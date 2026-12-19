# W13-LEARN-pair · Can a simultaneous comparison measure preserve a short response while cancelling permanent changes?

**Registered prediction.** A simultaneous comparison should cancel a shared disruption. An error in scale or timing could bring false calls back.

**Source and sample.** Class P. [Source and design](../../design/stage-15/week13/DESIGN.md). [Additional checks](../../design/stage-15/week13/CHECKS.md). [Timing design](../../design/stage-15/week13/TAIL_CLOCK.md). [Paired design](../../design/stage-15/week13/PAIRED_CLOCK.md). Generated 13-day windows for 300 and 1,678 people at 75% observation. Two independent noise streams.

**Registered quantities.** Match a signed decay after removing level and trend. Compare one measure with subtraction of a matched, 20% attenuated or one-day-late disturbance. Exclude 20 pilot sets per arm. Use the higher 95th percentile of 200 independent stable sets and 200 fresh sets per arm with exact 95% binomial bounds in counts. Require at most 20 false calls per rival, rising recovery and 160 hits at .05, strict at 180. [Operator](../../../runners/drive/cards/week13_pair.py).

Matched layouts meeting all requirements: 2 (2 layouts).

<details><summary>All 89 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Matched layouts meeting all requirements | 2 | 2 layouts | — | Control |
| 300 alone audit stable | 7 [2.83711, 14.1562] | 200 sets | — | Control |
| 300 matched audit stable | 11 [5.55445, 19.2555] | 200 sets | — | Control |
| 300 attenuated audit stable | 11 [5.55445, 19.2555] | 200 sets | — | Control |
| 300 late audit stable | 11 [5.55445, 19.2555] | 200 sets | — | Control |
| 300 alone audit ramp | 178 [167.641, 185.953] | 200 sets | — | Control |
| 300 matched audit ramp | 7 [2.83711, 14.1562] | 200 sets | — | Control |
| 300 attenuated audit ramp | 16 [9.28352, 25.333] | 200 sets | — | Control |
| 300 late audit ramp | 172 [160.811, 180.982] | 200 sets | — | Control |
| 300 alone audit plateau | 200 [196.345, 200] | 200 sets | — | Control |
| 300 matched audit plateau | 8 [3.48496, 15.4584] | 200 sets | — | Control |
| 300 attenuated audit plateau | 74 [60.594, 88.1893] | 200 sets | — | Control |
| 300 late audit plateau | 2 [0.24267, 7.13093] | 200 sets | — | Control |
| 300 alone audit jump -2 | 199 [194.492, 199.975] | 200 sets | — | Control |
| 300 matched audit jump -2 | 11 [5.55445, 19.2555] | 200 sets | — | Control |
| 300 attenuated audit jump -2 | 28 [19.0175, 39.1891] | 200 sets | — | Control |
| 300 late audit jump -2 | 0 [0, 3.65507] | 200 sets | — | Control |
| 300 alone audit jump -1 | 200 [196.345, 200] | 200 sets | — | Control |
| 300 matched audit jump -1 | 8 [3.48496, 15.4584] | 200 sets | — | Control |
| 300 attenuated audit jump -1 | 34 [24.1391, 45.8743] | 200 sets | — | Control |
| 300 late audit jump -1 | 1 [0.0253162, 5.50838] | 200 sets | — | Control |
| 300 alone audit jump +0 | 200 [196.345, 200] | 200 sets | — | Control |
| 300 matched audit jump +0 | 8 [3.48496, 15.4584] | 200 sets | — | Control |
| 300 attenuated audit jump +0 | 54 [41.9607, 67.4305] | 200 sets | — | Control |
| 300 late audit jump +0 | 199 [194.492, 199.975] | 200 sets | — | Control |
| 300 alone audit jump +1 | 150 [136.807, 161.679] | 200 sets | — | Control |
| 300 matched audit jump +1 | 3 [0.620822, 8.64166] | 200 sets | — | Control |
| 300 attenuated audit jump +1 | 8 [3.48496, 15.4584] | 200 sets | — | Control |
| 300 late audit jump +1 | 175 [164.205, 183.49] | 200 sets | — | Control |
| 300 alone audit jump +2 | 0 [0, 3.65507] | 200 sets | — | Control |
| 300 matched audit jump +2 | 7 [2.83711, 14.1562] | 200 sets | — | Control |
| 300 attenuated audit jump +2 | 3 [0.620822, 8.64166] | 200 sets | — | Control |
| 300 late audit jump +2 | 85 [71.1122, 99.3392] | 200 sets | — | Control |
| 300 alone audit 0.025 | 154 [141.079, 165.284] | 200 sets | — | Control |
| 300 matched audit 0.025 | 99 [84.7474, 113.283] | 200 sets | — | Control |
| 300 attenuated audit 0.025 | 99 [84.7474, 113.283] | 200 sets | — | Control |
| 300 late audit 0.025 | 99 [84.7474, 113.283] | 200 sets | — | Control |
| 300 alone audit 0.05 | 200 [196.345, 200] | 200 sets | — | Control |
| 300 matched audit 0.05 | 198 [192.869, 199.757] | 200 sets | — | Control |
| 300 attenuated audit 0.05 | 198 [192.869, 199.757] | 200 sets | — | Control |
| 300 late audit 0.05 | 198 [192.869, 199.757] | 200 sets | — | Control |
| 300 alone audit 0.1 | 200 [196.345, 200] | 200 sets | — | Control |
| 300 matched audit 0.1 | 200 [196.345, 200] | 200 sets | — | Control |
| 300 attenuated audit 0.1 | 200 [196.345, 200] | 200 sets | — | Control |
| 300 late audit 0.1 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 alone audit stable | 10 [4.84683, 18.0055] | 200 sets | — | Control |
| 1678 matched audit stable | 7 [2.83711, 14.1562] | 200 sets | — | Control |
| 1678 attenuated audit stable | 7 [2.83711, 14.1562] | 200 sets | — | Control |
| 1678 late audit stable | 7 [2.83711, 14.1562] | 200 sets | — | Control |
| 1678 alone audit ramp | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 matched audit ramp | 4 [1.09511, 10.0827] | 200 sets | — | Control |
| 1678 attenuated audit ramp | 45 [33.8205, 57.8479] | 200 sets | — | Control |
| 1678 late audit ramp | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 alone audit plateau | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 matched audit plateau | 11 [5.55445, 19.2555] | 200 sets | — | Control |
| 1678 attenuated audit plateau | 198 [192.869, 199.757] | 200 sets | — | Control |
| 1678 late audit plateau | 0 [0, 3.65507] | 200 sets | — | Control |
| 1678 alone audit jump -2 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 matched audit jump -2 | 6 [2.21749, 12.8301] | 200 sets | — | Control |
| 1678 attenuated audit jump -2 | 73 [59.6467, 87.1668] | 200 sets | — | Control |
| 1678 late audit jump -2 | 0 [0, 3.65507] | 200 sets | — | Control |
| 1678 alone audit jump -1 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 matched audit jump -1 | 11 [5.55445, 19.2555] | 200 sets | — | Control |
| 1678 attenuated audit jump -1 | 137 [123.144, 149.739] | 200 sets | — | Control |
| 1678 late audit jump -1 | 0 [0, 3.65507] | 200 sets | — | Control |
| 1678 alone audit jump +0 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 matched audit jump +0 | 8 [3.48496, 15.4584] | 200 sets | — | Control |
| 1678 attenuated audit jump +0 | 180 [169.957, 187.568] | 200 sets | — | Control |
| 1678 late audit jump +0 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 alone audit jump +1 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 matched audit jump +1 | 9 [4.15608, 16.7405] | 200 sets | — | Control |
| 1678 attenuated audit jump +1 | 34 [24.1391, 45.8743] | 200 sets | — | Control |
| 1678 late audit jump +1 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 alone audit jump +2 | 0 [0, 3.65507] | 200 sets | — | Control |
| 1678 matched audit jump +2 | 8 [3.48496, 15.4584] | 200 sets | — | Control |
| 1678 attenuated audit jump +2 | 2 [0.24267, 7.13093] | 200 sets | — | Control |
| 1678 late audit jump +2 | 189 [180.744, 194.446] | 200 sets | — | Control |
| 1678 alone audit 0.025 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 matched audit 0.025 | 199 [194.492, 199.975] | 200 sets | — | Control |
| 1678 attenuated audit 0.025 | 199 [194.492, 199.975] | 200 sets | — | Control |
| 1678 late audit 0.025 | 199 [194.492, 199.975] | 200 sets | — | Control |
| 1678 alone audit 0.05 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 matched audit 0.05 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 attenuated audit 0.05 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 late audit 0.05 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 alone audit 0.1 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 matched audit 0.1 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 attenuated audit 0.1 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 late audit 0.1 | 200 [196.345, 200] | 200 sets | — | Control |

</details>

**Verdict — description.** At 300 people the matched comparison detected 198 of 200 useful responses. The largest false counts per 200 for matched, weakened and delayed comparisons were 11, 74, 199 respectively. At 1678 people the matched comparison detected 200 of 200 useful responses. The largest false counts per 200 for matched, weakened and delayed comparisons were 11, 198, 200 respectively.

**Limit.** An equally timed comparison free of the focal signal is assumed. A reporting artifact unique to the first measure can look identical to a response. This synthetic check does not establish a human mechanism.

**Withholding and release condition.** Source records, private keys and individual predictions stay local. Only aggregates and invented examples are released.

[Released table](W13-LEARN-pair.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK13/LEARN-pair.json)
