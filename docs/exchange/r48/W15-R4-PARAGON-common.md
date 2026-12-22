# W15-R4-PARAGON-common · Does an independent implementation recover the Week 14 PARAGON-common comparison?

**Registered prediction.** Independent reconstruction must preserve the denominator, sign and three-place estimates.

**Source and sample.** Class P. [Registered design](../../design/stage-15/week15/SHEET_2026-12-21_B.md). OpenESM common item panels.

**Registered quantities.** Fit person-weighted smoothing tables on 0057 before opening 0056. Use five held-person folds for target adjustment and resample people.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Quantities differing at registered precision | 0 |  quantities | — | Control |
| 0057 retained people | 1429 |  people | — | Control |
| 0057 retained reports | 37997 |  reports | — | Control |
| 0057 other interactions | 1876 |  reports | — | Control |
| 0056 retained people | 296 |  people | — | Control |
| 0056 retained reports | 17969 |  reports | — | Control |
| 0056 other interactions | 65 |  reports | — | Control |
| 0057 local context gain | 0.0449565 [0.0409022, 0.0495714] | 1429 nats per item | — | Control |
| 0056 local context gain | 0.0286087 [0.0245266, 0.0338343] | 296 nats per item | — | Control |
| Frozen context gain | 0.0423426 [0.0352886, 0.0502378] | 296 nats per item | — | Control |
| Recalibration gain | 0.0127673 [0.00815227, 0.0173352] | 296 nats per item | — | Control |
| Local advantage over frozen | 0.00103585 [-0.00361075, 0.00559152] | 296 nats per item | — | Control |

**Verdict — description.** The reconstruction agreed on the checked quantities. Pursuit OPENED. Warrant DESCRIPTIVE ONLY.

**Limit.** Support, signs and rounded interval estimates agree.  This is a technical check on a reused source.

**Withholding and release condition.** Only aggregates across the eligible contributors are released. Source records, text, grouping keys and fitted weights stay local.

[Released table](W15-R4-PARAGON-common.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK15/R4-PARAGON-common.json)
