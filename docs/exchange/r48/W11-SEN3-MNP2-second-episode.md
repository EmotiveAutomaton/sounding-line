# W11-SEN3-MNP2-second-episode · Does the activity-by-company contrast recur on a different episode?

**Registered prediction.** Repeat the primary rank comparison and equivalence check at their original margins.

**Source and sample.** Class P. American Time Use Survey Well-Being Module, four releases used by TUS1. The respondents and the activity and company scores come from the primary MNP2-tus study. Rothrauff and Cooney (2008) studied generativity and well-being in MIDUS. The Round 42 review found that their model combined well-being indicators into one factor. It provides no mastery-by-generativity estimate for purpose. 40,898 respondents contributed one episode each. Of 41,295 primary respondents, 321 had no second eligible episode and 76 selected episodes lacked complete scores.

**Registered quantities.** Draw among each respondent’s remaining episodes using a separate seeded hash of the respondent key. Train both scores on the other respondents. Retain the seven-point response, nine cells, 2,000 person bootstraps and 200 shuffles.

Kendall tau contrast, high minus low: 0.116809 [0.101834, 0.139245] (40898 people).

<details><summary>All 45 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Respondents with a second eligible episode | 40974 | 41295 people | — | Support |
| Respondents with only one eligible episode | 321 | 41295 people | — | Support |
| Kendall tau contrast, high minus low | 0.116809 [0.101834, 0.139245] | 40898 people | — | Descriptive |
| Activity-score third 1 / tau | 0.0447343 [0.0296713, 0.0561875] | 13633 people | — | Descriptive |
| Activity-score third 1 / share at highest meaning rating | 0.337783 [0.329935, 0.346512] | 13633 people | — | Descriptive |
| Activity-score third 1 / raw lift | 0.345481 [0.253752, 0.407681] | 13633 people | — | Descriptive |
| Activity-score third 1 / rn lift | 0.148705 [0.109203, 0.175279] | 13633 people | — | Descriptive |
| Activity-score third 1, company-score third 1 / mean meaning | 3.87873 [3.83268, 3.93111] | 6910 people | — | Descriptive |
| Activity-score third 1, company-score third 1 / rank-normal mean | -0.201029 [-0.219329, -0.181007] | 6910 people | — | Descriptive |
| Activity-score third 1, company-score third 2 / mean meaning | 3.86898 [3.79697, 3.94122] | 3030 people | — | Descriptive |
| Activity-score third 1, company-score third 2 / rank-normal mean | -0.21298 [-0.240863, -0.180975] | 3030 people | — | Descriptive |
| Activity-score third 1, company-score third 3 / mean meaning | 4.22421 [4.15144, 4.27287] | 3693 people | — | Descriptive |
| Activity-score third 1, company-score third 3 / rank-normal mean | -0.0523244 [-0.0834641, -0.0327225] | 3693 people | — | Descriptive |
| Activity-score third 2 / tau | 0.0812748 [0.0708599, 0.0964211] | 13633 people | — | Descriptive |
| Activity-score third 2 / share at highest meaning rating | 0.377466 [0.370938, 0.387075] | 13633 people | — | Descriptive |
| Activity-score third 2 / raw lift | 0.423848 [0.374521, 0.544901] | 13633 people | — | Descriptive |
| Activity-score third 2 / rn lift | 0.186265 [0.164332, 0.239267] | 13633 people | — | Descriptive |
| Activity-score third 2, company-score third 1 / mean meaning | 4.01462 [3.92378, 4.05335] | 3830 people | — | Descriptive |
| Activity-score third 2, company-score third 1 / rank-normal mean | -0.143215 [-0.179958, -0.127158] | 3830 people | — | Descriptive |
| Activity-score third 2, company-score third 2 / mean meaning | 4.08442 [4.06431, 4.16234] | 6065 people | — | Descriptive |
| Activity-score third 2, company-score third 2 / rank-normal mean | -0.11054 [-0.119519, -0.0800543] | 6065 people | — | Descriptive |
| Activity-score third 2, company-score third 3 / mean meaning | 4.43847 [4.3923, 4.51018] | 3738 people | — | Descriptive |
| Activity-score third 2, company-score third 3 / rank-normal mean | 0.0430507 [0.0244667, 0.0747368] | 3738 people | — | Descriptive |
| Activity-score third 3 / tau | 0.161544 [0.150145, 0.176256] | 13632 people | — | Descriptive |
| Activity-score third 3 / share at highest meaning rating | 0.466403 [0.456206, 0.473298] | 13632 people | — | Descriptive |
| Activity-score third 3 / raw lift | 0.795544 [0.735403, 0.902968] | 13632 people | — | Descriptive |
| Activity-score third 3 / rn lift | 0.358282 [0.330199, 0.405914] | 13632 people | — | Descriptive |
| Activity-score third 3, company-score third 1 / mean meaning | 4.1514 [4.05473, 4.19862] | 2893 people | — | Descriptive |
| Activity-score third 3, company-score third 1 / rank-normal mean | -0.0806173 [-0.123245, -0.0611841] | 2893 people | — | Descriptive |
| Activity-score third 3, company-score third 2 / mean meaning | 4.46739 [4.41611, 4.51706] | 4538 people | — | Descriptive |
| Activity-score third 3, company-score third 2 / rank-normal mean | 0.0454863 [0.0241977, 0.0668205] | 4538 people | — | Descriptive |
| Activity-score third 3, company-score third 3 / mean meaning | 4.94694 [4.90281, 4.98074] | 6201 people | — | Descriptive |
| Activity-score third 3, company-score third 3 / rank-normal mean | 0.277664 [0.257037, 0.291837] | 6201 people | — | Descriptive |
| raw / lift contrast | 0.450063 [0.375259, 0.599416] | 40898 people | — | Descriptive |
| rn / lift contrast | 0.209577 [0.174787, 0.274488] | 40898 people | — | Descriptive |
| against / margin | 0.1 | 40898 people | — | Control |
| against / shuffle passes | 10 | 40898 people | 200 | Control |
| product_like / margin | 0.1 | 40898 people | — | Control |
| product_like / shuffle passes | 0 | 40898 people | 200 | Control |
| sum_like / margin | 0.15 | 40898 people | — | Control |
| sum_like / shuffle passes | 200 | 40898 people | 200 | Control |
| raw_lift_against / margin | 0 | 40898 people | — | Control |
| raw_lift_against / shuffle passes | 9 | 40898 people | 200 | Control |
| raw_lift_larger_high / margin | 0 | 40898 people | — | Control |
| raw_lift_larger_high / shuffle passes | 1 | 40898 people | 200 | Control |

</details>

**Verdict — Product comparison descriptive, equivalence comparison void.** The product comparison was met by its operator and descriptive after controls. 0 of 200 empirical shuffles passed. The primary calibration’s highest null pass rate was 0.0% and lowest planted recovery was 0.0%. The equivalence comparison was met by its operator and void after controls. 200 of 200 empirical shuffles passed. The primary calibration’s highest null pass rate was 0.0% and lowest planted recovery was 100.0%.

**Limit.** The calibration used the primary episode distribution. The second draw reuses respondents, and activity and company are proxies for mastery and generativity.

**Withholding and release condition.** The released table contains group summaries. The dated record preserves the operator output, including unavailable estimates.

[Released table](W11-SEN3-MNP2-second-episode.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/SEN3-MNP2-second-episode.json)
