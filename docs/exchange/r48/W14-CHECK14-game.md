# W14-CHECK14-game · Does an independent count recover the lag-one panel?

**Registered prediction.** A second roster grouping should reproduce the exact exposure counts.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). Rutledge phone-game roster. Only repeat eligibility, person and counter fields.

**Registered quantities.** Group original eligible rows by key, reject duplicate counters, subtract three visits and count 29 lagged choices per remaining play. Open the earlier totals after counting. [Operator](../../../runners/drive/cards/week14_audit.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Returning players evaluated | 4240 |  players | — | Control |
| Plays from fourth onward | 21131 |  plays | — | Control |
| Within-play lag-one evaluations | 612799 |  choices | — | Control |

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** This verifies counts only. It cannot check fitted coefficients or demonstrate a personal return.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-CHECK14-game.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/CHECK14-game.json)
