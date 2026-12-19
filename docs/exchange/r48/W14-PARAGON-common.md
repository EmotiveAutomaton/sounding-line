# W14-PARAGON-common · Can a fixed rating forecast travel from diary 0057 to 0056?

**Registered prediction.** The frozen 0057 context forecast should improve on the frozen marginal in 0056 by more than .005 nats per observed item.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Common fields and frozen forecasts](../../design/stage-15/week14/COMMON_FIELDS.md). OpenESM 0057 and 0056, provider Wave 1 codebooks and item releases. At least six complete interactions on the five common social ratings and twelve simultaneous feelings.

**Registered quantities.** Average five smoothed six-category probability tables. Fit 0057 before loading 0056. Compare against the frozen 0057 marginal. Separately evaluate five held-person folds within each diary and a training-only target marginal adjustment. Average item log losses by report and then person. Intervals use 2,000 fitted-person resamples. [Operator](../../../runners/drive/cards/week14_transport.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| 0057 retained people | 1429 |  people | — | Descriptive |
| 0056 retained people | 296 |  people | — | Descriptive |
| 0057 retained reports | 37997 |  reports | — | Descriptive |
| 0056 retained reports | 17969 |  reports | — | Descriptive |
| 0057 other interactions | 1876 |  reports | — | Descriptive |
| 0056 other interactions | 65 |  reports | — | Descriptive |
| 0057 local context gain | 0.0449565 [0.0409022, 0.0495714] | 1429 nats per item | — | Descriptive |
| 0056 local context gain | 0.0286087 [0.0245266, 0.0338343] | 296 nats per item | — | Descriptive |
| Frozen context gain | 0.0423426 [0.0352886, 0.0502378] | 296 nats per item | — | Descriptive |
| Recalibration gain | 0.0127673 [0.00815227, 0.0173352] | 296 nats per item | — | Descriptive |
| Local advantage over frozen | 0.00103585 [-0.00361075, 0.00559152] | 296 nats per item | — | Descriptive |
| 0056 Local marginal loss | 1.04591 |  nats per item | — | Descriptive |
| 0056 Local context loss | 1.0173 |  nats per item | — | Descriptive |
| 0056 Frozen marginal loss | 1.06068 |  nats per item | — | Descriptive |
| 0056 Frozen context loss | 1.01834 |  nats per item | — | Descriptive |
| 0056 Recalibrated context loss | 1.00557 |  nats per item | — | Descriptive |
| Frozen context gain by episode | 0.0435733 |  nats per item | — | Descriptive |

**Verdict — description.** Exploratory transfer between two previously examined diaries. The frozen forecast uses no target information. The recalibrated comparison uses local training frequencies. Simultaneous ratings and possible participant overlap limit interpretation.

**Limit.** Exploratory probability reference on exposed reports. Participants may overlap. No independent cohort, causal, action, geometry or unseen-situation claim. No exchangeability assumed.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-PARAGON-common.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/PARAGON-common.json)
