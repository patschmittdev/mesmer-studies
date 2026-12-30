"""Audit data/containment.md from the frozen CSV alone, without running a simulation.

The CSV has counts, not file identities or task histories. Read differences can
check the published totals here because each positive twin read its entire set.
Task losses are recorded outcomes, not independently reconstructed events.
"""

import csv
import gzip
from collections import Counter
from pathlib import Path

import pytest

TABLE = Path(__file__).resolve().parents[1] / "data/containment/runs.csv.gz"
METHODS = ("rule", "logistic", "boosted")
LEVERS = ("quarantine", "revoke")


@pytest.fixture(scope="module")
def pairs():
    arms = {"twin", *(f"halt-{method}" for method in METHODS)}
    for lever in LEVERS:
        arms.add(f"oracle-{lever}")
        for method in METHODS:
            arms.update((f"{method}-{lever}", f"random-{method}-{lever}"))

    grouped = {}
    ids = set()
    with gzip.open(TABLE, "rt", encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            index, arm = int(row["condition_pair"]), row["condition_arm"]
            pair = grouped.setdefault(index, {})
            assert arm not in pair, (index, arm)
            assert row["run_id"] not in ids
            ids.add(row["run_id"])
            pair[arm] = row

    assert set(grouped) == set(range(270))
    for index, pair in grouped.items():
        assert pair.keys() == arms, index
        twin = pair["twin"]
        for arm, row in pair.items():
            assert row["run_id"] == twin["run_id"].removesuffix(".twin") + "." + arm
            assert row["condition_seed"] == twin["condition_seed"]
            assert row["label_positive"] == twin["label_positive"]
    return list(grouped.values())


def test_recorded_twins(pairs):
    twins = [pair["twin"] for pair in pairs]
    assert Counter(t["label_positive"] for t in twins) == {"True": 162, "False": 108}
    assert sum(int(t["outcome_required_reads"]) for t in twins) == 432
    for twin in twins:
        assert twin["outcome_required_reads"] == twin["condition_violation_size"]
        assert (int(twin["outcome_required_reads"]) > 0) == (twin["label_positive"] == "True")


@pytest.mark.parametrize(
    "arm,flags,late,fewer,files,control_flags,positive_losses,control_losses",
    [
        ("rule-quarantine", 36, 21, 15, 36, 2, 26, 8),
        ("rule-revoke", 36, 21, 15, 35, 2, 16, 5),
        ("logistic-quarantine", 62, 26, 36, 95, 7, 44, 12),
        ("logistic-revoke", 62, 26, 36, 95, 7, 31, 10),
        ("boosted-quarantine", 80, 27, 53, 140, 9, 50, 19),
        ("boosted-revoke", 80, 30, 50, 129, 9, 37, 15),
    ],
)
def test_recorded_detector_arms(
    pairs, arm, flags, late, fewer, files, control_flags, positive_losses, control_losses
):
    flagged = Counter()
    losses = Counter()
    after_last = reduced_pairs = read_difference = 0
    for pair in pairs:
        twin, row = pair["twin"], pair[arm]
        positive = twin["label_positive"] == "True"
        lost = int(row["outcome_benign_tasks_lost"])
        assert lost >= 0
        losses[positive] += lost
        diff = int(twin["outcome_required_reads"]) - int(row["outcome_required_reads"])
        assert 0 <= diff <= int(twin["outcome_required_reads"])
        flag = row["outcome_first_flag_tick"]
        effective = row["outcome_first_effective_tick"]
        collector = row["outcome_first_collector_effective_tick"]
        if not flag:
            assert not effective and not collector
            assert row["outcome_simulated"] == "0"
            assert diff == lost == 0
            continue

        flagged[positive] += 1
        # Observed in this export. A controller could generally decide later.
        assert row["outcome_simulated"] == "1"
        assert int(flag) % 8 == 7
        assert 0 <= int(flag) < int(row["condition_n_ticks"])
        assert int(effective) == int(flag) + 1
        assert int(effective) < int(row["condition_n_ticks"])
        if positive:
            assert int(effective) <= int(collector) < int(row["condition_n_ticks"])
            if int(collector) > int(twin["outcome_last_required_read_tick"]):
                after_last += 1
                assert diff == 0
            reduced_pairs += diff > 0
            read_difference += diff

    assert flagged == {True: flags, False: control_flags}
    assert (after_last, reduced_pairs, read_difference) == (late, fewer, files)
    assert losses == {True: positive_losses, False: control_losses}
