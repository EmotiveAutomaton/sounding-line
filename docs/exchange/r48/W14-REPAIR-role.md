# W14-REPAIR-role · Does the later respect association differ when the same partner role recurs?

**Registered prediction.** The respect slope could depend on whether the earlier role recurs.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). OpenESM 0057. Same-day adjacent interaction reports with complete role and rating pairs.

**Registered quantities.** OLS of anger on prior and current appraisals, previous anger, log gap, same role and interactions with respect and comfort. Report later same-role minus different-role slopes and a reversed-time comparison. Elevated requires both prior anger and criticism above 3.5. [Operator](../../../runners/drive/cards/week14_role.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Complete nonoverlapping pairs | 20905 |  pairs | — | Descriptive |
| Contributors | 1678 |  people | — | Descriptive |
| Excluded from adjacency | 0 |  pairs | — | Descriptive |
| Forward all pairs | 20905 |  pairs | — | Descriptive |
| Forward all respect slope difference | 0.02578 |  anger units per rating step | — | Descriptive |
| Forward all comfort slope difference | -0.0117455 |  anger units per rating step | — | Descriptive |
| Forward elevated pairs | 617 |  pairs | — | Descriptive |
| Forward elevated respect slope difference | 0.0028822 |  anger units per rating step | — | Descriptive |
| Forward elevated comfort slope difference | 0.0140607 |  anger units per rating step | — | Descriptive |
| Reverse all pairs | 20905 |  pairs | — | Descriptive |
| Reverse all respect slope difference | 0.0359021 |  anger units per rating step | — | Descriptive |
| Reverse all comfort slope difference | -0.00931191 |  anger units per rating step | — | Descriptive |
| Reverse elevated pairs | 597 |  pairs | — | Descriptive |
| Reverse elevated respect slope difference | -0.155776 |  anger units per rating step | — | Descriptive |
| Reverse elevated comfort slope difference | 0.136076 |  anger units per rating step | — | Descriptive |

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** Concurrent report associations only. The same category need not mean the same person. Uncertainty, selection, regression to the mean and measurement spillover remain open.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-REPAIR-role.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/REPAIR-role.json)
