# W14-CHECK14-common · Does independent tabulation reproduce the common diary forecast?

**Registered prediction.** An independent reconstruction should match the exact denominators, signs and three-decimal estimates and interval limits from the common diary comparison.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Independent diary reconstruction](../../design/stage-15/week14/CHECK_COMMON.md). OpenESM Wave 1 studies 0057 and 0056. The same exposed interactions and response scales.

**Registered quantities.** Rebuild person folds, categorical histograms and held losses from source. Check six counts exactly and signs and three-decimal agreement for eleven estimates and ten interval endpoints. [Operator](../../../runners/drive/cards/week14_check_common.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Counts matching | 6 |  of 6 | — | Control |
| Estimates matching | 11 |  of 11 | — | Control |
| Interval endpoints matching | 10 |  of 10 | — | Control |
| 0057 retained people | 1429 |  people | — | Control |
| 0057 retained reports | 37997 |  reports | — | Control |
| 0057 other interactions | 1876 |  interactions | — | Control |
| 0056 retained people | 296 |  people | — | Control |
| 0056 retained reports | 17969 |  reports | — | Control |
| 0056 other interactions | 65 |  interactions | — | Control |

**Verdict — description.** Technical agreement on the same diaries. No new cohort.

**Limit.** Technical agreement on existing reports cannot establish independent replication. Hold any mismatch for reconciliation.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-CHECK14-common.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/CHECK14-common.json)
