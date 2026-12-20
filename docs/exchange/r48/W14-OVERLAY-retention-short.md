# W14-OVERLAY-retention-short · How sensitive is the personal interaction on the short clock to selective return?

**Registered prediction.** Selective return could change the estimated personal improvement at a fixed fourth play. Include worst-case bounds for everyone who stopped after three plays.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Comparison and exclusions](../../design/stage-15/week14/RETURN_SELECTION.md). Players observed through play three. Predictions cover decisions 13 through 29 of the fourth play for every returner.

**Registered quantities.** Train a return model on the first three plays of other people. Choose one of eight penalties inside each training set. Compare a full choice history with added own and matched donor interactions. Clip probabilities to [.01, .99]. Resample 2,000 paired player averages with and without capped inverse return weights. [Operator](../../../runners/drive/cards/week14_retention.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Three plays available | 7234 |  players | — | Descriptive |
| Returned | 4240 |  players | — | Descriptive |
| Observed return fraction | 0.586121 |  fraction | — | Descriptive |
| Fourth play decisions | 72080 |  decisions | — | Descriptive |
| Adverse windows | 20064 |  decisions | — | Descriptive |
| Nonzero signals | 41420 |  decisions | — | Descriptive |
| Effective players | 4114.2 |  players | — | Descriptive |
| Fold 1 penalty | 100 |  inverse C | — | Descriptive |
| Fold 2 penalty | 0.0001 |  inverse C | — | Descriptive |
| Fold 3 penalty | 0.001 |  inverse C | — | Descriptive |
| Fold 4 penalty | 0.001 |  inverse C | — | Descriptive |
| Fold 5 penalty | 10 |  inverse C | — | Descriptive |
| Rival loss | 0.454391 |  clipped nats per decision | — | Descriptive |
| Personal loss | 0.454358 |  clipped nats per decision | — | Descriptive |
| Donor loss | 0.454413 |  clipped nats per decision | — | Descriptive |
| Personal gain observed | 3.35172e-05 [-4.51509e-05, 0.000105974] | 4240 clipped nats per decision | — | Descriptive |
| Personal gain weighted | 3.21788e-05 [-4.15012e-05, 0.000106609] | 4240 clipped nats per decision | — | Descriptive |
| Personal gain lower | -1.9018 |  worst case nats per decision | — | Descriptive |
| Personal gain upper | 1.90184 |  worst case nats per decision | — | Descriptive |
| Advantage over donor observed | 5.51048e-05 [-2.53577e-05, 0.000139702] | 4240 clipped nats per decision | — | Descriptive |
| Advantage over donor weighted | 5.17663e-05 [-3.16603e-05, 0.000138322] | 4240 clipped nats per decision | — | Descriptive |
| Advantage over donor lower | -1.90179 |  worst case nats per decision | — | Descriptive |
| Advantage over donor upper | 1.90186 |  worst case nats per decision | — | Descriptive |

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** Weights require observed predictors to explain absence. Bounds allow any clipped loss difference for each missing fourth play. They are identification limits, not confidence intervals. This sensitivity uses a shorter horizon. No causal or mechanism claim.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-OVERLAY-retention-short.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/OVERLAY-retention-short.json)
