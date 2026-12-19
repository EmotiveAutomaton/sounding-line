# W14-CHECK14-immediate · Does the independent immediate clock refit agree?

**Registered prediction.** Independent construction and IRLS should recover identical support, direction and loss rounded to three decimals.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Independent protocol](../../design/stage-15/week14/CHECK_WINDOWS.md). Rutledge repeat players with four or more plays. Common trials 13 to 29 after play three.

**Registered quantities.** Rebuild from counters and raw fields, enumerate donor distances and fit penalized logistic models by IRLS. Compare the full panel only after saving the reconstruction. [Operator](../../../runners/drive/cards/week14_rebuild.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Exact support agreement | 1 |  indicator | — | Control |
| Rounded losses and signs agree | 1 |  indicator | — | Control |
| Players | 4240 |  players | — | Control |
| Decisions | 359227 |  choices | — | Control |
| Decisions with gamble | 199280 |  choices | — | Control |
| Rebuilt Direct loss | 0.533068 |  nats per decision | — | Control |
| Difference in Direct loss | 1.81673e-09 |  nats per decision | — | Control |
| Rebuilt Own gain | -2.97784e-06 |  nats per decision | — | Control |
| Difference in Own gain | 1.25086e-08 |  nats per decision | — | Control |
| Rebuilt Own advantage over donor | -2.16173e-05 |  nats per decision | — | Control |
| Difference in Own advantage over donor | 7.15553e-09 |  nats per decision | — | Control |

**Verdict — description.** Agreement verifies an implementation on the same observations. It cannot establish a mechanism.

**Limit.** Technical agreement only. The same people contribute to both fits.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-CHECK14-immediate.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/CHECK14-immediate.json)
