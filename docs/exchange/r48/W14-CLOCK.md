# W14-CLOCK · Can apparent return arise with no behavioral change?

**Registered prediction.** A noisy shared estimate alone produces apparent directional return.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). All 512 histories of nine independent fair choices and four invented practice settings.

**Registered quantities.** Enumerate four early and four recent choices and one later choice. Exchange two disjoint recent halves. Separately gate the new contribution after 120 steps. [Operator](../../../runners/drive/cards/week14_bind.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Shared recent estimate | 0.0625 |  mean product | — | Control |
| Split recent estimate | 0 |  mean product | — | Control |
| Reverse split | 0 |  mean product | — | Control |
| full initial | 0.721115 |  probability | — | Control |
| full end | 0.0431334 |  probability | — | Control |
| full gated | 0.721115 |  probability | — | Control |
| equal cost initial | 0.817574 |  probability | — | Control |
| equal cost end | 0.495355 |  probability | — | Control |
| equal cost gated | 0.817574 |  probability | — | Control |
| no practice initial | 0.721115 |  probability | — | Control |
| no practice end | 0.604624 |  probability | — | Control |
| no practice gated | 0.721115 |  probability | — | Control |
| neither initial | 0.817574 |  probability | — | Control |
| neither end | 0.817574 |  probability | — | Control |
| neither gated | 0.817574 |  probability | — | Control |

**Verdict — description.** Exact bookkeeping only.

**Limit.** The gated value is forced to its initial probability. The split removes shared noise only under independence.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-CLOCK.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/CLOCK.json)
