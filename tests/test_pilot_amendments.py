import json
import re
from pathlib import Path

from swarmtrace.study.freeze import (
    FREEZE_PACKAGES,
    SCORING_PACKAGES,
    sha256_file,
    sha256_source,
    source_hashes,
)

ROOT = Path(__file__).resolve().parents[1]
PILOT = ROOT / "benchmarks" / "agent-pilot"
HEX64 = re.compile(r"[0-9a-f]{64}")
DAY = re.compile(r"\d{4}-\d{2}-\d{2}")


def test_sources_differ_from_the_freeze_only_by_recorded_amendments():
    # The scoring commands refuse to run when a frozen source differs from freeze.json. A later
    # change to a frozen file is therefore recorded in amendments.json with its hashes, and the
    # official replay runs from the release commit. This fails on any change not recorded there.
    record = json.loads((PILOT / "amendments.json").read_text(encoding="utf-8"))
    freeze = json.loads((PILOT / "freeze.json").read_text(encoding="utf-8"))
    assert record["freeze_sha256"] == sha256_file(PILOT / "freeze.json")
    official = json.loads((PILOT / "results" / "test" / "OFFICIAL.json").read_text("utf-8"))
    assert official["freeze_sha256"] == record["freeze_sha256"]
    assert sha256_source(PILOT / freeze["protocol"]["file"]) == freeze["protocol"]["sha256"]
    expected, day = freeze["sources"], freeze["frozen_utc"][:10]
    for number, amendment in enumerate(record["amendments"], 1):
        assert set(amendment) == {"id", "date_utc", "after", "files", "reason", "effect"}
        assert amendment["id"] == number
        assert DAY.fullmatch(amendment["date_utc"]) and amendment["date_utc"] >= day
        day = amendment["date_utc"]
        for key in ("after", "reason", "effect"):
            assert isinstance(amendment[key], str) and amendment[key].strip(), key
        assert amendment["files"]
        for name, change in amendment["files"].items():
            assert name.split("/")[0] not in SCORING_PACKAGES, f"{name} is scoring code"
            assert expected.get(name) == change["before_sha256"], name
            assert HEX64.fullmatch(change["after_sha256"]), name
            expected[name] = change["after_sha256"]
    assert source_hashes(FREEZE_PACKAGES, ROOT / "src" / "swarmtrace") == expected
