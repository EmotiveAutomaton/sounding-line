# W10-GEN1-nested · Do slope terms improve held-out happiness predictions on the phone game?

**Registered prediction.** Adding slope terms improves held-out skill by at least 0.002, with a positive interval, across the three registered bases.

**Source and sample.** Class P. The original Rutledge phone-game release, using the SET4 roster and its fixed development rate. Repeat players with observed ratings in both chronological parity halves. Counts are reported for each fit.

**Registered quantities.** Whole-player intervals use 2,000 draws. Each of 200 controls permutes the added columns together within the eligible trials of the same play. A comparison passing more than 20 shuffles is void.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| all / standard_plus_both over standard | 0.0131232 [0.0120253, 0.0142017] | 14808 people | 579320 | Descriptive |
| all / standard_plus_both over standard / shuffles passing | 0 | 14808 people | 200 | Control |
| all / standard_plus_both over standard_plus_slope | 0.00911192 [0.00836514, 0.00984275] | 14808 people | 579320 | Descriptive |
| all / standard_plus_slope over standard | 0.00401132 [0.00360921, 0.00440608] | 14808 people | 579320 | Descriptive |
| all / standard_plus_slope over standard / shuffles passing | 0 | 14808 people | 200 | Control |

**Verdict — fixed-rate comparison filed.** all standard_plus_both over standard: met. all standard_plus_slope over standard: met. The broader GEN1 conclusion requires the rate controls.

**Limit.** Twelve ratings in a short gambling game give a narrow measure of the slope of a need. The preflight did not include a second fading rate.

**Withholding and release condition.** This open-source release reports model contrasts and support. The nearest prior model predicts momentary happiness from fading rewards and expectations (Rutledge et al., 2014).

[Released table](W10-GEN1-nested.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/GEN1-nested.json)
