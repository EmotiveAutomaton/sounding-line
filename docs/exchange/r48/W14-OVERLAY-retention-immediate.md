# W14-OVERLAY-retention-immediate · How sensitive is the personal interaction on the immediate clock to selective return?

**Registered prediction.** Selective return could change the estimated personal improvement at a fixed fourth play. Include worst-case bounds for everyone who stopped after three plays.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Comparison and exclusions](../../design/stage-15/week14/RETURN_SELECTION.md). Players observed through play three. Predictions cover decisions 13 through 29 of the fourth play for every returner.

**Registered quantities.** Train a return model on the first three plays of other people. Choose one of eight penalties inside each training set. Compare a full choice history with added own and matched donor interactions. Clip probabilities to [.01, .99]. Resample 2,000 paired player averages with and without capped inverse return weights. [Operator](../../../runners/drive/cards/week14_retention.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Three plays available | 7234 |  players | — | Descriptive |
| Returned | 4240 |  players | — | Descriptive |
| Observed return fraction | 0.586121 |  fraction | — | Descriptive |
| Fourth play decisions | 72080 |  decisions | — | Descriptive |
| Adverse windows | 19585 |  decisions | — | Descriptive |
| Nonzero signals | 39712 |  decisions | — | Descriptive |
| Effective players | 4114.2 |  players | — | Descriptive |
| Fold 1 penalty | 100 |  inverse C | — | Descriptive |
| Fold 2 penalty | 0.0001 |  inverse C | — | Descriptive |
| Fold 3 penalty | 0.0001 |  inverse C | — | Descriptive |
| Fold 4 penalty | 0.0001 |  inverse C | — | Descriptive |
| Fold 5 penalty | 100 |  inverse C | — | Descriptive |
| Rival loss | 0.454641 |  clipped nats per decision | — | Descriptive |
| Personal loss | 0.454647 |  clipped nats per decision | — | Descriptive |
| Donor loss | 0.454637 |  clipped nats per decision | — | Descriptive |
| Personal gain observed | -6.60357e-06 [-6.82674e-05, 5.62797e-05] | 4240 clipped nats per decision | — | Descriptive |
| Personal gain weighted | -1.61153e-05 [-8.12438e-05, 4.90708e-05] | 4240 clipped nats per decision | — | Descriptive |
| Personal gain lower | -1.90183 |  worst case nats per decision | — | Descriptive |
| Personal gain upper | 1.90182 |  worst case nats per decision | — | Descriptive |
| Advantage over donor observed | -1.03351e-05 [-7.537e-05, 5.59039e-05] | 4240 clipped nats per decision | — | Descriptive |
| Advantage over donor weighted | -2.0484e-05 [-8.94816e-05, 4.62995e-05] | 4240 clipped nats per decision | — | Descriptive |
| Advantage over donor lower | -1.90183 |  worst case nats per decision | — | Descriptive |
| Advantage over donor upper | 1.90182 |  worst case nats per decision | — | Descriptive |

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** Weights require observed predictors to explain absence. Bounds allow any clipped loss difference for each missing fourth play. They are identification limits, not confidence intervals. This sensitivity uses a shorter horizon. No causal or mechanism claim.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-OVERLAY-retention-immediate.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/OVERLAY-retention-immediate.json)
