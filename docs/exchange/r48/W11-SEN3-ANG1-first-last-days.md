# W11-SEN3-ANG1-first-last-days · How much of what separates people in anger depends on the type of interaction?

**Registered prediction.** Test setting and person dominance separately at their diary-specific margins. Read a share only where the interval for combined person and setting variance clears zero.

**Source and sample.** Class P. EMOTIONS interaction diary 0057. The sheet’s nearest reference is Endler and Hunt (1968), a questionnaire study. 1,353 people supplied 18,814 occasions across 3 activity categories. The split uses 1,134 people.

**Registered quantities.** Use the first four and last four calendar days of each recorded diary span. Require two disjoint windows. The margins and calibration worlds are from the primary 0057 study. Resample people 2,000 times. The shuffle table counts intervals on the appropriate side of each margin. A setting-label shuffle preserves stable person differences.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| setting_share | 0.40392 [0.218345, 0.588388] | 1134 people | 18814 | Descriptive |
| var_person | 0.136631 [0.0824762, 0.208313] | 1134 people | 18814 | Descriptive |
| var_setting | 0.0925844 [0.0449226, 0.144682] | 1134 people | 18814 | Descriptive |
| var_person_plus_setting | 0.229215 [0.160633, 0.307791] | 1134 people | 18814 | Descriptive |
| Occasion variance | 0.930028 | 1134 people | — | Descriptive |
| n_cell_pairs | 1980 | 1353 people with ratings | — | Support |
| n_cells | 5328 | 1353 people with ratings | — | Support |
| n_kinds | 3 | 1353 people with ratings | — | Support |
| n_occasions | 18814 | 1353 people with ratings | — | Support |
| n_ordered_pairs | 3292 | 1353 people with ratings | — | Support |
| n_people | 1353 | 1353 people with ratings | — | Support |
| n_people_two_kinds | 1235 | 1353 people with ratings | — | Support |
| n_people_used | 1134 | 1353 people with ratings | — | Support |
| n_rows | 18814 | 1353 people with ratings | — | Support |
| setting_bound / calibrated margin | 0.55 | 1134 people | — | Control |
| setting_bound / shuffled intervals meeting margin | 0 | 1134 people | 200 | Control |
| setting_bound / null pass fraction | 0.05 | 20 invented worlds | — | Control |
| setting_bound / smallest plant recovered | 1 | 20 invented worlds | — | Control |
| person_bound / calibrated margin | 0.45 | 1134 people | — | Control |
| person_bound / shuffled intervals meeting margin | 193 | 1134 people | 200 | Control |
| person_bound / null pass fraction | 0 | 20 invented worlds | — | Control |
| person_bound / smallest plant recovered | 0 | 20 invented worlds | — | Control |

**Verdict — setting and person comparisons filed.** setting bound was undecided (operator undecided, 0/200 shuffled intervals passed and 20/20 smallest plants recovered). person bound was void on shuffles (operator undecided, 193/200 shuffled intervals passed and 0/20 smallest plants recovered).

**Limit.** The split places anger differences on the observed rating scale. A floor compresses that scale. This diary cannot show a feeling becoming a habit or an identity over years.

**Withholding and release condition.** The released table contains group summaries. The dated record preserves the operator output, including unavailable estimates.

[Released table](W11-SEN3-ANG1-first-last-days.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/SEN3-ANG1-first-last-days.json)
