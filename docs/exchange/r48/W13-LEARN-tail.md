# W13-LEARN-tail · Can the response tail separate a decay from nearby permanent jumps?

**Registered prediction.** Removing the ambiguous days should reject displaced jumps but can lose real responses.

**Source and sample.** Class P. [Source and design](../../design/stage-15/week13/DESIGN.md). [Additional checks](../../design/stage-15/week13/CHECKS.md). [Timing design](../../design/stage-15/week13/TAIL_CLOCK.md). Generated 56-day diaries at 300 and 1,678 people. Thirteen event days, 75% observed.

**Registered quantities.** Project a signed three-day decay off level, drift and every step within the named radius. Exclude 20 pilots per arm. Calibrate at the higher 95th percentile of 200 stable draws. Compare the unchanged original boundary on paired draws. Audit 200 fresh sets per arm. Exact 95% binomial bounds are in counts. Hold above 20 calls for any rival, below 160 at .05 for any onset or on reversal. Strict requires 180. [Operator](../../../runners/drive/cards/week13_tail.py).

Guarded layouts meeting all tested requirements: 0 (2 layouts).

<details><summary>All 41 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Guarded layouts meeting all tested requirements | 0 | 2 layouts | — | Control |
| 300 people 0.75 coverage guard 2 audit stable | 6 [2.21749, 12.8301] | 200 sets | — | Control |
| 300 people 0.75 coverage original audit stable | 0 [0, 3.65507] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit ramp | 7 [2.83711, 14.1562] | 200 sets | — | Control |
| 300 people 0.75 coverage original audit ramp | 176 [165.346, 184.316] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit jump -2 | 5 [1.63323, 11.4749] | 200 sets | — | Control |
| 300 people 0.75 coverage original audit jump -2 | 200 [196.345, 200] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit jump -1 | 15 [8.51656, 24.1368] | 200 sets | — | Control |
| 300 people 0.75 coverage original audit jump -1 | 194 [187.17, 197.783] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit jump +0 | 8 [3.48496, 15.4584] | 200 sets | — | Control |
| 300 people 0.75 coverage original audit jump +0 | 2 [0.24267, 7.13093] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit jump +1 | 10 [4.84683, 18.0055] | 200 sets | — | Control |
| 300 people 0.75 coverage original audit jump +1 | 200 [196.345, 200] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit jump +2 | 10 [4.84683, 18.0055] | 200 sets | — | Control |
| 300 people 0.75 coverage original audit jump +2 | 200 [196.345, 200] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit plant 0.025 day +0 | 17 [10.0592, 26.521] | 200 sets | — | Control |
| 300 people 0.75 coverage original audit plant 0.025 day +0 | 5 [1.63323, 11.4749] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit plant 0.05 day +0 | 29 [19.8617, 40.3123] | 200 sets | — | Control |
| 300 people 0.75 coverage original audit plant 0.05 day +0 | 30 [20.7099, 41.4317] | 200 sets | — | Control |
| 300 people 0.75 coverage guard 2 audit plant 0.1 day +0 | 50 [38.3214, 63.1926] | 200 sets | — | Control |
| 300 people 0.75 coverage original audit plant 0.1 day +0 | 142 [128.363, 154.369] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit stable | 15 [8.51656, 24.1368] | 200 sets | — | Control |
| 1678 people 0.75 coverage original audit stable | 0 [0, 3.65507] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit ramp | 14 [7.75911, 22.9319] | 200 sets | — | Control |
| 1678 people 0.75 coverage original audit ramp | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit jump -2 | 12 [6.27679, 20.4924] | 200 sets | — | Control |
| 1678 people 0.75 coverage original audit jump -2 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit jump -1 | 13 [7.01214, 21.7174] | 200 sets | — | Control |
| 1678 people 0.75 coverage original audit jump -1 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit jump +0 | 13 [7.01214, 21.7174] | 200 sets | — | Control |
| 1678 people 0.75 coverage original audit jump +0 | 0 [0, 3.65507] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit jump +1 | 15 [8.51656, 24.1368] | 200 sets | — | Control |
| 1678 people 0.75 coverage original audit jump +1 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit jump +2 | 9 [4.15608, 16.7405] | 200 sets | — | Control |
| 1678 people 0.75 coverage original audit jump +2 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit plant 0.025 day +0 | 36 [25.8738, 48.0762] | 200 sets | — | Control |
| 1678 people 0.75 coverage original audit plant 0.025 day +0 | 41 [30.2621, 53.5308] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit plant 0.05 day +0 | 78 [64.3982, 92.2642] | 200 sets | — | Control |
| 1678 people 0.75 coverage original audit plant 0.05 day +0 | 182 [172.298, 189.157] | 200 sets | — | Control |
| 1678 people 0.75 coverage guard 2 audit plant 0.1 day +0 | 170 [158.568, 179.29] | 200 sets | — | Control |
| 1678 people 0.75 coverage original audit plant 0.1 day +0 | 200 [196.345, 200] | 200 sets | — | Control |

</details>

**Verdict — description.** At 1,678 people the original detected 182 of 200 useful responses but failed five rival checks. Allowing for jumps up to two days away kept every rival under the limit and detected 78 of 200. Neither sample size reached the required 160 with this adjustment.

**Limit.** Exploratory simulation only. A matching reporting effect is indistinguishable. A symmetric range describes only tested jumps. No human inference or revision of the parent.

**Withholding and release condition.** Source records, private keys and individual predictions stay local. Only aggregates and invented examples are released.

[Released table](W13-LEARN-tail.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK13/LEARN-tail.json)
