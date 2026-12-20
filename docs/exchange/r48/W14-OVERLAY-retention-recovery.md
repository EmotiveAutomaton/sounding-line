# W14-OVERLAY-retention-recovery · How sensitive is the personal interaction on the recovery clock to selective return?

**Registered prediction.** Selective return could change the estimated personal improvement at a fixed fourth play. Include worst-case bounds for everyone who stopped after three plays.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Comparison and exclusions](../../design/stage-15/week14/RETURN_SELECTION.md). Players observed through play three. Predictions cover decisions 13 through 29 of the fourth play for every returner.

**Registered quantities.** Train a return model on the first three plays of other people. Choose one of eight penalties inside each training set. Compare a full choice history with added own and matched donor interactions. Clip probabilities to [.01, .99]. Resample 2,000 paired player averages with and without capped inverse return weights. [Operator](../../../runners/drive/cards/week14_retention.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Three plays available | 7234 |  players | — | Descriptive |
| Returned | 4240 |  players | — | Descriptive |
| Observed return fraction | 0.586121 |  fraction | — | Descriptive |
| Fourth play decisions | 72080 |  decisions | — | Descriptive |
| Adverse windows | 23571 |  decisions | — | Descriptive |
| Nonzero signals | 50122 |  decisions | — | Descriptive |
| Effective players | 4114.2 |  players | — | Descriptive |
| Fold 1 penalty | 100 |  inverse C | — | Descriptive |
| Fold 2 penalty | 0.01 |  inverse C | — | Descriptive |
| Fold 3 penalty | 0.001 |  inverse C | — | Descriptive |
| Fold 4 penalty | 0.0001 |  inverse C | — | Descriptive |
| Fold 5 penalty | 10 |  inverse C | — | Descriptive |
| Rival loss | 0.45462 |  clipped nats per decision | — | Descriptive |
| Personal loss | 0.454626 |  clipped nats per decision | — | Descriptive |
| Donor loss | 0.454644 |  clipped nats per decision | — | Descriptive |
| Personal gain observed | -6.4542e-06 [-2.35262e-05, 1.07044e-05] | 4240 clipped nats per decision | — | Descriptive |
| Personal gain weighted | -3.77169e-06 [-2.07828e-05, 1.34049e-05] | 4240 clipped nats per decision | — | Descriptive |
| Personal gain lower | -1.90183 |  worst case nats per decision | — | Descriptive |
| Personal gain upper | 1.90182 |  worst case nats per decision | — | Descriptive |
| Advantage over donor observed | 1.75538e-05 [-1.62588e-05, 5.1555e-05] | 4240 clipped nats per decision | — | Descriptive |
| Advantage over donor weighted | 2.36436e-05 [-1.13055e-05, 6.01102e-05] | 4240 clipped nats per decision | — | Descriptive |
| Advantage over donor lower | -1.90181 |  worst case nats per decision | — | Descriptive |
| Advantage over donor upper | 1.90183 |  worst case nats per decision | — | Descriptive |

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** Weights require observed predictors to explain absence. Bounds allow any clipped loss difference for each missing fourth play. They are identification limits, not confidence intervals. This sensitivity uses a shorter horizon. No causal or mechanism claim.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-OVERLAY-retention-recovery.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/OVERLAY-retention-recovery.json)
