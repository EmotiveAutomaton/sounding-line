# W14-LOOK-switch · Does the one-step feature help after a reveal on unseen people and problems?

**Registered prediction.** The score may predict later decisions under joint exclusion of people and tasks.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). Experiment 5 random-price opportunities after a reveal. Stop remains eligible.

**Registered quantities.** Exclude all training rows sharing either held fold. Predict each of 25 intersections exactly once. Compare direct and augmented conditional logit and resample each evaluation axis separately 2,000 times. [Operator](../../../runners/drive/cards/week14_switch.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| States evaluated | 11524 |  states | — | Descriptive |
| Stop | 1535 |  choices | — | Descriptive |
| Same cell | 4602 |  choices | — | Descriptive |
| Other cell in same option | 1366 |  choices | — | Descriptive |
| Other option | 4021 |  choices | — | Descriptive |
| Switch among continuations | 0.402543 |  fraction | — | Descriptive |
| Participant gain | 0.00235419 [5.05462e-05, 0.00474049] | 183 nats per decision | — | Descriptive |
| Participant direct loss | 1.49208 |  nats per decision | — | Descriptive |
| Participant augmented loss | 1.48972 |  nats per decision | — | Descriptive |
| Task gain | 0.000718864 [-0.000950687, 0.00237407] | 776 nats per decision | — | Descriptive |
| Task direct loss | 1.41583 |  nats per decision | — | Descriptive |
| Task augmented loss | 1.41511 |  nats per decision | — | Descriptive |

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** Observed paths only. No policy regeneration, selection correction or recovery claim. Earlier transfer remains void.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-LOOK-switch.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/LOOK-switch.json)
