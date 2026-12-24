# W17-PERSON-1-cal · Can aspect effects survive halo adjustment and floor censoring?

**Registered prediction.** Allow at most 12 false calls per 200 domain-only panels, 10 per 200 halo panels and 20 across both. Require at least 165 recoveries per 200 panels at 0.22 SD on both transfer and diary. The implementation also checks the joint series. Recovery must be nondecreasing with dose.

**Source and sample.** Class P. Constructed data under the registered worlds. No human outcome enters the test. Each row names a control or dose. Calls count panels that meet the detection rule.

**Registered quantities.** Clip endpoint proportions before logit conversion, remove a training-only factor and compare two-block prediction on held respondents and original cohort boundaries. Integrate new-person effects over a random intercept with estimated log standard deviation. Each panel has 706 synthetic survey respondents and 1,645 synthetic diarists with 61,957 prompts. Require at least 0.005 nats and a positive lower bound from 2,000 whole-person draws. The joint control equally weights survey cross-validation and diary. Transfer is checked separately.

transfer · 0.22 SD recoveries: 40 (200 panels).

<details><summary>All 48 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| transfer · 0.22 SD recoveries | 40 | 200 panels | — | Control |
| diary · 0.22 SD recoveries | 0 | 200 panels | — | Control |
| joint · 0.22 SD recoveries | 8 | 200 panels | — | Control |
| domains · null · calls | 0 | 200 panels | — | Control |
| domains · null · first panel CPU seconds | 23.0938 | 1 panel | — | Control |
| domains · null · mean diary | -8.21035e-06 | 200 panels | — | Control |
| domains · null · mean diary call | 0 | 200 panels | — | Control |
| domains · null · mean intercept sd | 0.549442 | 200 panels | — | Control |
| domains · null · mean person | -0.00659173 | 200 panels | — | Control |
| domains · null · mean transfer | -0.0064486 | 200 panels | — | Control |
| domains · null · mean transfer call | 0 | 200 panels | — | Control |
| domains · null · mean without halo | -0.0182292 | 200 panels | — | Control |
| halo · null · calls | 0 | 200 panels | — | Control |
| halo · null · first panel CPU seconds | 19.75 | 1 panel | — | Control |
| halo · null · mean diary | -6.188e-06 | 200 panels | — | Control |
| halo · null · mean diary call | 0 | 200 panels | — | Control |
| halo · null · mean intercept sd | 0.643906 | 200 panels | — | Control |
| halo · null · mean person | -0.000325669 | 200 panels | — | Control |
| halo · null · mean transfer | -0.000362859 | 200 panels | — | Control |
| halo · null · mean transfer call | 0.005 | 200 panels | — | Control |
| halo · null · mean without halo | -0.00747717 | 200 panels | — | Control |
| small · plant 0.12 · calls | 0 | 200 panels | — | Control |
| small · plant 0.12 · first panel CPU seconds | 17.2812 | 1 panel | — | Control |
| small · plant 0.12 · mean diary | 0.000576737 | 200 panels | — | Control |
| small · plant 0.12 · mean diary call | 0 | 200 panels | — | Control |
| small · plant 0.12 · mean intercept sd | 0.617649 | 200 panels | — | Control |
| small · plant 0.12 · mean person | 0.000244472 | 200 panels | — | Control |
| small · plant 0.12 · mean transfer | -0.000117972 | 200 panels | — | Control |
| small · plant 0.12 · mean transfer call | 0.005 | 200 panels | — | Control |
| small · plant 0.12 · mean without halo | -0.00562531 | 200 panels | — | Control |
| medium · plant 0.22 · calls | 8 | 200 panels | — | Control |
| medium · plant 0.22 · first panel CPU seconds | 18.0312 | 1 panel | — | Control |
| medium · plant 0.22 · mean diary | 0.00213833 | 200 panels | — | Control |
| medium · plant 0.22 · mean diary call | 0 | 200 panels | — | Control |
| medium · plant 0.22 · mean intercept sd | 0.600237 | 200 panels | — | Control |
| medium · plant 0.22 · mean person | 0.00416847 | 200 panels | — | Control |
| medium · plant 0.22 · mean transfer | 0.00295231 | 200 panels | — | Control |
| medium · plant 0.22 · mean transfer call | 0.2 | 200 panels | — | Control |
| medium · plant 0.22 · mean without halo | -0.00113363 | 200 panels | — | Control |
| large · plant 0.35 · calls | 198 | 200 panels | — | Control |
| large · plant 0.35 · first panel CPU seconds | 21.4531 | 1 panel | — | Control |
| large · plant 0.35 · mean diary | 0.0054145 | 200 panels | — | Control |
| large · plant 0.35 · mean diary call | 0.84 | 200 panels | — | Control |
| large · plant 0.35 · mean intercept sd | 0.585048 | 200 panels | — | Control |
| large · plant 0.35 · mean person | 0.0138472 | 200 panels | — | Control |
| large · plant 0.35 · mean transfer | 0.011364 | 200 panels | — | Control |
| large · plant 0.35 · mean transfer call | 0.9 | 200 panels | — | Control |
| large · plant 0.35 · mean without halo | 0.0106141 | 200 panels | — | Control |

</details>

**Verdict — calibration failed.** At 0.22 SD the method recovered 40 of 200 planted splits on transfer, 0 on diary and 8 on the joint check. All three passed the false-call limits and dose ordering, but missed recovery. Independent recounts agree. Keep the protected human comparison closed and retain its Holm position.

**Limit.** Constructed noisy aspect and diary panels. The two instruments must qualify separately. A simulated effect cannot establish a human trait mechanism.

**Withholding and release condition.** No individual observations, group identifiers or private estimates are released.

[Released table](W17-PERSON-1-cal.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK17/PERSON-1-cal.json)
