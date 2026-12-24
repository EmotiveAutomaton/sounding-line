# W17-WASH-1-cal · Can arm assignment and pupil drift imitate an uncertainty reset?

**Registered prediction.** At most ten calls per 200 null panels. At most eighteen across both nulls. Recovery must be nondecreasing with dose.

**Source and sample.** Class P. Constructed data under the registered worlds. No human outcome enters the test. Each row names a control or dose. Calls count panels that meet the detection rule.

**Registered quantities.** Preserve parallel arm sizes, lapse and compressed confidence. In a separate control remove two prior baseline measurements and smooth response time terms. Check arm and pupil effects separately and require agreement for the combined direction.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| arm · null · calls | 1 | 200 panels | — | Control |
| arm · null · first panel CPU seconds | 0.078125 | 1 panel | — | Control |
| arm · null · mean arm | -0.0364982 | 200 panels | — | Control |
| arm · null · mean joint | -0.178413 | 200 panels | — | Control |
| arm · null · mean pupil | -0.000406127 | 200 panels | — | Control |
| pupil · null · calls | 11 | 200 panels | — | Control |
| pupil · null · first panel CPU seconds | 0.078125 | 1 panel | — | Control |
| pupil · null · mean arm | -0.00559309 | 200 panels | — | Control |
| pupil · null · mean joint | 0.0664857 | 200 panels | — | Control |
| pupil · null · mean pupil | 0.00070648 | 200 panels | — | Control |
| small · plant 0.15 · calls | 197 | 200 panels | — | Control |
| small · plant 0.15 · first panel CPU seconds | 0.078125 | 1 panel | — | Control |
| small · plant 0.15 · mean arm | 0.405574 | 200 panels | — | Control |
| small · plant 0.15 · mean joint | 5.67352 | 200 panels | — | Control |
| small · plant 0.15 · mean pupil | 0.0334766 | 200 panels | — | Control |
| medium · plant 0.3 · calls | 200 | 200 panels | — | Control |
| medium · plant 0.3 · first panel CPU seconds | 0.09375 | 1 panel | — | Control |
| medium · plant 0.3 · mean arm | 0.75974 | 200 panels | — | Control |
| medium · plant 0.3 · mean joint | 11.2445 | 200 panels | — | Control |
| medium · plant 0.3 · mean pupil | 0.066291 | 200 panels | — | Control |
| large · plant 0.45 · calls | 200 | 200 panels | — | Control |
| large · plant 0.45 · first panel CPU seconds | 0.078125 | 1 panel | — | Control |
| large · plant 0.45 · mean arm | 0.990509 | 200 panels | — | Control |
| large · plant 0.45 · mean joint | 16.7852 | 200 panels | — | Control |
| large · plant 0.45 · mean pupil | 0.0989782 | 200 panels | — | Control |

**Verdict — calibration failed.** At least one control missed its registered gate. Keep the affected comparison closed. This is a test of the method.

**Limit.** Parallel arm assignment, confidence compression and drift in feedback-locked pupil signals. Only artificial outcomes are tested.

**Withholding and release condition.** No individual observations, group identifiers or private estimates are released.

[Released table](W17-WASH-1-cal.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK17/WASH-1-cal.json)
