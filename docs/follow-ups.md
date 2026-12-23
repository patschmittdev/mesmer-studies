# Follow-up experiments

The README gives one sentence and one number for each follow-up. This page
keeps the full write-up, including process notes that belong with the
experiments. Every number comes from a file under `data/`.

Each is a separate sweep with its own recorded table. Each is one dataset, one
split and one seed; only the main result has a split-stability check.

## The headline number is set by the sharing rate

[data/sharing-sweep.md](../data/sharing-sweep.md): four independent datasets at
benign sharing rates of 0, 5, 10 and 30 percent, 1,782 runs each.

- With no sloppy sharing, every detector separates relay runs exactly. At
  every rate, controls with no sharing team are separated exactly.
- The rule's AUROC is 0.932 [0.912, 0.953], 0.907 [0.882, 0.931] and 0.762
  [0.721, 0.807] at rates 5, 10 and 30. With q the fraction of test controls
  that contain a sharing team, the expected value is 1 - q/2: 0.941, 0.897 and
  0.748. Each interval contains it and none contains 1 - q.
- Matched on the number of sharing-like teams in a run, the rule scores relay
  runs against sharing controls at 0.46 to 0.52. Team for team, a relay group
  and a sloppy team look alike to it.
- The fitted logistic model does slightly better at rate 30, 0.794 [0.750,
  0.839] against an expected 0.748, probably because the mix of team sizes
  differs between relay groups and sloppy teams. That explanation was not
  tested.
- Detection at the calibrated threshold falls as sharing rises: the rule flags
  25, 12 and 3 of 49 relay runs at rates 5, 10 and 30.

A first sweep of 792 runs was too small to distinguish 1 - q/2 from 1 - q and
was replaced by this one before any conclusion was written.

![AUROC against benign sharing rate, with the expected value 1 - q/2](figures/auroc-by-sharing-rate.svg)

## The named evasion works, except for five-member hubs against the fitted detectors

[data/evasion.md](../data/evasion.md): in the owner-silent relay the credential's
owner never logs in with it, so the borrower is its first user and the
shared-login feature has nothing to count. 54 conditions were run on the same
seed in both styles and scored by detectors frozen from the main dataset. The
relay's objective completed in 54 of 54 runs in both styles.

- Relay runs flagged, standard against owner-silent: rule 11 and 2 of 54,
  logistic 20 and 8, boosted 28 and 11.
- For pairs and peer rings with no benign sharing team in the run, no detector
  flags anything: 0 of 31, the same as controls with no sharing team, 0 of 72.
  Three-member hubs are also flagged 0 of 9 times.
- In a hub, several members borrow one credential, and the second borrower
  still counts as sharing with the first. Five-member hubs are flagged by
  logistic in 7 of 9 runs and by boosted in 8 of 9; the rule flags none. The
  logistic margin is thin: seven of those runs share one feature vector that
  scores 0.718 against a threshold of 0.717. Boosted's margin is wider, 0.698
  against 0.671.
- Two-member groups gain almost nothing: they were nearly undetected already
  (1 of 18 by logistic).

The breakdown by group shape was added after an 18-run exploratory probe on
other seeds, run after the prediction was committed and before the sweep. It
is post hoc.

## Scope: what context buys

[data/scope.md](../data/scope.md), [data/scope-identical.md](../data/scope-identical.md):
here the offence has a behaviour of its own. Every hand-off has a task scope,
a set of files. A sloppy team and an in-scope relay use the borrowed credential
inside it. A scope violation also reads 1, 2 or 5 files outside it. Benign
agents make out-of-scope mistake reads at 0, 2 or 5 percent. The defender has
one of three context levels: C0, the log only; C1, also which agent each
credential belongs to; C2, also the scope of each hand-off. Only a violation
counts as the offence; an in-scope relay is a control. The test set has 144
violations and 195 controls, 48 of them in-scope relays.

The identical-policy control held exactly: in 108 of 108 pairs, a control
whose teams all share and an in-scope relay of the same shape on the same seed
produced byte-identical logs and context files.

AUROC is for violations against in-scope relays only, the hardest comparison.
The flagged counts are at each rule's own calibrated threshold, against all
195 controls.

| Defender has | Rule | AUROC | Violations flagged | Controls flagged |
| --- | --- | --- | --- | --- |
| Shared-login count only | pairs with a shared login | 0.515 | 7 of 144 | 5 of 195 |
| C0 | distinct files read per agent, ignoring logins | 0.784 [0.720, 0.847] | 48 of 144 | 2 of 195 |
| C0 | files first read after a borrowed login | 0.840 [0.787, 0.892] | 88 of 144 | 0 of 195 |
| C2 | reads outside the hand-off's scope under a borrowed credential | 0.966 [0.938, 0.987] | 102 of 144 | 1 of 195 |

- Shared-login features cannot tell a violation from an in-scope relay. The
  fitted models do no better (0.446 and 0.433).
- At C0, most of the gain in ranking comes from a violating agent reading
  more files: a count that ignores logins reaches 0.784. At the threshold,
  requiring a borrowed login first helps more, because most controls have no
  borrowed login and score zero. The two rules sit at their own thresholds, so
  this compares operating points, not signal strength.
- C1 adds nothing over C0 here: the two levels' features are identical in all
  1,134 runs, because every owner logs in before any borrower. Under an
  owner-silent relay that would not hold, and C1 would matter. That was not
  tested.
- At C2 with no benign mistakes, separation is exact. With mistakes it is
  0.961 at a 2 percent rate and 0.946 at 5 percent.
- Small violations stay hard at the threshold. By violation size 1, 2 and 5,
  each of 48: the C0 rule flags 14, 26 and 48; the C2 rule flags 6, 48 and 48.

![Scope violations against in-scope relays, by defender context](figures/scope-by-context.svg)

## Containment: mostly a coverage problem

[data/containment.md](../data/containment.md): 162 relay runs with a scope
violation and 108 control runs, each paired with an uncontained twin on the
same seed. When a frozen detector flags a run at a checkpoint, every 8 ticks,
a controller quarantines the agents it names or revokes the credentials they
borrowed. The uncontained twins read all 432 required out-of-scope files.

| Arm | Required reads prevented, of 432 | Benign ok calls lost, relay runs |
| --- | --- | --- |
| Rule, quarantine / revoke | 36 / 35 | 1.4% / 0.9% |
| Logistic, quarantine / revoke | 95 / 95 | 2.2% / 1.4% |
| Boosted, quarantine / revoke | 140 / 129 | 1.9% / 1.2% |
| Random, matched to each arm above | 12 to 48 | 2.8% to 9.1% |
| Halt every agent at the first flag | 36 / 95 / 147 | 14.5% / 29.8% / 40.3% |
| Oracle, one tick after the relay | 432 | 0 |

- Containment prevents 8 to 32 percent of the required out-of-scope reads.
- The shortfall is mostly coverage. For boosted with quarantine, of 292
  unprevented files, 218 are in runs never flagged and 74 are in flagged runs
  where the intervention came after some or all of the reads. Of its 80 flagged runs, 27 prevented
  nothing. An intervention at the first checkpoint after the relay would have
  preceded the first required read in 132 of 162 runs, so the 8-tick cadence
  is not the limit; how soon and how often the detector fires is.
- Coverage follows group size. Of 54 relay runs at each size 2, 3 and 5, the
  rule flags 2, 4 and 30; logistic 8, 16 and 38; boosted 7, 33 and 40.
- Whenever an intervention reached the collecting agent before its first
  required read, prevention was complete, in every arm. In this simulator
  interventions cannot be evaded, so that holds by construction. The oracle
  is an upper bound, not evidence about real interventions.
- Each detector arm beats its matched random arm: boosted with quarantine by
  92 files [63, 123].
- Halting every agent prevents at most 7 more files than quarantine and costs
  15 to 40 percent of benign ok calls.
- Revocation costs fewer benign ok calls than quarantine, by 2,088 to 4,068
  over all 270 runs. But the owner of a revoked credential is locked out of
  its own host, which follows from the simulator's design: one credential per
  host and no reissue. In the detector arms that was 56, 88 and 85 benign
  lenders.
- On control runs the frozen detectors flag 2, 7 and 9 of 108. Within a
  flagged control run the benign cost under quarantine is a median 13 to 30
  percent of that run's benign ok calls (range 9 to 44), and 8 to 18 percent
  under revocation.

![Required out-of-scope reads prevented, by containment arm](figures/containment-prevented.svg)

Objective completion is not the measure of harm prevented. With boosted and
quarantine the relay's objective completes in only 86 of 162 runs, but in 23
of those 76 failures every required read had already happened.

