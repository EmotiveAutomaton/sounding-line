# W14-REPAIR-paired0039 · Which daily intervals can be reconstructed in diary 0039?

**Registered prediction.** The eight-day windows and participant counts should match the earlier T52 calendar after incomplete pairs and day gaps are handled separately.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Daily item dictionaries and T52 calendar checks](../../design/stage-15/week14/DAILY_CLOCKS.md). Class P OpenESM 0039, previously released T52 daily roster. loneliness and depressed.

**Registered quantities.** Require both answers on one record, then collapse person-days. Check consecutive run counts by exact day membership and reconcile eight-day support with T52. [Operator](../../../runners/drive/cards/week14_calendar.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Released rows | 28027 |  rows | — | Descriptive |
| Known person and day | 28027 |  rows | — | Descriptive |
| Also observed first item | 27873 |  rows | — | Descriptive |
| Both items on one row | 27827 |  rows | — | Descriptive |
| Distinct complete days | 27821 |  person-days | — | Descriptive |
| People with complete days | 514 |  people | — | Descriptive |
| Unbroken runs including single days | 3986 |  runs | — | Descriptive |
| Lag 1 days uninterrupted pairs | 23835 |  pairs | — | Descriptive |
| Lag 1 days contributing people | 500 |  people | — | Descriptive |
| Lag 1 days excluded across gaps | 0 |  pairs | — | Descriptive |
| Lag 2 days uninterrupted pairs | 20918 |  pairs | — | Descriptive |
| Lag 2 days contributing people | 493 |  people | — | Descriptive |
| Lag 2 days excluded across gaps | 2434 |  pairs | — | Descriptive |
| Lag 3 days uninterrupted pairs | 18638 |  pairs | — | Descriptive |
| Lag 3 days contributing people | 483 |  people | — | Descriptive |
| Lag 3 days excluded across gaps | 4378 |  pairs | — | Descriptive |
| Lag 4 days uninterrupted pairs | 16821 |  pairs | — | Descriptive |
| Lag 4 days contributing people | 470 |  people | — | Descriptive |
| Lag 4 days excluded across gaps | 5866 |  pairs | — | Descriptive |
| Lag 5 days uninterrupted pairs | 15320 |  pairs | — | Descriptive |
| Lag 5 days contributing people | 463 |  people | — | Descriptive |
| Lag 5 days excluded across gaps | 7053 |  pairs | — | Descriptive |
| Lag 6 days uninterrupted pairs | 14038 |  pairs | — | Descriptive |
| Lag 6 days contributing people | 446 |  people | — | Descriptive |
| Lag 6 days excluded across gaps | 8021 |  pairs | — | Descriptive |
| Lag 7 days uninterrupted pairs | 12932 |  pairs | — | Descriptive |
| Lag 7 days contributing people | 424 |  people | — | Descriptive |
| Lag 7 days excluded across gaps | 8752 |  pairs | — | Descriptive |
| Four through seven days combined | 59111 |  pairs | — | Descriptive |

**Verdict — description.** Exact agreement with the earlier calendar is a prerequisite for a daily fit. It supplies no event timing or evidence of recovery.

**Limit.** Calendar coverage only. No separate consent, form route, creation, submission, overlap or event-time clock. No recovery or reference-item inference.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-REPAIR-paired0039.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/REPAIR-paired0039.json)
