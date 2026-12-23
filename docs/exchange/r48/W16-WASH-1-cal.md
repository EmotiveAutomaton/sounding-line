# W16-WASH-1-cal · Can the action score distinguish a selective gain from a common mood shift?

**Registered prediction.** A null must stay within its false-call allowance. Test dose recovery where registered.

**Source and sample.** Class P. [Calibration registration](../../design/stage-15/week16/CALIBRATION.md). Local controls only. Each arm has its own complete panel set. Timing probes are excluded.

**Registered quantities.** Keep patient schedules and item scales, assign stable states synthetically and fit time-of-day cubic splines with a prior-beep lag. Test the paired standardized difference over whole patients.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| shared wash detections | 10 | 200 panels | — | Control |
| shared wash mean statistic | 0.000584701 | 200 panels | — | Control |
| shared wash maximum allowed | 10 | 200 panels | — | Control |
| correlated errors detections | 9 | 200 panels | — | Control |
| correlated errors mean statistic | 0.000362082 | 200 panels | — | Control |
| correlated errors maximum allowed | 10 | 200 panels | — | Control |
| smooth covariance detections | 8 | 200 panels | — | Control |
| smooth covariance mean statistic | 0.000162501 | 200 panels | — | Control |
| smooth covariance maximum allowed | 10 | 200 panels | — | Control |
| plant .15 detections | 180 | 200 panels | — | Control |
| plant .15 mean statistic | 0.142754 | 200 panels | — | Control |
| plant .30 detections | 200 | 200 panels | — | Control |
| plant .30 mean statistic | 0.279692 | 200 panels | — | Control |
| plant .50 detections | 200 | 200 panels | — | Control |
| plant .50 mean statistic | 0.451002 | 200 panels | — | Control |

**Verdict — calibration.** The calibration cleared its registered screens. The first dose reaching the recovery mark was plant .15. Pursuit OPENED. Warrant DESCRIPTIVE ONLY. Exposure is limited to control panels. This checks a measurement before its use in Art or ToMpathy.

**Limit.** Balanced states are generated for calibration. The observed stable OFF support is insufficient for the registered comparison.

**Withholding and release condition.** No human outcome contrast, private key or panel-level data is released.

[Released table](W16-WASH-1-cal.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK16/WASH-1-cal.json)
