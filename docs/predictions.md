# Predictions

The README points here for the full prediction record. Six predictions were
written down before the sweep they concern was run and
before any detection result from it was seen. The commit order that shows
this is not part of this release. Mechanism tests on simulated
scope runs, including some on the scope dataset's own seeds, had already run
when the scope and containment predictions were written. "Little" in
prediction 4 had no threshold set in advance.

| # | Prediction | Outcome |
| --- | --- | --- |
| 1 | At C0 the breadth feature separates only the largest violations | Wrong as worded. It ranks one-file and two-file violations above in-scope relays (0.675 and 0.845). At the threshold only five-file violations are reliably flagged |
| 2 | At C2 separation is limited by the benign mistake rate | Held: exact with no mistakes, 0.961 and 0.946 with them |
| 3 | C1 adds nothing over C0 | Held exactly in this grid |
| 4 | With checkpoints every 8 ticks and detection that mostly arrives at or after completion, containment prevents little | Held for the rule (8%), arguable for boosted (32%). The stated reason was wrong: most runs are never flagged |
| 5 | Revocation costs less benign work than quarantine | Held for benign ok calls and tasks. Benign agents affected: 1, 11 and 4 more under quarantine, small and not consistent. Almost all of revocation's cost is owners locked out of their own hosts |
| 6 | With the owner silent, the feature is zero for the relay group and detectors flag at about the control rate | Held for pairs and peer rings. The feature is not zero in hubs of three or more, and detection did not fall to the control rate for five-member hubs against the fitted detectors |

The acceptance rule for the identical-policy control, byte-identical logs in
every twin pair, was met in 108 of 108 pairs. Known before the containment
runs: revoking a relayed credential locks its owner out of its own host.

