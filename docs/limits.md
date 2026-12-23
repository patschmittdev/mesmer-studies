# Limits

The README lists five short limits. This page keeps the full list, including
process notes about calibration, splits, and generated reports.

The simulator:

- Agents are scripted policies, not LLM agents. Nothing reacts to being
  watched or contained.
- In the main dataset the offence is a colluding group of two to five scripted
  agents in a population of 12 to 28. Despite the project's name, nothing in
  this repository addresses swarms in the swarm-robotics sense of large,
  decentralised populations whose coordination emerges from local interaction.
- The offences and the features that detect them were designed together. The
  contribution is the controlled measurement, not the features.
- Shared-credential use is known bad practice that a defender can already
  alert on.
- In the main dataset a relay group and a sloppy team run the same code, so
  intent is not measurable there. The scope experiment gives the offence a
  behaviour of its own; its scope records are assumed complete and correct.
- The sharing rate, mistake rates and group shapes are chosen, not measured
  from any organisation.
- Each host accepts one credential and credentials are not reissued.
  Interventions take effect at the next tick and cannot be evaded.
- At V1 a relay hand-off is a fixed 11 bytes longer than a delegation
  hand-off. No feature reads sizes.
- The log is assumed complete and unaltered.
- Control runs record `offence_style=credential_relay`, and owner-silent runs
  record `evasion=none`, in their label-side condition. Neither is in the log.

The statistics:

- Split-conformal thresholds control the false-positive rate on average over
  calibration sets, not for the one calibration set drawn. They need at least
  19 calibration controls to fire.
- Each follow-up experiment is one dataset, one split and one seed.
- Hold-outs of channel and topology apply to the relay group only.
- Test sets are small. 32 relay runs in the main result; 3 loud runs.
- The loud-control pass rule was revised after one detector failed the
  original.
- The by-run split seed shares a spawn key with one simulation seed. It was
  left unchanged to avoid re-drawing the split after results were seen.
- The detectors used for containment were calibrated on data without scope
  files.
- Where every bootstrap resample gives the same value the interval is marked
  degenerate. It does not establish that value.
- The generated reports state three things loosely: a column in
  [data/scope.md](../data/scope.md) counts scores at or above the threshold while
  runs are flagged only above it; the first-collector-intervention tick in
  [data/containment.md](../data/containment.md) is an evaluation-side measure;
  "pairs" in [data/evasion.md](../data/evasion.md) means directed pairs, and
  that report cannot be rebuilt from its run table alone; a note in
  `data/scope.md` credits one threshold to in-scope relays alone, although
  three sharing controls contribute to it too.

Not tested:

- LLM-driven agents in the simulation. The
  [agent pilot](agent-pilot.md) used LLM-driven agents that were not
  trying to hide.
- Any adaptive adversary.
- Evasion of the scope features. An owner-silent relay under scope.
- Content relay: a group that colludes by relaying content, not credentials.
  It is invisible at V0 and V1 by construction. One write-side defence against
  a form of it, durable poisoned memory, is the author's
  the author's Ziggurat project.
- A re-test of the loud control on fresh runs, and hold-outs of channel and
  topology for every team. Both were planned and cut.

