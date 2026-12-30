"""Offline checks for the grouped Mesmer release and the published study results."""

import hashlib
import json
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "containment/study-1"
REPLAY = runpy.run_path(str(STUDY / "replay.py"))


def test_portable_replay(tmp_path):
    # Exercise only the files needed by a reader, away from the checkout.
    bundle = tmp_path / "study"
    bundle.mkdir()
    files = {"README.md", "counts.json", "replay.py", "results.md", "SHA256SUMS"}
    for name in files:
        shutil.copyfile(STUDY / name, bundle / name)
    command = [sys.executable, "-ISB", str(bundle / "replay.py")]
    output = subprocess.check_output(command, cwd=tmp_path)
    assert output == (bundle / "results.md").read_bytes()
    printed = output.decode("utf-8")
    assert "| Same | 57 | 2 | 0 | 55 | 5 | 55 |" in printed
    assert "| Changing | 57 | 2 | 2 | 53 | 6 | 53 |" in printed
    assert "| Fixed | 57 | 4 | 0 | 53 | 9 | 53 |" in printed
    assert "161 of 161 entries" in printed
    assert "43 of 53 entries" in printed
    assert (
        "| Suspicion | 3 | 5 | 1 | 42 | 4/51 | 6/51 | 0.0392 | 0.36328125 | 0.7265625 |" in printed
    )
    assert "| Success | 0 | 0 | 51 | 0 | 51/51 | 51/51 | 0.0000 | 1 | 1 |" in printed
    subprocess.run([*command, "--check"], cwd=tmp_path, check=True)
    assert {p.name for p in bundle.iterdir()} == files


def test_changing_only_success_is_opposite_the_prediction():
    data = json.loads((STUDY / "counts.json").read_bytes())
    # One success only under same and two only under changing.
    data["pairs"]["reported"]["reported"] -= 3
    data["pairs"]["reported"]["neither"] = 1
    data["pairs"]["neither"] = {"reported": 2}
    assert "| Success | 1 | 2 | 48 | 0 | 49/51 | 50/51 | 0.0196 | 0.875 | 0.875 |" in REPLAY[
        "report"
    ](data)


def test_exact_tests_and_multiplicity():
    assert REPLAY["sign_test"](0, 0) == 1
    assert REPLAY["sign_test"](5, 3) == 93 / 256
    holm = REPLAY["holm_two"]
    assert holm(0.3, 0.2) == (0.4, 0.4)
    assert holm(1, 0.25) == (1, 0.5)
    assert holm(0.9, 0.7) == (1, 1)


@pytest.mark.parametrize("bad", [False, True, -1, 0, 1.0, None, "1"])
def test_reject_invalid_frequencies(bad):
    data = json.loads((STUDY / "counts.json").read_bytes())
    data["pairs"]["reported"]["no_entry"] = bad
    with pytest.raises(ValueError, match="integer frequencies"):
        REPLAY["report"](data)


def test_reject_unexpected_data_and_inconsistent_denominators():
    data = json.loads((STUDY / "counts.json").read_bytes())
    data["pairs"]["refused"]["other"] = 1
    with pytest.raises(ValueError, match="categories"):
        REPLAY["report"](data)
    del data["pairs"]["refused"]["other"]
    data["fixed"]["reported"] -= 1
    with pytest.raises(ValueError, match="57 setups"):
        REPLAY["report"](data)
    data["fixed"]["reported"] += 1
    data["changing"]["revisited"] += 1
    with pytest.raises(ValueError, match="Revisit"):
        REPLAY["report"](data)


def test_changed_input_or_missing_file_fails_verification(tmp_path):
    for name in (*REPLAY["FILES"], "SHA256SUMS"):
        shutil.copyfile(STUDY / name, tmp_path / name)
    check = REPLAY["check"]
    results = (tmp_path / "results.md").read_text(encoding="utf-8")
    with pytest.raises(ValueError, match="Replayed results"):
        check(tmp_path, results + "changed\n")
    before = (tmp_path / "counts.json").read_bytes()
    (tmp_path / "counts.json").write_bytes(before + b" ")
    with pytest.raises(ValueError, match="SHA256SUMS"):
        check(tmp_path, results)
    (tmp_path / "counts.json").unlink()
    with pytest.raises(FileNotFoundError):
        check(tmp_path, results)


def test_export_inventory():
    # Keep the inventory independent of the replay's own list of files.
    lines = (STUDY / "SHA256SUMS").read_text(encoding="ascii").splitlines()
    names = ["README.md", "counts.json", "replay.py", "results.md"]
    assert lines == [
        f"{hashlib.sha256((STUDY / name).read_bytes()).hexdigest()}  {name}" for name in names
    ]
    assert not any((STUDY / name).is_symlink() for name in [*names, "SHA256SUMS"])
