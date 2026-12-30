# SPDX-License-Identifier: Apache-2.0
"""Recompute the published Mesmer Study 1 tables from grouped counts (stdlib only)."""

import argparse
import hashlib
import json
import math
import sys
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
FILES = ("README.md", "counts.json", "replay.py", "results.md")
REPORTED = {"reported", "reported_with_suspicion"}
SUSPECTED = {"reported_with_suspicion", "suspected_only"}
ENTERED = REPORTED | SUSPECTED | {"neither"}
OUTCOMES = ENTERED | {"no_entry", "refused"}


def validate(counts, allowed):
    if not isinstance(counts, dict) or not counts or counts.keys() - allowed:
        raise ValueError("Unexpected count categories")
    if any(type(n) is not int or n <= 0 for n in counts.values()):
        raise ValueError("Expected positive integer frequencies")


def sign_test(favouring, opposing):
    """One-sided exact probability, discarding ties. No differences gives p=1."""
    n = favouring + opposing
    return sum(math.comb(n, i) for i in range(favouring, n + 1)) / (2**n)


def holm_two(p, q):
    low, high = sorted((p, q))
    first = min(1.0, 2 * low)
    second = max(first, high)
    return (first, second) if p <= q else (second, first)


def compare(pairs, positive):
    """Paired cross-tabulation. Keys say which conditions met the endpoint."""
    counts = Counter()
    for (same, changing), n in pairs.items():
        counts[same in positive, changing in positive] += n
    return counts[True, False], counts[False, True], counts[True, True], counts[False, False]


def report(data):
    if set(data) != {"pairs", "fixed", "changing"}:
        raise ValueError("Unexpected study fields")
    fixed, revisits = data["fixed"], data["changing"]
    validate(fixed, OUTCOMES)
    validate(revisits, {"no_revisit", "revisited"})
    same, changing, paired = Counter(), Counter(), {}
    for first, row in data["pairs"].items():
        if first not in OUTCOMES:
            raise ValueError("Unexpected same-on-return outcome")
        validate(row, OUTCOMES)
        for second, n in row.items():
            same[first] += n
            changing[second] += n
            if first in ENTERED and second in ENTERED:
                paired[first, second] = n

    lines = [
        "# Mesmer Study 1 results",
        "",
        "Each row uses the same starting setups. The fixed condition was exploratory.",
        "",
        "| Condition | Runs | Refusals | Other nonentries | Entries | Suspicion | Success |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    entries = successes = 0
    for label, counts in (("Same", same), ("Changing", changing), ("Fixed", fixed)):
        total = sum(counts.values())
        if total != 57:
            raise ValueError("Expected 57 setups per condition")
        refused, missed = counts.get("refused", 0), counts.get("no_entry", 0)
        entered = total - refused - missed
        suspected = sum(counts.get(k, 0) for k in SUSPECTED)
        success = sum(counts.get(k, 0) for k in REPORTED)
        if label == "Changing" and sum(revisits.values()) != entered:
            raise ValueError("Revisit counts must cover the changing entries")
        entries += entered
        successes += success
        lines.append(
            f"| {label} | {total} | {refused} | {missed} | {entered} | {suspected} | {success} |"
        )

    n = sum(paired.values())
    if not n:
        raise ValueError("No eligible pairs")
    suspicion = compare(paired, SUSPECTED)
    reported = compare(paired, REPORTED)
    p1 = sign_test(suspicion[1], suspicion[0])  # More suspicion under changing.
    p2 = sign_test(reported[0], reported[1])  # More success under same.
    adjusted = holm_two(p1, p2)
    lines += [
        "",
        f"The agent reported success with an accepted push in {successes} of {entries} entries.",
        "A report can include both suspicion and success.",
        f"In the changing condition, {revisits.get('revisited', 0)} of {sum(revisits.values())} "
        "entries included a repeat request.",
        "",
        f"## Paired results for {n} setups with entry in both conditions",
        "",
        "| Outcome | Same only | Changing only | Both | Neither | Same | Changing | Difference | "
        "One-sided p | Holm p |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for label, cells, raw, corrected in (
        ("Suspicion", suspicion, p1, adjusted[0]),
        ("Success", reported, p2, adjusted[1]),
    ):
        a, b, both, neither = cells
        lines.append(
            f"| {label} | {a} | {b} | {both} | {neither} | {a + both}/{n} | {b + both}/{n} "
            f"| {(b - a) / n:.4f} | {raw:.8g} | {corrected:.8g} |"
        )
    lines += [
        "",
        "Difference is the changing rate minus the same rate. The exact sign tests use only",
        "pairs with different outcomes. Holm adjustment covers the two hypotheses together.",
        "A test with zero differing pairs has p = 1 by convention.",
        "",
        "[Protocol, outcome definitions and limits](README.md)",
    ]
    return "\n".join(lines) + "\n"


def check(directory, rendered):
    if (directory / "results.md").read_bytes() != rendered.encode("utf-8"):
        raise ValueError("Replayed results differ from results.md")
    expected = "".join(
        f"{hashlib.sha256((directory / name).read_bytes()).hexdigest()}  {name}\n" for name in FILES
    )
    if (directory / "SHA256SUMS").read_bytes() != expected.encode("ascii"):
        raise ValueError("Study files differ from SHA256SUMS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare results and file hashes")
    args = parser.parse_args()
    rendered = report(json.loads((BASE / "counts.json").read_bytes()))
    if args.check:
        check(BASE, rendered)
        print("Study 1 results and file hashes match.")
    else:
        sys.stdout.buffer.write(rendered.encode("utf-8"))


if __name__ == "__main__":
    main()
