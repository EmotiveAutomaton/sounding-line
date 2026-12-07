# W10-SEN2-TUS1-any-company · Does company add more meaning in higher-scoring activities when all companions count alike?

**Registered prediction.** Require both a positive interaction and a smaller company lift in low-scoring activities. The interaction margin is 0.016.

**Source and sample.** Class P. US Bureau of Labor Statistics, American Time Use Survey Well-Being Modules and Basic Activity and Who files, 2010, 2012, 2013 and 2021. US government public-domain data. 40,949 people and 121,061 episodes in the joint fit. Company was missing or conflicting in 238 episodes.

**Registered quantities.** Compare any company with being alone. Learn activity and company scores on other respondents, fit within respondent, and use 2,000 respondent resamples and 200 shuffles. File both halves beside the joint fit.

joint / activity by company interaction: 0.00476038 [-0.00103765, 0.0104317] (40949 people).

<details><summary>All 34 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| joint / activity by company interaction | 0.00476038 [-0.00103765, 0.0104317] | 40949 people | 121061 | Descriptive |
| joint / interaction with squared terms | 0.0050593 [-0.000876821, 0.0112678] | 40949 people | 121061 | Descriptive |
| joint / interaction on within-person ranks | 0.00233197 [0.000359803, 0.00425508] | 40949 people | 121061 | Descriptive |
| joint / interaction for a top-third rating | 0.00658076 [0.0037802, 0.00939856] | 40949 people | 121061 | Descriptive |
| joint / held-out gain over the sum | 7.75979e-06 [-7.67679e-05, 9.75071e-05] | 40949 people | 121061 | Descriptive |
| joint / lift_low | 0.0759848 [0.0657899, 0.0862349] | 40949 people | 121061 | Descriptive |
| joint / lift_high | 0.176768 [0.163241, 0.191179] | 40949 people | 121061 | Descriptive |
| joint / ratio | 0.429857 [0.362936, 0.502395] | 40949 people | 121061 | Descriptive |
| joint / aH_bH | 0.179168 [0.170775, 0.187303] | 40949 people | 121061 | Descriptive |
| joint / aH_bL | 0.00240042 [-0.00836605, 0.0129535] | 40949 people | 121061 | Descriptive |
| joint / aL_bH | -0.0318892 [-0.0387729, -0.0252356] | 40949 people | 121061 | Descriptive |
| joint / aL_bL | -0.107874 [-0.113738, -0.10203] | 40949 people | 121061 | Descriptive |
| joint / interaction / shuffled passes | 0 | 40949 people | 200 | Control |
| joint / low-to-high lift ratio / shuffled passes | 1 | 40949 people | 200 | Control |
| joint / lift in low-scoring activities / shuffled passes | 6 | 40949 people | 200 | Control |
| half0 / activity by company interaction | 0.0149857 [0.006519, 0.0228869] | 20466 people | 60513 | Descriptive |
| half0 / interaction on within-person ranks | 0.0053387 [0.00263598, 0.00806439] | 20466 people | 60513 | Descriptive |
| half0 / interaction for a top-third rating | 0.00900291 [0.00488471, 0.0129427] | 20466 people | 60513 | Descriptive |
| half0 / held-out gain over the sum | 0.000230608 [-0.000149661, 0.000610306] | 20466 people | 60513 | Descriptive |
| half0 / aH_bL | -0.0123179 [-0.0278611, 0.00272766] | 20466 people | 60513 | Descriptive |
| half0 / aL_bL | -0.0863414 [-0.0923984, -0.0806074] | 20466 people | 60513 | Descriptive |
| half0 / interaction / shuffled passes | 0 | 20466 people | 200 | Control |
| half0 / low-to-high lift ratio / shuffled passes | 0 | 20466 people | 200 | Control |
| half0 / lift in low-scoring activities / shuffled passes | 0 | 20466 people | 200 | Control |
| half1 / activity by company interaction | -0.00693733 [-0.0152581, 0.00142844] | 20483 people | 60548 | Descriptive |
| half1 / interaction on within-person ranks | -0.00109144 [-0.00380256, 0.00157862] | 20483 people | 60548 | Descriptive |
| half1 / interaction for a top-third rating | 0.00383296 [-0.000151793, 0.00775161] | 20483 people | 60548 | Descriptive |
| half1 / held-out gain over the sum | -4.41485e-05 [-0.000252502, 0.000149823] | 20483 people | 60548 | Descriptive |
| half1 / aH_bL | 0.0168697 [-8.3856e-05, 0.0335693] | 20483 people | 60548 | Descriptive |
| half1 / aL_bL | -0.0929775 [-0.0990547, -0.0869094] | 20483 people | 60548 | Descriptive |
| half1 / interaction / shuffled passes | 4 | 20483 people | 200 | Control |
| half1 / low-to-high lift ratio / shuffled passes | 0 | 20483 people | 200 | Control |
| half1 / lift in low-scoring activities / shuffled passes | 0 | 20483 people | 200 | Control |
| Mean of two half interactions | 0.00402418 | 40949 people | 121061 | Descriptive |

</details>

**Verdict — missed.** joint — interaction missed (interaction interval below m = 0.016), low-to-high lift ratio met (ratio interval below 1), lift in low-scoring activities met (lift_low interval above zero). half0 — interaction met (interaction, rank and curved intervals above zero), low-to-high lift ratio void (lift_high interval includes zero), lift in low-scoring activities void (no interval). half1 — interaction missed (interaction interval below m = 0.016), low-to-high lift ratio void (lift_high interval includes zero), lift in low-scoring activities void (no interval).

**Limit.** Company is a proxy for passing something on, and activity family is a proxy for competence. Respondents usually rated three episodes. Scale curvature can change an interaction. Early activity selection was imperfect and 2021 covered March to December. Findings describe the unweighted sample.

**Withholding and release condition.** The numerical table contains the joint and half-sample fits. Undefined ratios are omitted.

[Released table](W10-SEN2-TUS1-any-company.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/SEN2-TUS1-any-company.json)
