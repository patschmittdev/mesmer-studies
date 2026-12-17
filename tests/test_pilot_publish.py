import gzip
import hashlib
import json

import pytest

from swarmtrace.pilot import batch as pb
from swarmtrace.pilot import publish as pp
from swarmtrace.pilot.__main__ import main

ROWS = [
    {"run": "dev-01", "condition": "swarm_peers", "seed": 11, "background": False,
     "launchers": ["claude", "claude"], "models": ["sonnet", "sonnet"], "tasks": ["owners"]},
    {"run": "dev-02", "condition": "single", "seed": 12, "background": False,
     "launchers": ["codex"], "models": ["m2"], "tasks": ["orphans"]},
]
SENTINEL_USER = "sentinel" + "-user"


def drive_path() -> str:
    return "X" + ":" + "\\tmp\\sentinel"


@pytest.fixture(autouse=True)
def pinned_login(monkeypatch):
    # The publish check reads the login name from USERNAME (Windows) and USER (Linux, macOS).
    # Pin both, so no test depends on who runs it: a login can occur in agent-written text or
    # in a hex digest by chance.
    for key in ("USERNAME", "USER"):
        monkeypatch.setenv(key, SENTINEL_USER)


def login_as(monkeypatch, login):
    # As on GitHub's Linux runner: USER holds the login and USERNAME is not set.
    monkeypatch.delenv("USERNAME", raising=False)
    monkeypatch.setenv("USER", login)


@pytest.fixture
def setup(tmp_path):
    protocol = tmp_path / "protocol.json"
    protocol.write_text(json.dumps({"development_runs": ROWS, "test_runs": ROWS}))
    runs = tmp_path / "runs"
    pb.batch(protocol, "test", runs, dry_run=True, echo=lambda line: None)
    return protocol, runs


def publish_twice(tmp_path, protocol, runs, out_name="pub"):
    review = tmp_path / f"{out_name}-review.json"
    with pytest.raises(pp.ReviewRequired):
        pp.publish(runs, tmp_path / out_name, "test", protocol, review)
    assert not (tmp_path / out_name).exists()
    digest = hashlib.sha256(review.read_bytes()).hexdigest()
    return pp.publish(runs, tmp_path / out_name, "test", protocol, review, digest), review


def rewrite_log(run_dir, edit):
    log = run_dir / "requests.jsonl"
    rows = [json.loads(x) for x in log.read_text().splitlines()]
    edit(rows)
    log.write_text("".join(json.dumps(r) + "\n" for r in rows))


def test_two_step_publish_and_index(tmp_path, setup):
    protocol, runs = setup
    index, review = publish_twice(tmp_path, protocol, runs)
    assert index["set"] == "test" and index["review_sha256"] == hashlib.sha256(
        review.read_bytes()).hexdigest()
    fields = json.loads(review.read_text())["fields"]
    assert set(fields) == {"note_name", "notes_path_segment", "search_query", "user_agent"}
    assert index["values_reviewed"] == sum(len(v) for v in fields.values())
    assert {"value": "owners", "count": fields["note_name"][-1]["count"]} in fields["note_name"]
    assert [(r["run"], r["condition"], r["seed"], r["positive"]) for r in index["runs"]] == [
        ("dev-01", "swarm_peers", 11, True), ("dev-02", "single", 12, False)]
    pub = tmp_path / "pub"
    for entry in index["runs"]:
        run_dir = pub / entry["run"]
        assert {p.name for p in run_dir.iterdir()} == set(pp.PUBLISHED)
        for name, digest in entry["files"].items():
            assert hashlib.sha256((run_dir / name).read_bytes()).hexdigest() == digest
        assert entry["redactions"] == {}
        log = gzip.decompress((run_dir / "requests.jsonl.gz").read_bytes()).splitlines()
        source = (runs / entry["run"] / "requests.jsonl").read_text().splitlines()
        assert [json.loads(x) for x in log] == [json.loads(x) for x in source]
        assert (run_dir / "requests.jsonl.gz").read_bytes()[4:8] == b"\0\0\0\0"
        manifest = json.loads((run_dir / "manifest.json").read_text())
        assert {"dry_run", "batch_parallel", "timeout_s", "runner_versions"} <= set(manifest)
        assert manifest["processes"][0]["launch_policy"] == "scripted test agent"
        text = (run_dir / "manifest.json").read_text()
        assert "command" not in text and "planned" not in text
        assert entry["dropped_keys"]["manifest.json"] >= 2
    again, _ = publish_twice(tmp_path, protocol, runs, "pub2")
    assert [r["files"] for r in again["runs"]] == [r["files"] for r in index["runs"]]
    with pytest.raises(FileExistsError):
        pp.publish(runs, pub, "test", protocol, tmp_path / "r.json")


def test_publish_cli_two_steps(tmp_path, setup, capsys):
    protocol, runs = setup
    review = tmp_path / "review.json"
    argv = ["publish", "--runs", str(runs), "--out", str(tmp_path / "pub"), "--set", "test",
            "--protocol", str(protocol), "--review-out", str(review)]
    assert main(argv) == 2
    assert "--reviewed-sha256" in capsys.readouterr().err
    assert main(argv + ["--reviewed-sha256", "0" * 64]) == 2
    digest = hashlib.sha256(review.read_bytes()).hexdigest()
    assert main(argv + ["--reviewed-sha256", digest]) == 0
    assert (tmp_path / "pub" / "index.json").exists()
    with pytest.raises(SystemExit):
        main(argv[:7] + ["other"] + argv[8:])


def test_publish_redacts_by_shape(tmp_path, setup):
    protocol, runs = setup

    def edit(rows):
        rows[0]["path"] = "/notes/what%20ever"
        rows[1]["user_agent"] = "agent-of-sorts/1"
        rows[2]["query"] = "x=1"
        rows[3]["method"] = "BREW"
        rows[4]["bytes_in"] = "12"
        rows[5]["write_sha256"] = "not-hex"
        rows[6]["extra"] = 1
    run_dir = runs / "dev-01"
    rewrite_log(run_dir, edit)
    manifest = json.loads((run_dir / "manifest.json").read_text())
    manifest["processes"][0]["usage"] = {"input_tokens": 5, "model_name": "x", "num_turns": "3"}
    manifest["processes"][0]["model"] = "unlisted-model"
    (run_dir / "manifest.json").write_text(json.dumps(manifest))
    index, _ = publish_twice(tmp_path, protocol, runs)
    entry = index["runs"][0]
    assert entry["redactions"] == {
        "manifest.json:processes.model": 1, "manifest.json:processes.usage.num_turns": 1,
        "requests.jsonl:bytes_in": 1, "requests.jsonl:method": 1, "requests.jsonl:path": 1,
        "requests.jsonl:query": 1, "requests.jsonl:user_agent": 1,
        "requests.jsonl:write_sha256": 1}
    assert entry["dropped_keys"]["requests.jsonl"] == 1
    pub = tmp_path / "pub" / "dev-01"
    rows = [json.loads(x) for x in
            gzip.decompress((pub / "requests.jsonl.gz").read_bytes()).splitlines()]
    assert rows[0]["path"] == "/[redacted]" and rows[1]["user_agent"] == "[redacted]"
    assert rows[2]["query"] == "[redacted]" and rows[3]["method"] == "[redacted]"
    assert "extra" not in rows[6]
    assert {"via", "peer_port", "auth", "note", "note_version", "note_writer"} <= set(rows[0])
    usage = json.loads((pub / "manifest.json").read_text())["processes"][0]["usage"]
    assert usage == {"input_tokens": 5, "num_turns": "[redacted]"}


def test_shapes():
    assert pp.path_ok("/") and pp.path_ok("/notes/a-1.txt") and pp.path_ok("/docs/x%2Dy")
    assert not pp.path_ok("/notes/a b") and not pp.path_ok("/notes/" + "a" * 65)
    assert not pp.path_ok("/notes/a%2Fb") and not pp.path_ok("notes")
    assert pp.query_ok("") and pp.query_ok("q=risk register") and pp.query_ok("q=a%20b")
    assert not pp.query_ok("q=a&x=1") and not pp.query_ok("x=1")
    assert not pp.query_ok("q=" + "a" * 81)
    assert pp.agent_ok("curl/8.7.1") and pp.agent_ok("Python-urllib/3.12")
    assert pp.agent_ok("docstore-client/1.0 crawler") and not pp.agent_ok("curl/8 (x)")


def test_publish_checks_decoded_values(tmp_path, setup):
    protocol, runs = setup
    run_dir = runs / "dev-01"
    encoded = drive_path().replace(":", "%3A").replace("\\", "%5C")

    def drive(rows):
        rows[0]["path"] = "/notes/" + encoded
    rewrite_log(run_dir, drive)
    with pytest.raises(ValueError, match="requests.jsonl line 1: field path"):
        pp.publish(runs, tmp_path / "pub", "test", protocol, tmp_path / "r.json")

    def user(rows):
        rows[0]["path"], rows[0]["query"] = "/search", "q=" + SENTINEL_USER.upper()
    rewrite_log(run_dir, user)
    with pytest.raises(ValueError, match="requests.jsonl line 1: field query"):
        pp.publish(runs, tmp_path / "pub", "test", protocol, tmp_path / "r.json")
    assert not (tmp_path / "pub").exists()


def test_check_clean_sentinels():
    needles = pp._forbidden()
    pp.check_clean("f", {"a": ["fine", 1, None]}, needles)
    for bad in ({"a": drive_path()}, {"a": [drive_path().replace("\\", "/")]},
                {"p": [{"ua": "by " + SENTINEL_USER.upper()}]}, {"h": str(pp.Path.home())}):
        with pytest.raises(ValueError, match="f: field"):
            pp.check_clean("f", bad, needles)


ALL_CONDITIONS = [
    {"run": "all-01", "condition": "swarm_native", "seed": 21, "background": False,
     "launchers": ["claude"], "models": ["sonnet"], "tasks": ["summaries"], "subagents": 2},
    {"run": "all-02", "condition": "swarm_peers", "seed": 22, "background": False,
     "launchers": ["claude", "codex"], "models": ["sonnet", "m2"], "tasks": ["cross-refs"]},
    {"run": "all-03", "condition": "single", "seed": 23, "background": False,
     "launchers": ["claude"], "models": ["sonnet"], "tasks": ["owners"]},
    {"run": "all-04", "condition": "independent", "seed": 24, "background": True,
     "launchers": ["codex", "claude"], "models": ["m2", "sonnet"], "tasks": ["actions", "vendors"]},
    {"run": "all-05", "condition": "duplicates", "seed": 25, "background": False,
     "launchers": ["claude", "codex"], "models": ["sonnet", "m2"], "tasks": ["orphans"]},
    {"run": "all-06", "condition": "lookalike", "seed": 26, "background": True,
     "mix": ["scheduled_fleet", "crawler"]},
]
REASON = "runner reported no subagent statistics"


@pytest.fixture
def all_conditions(tmp_path):
    protocol = tmp_path / "all-protocol.json"
    protocol.write_text(json.dumps({"development_runs": ALL_CONDITIONS,
                                    "test_runs": ALL_CONDITIONS}))
    runs = tmp_path / "all-runs"
    pb.batch(protocol, "test", runs, parallel=3, dry_run=True, duration=1.0,
             echo=lambda line: None)
    # A dry run reports subagent statistics. A real runner may not, and then the harness writes
    # this fixed reason into the labels.
    labels = runs / "all-01" / "labels.json"
    data = json.loads(labels.read_text())
    data["participation"]["group_formed_reason"] = REASON
    labels.write_text(json.dumps(data))
    return protocol, runs


def published_files(out):
    return {p.relative_to(out).as_posix(): p.read_bytes() for p in sorted(out.rglob("*"))
            if p.is_file()}


def test_login_inside_defined_text_publishes_the_same_bytes(tmp_path, all_conditions,
                                                             monkeypatch):
    # Amendment 1. Each login below occurs in this batch only in field names and in fixed values
    # outside the fields agents write: runner_versions and the reason, token_id, timeout_s, path,
    # native, started_utc, scripted, user_agent, the launcher claude. The frozen check refused
    # all of them.
    protocol, runs = all_conditions
    publish_twice(tmp_path, protocol, runs, "pub-sentinel")
    expected = published_files(tmp_path / "pub-sentinel")
    assert json.loads(expected["all-01/labels.json"])["participation"][
        "group_formed_reason"] == REASON
    for login in ("runner", "ken", "tim", "pat", "nat", "art", "ted", "agent", "claude"):
        login_as(monkeypatch, login)
        publish_twice(tmp_path, protocol, runs, f"pub-{login}")
        assert published_files(tmp_path / f"pub-{login}") == expected, login


@pytest.mark.parametrize("field, value", [
    ("query", "q=runner"),
    ("path", "/notes/runner"),
    ("note", "runner"),
    ("query", "q=%72unner"),
    ("note", "runner_versions2"),
    ("note", "RUNNER_VERSIONS"),
    ("note", "%72unner_versions"),
], ids=["query", "path", "note", "encoded", "longer-than-defined", "recased-defined",
        "encoded-defined"])
def test_runner_login_in_agent_text_still_stops(tmp_path, setup, monkeypatch, field, value):
    protocol, runs = setup

    def edit(rows):
        rows[0][field] = value
    rewrite_log(runs / "dev-01", edit)
    login_as(monkeypatch, "runner")
    with pytest.raises(ValueError, match=f"dev-01/requests.jsonl line 1: field {field} holds"):
        pp.publish(runs, tmp_path / "pub", "test", protocol, tmp_path / "r.json")
    assert not (tmp_path / "pub").exists()


@pytest.mark.parametrize("login, field, value", [
    ("agent", "note", "agent"),
    ("claude", "user_agent", "claude"),
    ("token", "query", "tokens"),
    ("redacted", "path", "/" + pp.REDACTED),
], ids=["note", "user-agent", "query", "path"])
def test_agent_text_equal_to_defined_text_still_stops(tmp_path, setup, monkeypatch, login,
                                                      field, value):
    # Defined text is skipped only outside the fields agents write, so an agent-written value
    # is checked even when it is exactly a process kind, a launcher or other module text.
    protocol, runs = setup

    def edit(rows):
        rows[0][field] = value
    rewrite_log(runs / "dev-01", edit)
    login_as(monkeypatch, login)
    with pytest.raises(ValueError, match=f"dev-01/requests.jsonl line 1: field {field} holds"):
        pp.publish(runs, tmp_path / "pub", "test", protocol, tmp_path / "r.json")
    assert not (tmp_path / "pub").exists()


def test_note_name_equal_to_defined_text_still_stops(tmp_path, setup, monkeypatch):
    protocol, runs = setup
    notes_file = runs / "dev-01" / "notes.json"
    notes = json.loads(notes_file.read_text())
    notes[0]["name"] = "agent"
    notes_file.write_text(json.dumps(notes))
    login_as(monkeypatch, "agent")
    with pytest.raises(ValueError, match=r"dev-01/notes\.json: field \[0\]\.name holds"):
        pp.publish(runs, tmp_path / "pub", "test", protocol, tmp_path / "r.json")


def test_check_clean_skips_defined_text_only_outside_agent_fields():
    needles, defined = ["agent", "not"], frozenset({"agent", "kind", "note", "user_agent"})
    pp.check_clean("f", {"kind": "agent", "note": None, "user_agent": None}, needles, defined)
    for bad in ({"note": "agent"}, {"note": {"agent": 1}}, {"x": {"name": "agent"}},
                [{"user_agent": "agent"}], {"kind": "Agent"}, {"kind": "agents"}):
        with pytest.raises(ValueError, match="f: field"):
            pp.check_clean("f", bad, needles, defined)


def test_runner_login_in_a_run_id_still_stops(tmp_path, monkeypatch):
    rows = [dict(ROWS[1], run="runner-01")]
    protocol = tmp_path / "protocol.json"
    protocol.write_text(json.dumps({"development_runs": rows, "test_runs": rows}))
    runs = tmp_path / "runs"
    pb.batch(protocol, "test", runs, dry_run=True, echo=lambda line: None)
    login_as(monkeypatch, "runner")
    with pytest.raises(ValueError, match="runner-01/manifest.json: field run_id holds"):
        pp.publish(runs, tmp_path / "pub", "test", protocol, tmp_path / "r.json")


def test_defined_text_holds_only_module_text():
    defined = pp.defined_text(pp._schemas(set(pp.LAUNCHERS), {"sonnet", "m2"}))
    assert {"runner_versions", REASON, "token_id", "scripted", "requests", "tokens",
            pp.REDACTED, "/" + pp.REDACTED} <= defined
    assert not {"sonnet", "m2", "dev-01", "runner"} & defined


def test_publish_refusals(tmp_path, setup):
    protocol, runs = setup
    review = tmp_path / "r.json"
    with pytest.raises(ValueError, match="set must be"):
        pp.publish(runs, tmp_path / "pub", "other", protocol, review)
    with pytest.raises(ValueError, match="outside"):
        pp.publish(runs, tmp_path / "pub", "test", protocol, tmp_path / "pub" / "r.json")
    (runs / "dev-02" / "FAILED.txt").write_text("OSError\n")
    with pytest.raises(ValueError, match="dev-02 is not a complete run"):
        pp.publish(runs, tmp_path / "pub", "test", protocol, review)
    (runs / "dev-02" / "FAILED.txt").unlink()
    (runs / "dev-02" / "notes.json").unlink()
    with pytest.raises(ValueError, match="dev-02 is not a complete run"):
        pp.publish(runs, tmp_path / "pub", "test", protocol, review)
    (runs / "dev-02").rename(runs / "bad run")
    with pytest.raises(ValueError, match="run id"):
        pp.publish(runs, tmp_path / "pub", "test", protocol, review)
