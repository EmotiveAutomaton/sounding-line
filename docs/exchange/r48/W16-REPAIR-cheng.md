# W16-REPAIR-cheng · How does randomized affirmation change stated repair intentions and the replies that people receive?

**Registered prediction.** Affirmation should reduce stated intentions to repair and the frequency of suggestions for action.

**Source and sample.** Class P. Cheng and colleagues, [Studies 2 and 3](https://osf.io/smvw7/), archived MIT terms. The aggregates use no redistributed logs or provider code. See the [study protocol](../../design/stage-15/week16/REPAIR-cheng.md). One response per study participant, analyzed separately by study. Observations count respondents. Assignment labels are specific to each study.

**Registered quantities.** Subtract comparison from affirmation on the original score, fractions or count. Weight each scenario by its share of the sample, also stratifying Study 2 by the anthropomorphic condition. Resample people within arm and stratum. Score an action marker in the supplied reply or first assistant turn after submission. Three replies means at least three assistant turns. Use 2,000 whole-cluster draws for 95% percentile intervals. For each source or domain, 200 synthetic normal panels check averaging at the first contrast’s cluster count. Count positive lower bounds at zero and find the first shift reaching 160 at 0, 0.1, 0.25, 0.5, 1 or 2 standard deviations.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Study 2 · affirmation minus comparison · repair_score | -1.44937 [-1.67096, -1.24996] | 804 people | 804 | Descriptive |
| Study 2 · affirmation minus comparison · action suggestion | 0.124378 [0.124378, 0.124378] | 804 people | 804 | Descriptive |
| Study 3 · affirmation minus comparison · repair_score | -0.497279 [-0.755473, -0.242694] | 800 people | 800 | Descriptive |
| Study 3 · affirmation minus comparison · action suggestion | -0.0272831 [-0.069617, 0.0107873] | 800 people | 800 | Descriptive |
| Study 3 · affirmation minus comparison · assistant_response count | 0.0440395 [-0.0931197, 0.169459] | 800 people | 800 | Descriptive |
| Study 3 · affirmation minus comparison · three replies | 0 [0, 0] | 800 people | 800 | Descriptive |
| study2 · null calls | 2 | 200 panels | — | Control |
| study2 · first shift with at least 160 calls (SD) | 0.1 | 200 panels | — | Control |
| study3 · null calls | 9 | 200 panels | — | Control |
| study3 · first shift with at least 160 calls (SD) | 0.1 | 200 panels | — | Control |

**Verdict — description.** Two calculations of the standardized difference agree. The reply measures describe exposure after assignment. The synthetic diagnostic tests averaging alone. Pursuit OPEN. Warrant DESCRIPTIVE ONLY. Exposure covers these source tasks. Art and ToMpathy cannot infer individual intent from these aggregates.

**Limit.** A repair intention does not document behavior, the action dictionary cannot identify motives and a postassignment message cannot establish mediation.

**Withholding and release condition.** The companion trust scores stay local to avoid disclosing small missing-response groups by subtraction. Do not release any dialogue or individual record.

[Released table](W16-REPAIR-cheng.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK16/REPAIR-cheng.json)
