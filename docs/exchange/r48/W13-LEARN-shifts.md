# W13-LEARN-shifts · Can a permanent jump near an event pass for a transient?

**Registered prediction.** A permanent jump exactly at the event should disappear under the detector. A jump displaced by one or two days may resemble a transient.

**Source and sample.** Class P. [Source and design](../../design/stage-15/week13/DESIGN.md). [Additional checks](../../design/stage-15/week13/CHECKS.md). [Diagnostic design](../../design/stage-15/week13/RANK5.md). Generated 56-day diaries at 75% observation, 300 or 1,678 people, centered on a signed event. Each of ten conditions per size has 20 excluded pilot sets and 200 independent audit sets.

**Registered quantities.** Retain the LEARN-lengths threshold for a three-day decay without delay or sign error. Compare permanent .10 jumps at five offsets in days, a ramp and no change with three decays. Report exact 95% binomial limits in sets of 200. Repeat large reversals once. A rival above 20 holds the layout even with 160 or 180 useful recoveries. [Operator](../../../runners/drive/cards/week13_stress.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| 300 audit stable | 0 [0, 3.65507] | 200 sets | — | Control |
| 300 audit ramp | 171 [159.688, 180.138] | 200 sets | — | Control |
| 300 audit jump -2 | 200 [196.345, 200] | 200 sets | — | Control |
| 300 audit jump -1 | 195 [188.525, 198.367] | 200 sets | — | Control |
| 300 audit jump +0 | 0 [0, 3.65507] | 200 sets | — | Control |
| 300 audit jump +1 | 200 [196.345, 200] | 200 sets | — | Control |
| 300 audit jump +2 | 200 [196.345, 200] | 200 sets | — | Control |
| 300 audit 0.025 | 2 [0.24267, 7.13093] | 200 sets | — | Control |
| 300 audit 0.05 | 18 [10.8429, 27.7016] | 200 sets | — | Control |
| 300 audit 0.1 | 142 [128.363, 154.369] | 200 sets | — | Control |
| 300 false conditions above limit | 5 | 7 rivals | — | Control |
| 1678 audit stable | 0 [0, 3.65507] | 200 sets | — | Control |
| 1678 audit ramp | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 audit jump -2 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 audit jump -1 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 audit jump +0 | 1 [0.0253162, 5.50838] | 200 sets | — | Control |
| 1678 audit jump +1 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 audit jump +2 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 audit 0.025 | 41 [30.2621, 53.5308] | 200 sets | — | Control |
| 1678 audit 0.05 | 182 [172.298, 189.157] | 200 sets | — | Control |
| 1678 audit 0.1 | 200 [196.345, 200] | 200 sets | — | Control |
| 1678 false conditions above limit | 5 | 7 rivals | — | Control |

**Verdict — description.** At 300 people the rivals above 20 of 200 were ramp, -2, -1, 1, 2. The useful transient cleared 18 times. At 1678 people the rivals above 20 of 200 were ramp, -2, -1, 1, 2. The useful transient cleared 182 times.

**Limit.** The timing perturbation tests one model of event alignment. Identical observed responses cannot identify their cause. The earlier qualification stays fixed.

**Withholding and release condition.** Source records, private keys and individual predictions stay local. Only aggregates and invented examples are released.

[Released table](W13-LEARN-shifts.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK13/LEARN-shifts.json)
