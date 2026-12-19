# W14-CHECK14-scaled-short · Does the independent scaled short clock refit agree?

**Registered prediction.** The independent model should match player, decision and exposure counts, signs and rounded losses on the same clock.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Independent timing reconstruction](../../design/stage-15/week14/CHECK_SCALED.md). Rutledge repeat players with four or more plays. Common trials 13 to 29 after play three.

**Registered quantities.** Rebuild from counters and raw fields, enumerate donor distances and fit penalized logistic models by IRLS. Compare the full panel only after saving the reconstruction. [Operator](../../../runners/drive/cards/week14_check_scaled.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Exact support agreement | 1 |  indicator | — | Control |
| Rounded losses and signs agree | 1 |  indicator | — | Control |
| Players | 4240 |  players | — | Control |
| Decisions | 359227 |  choices | — | Control |
| Decisions with gamble | 270479 |  choices | — | Control |
| Rebuilt Direct loss | 0.532989 |  nats per decision | — | Control |
| Difference in Direct loss | -2.39786e-09 |  nats per decision | — | Control |
| Rebuilt Own gain | -7.4335e-06 |  nats per decision | — | Control |
| Difference in Own gain | -5.78967e-10 |  nats per decision | — | Control |
| Rebuilt Own advantage over donor | -4.18481e-06 |  nats per decision | — | Control |
| Difference in Own advantage over donor | -5.34992e-09 |  nats per decision | — | Control |

**Verdict — description.** Technical agreement on the same players only.

**Limit.** Technical agreement only. The same people contribute to both fits.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-CHECK14-scaled-short.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/CHECK14-scaled-short.json)
