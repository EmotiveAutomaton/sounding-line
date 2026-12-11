# W11-MNP2-tus · Does company’s association with episode meaning grow across thirds of the activity score?

**Registered prediction.** Compare rank associations in high and low activity-score thirds. The product margin is 0.10 and the sum-equivalence margin is 0.15.

**Source and sample.** Class P. American Time Use Survey Well-Being Module. This reuses the TUS1 respondents and activity/company scores. The supplied literature review cites Lubinski and Humphreys (1990) on curvature and interactions. 41,295 respondents supplied one seeded episode each. 41,214 contributed to the fit and 81 lacked complete scores.

**Registered quantities.** Train activity and company scores on other respondents. Use the meaning rating from one seeded episode per person, nine raw and rank-normal cell means, three Kendall correlations, 2,000 respondent bootstraps and 200 shuffles.

Kendall tau contrast, high minus low: 0.129719 [0.111945, 0.148962] (41214 people).

<details><summary>All 43 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Kendall tau contrast, high minus low | 0.129719 [0.111945, 0.148962] | 41214 people | — | Descriptive |
| Activity-score third 1 / tau | 0.0456814 [0.0301074, 0.0564542] | 13738 people | — | Descriptive |
| Activity-score third 1 / share at highest meaning rating | 0.345975 [0.337893, 0.353618] | 13738 people | — | Descriptive |
| Activity-score third 1 / raw lift | 0.329002 [0.227981, 0.384761] | 13738 people | — | Descriptive |
| Activity-score third 1 / rn lift | 0.139825 [0.096553, 0.164184] | 13738 people | — | Descriptive |
| Activity-score third 1, company-score third 1 / mean meaning | 3.89201 [3.85007, 3.94655] | 6880 people | — | Descriptive |
| Activity-score third 1, company-score third 1 / rank-normal mean | -0.199849 [-0.215122, -0.17775] | 6880 people | — | Descriptive |
| Activity-score third 1, company-score third 2 / mean meaning | 3.91181 [3.83079, 3.97648] | 3107 people | — | Descriptive |
| Activity-score third 1, company-score third 2 / rank-normal mean | -0.198251 [-0.233074, -0.174185] | 3107 people | — | Descriptive |
| Activity-score third 1, company-score third 3 / mean meaning | 4.22101 [4.14465, 4.27158] | 3751 people | — | Descriptive |
| Activity-score third 1, company-score third 3 / rank-normal mean | -0.0600243 [-0.0923109, -0.0383404] | 3751 people | — | Descriptive |
| Activity-score third 2 / tau | 0.0678443 [0.0578719, 0.0853637] | 13738 people | — | Descriptive |
| Activity-score third 2 / share at highest meaning rating | 0.377857 [0.370649, 0.386375] | 13738 people | — | Descriptive |
| Activity-score third 2 / raw lift | 0.403066 [0.320616, 0.498681] | 13738 people | — | Descriptive |
| Activity-score third 2 / rn lift | 0.169067 [0.132843, 0.212107] | 13738 people | — | Descriptive |
| Activity-score third 2, company-score third 1 / mean meaning | 3.99037 [3.92776, 4.05232] | 3945 people | — | Descriptive |
| Activity-score third 2, company-score third 1 / rank-normal mean | -0.155692 [-0.18196, -0.129061] | 3945 people | — | Descriptive |
| Activity-score third 2, company-score third 2 / mean meaning | 4.09574 [4.04417, 4.14188] | 6016 people | — | Descriptive |
| Activity-score third 2, company-score third 2 / rank-normal mean | -0.111874 [-0.132468, -0.0928951] | 6016 people | — | Descriptive |
| Activity-score third 2, company-score third 3 / mean meaning | 4.39343 [4.34244, 4.4588] | 3777 people | — | Descriptive |
| Activity-score third 2, company-score third 3 / rank-normal mean | 0.0133751 [-0.00898687, 0.0420278] | 3777 people | — | Descriptive |
| Activity-score third 3 / tau | 0.175401 [0.161547, 0.18636] | 13738 people | — | Descriptive |
| Activity-score third 3 / share at highest meaning rating | 0.47758 [0.46848, 0.485369] | 13738 people | — | Descriptive |
| Activity-score third 3 / raw lift | 0.839889 [0.764264, 0.92237] | 13738 people | — | Descriptive |
| Activity-score third 3 / rn lift | 0.384888 [0.348868, 0.420203] | 13738 people | — | Descriptive |
| Activity-score third 3, company-score third 1 / mean meaning | 4.14658 [4.07442, 4.21726] | 2913 people | — | Descriptive |
| Activity-score third 3, company-score third 1 / rank-normal mean | -0.0928682 [-0.121392, -0.0621426] | 2913 people | — | Descriptive |
| Activity-score third 3, company-score third 2 / mean meaning | 4.51896 [4.46843, 4.56765] | 4615 people | — | Descriptive |
| Activity-score third 3, company-score third 2 / rank-normal mean | 0.0595421 [0.037379, 0.079781] | 4615 people | — | Descriptive |
| Activity-score third 3, company-score third 3 / mean meaning | 4.98647 [4.95048, 5.02779] | 6210 people | — | Descriptive |
| Activity-score third 3, company-score third 3 / rank-normal mean | 0.29202 [0.275617, 0.309821] | 6210 people | — | Descriptive |
| raw / lift contrast | 0.510887 [0.419197, 0.641743] | 41214 people | — | Descriptive |
| rn / lift contrast | 0.245063 [0.202373, 0.300965] | 41214 people | — | Descriptive |
| against / margin | 0.1 | 41214 people | — | Control |
| against / shuffle passes | 10 | 41214 people | 200 | Control |
| product_like / margin | 0.1 | 41214 people | — | Control |
| product_like / shuffle passes | 0 | 41214 people | 200 | Control |
| sum_like / margin | 0.15 | 41214 people | — | Control |
| sum_like / shuffle passes | 200 | 41214 people | 200 | Control |
| raw_lift_against / margin | 0 | 41214 people | — | Control |
| raw_lift_against / shuffle passes | 9 | 41214 people | 200 | Control |
| raw_lift_larger_high / margin | 0 | 41214 people | — | Control |
| raw_lift_larger_high / shuffle passes | 6 | 41214 people | 200 | Control |

</details>

**Verdict — descriptive rank increase; equivalence void on shuffles.** The rank contrast meets both numerical bands. The product criterion had 0/200 shuffled passes, but the half-product in HALF_CEIL recovered less than half its known effects. The equivalence criterion passed 200/200 shuffles. The operator treats those as informative for equivalence. Under the sheet’s common shuffle rule that reading is void. The two overlapping bands do not distinguish an additive from a multiplicative process in these data.

**Limit.** Activity family and company are proxies. One episode cannot establish a mechanism of personal purpose, and these respondents already contributed to TUS1.

**Withholding and release condition.** The released table contains group summaries. The dated record preserves the operator output, including unavailable estimates.

[Released table](W11-MNP2-tus.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/MNP2-tus.json)
