# W11-SEN3-ANG1-other-kind · How much of what separates people in anger depends on the type of interaction?

**Registered prediction.** Test setting and person dominance separately at their diary-specific margins. Read a share only where the interval for combined person and setting variance clears zero.

**Source and sample.** Class P. EMOTIONS interaction diary 0057. The sheet’s nearest reference is Endler and Hunt (1968), a questionnaire study. 2,190 people supplied 39,873 occasions across 10 partner categories. The split uses 1,518 people.

**Registered quantities.** Use the first reported partner category. Pool categories under 2% into other. The margins and calibration worlds are from the primary 0057 study. Resample people 2,000 times. The shuffle table counts intervals on the appropriate side of each margin. A setting-label shuffle preserves stable person differences.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| setting_share | 0.405463 [0.291169, 0.513434] | 1518 people | 39873 | Descriptive |
| var_person | 0.175626 [0.13331, 0.228036] | 1518 people | 39873 | Descriptive |
| var_setting | 0.119773 [0.0774182, 0.164065] | 1518 people | 39873 | Descriptive |
| var_person_plus_setting | 0.2954 [0.239651, 0.360933] | 1518 people | 39873 | Descriptive |
| Occasion variance | 0.944083 | 1518 people | — | Descriptive |
| n_cell_pairs | 3919 | 2190 people with ratings | — | Support |
| n_cells | 11878 | 2190 people with ratings | — | Support |
| n_kinds | 10 | 2190 people with ratings | — | Support |
| n_occasions | 39873 | 2190 people with ratings | — | Support |
| n_ordered_pairs | 17387 | 2190 people with ratings | — | Support |
| n_people | 2190 | 2190 people with ratings | — | Support |
| n_people_two_kinds | 1787 | 2190 people with ratings | — | Support |
| n_people_used | 1518 | 2190 people with ratings | — | Support |
| n_rows | 39873 | 2190 people with ratings | — | Support |
| setting_bound / calibrated margin | 0.55 | 1518 people | — | Control |
| setting_bound / shuffled intervals meeting margin | 0 | 1518 people | 200 | Control |
| setting_bound / null pass fraction | 0.05 | 20 invented worlds | — | Control |
| setting_bound / smallest plant recovered | 1 | 20 invented worlds | — | Control |
| person_bound / calibrated margin | 0.45 | 1518 people | — | Control |
| person_bound / shuffled intervals meeting margin | 200 | 1518 people | 200 | Control |
| person_bound / null pass fraction | 0 | 20 invented worlds | — | Control |
| person_bound / smallest plant recovered | 0 | 20 invented worlds | — | Control |

**Verdict — setting and person comparisons filed.** setting bound was missed (operator missed, 0/200 shuffled intervals passed and 20/20 smallest plants recovered). person bound was void on shuffles (operator undecided, 200/200 shuffled intervals passed and 0/20 smallest plants recovered).

**Limit.** The split places anger differences on the observed rating scale. A floor compresses that scale. This diary cannot show a feeling becoming a habit or an identity over years.

**Withholding and release condition.** The released table contains group summaries. The dated record preserves the operator output, including unavailable estimates.

[Released table](W11-SEN3-ANG1-other-kind.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/SEN3-ANG1-other-kind.json)
