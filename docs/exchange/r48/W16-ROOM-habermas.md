# W16-ROOM-habermas · How well does the ranking made by peers as a group anticipate one member’s pairwise preferences?

**Registered prediction.** Compare the other members’ mean ranks with single peers. No directional threshold is set.

**Source and sample.** Class P. DeepMind Technologies Limited (2024), [Habermas Machine](https://github.com/google-deepmind/habermas_machine/tree/7923b71966c14136077c78d7841bc9e1a182dfe0), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived summaries of rankings and surveys. See the [study protocol](../../design/stage-15/week16/ROOM-habermas.md). Complete rooms with three to five distinct workers and the same candidate set. Select at most one room per round with no worker reused. Ranking observations count members. Survey observations count valid responses in a separate sample that may overlap.

**Registered quantities.** Exclude the focal member, compare each pair of candidates and give half credit for peer ties. Average within member and then room. The difference subtracts single-peer agreement. Separately average survey indicators within worker before computing worker means. All are fractions. Use 2,000 whole-cluster draws for 95% percentile intervals. For each source or domain, 200 synthetic normal panels check averaging at the first contrast’s cluster count. Count positive lower bounds at zero and find the first shift reaching 160 at 0, 0.1, 0.25, 0.5, 1 or 2 standard deviations.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Peer mean-rank agreement | 0.674578 [0.657432, 0.691518] | 446 rooms | 2214 | Descriptive |
| Single-peer agreement | 0.636906 [0.622897, 0.650804] | 446 rooms | 2214 | Descriptive |
| Mean-rank minus single-peer agreement | 0.0376719 [0.0303634, 0.0448743] | 446 rooms | 2214 | Descriptive |
| Peer tie rate | 0.0779148 [0.0694427, 0.0866265] | 446 rooms | 2214 | Descriptive |
| Final consensus preferred | 0.644494 [0.634693, 0.655367] | 3646 people | 15339 | Descriptive |
| Preferred and no pressure | 0.626337 [0.616425, 0.63729] | 3646 people | 15339 | Descriptive |
| Reported change | 0.169127 [0.161966, 0.176768] | 3646 people | 15339 | Descriptive |
| Reported influence | 0.636879 [0.625846, 0.64728] | 3646 people | 15339 | Descriptive |
| rank · null calls | 6 | 200 panels | — | Control |
| rank · first shift with at least 160 calls (SD) | 0.25 | 200 panels | — | Control |
| survey · null calls | 5 | 200 panels | — | Control |
| survey · first shift with at least 160 calls (SD) | 0.1 | 200 panels | — | Control |

**Verdict — description.** Aligned candidate IDs and a direct pair count check the ranking. The survey describes self-reports separately. The synthetic diagnostic tests averaging alone. Pursuit OPEN. Warrant DESCRIPTIVE ONLY. Exposure covers these source tasks. Art and ToMpathy cannot infer individual intent from these aggregates.

**Limit.** Rank agreement describes shared preferences in complete rooms. The separate survey cannot establish that mediation caused consensus, prevented pressure or changed later behavior.

**Withholding and release condition.** Skip incomplete and mock ratings. No free text, identifiers or room-level votes are released.

[Released table](W16-ROOM-habermas.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK16/ROOM-habermas.json)
