# Related work

The README keeps one sentence on related work. This page keeps the full
comparison and the bibliography.

The work on collusion among AI agents reviewed here mostly gives the monitor
more than a log. Motwani et al. [1] study steganographic collusion and monitors that read
message content. Rose et al. [2] detect collusion from model activations.
Nakamura et al. [3] audit collusion both from messages, with an LLM judge, and
from actions, with regret against the cooperative optimum; the action-side
audit is the closest precedent to this study, and it assumes a known reward and
a known coalition. Ghanem [4] proposes a trace-only, tool-call-aware detector
with conformal calibration. This study differs in what it varies and what it
controls. The logging tier is the variable, the detector knows neither the
reward nor who is in the group, and the negative controls are benign teams
that produce the same signal.

Two of its results confirm known limits in a new setting. Siadati and Memon [5]
detect credential misuse from login records and state that a credential used
where it is normally used cannot be detected; here benign delegation and
sloppy sharing create that normality. Idowu et al. [6] name the difficulty of
telling beneficial cooperation from harmful collusion as an open boundary
problem; this study measures one instance of it. Detecting coordinated hosts
as a group from traffic metadata goes back at least to BotMiner [7].

In the published taxonomy of failure modes in agentic systems [8],
a credential relay is closest to "inter-agent trust escalation" (version 2.0),
and the logging tiers correspond to its "identity" and "logging and
monitoring" mitigations. The taxonomy prescribes attributable identity on tool
calls. It does not test what a given level of logging detects, which is what
this study measures, with scripted agents where the collusion studies above
use LLM agents.

Thresholds here use split-conformal calibration. Bates et al. [9] show that
its false-positive guarantee holds on average over calibration sets, which is
why the limits say so. Work on control protocols for untrusted agents has not
been reviewed in depth and no head-to-head comparison was made, so the
containment experiment is not positioned against it. The nearest work found
is three recent studies of attacks split across LLM agents and of monitoring
across agents. Makins et al. [10] find that per-agent monitoring becomes less
likely to catch any attacker as more agents coordinate. Kitaoka et al. [11]
report that a frontier LLM monitor reading each agent separately flags 7% of
successful distributed attacks. Brown et al. [12] propose a stateful online
monitor that clusters weak signals across many agent transcripts and
escalates to a language model. Separately, Zhan et al. [13] address
containment after an alert by tracing cross-agent data consumption on a
provenance graph. This study has not been compared with any of them.

The closed vocabularies in this repository (tools, statuses, roles, tiers) are
pinned as literals by tests, following the practice described in the author's
the author's trust-surface-ratchet project.

1. S. R. Motwani, M. Baranchuk, M. Strohmeier, V. Bolina, P. H. S. Torr,
   L. Hammond, C. Schroeder de Witt. "Secret Collusion among AI Agents:
   Multi-Agent Deception via Steganography." NeurIPS 2024.
   <https://arxiv.org/abs/2402.07510>
2. A. Rose, C. Cullen, S. Abdelnabi, P. Torr, B. G. Kaplowitz, C. Schroeder de
   Witt. "Detecting Multi-Agent Collusion Through Multi-Agent
   Interpretability." 2026. <https://arxiv.org/abs/2604.01151>
3. M. Nakamura, A. Kumar, S. Das, S. Abdelnabi, S. Mahmud, F. Fioretto,
   S. Zilberstein, E. Bagdasarian. "Colosseum: Auditing Collusion in
   Cooperative Multi-Agent Systems." 2026. <https://arxiv.org/abs/2602.15198>
4. M. C. Ghanem. "Steganalysis of Adaptive Covert Collusion in Tool-Using Agent
   Populations: A Black-Box, Cross-Principal Approach." 2026.
   <https://arxiv.org/abs/2608.02698>
5. H. Siadati, N. Memon. "Detecting Structurally Anomalous Logins Within
   Enterprise Networks." ACM CCS 2017.
   <https://doi.org/10.1145/3133956.3134003>
6. J. Idowu, A. Almasoud, A. Alfahid. "Mapping Human Anti-collusion Mechanisms
   to Multi-agent AI Systems." 2026. <https://arxiv.org/abs/2601.00360>
7. G. Gu, R. Perdisci, J. Zhang, W. Lee. "BotMiner: Clustering Analysis of
   Network Traffic for Protocol- and Structure-Independent Botnet Detection."
   USENIX Security 2008.
   <https://www.usenix.org/legacy/event/sec08/tech/full_papers/gu/gu_html/index.html>
8. "Taxonomy of Failure Mode in Agentic AI Systems,"
   April 2025, and "Taxonomy of Failure Modes in Agentic AI Systems, Version
   2.0," April 2026.
9. S. Bates, E. Candes, L. Lei, Y. Romano, M. Sesia. "Testing for Outliers with
   Conformal p-values." Annals of Statistics 51(1), 2023.
   <https://doi.org/10.1214/22-AOS2244>
10. O. Makins, O. Angelini, Z. Shams, M. Phuong. "Multi-Agent AI Control:
    Distributed Attacks Hamper Per-Instance Monitors." 2026.
    <https://arxiv.org/abs/2607.07368>
11. J. Kitaoka, T. A. Pham, C. R. Giudice, J. Merizian. "Red-Teaming
    Multi-Agent Attacks for Loss-of-Control Risks." 2026.
    <https://arxiv.org/abs/2610.24052>
12. D. Brown, S. Bhargav, A. Santhanam, K. Hong, I. Zhang, M. Shtepel,
    S. Chern, A. Robey, E. Wong, H. Hassani. "Stateful Online Monitoring
    Catches Distributed Agent Attacks." 2026.
    <https://arxiv.org/abs/2605.31593>
13. Z. Zhan, J. Forough, Y. Zhang, K. Li, X. Ma, H. Haddadi. "Airlock:
    Bounding the Multi-Agent Blast Radius via Selective Online Containment."
    2026. <https://arxiv.org/abs/2611.06727>

