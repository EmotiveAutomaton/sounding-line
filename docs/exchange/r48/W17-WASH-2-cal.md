# W17-WASH-2-cal · Can visit order or repeated dates produce false crossover effects?

**Registered prediction.** At most ten calls per 200 null panels.

**Source and sample.** Class P. Constructed data under the registered worlds. No human outcome enters the test. Each row names a control or dose. Calls count panels that meet the detection rule.

**Registered quantities.** Move assigned labels within artificial participants while retaining session drift. Shuffle hormone measurements across distinct dates within participant after removing row duplication. The crossover tasks remain separate.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| simon · null · calls | 24 | 200 panels | — | Control |
| simon · null · first panel CPU seconds | 0 | 1 panel | — | Control |
| simon · null · mean effect | 0.00416203 | 200 panels | — | Control |
| simon · null · mean lower | -0.504715 | 200 panels | — | Control |
| simon · null · mean upper | 0.516103 | 200 panels | — | Control |
| pst · null · calls | 19 | 200 panels | — | Control |
| pst · null · first panel CPU seconds | 0.015625 | 1 panel | — | Control |
| pst · null · mean effect | -0.00189573 | 200 panels | — | Control |
| pst · null · mean lower | -0.517227 | 200 panels | — | Control |
| pst · null · mean upper | 0.512741 | 200 panels | — | Control |
| amphetamine · null · calls | 22 | 200 panels | — | Control |
| amphetamine · null · first panel CPU seconds | 0 | 1 panel | — | Control |
| amphetamine · null · mean effect | -0.0176377 | 200 panels | — | Control |
| amphetamine · null · mean lower | -0.299144 | 200 panels | — | Control |
| amphetamine · null · mean upper | 0.263806 | 200 panels | — | Control |
| chakroun · null · calls | 8 | 200 panels | — | Control |
| chakroun · null · first panel CPU seconds | 0 | 1 panel | — | Control |
| chakroun · null · mean effect | -0.00732354 | 200 panels | — | Control |
| chakroun · null · mean lower | -0.252235 | 200 panels | — | Control |
| chakroun · null · mean upper | 0.236832 | 200 panels | — | Control |
| face · null · calls | 10 | 200 panels | — | Control |
| face · null · first panel CPU seconds | 0 | 1 panel | — | Control |
| face · null · mean effect | -0.000327906 | 200 panels | — | Control |
| face · null · mean lower | -0.0307493 | 200 panels | — | Control |
| face · null · mean upper | 0.0301807 | 200 panels | — | Control |
| disgust · null · calls | 17 | 200 panels | — | Control |
| disgust · null · first panel CPU seconds | 0.015625 | 1 panel | — | Control |
| disgust · null · mean effect | -0.00305632 | 200 panels | — | Control |
| disgust · null · mean lower | -0.0497904 | 200 panels | — | Control |
| disgust · null · mean upper | 0.043556 | 200 panels | — | Control |

**Verdict — calibration failed.** At least one control missed its registered gate. Keep the affected comparison closed. This is a test of the method.

**Limit.** Visit-order and repeated-date randomization controls by source. Only artificial outcomes are tested.

**Withholding and release condition.** No individual observations, group identifiers or private estimates are released.

[Released table](W17-WASH-2-cal.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK17/WASH-2-cal.json)
