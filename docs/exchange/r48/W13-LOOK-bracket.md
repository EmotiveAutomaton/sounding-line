# W13-LOOK-bracket · At what tested gain above the useful margin does the fixed search comparison become reliable?

**Registered prediction.** Reliability should rise at the four intermediate gains. The first qualifying level must keep every stronger tested level above the same recovery floor.

**Source and sample.** Class P. [Source and design](../../design/stage-15/week13/DESIGN.md). [Additional checks](../../design/stage-15/week13/CHECKS.md). [Exploratory design](../../design/stage-15/week13/LOOK_BRACKET.md). Only generated choices and aggregate quantities can be released here. The fixed opportunities come from the already examined random-price panel. [Experiment 5](https://github.com/fredcallaway/optimal-nudging/tree/f8d1719725b23851078dc137dff242a0a97b8af0). Generated decisions at 14,561 fixed random-price opportunities from 250 people. No new observed choices.

**Registered quantities.** Use the parent detector unchanged. Compare five-fold held-person logits with and without bounded value. Refit by fold and resample person means 2,000 times. Exclude 20 pilots per kind. Audit 200 fresh sets per kind, with three conditional controls. Count positive lower bounds separately from also exceeding the frozen margin. Give exact binomial 95% intervals on the count scale. Require at most 20 false alarms per control and a stable suffix of 160 or 180 recoveries. [Operator](../../../runners/drive/cards/week13_bracket.py).

gain-0.00525 audit clears: 146 [132.569, 158.039] (200 sets).

<details><summary>All 38 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| fixed states | 14561 |  opportunities | — | Descriptive |
| held people | 250 |  participants | — | Descriptive |
| frozen margin | 0.005 |  nats per decision | — | Descriptive |
| gain-0.00525 oracle | 0.00525 |  nats per decision | — | Descriptive |
| gain-0.00550 oracle | 0.0055 |  nats per decision | — | Descriptive |
| gain-0.00600 oracle | 0.006 |  nats per decision | — | Descriptive |
| gain-0.00750 oracle | 0.0075 |  nats per decision | — | Descriptive |
| pilot CPU | 165.281 |  seconds including setup | — | Descriptive |
| audit count | 200 |  sets per kind | — | Descriptive |
| direct audit mean gain | -2.70253e-05 |  nats per decision | — | Descriptive |
| direct audit positive lower bound | 0 | 200 sets | — | Descriptive |
| direct audit clears | 0 [0, 3.65507] | 200 sets | — | Descriptive |
| motor audit mean gain | -1.84133e-05 |  nats per decision | — | Descriptive |
| motor audit positive lower bound | 0 | 200 sets | — | Descriptive |
| motor audit clears | 0 [0, 3.65507] | 200 sets | — | Descriptive |
| nonlinear motor audit mean gain | -2.91601e-05 |  nats per decision | — | Descriptive |
| nonlinear motor audit positive lower bound | 0 | 200 sets | — | Descriptive |
| nonlinear motor audit clears | 0 [0, 3.65507] | 200 sets | — | Descriptive |
| gain-0.00525 audit mean gain | 0.00551325 |  nats per decision | — | Descriptive |
| gain-0.00525 audit positive lower bound | 200 | 200 sets | — | Descriptive |
| gain-0.00525 audit clears | 146 [132.569, 158.039] | 200 sets | — | Descriptive |
| gain-0.00550 audit mean gain | 0.00605288 |  nats per decision | — | Descriptive |
| gain-0.00550 audit positive lower bound | 200 | 200 sets | — | Descriptive |
| gain-0.00550 audit clears | 164 [151.924, 174.126] | 200 sets | — | Descriptive |
| gain-0.00600 audit mean gain | 0.00631338 |  nats per decision | — | Descriptive |
| gain-0.00600 audit positive lower bound | 200 | 200 sets | — | Descriptive |
| gain-0.00600 audit clears | 183 [173.479, 189.941] | 200 sets | — | Descriptive |
| gain-0.00750 audit mean gain | 0.00799562 |  nats per decision | — | Descriptive |
| gain-0.00750 audit positive lower bound | 200 | 200 sets | — | Descriptive |
| gain-0.00750 audit clears | 200 [196.345, 200] | 200 sets | — | Descriptive |
| reversal | 0 |  one if triggered | — | Descriptive |
| valid controls | 1 |  one if clear | — | Descriptive |
| 160 resolved | 1 |  one if a tested suffix clears | — | Descriptive |
| 160 first tested gain | 0.0055 |  nats per decision | — | Descriptive |
| 180 resolved | 1 |  one if a tested suffix clears | — | Descriptive |
| 180 first tested gain | 0.006 |  nats per decision | — | Descriptive |
| omitted first audit sets | 0 |  sets | — | Descriptive |
| certified fallback fits | 0 |  fits | — | Descriptive |

</details>

**Verdict — description.** The first tested gain to reach 160 recoveries was .00550 nats per decision. The first to reach 180 was .00600. The three control groups each gave zero false calls in 200. The original .005 result still falls short.

**Limit.** Read only the tested levels with a stable suffix. This exploratory map cannot upgrade the original .005 result, identify a cause or establish a human effect. No interpolation between levels.

**Withholding and release condition.** Source records, private keys and individual predictions stay local. Only aggregates and invented examples are released.

[Released table](W13-LOOK-bracket.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK13/LOOK-bracket.json)
