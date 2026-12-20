# W14-REPAIR-calendar-0072 · How sensitive is the paired test to a shifted or mismeasured common change on calendar 0072?

**Registered prediction.** A perturbed reference can mimic a short pulse on the observed 0072 calendar.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Comparison and exclusions](../../design/stage-15/week14/PAIRED_SUNDAY.md). Generated ratings on the first 13 calendar days from each person’s first joint OpenESM record. Actual item values do not enter the simulated responses.

**Registered quantities.** Keep absent dates. Add correlated noise, clip and round to the item grid, then apply the frozen detrended pulse contrast. Calibrate on 200 separate panels and count 200 trials per condition with exact binomial limits. Hold at 21 false calls or fewer than 160 recoveries. [Operator](../../../runners/drive/cards/week14_paired.py).

Observed calendar cells: 5121 ( person days).

<details><summary>All 45 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| People | 553 |  people | — | Control |
| Observed calendar cells | 5121 |  person days | — | Control |
| Fewest contributors | 334 |  people | — | Control |
| Pulse | 200 [196.345, 200] | 200 panels | — | Control |
| Reporting twin | 200 [196.345, 200] | 200 panels | — | Control |
| Stable | 12 [6.27679, 20.4924] | 200 panels | — | Control |
| Delayed pulse | 191 [183.259, 195.844] | 200 panels | — | Control |
| Half leakage | 184 [174.667, 190.716] | 200 panels | — | Control |
| Pulse with selective loss | 200 [196.345, 200] | 200 panels | — | Control |
| Matched -2 | 10 [4.84683, 18.0055] | 200 panels | — | Control |
| Lower -2 | 58 [45.6314, 71.6375] | 200 panels | — | Control |
| Higher -2 | 0 [0, 3.65507] | 200 panels | — | Control |
| Late -2 | 0 [0, 3.65507] | 200 panels | — | Control |
| Matched -1 | 14 [7.75911, 22.9319] | 200 panels | — | Control |
| Lower -1 | 99 [84.7474, 113.283] | 200 panels | — | Control |
| Higher -1 | 0 [0, 3.65507] | 200 panels | — | Control |
| Late -1 | 0 [0, 3.65507] | 200 panels | — | Control |
| Matched 0 | 12 [6.27679, 20.4924] | 200 panels | — | Control |
| Lower 0 | 123 [108.752, 136.555] | 200 panels | — | Control |
| Higher 0 | 0 [0, 3.65507] | 200 panels | — | Control |
| Late 0 | 200 [196.345, 200] | 200 panels | — | Control |
| Matched 1 | 10 [4.84683, 18.0055] | 200 panels | — | Control |
| Lower 1 | 26 [17.3417, 36.9305] | 200 panels | — | Control |
| Higher 1 | 2 [0.24267, 7.13093] | 200 panels | — | Control |
| Late 1 | 199 [194.492, 199.975] | 200 panels | — | Control |
| Matched 2 | 10 [4.84683, 18.0055] | 200 panels | — | Control |
| Lower 2 | 6 [2.21749, 12.8301] | 200 panels | — | Control |
| Higher 2 | 24 [15.684, 34.6545] | 200 panels | — | Control |
| Late 2 | 183 [173.479, 189.941] | 200 panels | — | Control |
| Matched plateau | 8 [3.48496, 15.4584] | 200 panels | — | Control |
| Lower plateau | 177 [166.491, 185.137] | 200 panels | — | Control |
| Higher plateau | 0 [0, 3.65507] | 200 panels | — | Control |
| Late plateau | 0 [0, 3.65507] | 200 panels | — | Control |
| Matched trend | 13 [7.01214, 21.7174] | 200 panels | — | Control |
| Lower trend | 13 [7.01214, 21.7174] | 200 panels | — | Control |
| Higher trend | 12 [6.27679, 20.4924] | 200 panels | — | Control |
| Late trend | 13 [7.01214, 21.7174] | 200 panels | — | Control |
| Higher maximum | 24 |  panels | — | Control |
| Higher held | 1 |  indicator | — | Control |
| Late maximum | 200 |  panels | — | Control |
| Late held | 1 |  indicator | — | Control |
| Lower maximum | 177 |  panels | — | Control |
| Lower held | 1 |  indicator | — | Control |
| Matched maximum | 14 |  panels | — | Control |
| Matched held | 0 |  indicator | — | Control |

</details>

**Verdict — description.** Generated calibration only. No human outcome or scientific verdict.

**Limit.** The reporting twin is observationally identical. Observed dates alone cannot identify a real event, its onset or an unaffected item.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-REPAIR-calendar-0072.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/REPAIR-calendar-0072.json)
