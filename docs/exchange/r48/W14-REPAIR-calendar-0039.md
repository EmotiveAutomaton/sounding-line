# W14-REPAIR-calendar-0039 · How sensitive is the paired test to a shifted or mismeasured common change on calendar 0039?

**Registered prediction.** A perturbed reference can mimic a short pulse on the observed 0039 calendar.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Comparison and exclusions](../../design/stage-15/week14/PAIRED_SUNDAY.md). Generated ratings on the first 13 calendar days from each person’s first joint OpenESM record. Actual item values do not enter the simulated responses.

**Registered quantities.** Keep absent dates. Add correlated noise, clip and round to the item grid, then apply the frozen detrended pulse contrast. Calibrate on 200 separate panels and count 200 trials per condition with exact binomial limits. Hold at 21 false calls or fewer than 160 recoveries. [Operator](../../../runners/drive/cards/week14_paired.py).

Observed calendar cells: 5671 ( person days).

<details><summary>All 45 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| People | 514 |  people | — | Control |
| Observed calendar cells | 5671 |  person days | — | Control |
| Fewest contributors | 417 |  people | — | Control |
| Pulse | 200 [196.345, 200] | 200 panels | — | Control |
| Reporting twin | 200 [196.345, 200] | 200 panels | — | Control |
| Stable | 6 [2.21749, 12.8301] | 200 panels | — | Control |
| Delayed pulse | 193 [185.844, 197.163] | 200 panels | — | Control |
| Half leakage | 192 [184.542, 196.515] | 200 panels | — | Control |
| Pulse with selective loss | 200 [196.345, 200] | 200 panels | — | Control |
| Matched -2 | 11 [5.55445, 19.2555] | 200 panels | — | Control |
| Lower -2 | 56 [43.7922, 69.5377] | 200 panels | — | Control |
| Higher -2 | 0 [0, 3.65507] | 200 panels | — | Control |
| Late -2 | 0 [0, 3.65507] | 200 panels | — | Control |
| Matched -1 | 9 [4.15608, 16.7405] | 200 panels | — | Control |
| Lower -1 | 103 [88.6927, 117.217] | 200 panels | — | Control |
| Higher -1 | 0 [0, 3.65507] | 200 panels | — | Control |
| Late -1 | 0 [0, 3.65507] | 200 panels | — | Control |
| Matched 0 | 10 [4.84683, 18.0055] | 200 panels | — | Control |
| Lower 0 | 132 [117.969, 145.066] | 200 panels | — | Control |
| Higher 0 | 0 [0, 3.65507] | 200 panels | — | Control |
| Late 0 | 200 [196.345, 200] | 200 panels | — | Control |
| Matched 1 | 8 [3.48496, 15.4584] | 200 panels | — | Control |
| Lower 1 | 25 [16.5105, 35.7948] | 200 panels | — | Control |
| Higher 1 | 2 [0.24267, 7.13093] | 200 panels | — | Control |
| Late 1 | 200 [196.345, 200] | 200 panels | — | Control |
| Matched 2 | 6 [2.21749, 12.8301] | 200 panels | — | Control |
| Lower 2 | 2 [0.24267, 7.13093] | 200 panels | — | Control |
| Higher 2 | 16 [9.28352, 25.333] | 200 panels | — | Control |
| Late 2 | 170 [158.568, 179.29] | 200 panels | — | Control |
| Matched plateau | 3 [0.620822, 8.64166] | 200 panels | — | Control |
| Lower plateau | 175 [164.205, 183.49] | 200 panels | — | Control |
| Higher plateau | 0 [0, 3.65507] | 200 panels | — | Control |
| Late plateau | 0 [0, 3.65507] | 200 panels | — | Control |
| Matched trend | 8 [3.48496, 15.4584] | 200 panels | — | Control |
| Lower trend | 8 [3.48496, 15.4584] | 200 panels | — | Control |
| Higher trend | 8 [3.48496, 15.4584] | 200 panels | — | Control |
| Late trend | 8 [3.48496, 15.4584] | 200 panels | — | Control |
| Higher maximum | 16 |  panels | — | Control |
| Higher held | 0 |  indicator | — | Control |
| Late maximum | 200 |  panels | — | Control |
| Late held | 1 |  indicator | — | Control |
| Lower maximum | 175 |  panels | — | Control |
| Lower held | 1 |  indicator | — | Control |
| Matched maximum | 11 |  panels | — | Control |
| Matched held | 0 |  indicator | — | Control |

</details>

**Verdict — description.** Generated calibration only. No human outcome or scientific verdict.

**Limit.** The reporting twin is observationally identical. Observed dates alone cannot identify a real event, its onset or an unaffected item.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-REPAIR-calendar-0039.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/REPAIR-calendar-0039.json)
