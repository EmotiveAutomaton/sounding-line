# W10-GEN1-bands · Do slope terms improve held-out happiness predictions on the phone game?

**Registered prediction.** Adding slope terms improves held-out skill by at least 0.002, with a positive interval, across the three registered bases.

**Source and sample.** Class P. The original Rutledge phone-game release, using the SET4 roster and its fixed development rate. Repeat players with observed ratings in both chronological parity halves. Counts are reported for each fit.

**Registered quantities.** Whole-player intervals use 2,000 draws. Each of 200 controls permutes the added columns together within the eligible trials of the same play. A comparison passing more than 20 shuffles is void. Band labels 2 and 3 refer to exact repeat-play counts; 4 means 4–5, 6 means 6–7 and 8 means at least 8.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| 2 / standard_plus_both over standard | 0.0186311 [0.0161811, 0.0212499] | 7619 people | 152380 | Descriptive |
| 2 / standard_plus_both over standard / shuffles passing | 0 | 7619 people | 200 | Control |
| 2 / standard_plus_both over standard_plus_slope | 0.0155196 [0.0134384, 0.0176624] | 7619 people | 152380 | Descriptive |
| 2 / standard_plus_slope over standard | 0.00311155 [0.00257273, 0.00369286] | 7619 people | 152380 | Descriptive |
| 2 / standard_plus_slope over standard / shuffles passing | 0 | 7619 people | 200 | Control |
| 3 / standard_plus_both over standard | 0.0187904 [0.0161882, 0.0214491] | 2953 people | 88590 | Descriptive |
| 3 / standard_plus_both over standard / shuffles passing | 0 | 2953 people | 200 | Control |
| 3 / standard_plus_both over standard_plus_slope | 0.0137225 [0.0118444, 0.0156925] | 2953 people | 88590 | Descriptive |
| 3 / standard_plus_slope over standard | 0.00506795 [0.00419438, 0.00588235] | 2953 people | 88590 | Descriptive |
| 3 / standard_plus_slope over standard / shuffles passing | 0 | 2953 people | 200 | Control |
| 4 / standard_plus_both over standard | 0.0109982 [0.00878678, 0.0131884] | 2277 people | 99400 | Descriptive |
| 4 / standard_plus_both over standard / shuffles passing | 0 | 2277 people | 200 | Control |
| 4 / standard_plus_both over standard_plus_slope | 0.00754549 [0.00608282, 0.00904713] | 2277 people | 99400 | Descriptive |
| 4 / standard_plus_slope over standard | 0.00345274 [0.00257874, 0.00425183] | 2277 people | 99400 | Descriptive |
| 4 / standard_plus_slope over standard / shuffles passing | 0 | 2277 people | 200 | Control |
| 6 / standard_plus_both over standard | 0.00776445 [0.00520661, 0.0102859] | 803 people | 51350 | Descriptive |
| 6 / standard_plus_both over standard / shuffles passing | 0 | 803 people | 200 | Control |
| 6 / standard_plus_both over standard_plus_slope | 0.00601019 [0.00422336, 0.00786348] | 803 people | 51350 | Descriptive |
| 6 / standard_plus_slope over standard | 0.00175426 [0.000705084, 0.00272946] | 803 people | 51350 | Descriptive |
| 6 / standard_plus_slope over standard / shuffles passing | 0 | 803 people | 200 | Control |
| 8 / standard_plus_both over standard | 0.0086 [0.00685087, 0.0103275] | 1156 people | 187600 | Descriptive |
| 8 / standard_plus_both over standard / shuffles passing | 0 | 1156 people | 200 | Control |
| 8 / standard_plus_both over standard_plus_slope | 0.00573279 [0.00468703, 0.00676149] | 1156 people | 187600 | Descriptive |
| 8 / standard_plus_slope over standard | 0.00286721 [0.00204991, 0.003675] | 1156 people | 187600 | Descriptive |
| 8 / standard_plus_slope over standard / shuffles passing | 0 | 1156 people | 200 | Control |

**Verdict — fixed-rate comparison filed.** 2 standard_plus_both over standard: met. 2 standard_plus_slope over standard: met. 3 standard_plus_both over standard: met. 3 standard_plus_slope over standard: met. 4 standard_plus_both over standard: met. 4 standard_plus_slope over standard: met. 6 standard_plus_both over standard: met. 6 standard_plus_slope over standard: undecided. 8 standard_plus_both over standard: met. 8 standard_plus_slope over standard: met. The broader GEN1 conclusion requires the rate controls.

**Limit.** Twelve ratings in a short gambling game give a narrow measure of the slope of a need. The preflight did not include a second fading rate.

**Withholding and release condition.** This open-source release reports model contrasts and support. The nearest prior model predicts momentary happiness from fading rewards and expectations (Rutledge et al., 2014).

[Released table](W10-GEN1-bands.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/GEN1-bands.json)
