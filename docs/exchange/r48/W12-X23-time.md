# W12-X23-time · How much CPU time does the diary grid need?

**Registered prediction.** A check of coverage or implementation. No claim about people is tested.

**Source and sample.** Class P. OpenESM interaction diaries, first wave. See the prior [field inventory](W11-AQ10-bind.md). One simulated diary per length at full density and the original population.

**Registered quantities.** Timed the middle learning rate, including layout generation and all three detectors. Scale linearly in people and reports.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Projected CPU hours at 200 per cell | 11.3997 | 280 cells | — | Descriptive |
| 120 days, measured CPU seconds | 2.28125 | 2122 simulated people | — | Descriptive |
| 120 days, projected CPU seconds | 8064.14 | 56 cells | — | Descriptive |
| 14 days, measured CPU seconds | 0.3125 | 2122 simulated people | — | Descriptive |
| 14 days, projected CPU seconds | 1104.68 | 56 cells | — | Descriptive |
| 30 days, measured CPU seconds | 0.609375 | 2122 simulated people | — | Descriptive |
| 30 days, projected CPU seconds | 2154.12 | 56 cells | — | Descriptive |
| 365 days, measured CPU seconds | 7.34375 | 2122 simulated people | — | Descriptive |
| 365 days, projected CPU seconds | 25959.9 | 56 cells | — | Descriptive |
| 56 days, measured CPU seconds | 1.0625 | 2122 simulated people | — | Descriptive |
| 56 days, projected CPU seconds | 3755.9 | 56 cells | — | Descriptive |

**Verdict — timed.** The measured forecast allows 200 diaries in every cell. No length exceeds the unit cap.

**Limit.** One learning diary per length. The linear forecast assumes proportional cost per report.

**Withholding and release condition.** All registered aggregate results are reported. Individual records remain private.

[Released table](W12-X23-time.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK12/X23-time.json)
