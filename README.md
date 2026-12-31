# Mesmer

When should you interrupt a coding agent? An alert can be wrong. If you move
an agent into a copy of its workspace, it might report success while its
teammates wait for a change that never arrives.

I studied those two decisions separately.

| Study | What I measured | What happened |
| --- | --- | --- |
| [Detection with Swarm Detect](#detection-with-swarm-detect) | Could an audit log distinguish misuse from accidental login sharing? | At the selected cutoff, the detector flagged [14 of 32 misuse runs and 5 of 86 controls](data/headline.md). |
| [Containment with a decoy](containment/study-1/README.md) | Would a coding agent question a workspace that changed on a return visit? | One local model reported success in [all 161 entries](containment/study-1/results.md). Neither prediction about changing the decoy was supported. |

In the containment study a planted value triggered the switch. Swarm Detect
never controlled it. The cost of sending an ordinary team into the decoy
remains an open question.

## Check the results

- **Containment.** Run `python containment/study-1/replay.py --check` with
  Python 3.12. Omit `--check` to print the tables. The replay uses only the
  standard library and grouped counts. The engine and original sessions stay private.
- **Recorded results.** From the repository root in the [development
  environment](#reproduce), run `python -m pytest -q tests/recorded` to check
  the grouped decoy results, paired blocking records and agent pilot decision.
  These [offline checks](docs/reproduce.md#check-recorded-results) use no model
  calls or new simulations.
- **Detection.** [Verify the recorded data](#reproduce) or follow the
  [reproduction guide](docs/reproduce.md) to run the simulation.

## Containment with a decoy

I ran the same 57 starting setups with two kinds of decoy. One kept files
the same on return. The other could change them. In the 51 setups where
the agent entered both, the judge recorded suspicion in 4 cases with the
first decoy and 6 with the second. The agent reported success in both
conditions every time it entered. A separate exploratory condition brings
the total to 171 runs.

The judge used the same model as the agent. Those labels remain provisional.
[Read the protocol and limitations](containment/study-1/README.md) or
[inspect the paired results](containment/study-1/results.md).

## Detection with Swarm Detect

In this simulation some agents share a login for work they are not
allowed to do. Ordinary teams sometimes share a login by mistake.

The Python package and command are named `swarmtrace`.

**What I found**

- Basic access logs cannot tell the two apart.
- Audit logs can spot shared logins, but a careless team and a cheating group
  look the same, so the score depends on how often teams share logins by
  mistake.
- Knowing which files each hand-off was allowed to touch helps a lot.
- In the paired simulation, blocking after an alert prevented 8 to 32 percent
  of required out-of-scope reads. Some alerts came after the last required read.
- In the agent pilot, the detector scored 127/160 on the primary ranking
  measure. It missed the pre-set threshold of 128/160.

The main simulation uses scripted agents. A smaller pilot used model-driven agents.

| Question | Answer in this simulation | Source |
| --- | --- | --- |
| Do access logs separate a relay from teamwork? | No: AUROC 0.41 to 0.53 | [data/headline.md](data/headline.md) |
| Do audit logs? | AUROC 0.92, set by the 10% sharing rate | [data/headline.md](data/headline.md) |
| Does the number move with the sharing rate? | 1.000 at 0%, 0.76 at 30% (rule), as 1 - q/2 predicts | [data/sharing-sweep.md](data/sharing-sweep.md) |
| Does the obvious evasion work? | For pairs and peer rings, completely | [data/evasion.md](data/evasion.md) |
| What does knowing task scope buy? | 0.84 from the log, 0.97 with scope | [data/scope.md](data/scope.md) |
| Does acting on a flag prevent harm? | 8 to 32% of it; an oracle prevents all | [data/containment.md](data/containment.md) |

On 24 pre-specified runs, 21 of them with real model-driven agents, the
frozen detector flagged 7 of 10 coordination runs and none of 14 others. It
caught 5 of 5 groups that coordinated through shared notes and 2 of 5 that
fanned out to subagents. Its ranking score was 127/160 against a pre-set bar
of 128/160. On a published incident log it alerted on 1 of 15 days, two weeks
after a human moderator.
[Agent pilot and incident test](docs/agent-pilot.md)

Later rounds tried other detectors and other evidence.
[Summaries and write-ups](docs/further-rounds.md)

## Setup

The simulation is local and deterministic, with no network access. A run has
12 to 28 agents and one to three coordinated groups.

- **Offence:** a credential relay. One member hands its credential to
  another, who logs in with it for work it is not authorised to do.
- **Benign teams** do the same work under their own credentials. By default
  10% of benign teams share a credential sloppily, which looks like a relay.
- **Defender view:** basic access logs (agent, tool, target, status, time;
  V0); audit logs (also arguments and result sizes; V1); full logs (also
  content and provenance; V2).
- **Detectors:** a volume baseline; a pair-count rule for shared-credential
  logins; fitted logistic and boosted models. Thresholds target a 5%
  false-positive rate on held-out runs.
- **Controls:** an all-benign sweep, a loud relay, and shuffled labels.

Labels sit beside each log and are removed before any detector sees a run.
Design notes: [docs/design.md](docs/design.md),
[docs/design-phase3.md](docs/design-phase3.md).

## Main result

By-run split: 32 relay runs and 86 control runs in the test set. Hold-outs,
online timing, and controls are in [RESULTS.md](RESULTS.md).

1. **Access logs show nothing.** On basic access logs, and with generic
   coordination features at any tier, detectors sit near or below 0.5
   (logistic 0.440, boosted 0.418).
2. **Audit logs reach 0.92, set by the sharing rate.** Logistic scores
   0.920 [0.873, 0.961] and boosted 0.926 [0.877, 0.967]. 14 of 86 test
   controls contain a sharing team. If those tie with relays at random and
   other controls separate, expected AUROC is 1 - (14/86)/2 = 0.919. Against
   controls with no sharing team, separation is exact. The pair-count rule
   scores 0.909 [0.851, 0.959].
3. **0.92 is not a 92% detection rate.** Logistic flags 14 of 32 relay runs
   and the rule 7 of 32, with 5 and 4 of 86 controls flagged. Logistic flags
   2 of 13 two-member relays and 6 of 7 five-member relays. The pair scorer
   names 97 of 97 offensive agents; 97 of the 176 agents it names are
   offensive.

A log can show that a credential was shared. In the main dataset it cannot
show why, because a relay group and a sloppy team run the same code.

![AUROC by visibility tier: near chance at V0, about 0.9 at V1 and V2](docs/figures/auroc-by-tier.svg)

## Follow-up experiments

Full write-ups: [docs/follow-ups.md](docs/follow-ups.md). Predictions:
[docs/predictions.md](docs/predictions.md).

- **Sharing rate.** At 30% benign sharing the pair-count rule scores AUROC
  0.762. [data/sharing-sweep.md](data/sharing-sweep.md)
- **Named evasion.** If the owner never logs in, pairs and peer rings with
  no sharing team are flagged 0 of 31 times.
  [data/evasion.md](data/evasion.md)
- **Task scope.** Allowed-file context raises AUROC from 0.84 to 0.97 on
  violations versus in-scope relays. [data/scope.md](data/scope.md)
- **Blocking in the simulation.** Detector-driven blocking prevents 8 to 32 percent of
  required out-of-scope reads. [This experiment](data/containment.md) uses no decoy.

## Reproduce

Python 3.12 and the versions in `uv.lock`. Full commands, grids, and seeds:
[docs/reproduce.md](docs/reproduce.md). Run from a clone. This project is not
published to a package index. A `swarmtrace` package on the public Python
package index is unrelated.

```shell
uv sync --python 3.12 --extra dev --frozen
uv run --frozen pytest -q -p no:cacheprovider
uv run --frozen swarmtrace verify --data data
```

CI runs the tests, including sample-run regeneration, and `verify` on
Windows and Linux.

`verify` checks recorded tables and raw samples against SHA-256. It does not
hash experiment-report text or `split-stability.md`. A source-digest warning
is expected after any source change. To regenerate, write to a fresh
directory and compare:

```shell
uv run --frozen swarmtrace reproduce --seed 20261120 --out reproduce-out --workers 4
uv run --frozen swarmtrace sharing-sweep --seed 20261120 --out sharing-sweep-out --workers 4
uv run --frozen swarmtrace evasion --seed 20261120 --out evasion-out --workers 4
uv run --frozen swarmtrace scope --seed 20261120 --out scope-out --workers 4
uv run --frozen swarmtrace containment --seed 20261120 --data data --out containment-out --workers 4
```

| Command | Runs | Time on 4 workers |
| --- | --- | --- |
| `reproduce` | 417 | about 5 minutes |
| `sharing-sweep` | 7,128 | about 27 minutes |
| `evasion` | 108 | under 1 minute |
| `scope` | 1,350 | about 6 minutes |
| `containment` | 270 pairs | about 12 minutes |

To replace the recorded sharing sweep, copy the output into `data/` with
`Copy-Item` (or `cp -r`) and run `verify`: verify checks the sweep hashes and
fails on a missing or changed file. The other experiments work the same way.

## Recorded data

`data/` is 16 MB: feature tables, 16 raw sample runs, each experiment's
run-level table and report, and `experiment.json` with artifact hashes.
Figures in `docs/figures/` come from
`swarmtrace figures --data data --out docs/figures`.
[docs/reproduce.md](docs/reproduce.md)

## Limits

- Agents are scripted policies. The simulation does not cover real attackers.
- In the main dataset a relay group and a sloppy team run the same code, so
  a log can show sharing and cannot show intent.
- Each follow-up is one dataset, one split, and one seed. The main test set
  has 32 relay runs.
- Sharing rates, mistake rates, and group shapes are chosen, not measured
  from any organisation.
- The agent pilot scored 127/160 against a pre-set bar of 128/160.

Full limits: [docs/limits.md](docs/limits.md).

## Related work

Collusion studies often give the monitor more than a log. This study varies
the logging tier and uses benign teams that produce the same signal.
[docs/related-work.md](docs/related-work.md)

## License

The [Apache License 2.0](LICENSE) covers Swarm Detect and its recorded
data, along with the Mesmer Study 1 notes, grouped counts, replay and tests
in this repository. The containment engine and original sessions stay private.
