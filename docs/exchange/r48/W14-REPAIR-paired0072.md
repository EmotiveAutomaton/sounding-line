# W14-REPAIR-paired0072 · Which daily intervals can be reconstructed in diary 0072?

**Registered prediction.** The eight-day windows and participant counts should match the earlier T52 calendar after incomplete pairs and day gaps are handled separately.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Daily item dictionaries and T52 calendar checks](../../design/stage-15/week14/DAILY_CLOCKS.md). Class P OpenESM 0072, previously released T52 daily roster. connected and parent_happy.

**Registered quantities.** Require both answers on one record, then collapse person-days. Check consecutive run counts by exact day membership and reconcile eight-day support with T52. [Operator](../../../runners/drive/cards/week14_calendar.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Released rows | 7747 |  rows | — | Descriptive |
| Known person and day | 7747 |  rows | — | Descriptive |
| Also observed first item | 7648 |  rows | — | Descriptive |
| Both items on one row | 7640 |  rows | — | Descriptive |
| Distinct complete days | 7640 |  person-days | — | Descriptive |
| People with complete days | 553 |  people | — | Descriptive |
| Unbroken runs including single days | 1626 |  runs | — | Descriptive |
| Lag 1 days uninterrupted pairs | 6014 |  pairs | — | Descriptive |
| Lag 1 days contributing people | 512 |  people | — | Descriptive |
| Lag 1 days excluded across gaps | 0 |  pairs | — | Descriptive |
| Lag 2 days uninterrupted pairs | 4954 |  pairs | — | Descriptive |
| Lag 2 days contributing people | 452 |  people | — | Descriptive |
| Lag 2 days excluded across gaps | 736 |  pairs | — | Descriptive |
| Lag 3 days uninterrupted pairs | 4167 |  pairs | — | Descriptive |
| Lag 3 days contributing people | 422 |  people | — | Descriptive |
| Lag 3 days excluded across gaps | 1165 |  pairs | — | Descriptive |
| Lag 4 days uninterrupted pairs | 3523 |  pairs | — | Descriptive |
| Lag 4 days contributing people | 389 |  people | — | Descriptive |
| Lag 4 days excluded across gaps | 1454 |  pairs | — | Descriptive |
| Lag 5 days uninterrupted pairs | 2995 |  pairs | — | Descriptive |
| Lag 5 days contributing people | 351 |  people | — | Descriptive |
| Lag 5 days excluded across gaps | 1675 |  pairs | — | Descriptive |
| Lag 6 days uninterrupted pairs | 2555 |  pairs | — | Descriptive |
| Lag 6 days contributing people | 309 |  people | — | Descriptive |
| Lag 6 days excluded across gaps | 1794 |  pairs | — | Descriptive |
| Lag 7 days uninterrupted pairs | 2195 |  pairs | — | Descriptive |
| Lag 7 days contributing people | 272 |  people | — | Descriptive |
| Lag 7 days excluded across gaps | 1837 |  pairs | — | Descriptive |
| Four through seven days combined | 11268 |  pairs | — | Descriptive |

**Verdict — description.** Exact agreement with the earlier calendar is a prerequisite for a daily fit. It supplies no event timing or evidence of recovery.

**Limit.** Calendar coverage only. No separate consent, form route, creation, submission, overlap or event-time clock. No recovery or reference-item inference.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-REPAIR-paired0072.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/REPAIR-paired0072.json)
