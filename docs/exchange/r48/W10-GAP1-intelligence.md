# W10-GAP1-intelligence · Is a yes less likely on either side of equal intelligence?

**Registered prediction.** The upper-arm slope is negative and the lower-arm slope positive. The registered margin is 0.03 in probability per partner standard deviation.

**Source and sample.** Class P. Fisman et al., Columbia keyed speed-dating study. Other raters' consensus for the partner, excluding all the decision-maker's votes, and the decision-maker's own prior rating. 542 raters, 8,263 decisions in the matched sample.

**Registered quantities.** Fit separate within-rater slopes above and below equal standing on a common partner standard-deviation scale. On the lower side a positive slope means a higher probability of yes when approaching equality from below. The registered fit includes the square of the partner's scaled standing. Resample raters 2,000 times and shuffle gaps within raters 200 times.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Slope above the rater's own standing | 0.244999 [0.0581536, 0.434095] | 542 raters | 8263 | Descriptive |
| Slope below the rater's own standing | 0.250264 [0.0752178, 0.429382] | 542 raters | 8263 | Descriptive |
| Gap below zero / dates | 6589 | 542 raters | — | Descriptive |
| Gap above zero / dates | 1508 | 542 raters | — | Descriptive |
| Gap exactly zero / dates | 166 | 542 raters | — | Descriptive |
| Partner standard deviation in original units | 0.619232 | 542 raters | — | Descriptive |
| Quadratic peak location | 109.503 [9.19643, 1234.38] | 542 raters | — | Descriptive |
| Quadratic fit / c1 | 0.230312 | 542 raters | — | Descriptive |
| Quadratic fit / c2 | -0.00105163 | 542 raters | — | Descriptive |
| Quadratic fit / peak_share | 0.7485 | 542 raters | — | Descriptive |
| falls_both_ways / positive shuffled copies | 0 | 200 shuffled copies | — | Control |
| flat / positive shuffled copies | 1 | 200 shuffled copies | — | Control |
| rises_with_gap / positive shuffled copies | 0 | 200 shuffled copies | — | Control |

**Verdict — missed.** The two-sided fall was missed, the rise across both sides was met, and the flat reading was missed. The no-effect calibration met the two-sided rule in 0/40 worlds. The planted three-point drop was detected in 34/40.

**Limit.** A four-minute date measures willingness to meet again. Belonging is outside the measurement. Arm slopes are fitted terms conditional on the partner-level curvature. Other people's assessments of the partner and the rater's self-assessment may use the rating scale differently.

**Withholding and release condition.** Both arm intervals, all three shuffle counts and the quadratic description are filed.

[Released table](W10-GAP1-intelligence.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/GAP1-intelligence.json)
