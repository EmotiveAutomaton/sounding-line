# W13-LEARN-clock · How much timing error can a later observation window tolerate?

**Registered prediction.** Widening the timing allowance should reject more displaced jumps at the cost of sensitivity.

**Source and sample.** Class P. [Source and design](../../design/stage-15/week13/DESIGN.md). [Additional checks](../../design/stage-15/week13/CHECKS.md). [Timing design](../../design/stage-15/week13/TAIL_CLOCK.md). Generated 56-day diaries at 300 and 1,678 people. Twenty-eight event days, 75% independent or 50% with lag-one correlation .55.

**Registered quantities.** Project a signed three-day decay off level, drift and every step within the named radius. Exclude 20 pilots per arm. Calibrate at the higher 95th percentile of 200 stable draws. Use onsets at days −2, 0 and +2. Audit 200 fresh sets per arm. Exact 95% binomial bounds are in counts. Hold above 20 calls for any rival, below 160 at .05 for any onset or on reversal. Strict requires 180. [Operator](../../../runners/drive/cards/week13_tail.py).

Guarded layouts meeting all tested requirements: 0 (8 layouts).

<details><summary>All 193 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Guarded layouts meeting all tested requirements | 0 | 8 layouts | — | Control |
| 300 people 0.75 coverage guard 2 audit stable | 9 [4.15608, 16.7405] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 4 audit stable | 10 [4.84683, 18.0055] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit ramp | 8 [3.48496, 15.4584] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 4 audit ramp | 6 [2.21749, 12.8301] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit trend | 5 [1.63323, 11.4749] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 4 audit trend | 7 [2.83711, 14.1562] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit plateau | 200 [196.345, 200] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 4 audit plateau | 200 [196.345, 200] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit jump -5 | 152 [138.939, 163.486] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 4 audit jump -5 | 51 [39.2282, 64.2551] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit jump -4 | 112 [97.6501, 125.989] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 4 audit jump -4 | 9 [4.15608, 16.7405] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit jump -3 | 75 [61.5428, 89.2103] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 4 audit jump -3 | 13 [7.01214, 21.7174] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit jump -2 | 4 [1.09511, 10.0827] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 4 audit jump -2 | 9 [4.15608, 16.7405] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit jump -1 | 2 [0.24267, 7.13093] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 4 audit jump -1 | 6 [2.21749, 12.8301] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit jump +0 | 5 [1.63323, 11.4749] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 4 audit jump +0 | 5 [1.63323, 11.4749] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit jump +1 | 6 [2.21749, 12.8301] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 4 audit jump +1 | 13 [7.01214, 21.7174] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit jump +2 | 3 [0.620822, 8.64166] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 4 audit jump +2 | 10 [4.84683, 18.0055] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit jump +3 | 0 [0, 3.65507] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 4 audit jump +3 | 4 [1.09511, 10.0827] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit jump +4 | 0 [0, 3.65507] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 4 audit jump +4 | 6 [2.21749, 12.8301] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit jump +5 | 0 [0, 3.65507] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 4 audit jump +5 | 0 [0, 3.65507] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit plant 0.025 day -2 | 11 [5.55445, 19.2555] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 4 audit plant 0.025 day -2 | 17 [10.0592, 26.521] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit plant 0.05 day -2 | 20 [12.4319, 30.0426] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 4 audit plant 0.05 day -2 | 21 [13.2362, 31.2037] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit plant 0.1 day -2 | 66 [53.0596, 79.9659] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 4 audit plant 0.1 day -2 | 32 [22.4175, 43.6598] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit plant 0.025 day +0 | 16 [9.28352, 25.333] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 4 audit plant 0.025 day +0 | 19 [11.6339, 28.8753] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit plant 0.05 day +0 | 63 [50.2611, 76.8555] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 4 audit plant 0.05 day +0 | 37 [26.7457, 49.1727] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit plant 0.1 day +0 | 181 [171.125, 188.366] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 4 audit plant 0.1 day +0 | 87 [73.0434, 101.348] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit plant 0.025 day +2 | 66 [53.0596, 79.9659] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 4 audit plant 0.025 day +2 | 33 [23.2766, 44.7687] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit plant 0.05 day +2 | 175 [164.205, 183.49] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 4 audit plant 0.05 day +2 | 72 [58.7009, 86.1428] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit plant 0.1 day +2 | 200 [196.345, 200] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 4 audit plant 0.1 day +2 | 183 [173.479, 189.941] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 2 audit stable | 10 [4.84683, 18.0055] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 4 audit stable | 11 [5.55445, 19.2555] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 2 audit ramp | 8 [3.48496, 15.4584] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 4 audit ramp | 12 [6.27679, 20.4924] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 2 audit trend | 4 [1.09511, 10.0827] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 4 audit trend | 8 [3.48496, 15.4584] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 2 audit plateau | 200 [196.345, 200] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 4 audit plateau | 197 [191.358, 199.379] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 2 audit jump -5 | 87 [73.0434, 101.348] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 4 audit jump -5 | 44 [32.9272, 56.7722] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 2 audit jump -4 | 71 [57.7568, 85.1172] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 4 audit jump -4 | 5 [1.63323, 11.4749] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 2 audit jump -3 | 26 [17.3417, 36.9305] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 4 audit jump -3 | 7 [2.83711, 14.1562] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 2 audit jump -2 | 16 [9.28352, 25.333] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 4 audit jump -2 | 13 [7.01214, 21.7174] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 2 audit jump -1 | 2 [0.24267, 7.13093] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 4 audit jump -1 | 4 [1.09511, 10.0827] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 2 audit jump +0 | 6 [2.21749, 12.8301] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 4 audit jump +0 | 8 [3.48496, 15.4584] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 2 audit jump +1 | 7 [2.83711, 14.1562] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 4 audit jump +1 | 7 [2.83711, 14.1562] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 2 audit jump +2 | 7 [2.83711, 14.1562] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 4 audit jump +2 | 7 [2.83711, 14.1562] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 2 audit jump +3 | 0 [0, 3.65507] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 4 audit jump +3 | 8 [3.48496, 15.4584] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 2 audit jump +4 | 0 [0, 3.65507] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 4 audit jump +4 | 8 [3.48496, 15.4584] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 2 audit jump +5 | 0 [0, 3.65507] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 4 audit jump +5 | 0 [0, 3.65507] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 2 audit plant 0.025 day -2 | 17 [10.0592, 26.521] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 4 audit plant 0.025 day -2 | 10 [4.84683, 18.0055] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 2 audit plant 0.05 day -2 | 14 [7.75911, 22.9319] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 4 audit plant 0.05 day -2 | 10 [4.84683, 18.0055] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 2 audit plant 0.1 day -2 | 33 [23.2766, 44.7687] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 4 audit plant 0.1 day -2 | 15 [8.51656, 24.1368] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 2 audit plant 0.025 day +0 | 18 [10.8429, 27.7016] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 4 audit plant 0.025 day +0 | 12 [6.27679, 20.4924] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 2 audit plant 0.05 day +0 | 52 [40.137, 65.3156] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 4 audit plant 0.05 day +0 | 28 [19.0175, 39.1891] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 2 audit plant 0.1 day +0 | 106 [91.6661, 120.153] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 4 audit plant 0.1 day +0 | 33 [23.2766, 44.7687] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 2 audit plant 0.025 day +2 | 38 [27.6206, 50.2663] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 4 audit plant 0.025 day +2 | 19 [11.6339, 28.8753] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 2 audit plant 0.05 day +2 | 105 [90.6736, 119.176] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 4 audit plant 0.05 day +2 | 40 [29.3789, 52.4453] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 2 audit plant 0.1 day +2 | 197 [191.358, 199.379] | 200 sets | — | Control |
| 300 people 0.5 coverage guard 4 audit plant 0.1 day +2 | 115 [100.661, 128.888] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit stable | 10 [4.84683, 18.0055] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 4 audit stable | 15 [8.51656, 24.1368] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit ramp | 11 [5.55445, 19.2555] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 4 audit ramp | 17 [10.0592, 26.521] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit trend | 10 [4.84683, 18.0055] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 4 audit trend | 11 [5.55445, 19.2555] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit plateau | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 4 audit plateau | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit jump -5 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 4 audit jump -5 | 181 [171.125, 188.366] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit jump -4 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 4 audit jump -4 | 14 [7.75911, 22.9319] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit jump -3 | 185 [175.863, 191.483] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 4 audit jump -3 | 13 [7.01214, 21.7174] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit jump -2 | 8 [3.48496, 15.4584] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 4 audit jump -2 | 8 [3.48496, 15.4584] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit jump -1 | 8 [3.48496, 15.4584] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 4 audit jump -1 | 14 [7.75911, 22.9319] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit jump +0 | 7 [2.83711, 14.1562] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 4 audit jump +0 | 13 [7.01214, 21.7174] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit jump +1 | 10 [4.84683, 18.0055] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 4 audit jump +1 | 7 [2.83711, 14.1562] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit jump +2 | 10 [4.84683, 18.0055] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 4 audit jump +2 | 16 [9.28352, 25.333] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit jump +3 | 0 [0, 3.65507] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 4 audit jump +3 | 16 [9.28352, 25.333] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit jump +4 | 0 [0, 3.65507] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 4 audit jump +4 | 13 [7.01214, 21.7174] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit jump +5 | 0 [0, 3.65507] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 4 audit jump +5 | 0 [0, 3.65507] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit plant 0.025 day -2 | 51 [39.2282, 64.2551] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 4 audit plant 0.025 day -2 | 29 [19.8617, 40.3123] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit plant 0.05 day -2 | 131 [116.939, 144.127] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 4 audit plant 0.05 day -2 | 60 [47.4779, 73.73] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit plant 0.1 day -2 | 198 [192.869, 199.757] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 4 audit plant 0.1 day -2 | 124 [109.77, 137.507] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit plant 0.025 day +0 | 120 [105.707, 133.691] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 4 audit plant 0.025 day +0 | 49 [37.4168, 62.128] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit plant 0.05 day +0 | 197 [191.358, 199.379] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 4 audit plant 0.05 day +0 | 110 [95.6499, 124.049] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit plant 0.1 day +0 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 4 audit plant 0.1 day +0 | 195 [188.525, 198.367] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit plant 0.025 day +2 | 194 [187.17, 197.783] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 4 audit plant 0.025 day +2 | 98 [83.7645, 112.296] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit plant 0.05 day +2 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 4 audit plant 0.05 day +2 | 196 [189.917, 198.905] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit plant 0.1 day +2 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 4 audit plant 0.1 day +2 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 2 audit stable | 4 [1.09511, 10.0827] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 4 audit stable | 3 [0.620822, 8.64166] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 2 audit ramp | 12 [6.27679, 20.4924] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 4 audit ramp | 7 [2.83711, 14.1562] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 2 audit trend | 8 [3.48496, 15.4584] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 4 audit trend | 1 [0.0253162, 5.50838] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 2 audit plateau | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 4 audit plateau | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 2 audit jump -5 | 198 [192.869, 199.757] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 4 audit jump -5 | 100 [85.7317, 114.268] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 2 audit jump -4 | 191 [183.259, 195.844] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 4 audit jump -4 | 6 [2.21749, 12.8301] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 2 audit jump -3 | 124 [109.77, 137.507] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 4 audit jump -3 | 7 [2.83711, 14.1562] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 2 audit jump -2 | 9 [4.15608, 16.7405] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 4 audit jump -2 | 4 [1.09511, 10.0827] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 2 audit jump -1 | 7 [2.83711, 14.1562] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 4 audit jump -1 | 10 [4.84683, 18.0055] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 2 audit jump +0 | 11 [5.55445, 19.2555] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 4 audit jump +0 | 4 [1.09511, 10.0827] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 2 audit jump +1 | 7 [2.83711, 14.1562] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 4 audit jump +1 | 7 [2.83711, 14.1562] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 2 audit jump +2 | 7 [2.83711, 14.1562] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 4 audit jump +2 | 9 [4.15608, 16.7405] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 2 audit jump +3 | 0 [0, 3.65507] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 4 audit jump +3 | 8 [3.48496, 15.4584] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 2 audit jump +4 | 0 [0, 3.65507] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 4 audit jump +4 | 7 [2.83711, 14.1562] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 2 audit jump +5 | 0 [0, 3.65507] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 4 audit jump +5 | 0 [0, 3.65507] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 2 audit plant 0.025 day -2 | 33 [23.2766, 44.7687] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 4 audit plant 0.025 day -2 | 17 [10.0592, 26.521] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 2 audit plant 0.05 day -2 | 68 [54.9337, 82.0312] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 4 audit plant 0.05 day -2 | 22 [14.0466, 32.3592] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 2 audit plant 0.1 day -2 | 149 [135.745, 160.772] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 4 audit plant 0.1 day -2 | 45 [33.8205, 57.8479] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 2 audit plant 0.025 day +0 | 58 [45.6314, 71.6375] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 4 audit plant 0.025 day +0 | 18 [10.8429, 27.7016] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 2 audit plant 0.05 day +0 | 163 [150.827, 173.254] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 4 audit plant 0.05 day +0 | 47 [35.6141, 59.9924] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 2 audit plant 0.1 day +0 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 4 audit plant 0.1 day +0 | 130 [115.91, 143.186] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 2 audit plant 0.025 day +2 | 144 [130.462, 156.208] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 4 audit plant 0.025 day +2 | 30 [20.7099, 41.4317] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 2 audit plant 0.05 day +2 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 4 audit plant 0.05 day +2 | 128 [113.857, 141.299] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 2 audit plant 0.1 day +2 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 people 0.5 coverage guard 4 audit plant 0.1 day +2 | 198 [192.869, 199.757] | 200 sets | — | Control |

</details>

**Verdict — description.** Across the three onset times, the best worst-case recovery was 131 of 200. Two-day and four-day adjustments protected against jumps within their respective ranges. Every layout confused a temporary plateau with a decay. None met all requirements.

**Limit.** Exploratory simulation only. A matching reporting effect is indistinguishable. A symmetric range describes only tested jumps. No human inference or revision of the parent.

**Withholding and release condition.** Source records, private keys and individual predictions stay local. Only aggregates and invented examples are released.

[Released table](W13-LEARN-clock.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK13/LEARN-clock.json)
