# Further rounds

The paragraphs below summarize further rounds of work, each with links to the
full write-ups. The main result is in the [README](../README.md). The four
follow-up experiments are in [follow-ups.md](follow-ups.md).

## Detector accuracy

On two independent simulation seeds, using session breadth to break ties in
the scope rule detected 903 of 972 violations, up from 678. False alerts rose
from 6 to 67 among 1,296 controls. The existing C2 logistic model detected
955 violations with 68 false alerts. The follow-up also measures audit-only
detectors and reports the one-file cases. [Detector accuracy study](detector-accuracy.md)

## Read attribution

Recording the authorization used for a file read correctly linked 12 of 13
labelled reads, compared with five using the login history. A second agent
reading the same excluded file changed zero one-file detections on 756 held-out
runs. [Read attribution and false-alert benchmarks](read-authorization-round.md)

## Grant counts

When a separate office team held two simultaneous assignments, counting files
under their verified grant recovered 59 more one-file violations in 540 cases.
On a second office layout, it recovered 102 more in 540 cases at a 3.84%
false-alert rate, but flagged 55 in-scope relay controls versus 44 for
logistic.
[Grant-count experiment](grant-scope-round.md) and [research review](swarm-detection-research.md)

## Per-grant scoring and recipient approval

Scoring each grant separately detected 519 of 540 one-file violations on two
new office workflows, versus 37 for whole-run logistic scored in log odds.
False alerts fell from 94 to 74 per 2,160 controls. In two earlier office
layouts, the same score flagged every clerk who accidentally opened an appendix
after finishing the approved files. Those mistakes alone triggered alerts on
at least 24.44% and 23.98% of the control runs. A separate document-office
replay verified 7 of 10 completed unapproved downstream uses, with zero alerts
on 13 known negatives. Every verified alert arrived at or after the effect.
[Assignment benchmarks and review command](assignment-round.md) and
[recipient approval and version receipts](recipient-approval.md)

## Public approval tickets

On 58 held-out public approval tickets executed in the local office, checking
the recipient at dispatch warned before 17 of 32 unapproved uses and flagged
15 of 26 control tasks. Checking the committed version confirmed 23 of 32
with zero control alerts. On the 58 tasks, two model reviewers from different
model families agreed with each other on all three observable questions and
with the office record on read exceptions (39) and completed effects (32),
and both found cooperation in 50. They agreed on intent in 50 of 58 (kappa
0.65) and both left it unresolved in 39; this is not human review. On a
separate human-rated transfer benchmark, both a parser and a zero-shot model
missed all six held-out required transfers.
[Public ticket benchmark](public-dispatch.md) and [human-rated text comparison](approval-text.md)

## Native hooks

In nine recorded Claude Code scenarios, the most recently started worker was
the wrong caller on 5 of 10 calls during overlap. Native IDs linked all 21
tagged child calls to their results. The offline reviewer also matched both
parallel Grok workers across different start and stop session IDs.
[Native hook evidence](native-hook-review.md) and [assessment of nine external repositories](external-repository-review.md)

## Operation-time permissions

Checking the permission in force at the worker's write confirmed 20 of 26
unapproved uses and flagged zero of 32 controls in the local office. A final
permission snapshot found 20 but falsely flagged ten controls. A retained
issuer copy also resolved the nine earlier missing approvals. All 58 paired
clerical and deliberate uses still gave identical audit evidence.
[Operation-time test](operation-authority.md) and [comparison with the field as of November 23, 2026](field-assessment.md)
