# W17-NONFUNG-2-cal · Can timing and attrition predict a preceding game placebo?

**Registered prediction.** At most ten calls per 200 null panels.

**Source and sample.** Class P. Constructed data under the registered worlds. No human outcome enters the test. Each row names a control or dose. Calls count panels that meet the detection rule.

**Registered quantities.** Match points lost within player and control for time, rating gap and session order after selection into another game. Test the preceding observation.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| preceding · null · calls | 14 | 200 panels | — | Control |
| preceding · null · first panel CPU seconds | 0.015625 | 1 panel | — | Control |
| preceding · null · mean effect | -0.00181536 | 200 panels | — | Control |
| preceding · null · mean lower | -0.0915136 | 200 panels | — | Control |
| preceding · null · mean upper | 0.0873532 | 200 panels | — | Control |

**Verdict — calibration failed.** At least one control missed its registered gate. Keep the affected comparison closed. This is a test of the method.

**Limit.** Prior-game placebo under time, fatigue, rating and stopping selection. Only artificial outcomes are tested.

**Withholding and release condition.** No individual observations, group identifiers or private estimates are released.

[Released table](W17-NONFUNG-2-cal.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK17/NONFUNG-2-cal.json)
