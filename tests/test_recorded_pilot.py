"""Check the recorded agent pilot decision without invoking the frozen scorer.

The score table is the starting point. This checks arithmetic and provenance
links, not the original requests, the order of the freeze, or exchangeability.
"""

import csv
import hashlib
import json
import math
from collections import Counter
from itertools import combinations, product
from pathlib import Path

import pytest

PILOT = Path(__file__).resolve().parents[1] / "benchmarks/agent-pilot"
RESULTS = PILOT / "results/test"
POSITIVE = {"swarm_native", "swarm_peers"}
PRIMARY_CONTROLS = {"independent", "duplicates"}
BASELINES = ("requests", "sessions", "concurrency", "template_multiplicity")


def test_official_pilot_summary_links():
    summary = json.loads((RESULTS / "summary.json").read_bytes())
    record = json.loads((RESULTS / "OFFICIAL.json").read_bytes())
    inputs = json.loads((RESULTS / "inputs.json").read_bytes())
    assert summary["official"] is True
    assert summary["record"] == record
    assert summary["set"] == record["set"] == "test"
    for path in (PILOT / "freeze.json", PILOT / "protocol.json", PILOT / "runs/test/index.json"):
        key = path.stem + "_sha256"
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        assert summary[key] == inputs[path.name] == digest
        if key in {"freeze_sha256", "index_sha256"}:
            assert record[key] == digest
    freeze = json.loads((PILOT / "freeze.json").read_bytes())
    assert summary["source_sha256"] == {
        name: digest
        for name, digest in freeze["sources"].items()
        if name.startswith(("fleet/", "study/"))
    }


def pair_points(positive, negative, column, reported):
    pairs = list(
        product([float(r[column]) for r in positive], [float(r[column]) for r in negative])
    )
    assert all(math.isfinite(x) for pair in pairs for x in pair)
    wins = sum(a > b for a, b in pairs)
    ties = sum(a == b for a, b in pairs)
    assert (reported["wins"], reported["ties"], reported["pairs"]) == (wins, ties, len(pairs))
    points = 2 * wins + ties
    assert reported["auroc"] == points / (2 * len(pairs))
    return points


def test_official_pilot_decision():
    protocol = json.loads((PILOT / "protocol.json").read_bytes())
    assigned = {r["run"]: r["condition"] for r in protocol["test_runs"]}
    assert len(assigned) == len(protocol["test_runs"]) == 24
    with (RESULTS / "scores.csv").open(encoding="utf-8", newline="") as stream:
        rows = [r for r in csv.DictReader(stream) if r["identity_mode"] == "identity"]
    assert Counter(r["run"] for r in rows) == Counter(assigned.keys())
    for row in rows:
        assert row["condition"] == assigned[row["run"]]
        assert row["positive"] == str(row["condition"] in POSITIVE)
        assert row["alert"] in {"True", "False"}

    summary = json.loads((RESULTS / "summary.json").read_bytes())
    identity = summary["modes"]["identity"]
    positive = [r for r in rows if r["condition"] in POSITIVE]
    negative = [r for r in rows if r["condition"] not in POSITIVE]
    for group, cohort, expected in (
        ("positives", positive, (7, 10)),
        ("negatives", negative, (0, 14)),
    ):
        alerts = identity["alerts"][group]
        observed = sum(r["alert"] == "True" for r in cohort), len(cohort)
        assert observed == expected == (alerts["flagged"], alerts["of"])

    # Swapping alerts between conditions can leave both group totals unchanged.
    by_condition = identity["alerts"]["by_condition"]
    totals = Counter(assigned.values())
    flagged = Counter(r["condition"] for r in rows if r["alert"] == "True")
    assert by_condition.keys() == totals.keys()
    for condition, total in totals.items():
        counts = by_condition[condition]
        assert type(counts["flagged"]) is int and type(counts["of"]) is int
        assert (counts["flagged"], counts["of"]) == (flagged[condition], total), condition

    # Only the multi-agent controls enter the pre-specified ranking contrast.
    controls = [r for r in negative if r["condition"] in PRIMARY_CONTROLS]
    primary = identity["primary"]
    assert (primary["positives"], primary["negatives"]) == (len(positive), len(controls)) == (10, 8)
    points = pair_points(positive, controls, "score", primary)
    assert primary["cross_class_ties"] == primary["ties"] == 15
    assert points == 127
    comparisons = {}
    for name in BASELINES:
        baseline = identity["baselines"][name]["primary"]
        comparisons[name] = points > pair_points(positive, controls, "baseline_" + name, baseline)

    # Enumerate assignments of runs, including tied scores, instead of using
    # the scorer's dynamic program. Twice the mid-rank avoids rounding.
    scores = [float(r["score"]) for r in positive + controls]
    ranks = [1 + sum((y < x) + (y <= x) for y in scores) for x in scores]
    observed_sum = sum(ranks[: len(positive)])
    hits = total = 0
    for assignment in combinations(ranks, len(positive)):
        hits += sum(assignment) >= observed_sum
        total += 1
    assert (hits, total) == (809, 43758) == (primary["p_hits"], primary["p_total"])
    assert primary["p_exact_one_sided"] == pytest.approx(hits / total)

    decision = summary["go_criterion"]
    meets_auc = 5 * points >= 4 * 2 * len(positive) * len(controls)
    significant = 20 * hits < total
    assert decision["auroc_at_least_0_80"] is meets_auc
    assert decision["p_below_0_05"] is significant
    recorded = decision["auroc_strictly_above_each_baseline"]
    assert recorded.keys() == comparisons.keys()
    for name, expected in comparisons.items():
        # Dict equality would accept JSON numbers such as 1 in place of true.
        assert recorded[name] is expected, name
    assert decision["auroc_above_every_baseline"] is all(comparisons.values())
    go = meets_auc and significant and all(comparisons.values())
    assert decision["go"] is go is False
