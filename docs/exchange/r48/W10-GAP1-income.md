# W10-GAP1-income · Is a yes less likely on either side of equal neighbourhood income?

**Registered prediction.** The upper-arm slope is negative and the lower-arm slope positive. The registered margin is 0.03 in probability per partner standard deviation.

**Source and sample.** Class P. Fisman et al., Columbia keyed speed-dating study. Home-neighbourhood income for each member of the pair. 281 raters, 2,178 decisions in the matched sample.

**Registered quantities.** Fit separate within-rater slopes above and below equal standing on a common partner standard-deviation scale. On the lower side a positive slope means a higher probability of yes when approaching equality from below. The registered fit includes the square of the partner's scaled standing. Resample raters 2,000 times and shuffle gaps within raters 200 times.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Slope above the rater's own standing | 0.00738422 [-0.108236, 0.118349] | 281 raters | 2178 | Descriptive |
| Slope below the rater's own standing | 0.00467814 [-0.0817742, 0.0892689] | 281 raters | 2178 | Descriptive |
| Gap below zero / dates | 1089 | 281 raters | — | Descriptive |
| Gap above zero / dates | 1089 | 281 raters | — | Descriptive |
| Gap exactly zero / dates | 0 | 281 raters | — | Descriptive |
| Partner standard deviation in original units | 17205.4 | 281 raters | — | Descriptive |
| Quadratic peak location | -1.68487 [-24.4114, 22.7624] | 281 raters | — | Descriptive |
| Quadratic fit / c1 | -0.014451 | 281 raters | — | Descriptive |
| Quadratic fit / c2 | -0.00428845 | 281 raters | — | Descriptive |
| Quadratic fit / peak_share | 0.811 | 281 raters | — | Descriptive |
| falls_both_ways / positive shuffled copies | 0 | 200 shuffled copies | — | Control |
| flat / positive shuffled copies | 0 | 200 shuffled copies | — | Control |
| rises_with_gap / positive shuffled copies | 0 | 200 shuffled copies | — | Control |

**Verdict — undecided.** The two-sided fall was undecided, the rise across both sides was undecided, and the flat reading was undecided. The no-effect calibration met the two-sided rule in 0/40 worlds. The planted three-point drop was detected in 3/40.

**Limit.** A four-minute date measures willingness to meet again. Belonging is outside the measurement. Arm slopes are fitted terms conditional on the partner-level curvature. Limited sensitivity at the margin. Income represents the home neighbourhood, and matching required figures for both people.

**Withholding and release condition.** Both arm intervals, all three shuffle counts and the quadratic description are filed.

[Released table](W10-GAP1-income.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/GAP1-income.json)
