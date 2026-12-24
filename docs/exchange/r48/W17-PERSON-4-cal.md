# W17-PERSON-4-cal · Can hazard differences mimic changes after a life shock?

**Registered prediction.** At most ten calls per 200 null panels. Recovery must be nondecreasing with dose.

**Source and sample.** Class P. Constructed data under the registered worlds. No human outcome enters the test. Each row names a control or dose. Calls count panels that meet the detection rule.

**Registered quantities.** Account for the shared baseline measurement error when predicting change. Preserve three waves and resample whole families.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| baseline · null · calls | 1 | 200 panels | — | Control |
| baseline · null · first panel CPU seconds | 0.0625 | 1 panel | — | Control |
| baseline · null · mean effect | -0.00191713 | 200 panels | — | Control |
| baseline · null · mean lower | -0.0621062 | 200 panels | — | Control |
| baseline · null · mean upper | 0.0580029 | 200 panels | — | Control |
| small · plant 0.12 · calls | 192 | 200 panels | — | Control |
| small · plant 0.12 · first panel CPU seconds | 0.046875 | 1 panel | — | Control |
| small · plant 0.12 · mean effect | 0.120341 | 200 panels | — | Control |
| small · plant 0.12 · mean lower | 0.0602447 | 200 panels | — | Control |
| small · plant 0.12 · mean upper | 0.180676 | 200 panels | — | Control |
| medium · plant 0.22 · calls | 200 | 200 panels | — | Control |
| medium · plant 0.22 · first panel CPU seconds | 0.0625 | 1 panel | — | Control |
| medium · plant 0.22 · mean effect | 0.219403 | 200 panels | — | Control |
| medium · plant 0.22 · mean lower | 0.159139 | 200 panels | — | Control |
| medium · plant 0.22 · mean upper | 0.279743 | 200 panels | — | Control |
| large · plant 0.35 · calls | 200 | 200 panels | — | Control |
| large · plant 0.35 · first panel CPU seconds | 0.078125 | 1 panel | — | Control |
| large · plant 0.35 · mean effect | 0.349079 | 200 panels | — | Control |
| large · plant 0.35 · mean lower | 0.288373 | 200 panels | — | Control |
| large · plant 0.35 · mean upper | 0.409697 | 200 panels | — | Control |

**Verdict — calibration passed.** All registered gates passed. The study remains subject to source and independent checks.

**Limit.** Three-wave latent change under baseline-dependent exposure and family sampling. Only artificial outcomes are tested.

**Withholding and release condition.** No individual observations, group identifiers or private estimates are released.

[Released table](W17-PERSON-4-cal.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK17/PERSON-4-cal.json)
