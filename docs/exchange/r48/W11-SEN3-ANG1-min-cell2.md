# W11-SEN3-ANG1-min-cell2 · How much of what separates people in anger depends on the type of interaction?

**Registered prediction.** Test setting and person dominance separately at their diary-specific margins. Read a share only where the interval for combined person and setting variance clears zero.

**Source and sample.** Class P. EMOTIONS interaction diary 0057. The sheet’s nearest reference is Endler and Hunt (1968), a questionnaire study. 2,190 people supplied 39,873 occasions across 3 activity categories. The split uses 1,091 people.

**Registered quantities.** Require two observations per person, activity and half. The margins and calibration worlds are from the primary 0057 study. Resample people 2,000 times. The shuffle table counts intervals on the appropriate side of each margin. A setting-label shuffle preserves stable person differences.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| setting_share | 0.164142 [0.0205594, 0.306456] | 1091 people | 39873 | Descriptive |
| var_person | 0.19393 [0.141864, 0.259384] | 1091 people | 39873 | Descriptive |
| var_setting | 0.0380832 [0.00486542, 0.0722621] | 1091 people | 39873 | Descriptive |
| var_person_plus_setting | 0.232014 [0.181518, 0.291632] | 1091 people | 39873 | Descriptive |
| Occasion variance | 0.964219 | 1091 people | — | Descriptive |
| n_cell_pairs | 2102 | 2190 people with ratings | — | Support |
| n_cells | 8044 | 2190 people with ratings | — | Support |
| n_kinds | 3 | 2190 people with ratings | — | Support |
| n_occasions | 39873 | 2190 people with ratings | — | Support |
| n_ordered_pairs | 3277 | 2190 people with ratings | — | Support |
| n_people | 2190 | 2190 people with ratings | — | Support |
| n_people_two_kinds | 1669 | 2190 people with ratings | — | Support |
| n_people_used | 1091 | 2190 people with ratings | — | Support |
| n_rows | 39873 | 2190 people with ratings | — | Support |
| setting_bound / calibrated margin | 0.55 | 1091 people | — | Control |
| setting_bound / shuffled intervals meeting margin | 0 | 1091 people | 200 | Control |
| setting_bound / null pass fraction | 0.05 | 20 invented worlds | — | Control |
| setting_bound / smallest plant recovered | 1 | 20 invented worlds | — | Control |
| person_bound / calibrated margin | 0.45 | 1091 people | — | Control |
| person_bound / shuffled intervals meeting margin | 200 | 1091 people | 200 | Control |
| person_bound / null pass fraction | 0 | 20 invented worlds | — | Control |
| person_bound / smallest plant recovered | 0 | 20 invented worlds | — | Control |

**Verdict — setting and person comparisons filed.** setting bound was missed (operator missed, 0/200 shuffled intervals passed and 20/20 smallest plants recovered). person bound was void on shuffles (operator met, 200/200 shuffled intervals passed and 0/20 smallest plants recovered).

**Limit.** The split places anger differences on the observed rating scale. A floor compresses that scale. This diary cannot show a feeling becoming a habit or an identity over years.

**Withholding and release condition.** The released table contains group summaries. The dated record preserves the operator output, including unavailable estimates.

[Released table](W11-SEN3-ANG1-min-cell2.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/SEN3-ANG1-min-cell2.json)
