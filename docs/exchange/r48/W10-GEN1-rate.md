# W10-GEN1-rate · Do slope terms improve held-out happiness predictions on the phone game?

**Registered prediction.** Adding slope terms improves held-out skill by at least 0.002, with a positive interval, across the three registered bases.

**Source and sample.** Class P. Original Rutledge phone-game release, on the SET4 repeat-player roster. Repeat players with observed ratings in both chronological parity halves. Counts are reported for each fit.

**Registered quantities.** Whole-player intervals use 2,000 draws. Each of 200 controls permutes the added columns together within the eligible trials of the same play. A comparison passing more than 20 shuffles is void. Both held-out comparisons use the same trials. Each training half and fold selected its rate from 0.1 to 0.9 using only training players. The second base also includes the three sums at half that rate. Rates by training half and fold: 0-0 = 0.7, 0-1 = 0.7, 1-0 = 0.7, 1-1 = 0.7.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| selected_rate / both over slope | 0.00798988 [0.00731649, 0.00865973] | 14808 people | 579320 | Descriptive |
| selected_rate / both over standard | 0.00941241 [0.0085984, 0.0102127] | 14808 people | 579320 | Descriptive |
| selected_rate / both over standard / shuffles passing | 0 | 14808 people | 200 | Control |
| selected_rate / derivatives over level | 0.00721896 [0.00651415, 0.0079329] | 14808 people | 579320 | Descriptive |
| selected_rate / derivatives over level / shuffles passing | 0 | 14808 people | 200 | Control |
| selected_rate / slope over standard | 0.00142253 [0.00123986, 0.00161052] | 14808 people | 579320 | Descriptive |
| selected_rate / slope over standard / shuffles passing | 0 | 14808 people | 200 | Control |
| two_rates / both over slope | 0.00856277 [0.00784021, 0.00925572] | 14808 people | 579320 | Descriptive |
| two_rates / both over standard | 0.0136783 [0.0125668, 0.0148261] | 14808 people | 579320 | Descriptive |
| two_rates / both over standard / shuffles passing | 0 | 14808 people | 200 | Control |
| two_rates / derivatives over level | 0.0111847 [0.0101769, 0.0122143] | 14808 people | 579320 | Descriptive |
| two_rates / derivatives over level / shuffles passing | 0 | 14808 people | 200 | Control |
| two_rates / slope over standard | 0.00511557 [0.00460728, 0.00563009] | 14808 people | 579320 | Descriptive |
| two_rates / slope over standard / shuffles passing | 0 | 14808 people | 200 | Control |

**Verdict — First and second differences together met on all three bases; First differences alone did not meet the criterion on all three bases; Derivatives against the prediction-error level met on all three bases.** First and second differences together met on all three bases (met, met, met). First differences alone did not meet the criterion on all three bases (met, missed, met). Derivatives against the prediction-error level met on all three bases (met, met, met). The contrast between the two expanded models is descriptive.

**Limit.** Twelve ratings in a short gambling game give a narrow measure of the slope of a need. The preflight did not include a second fading rate.

**Withholding and release condition.** This open-source release reports model contrasts and support. The nearest prior model predicts momentary happiness from fading rewards and expectations (Rutledge et al., 2014).

[Released table](W10-GEN1-rate.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/GEN1-rate.json)
