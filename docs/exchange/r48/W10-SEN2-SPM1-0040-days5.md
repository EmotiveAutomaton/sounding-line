# W10-SEN2-SPM1-0040-days5 · Does personal history predict the next diary stretch better than strangers and the dated community?

**Registered prediction.** Require both the matched-stranger and same-date community comparisons. Apply the independently calibrated margins.

**Source and sample.** Class P. The openESM 0040 diary and its dictionary, original release. 205 eligible people with 34753 complete days; 34744 days had another participant for drift adjustment.

**Registered quantities.** Average daily observations, standardize each item within person, subtract each day's mean across items and compare 5-observation stretches using the supplied operator. Drift subtracts the mean of other people observed on the same calendar date. The original operator resamples whole people and shuffles histories.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| own_minus_stranger | -0.088968 [-0.0950693, -0.0835468] | 205 people | 6450 | Descriptive |
| own_minus_stranger / shuffled copies passing | 10 | 205 people | 200 | Control |
| own_minus_community | -0.14233 [-0.156753, -0.12844] | 205 people | 6450 | Descriptive |
| own_minus_community / shuffled copies passing | 0 | 205 people | 200 | Control |
| Drift growth, descriptive | 0.154128 [-0.108133, 0.434222] | 205 people | — | Descriptive |

**Verdict — missed against dated community.** own beats stranger: missed. own beats community: missed. drifts: missed (descriptive). returns to own: met (descriptive).

**Limit.** A few rated items stand in for needs. A consistent response style can produce a person's usual mix. Scaling over each person's full record centers every item at zero and uses the target days in that scaling. These comparisons concern fluctuations. They cannot recover stable differences in average item levels. The simulations used the eligible roster dimensions but did not apply that centering to their planted levels.

**Withholding and release condition.** Only aggregate study and simulation figures are reported. Personal set points in well-being are previously described.

[Released table](W10-SEN2-SPM1-0040-days5.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/SEN2-SPM1-0040-days5.json)
