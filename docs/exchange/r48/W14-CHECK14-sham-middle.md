# W14-CHECK14-sham-middle · Does the independent sham middle clock refit agree?

**Registered prediction.** The independent model should match player, decision and exposure counts, signs and rounded losses on the same clock.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Independent timing reconstruction](../../design/stage-15/week14/CHECK_SCALED.md). Rutledge repeat players with four or more plays. Common trials 13 to 29 after play three.

**Registered quantities.** Rebuild from counters and raw fields, enumerate donor distances and fit penalized logistic models by IRLS. Compare the full panel only after saving the reconstruction. [Operator](../../../runners/drive/cards/week14_check_scaled.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Exact support agreement | 1 |  indicator | — | Control |
| Rounded losses and signs agree | 1 |  indicator | — | Control |
| Players | 4240 |  players | — | Control |
| Decisions | 359227 |  choices | — | Control |
| Decisions with gamble | 334603 |  choices | — | Control |
| Rebuilt Direct loss | 0.526247 |  nats per decision | — | Control |
| Difference in Direct loss | -4.46721e-09 |  nats per decision | — | Control |
| Rebuilt Own gain | 4.18638e-07 |  nats per decision | — | Control |
| Difference in Own gain | -2.84006e-09 |  nats per decision | — | Control |
| Rebuilt Own advantage over donor | -3.01347e-07 |  nats per decision | — | Control |
| Difference in Own advantage over donor | 9.28444e-10 |  nats per decision | — | Control |

**Verdict — description.** Technical agreement on the same players only.

**Limit.** Technical agreement only. The same people contribute to both fits.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-CHECK14-sham-middle.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/CHECK14-sham-middle.json)
