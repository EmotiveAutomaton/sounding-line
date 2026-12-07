# W10-STR1-0039-standin · Do the measured shortfalls account for persistent COVID anxiety in diary 0039?

**Registered prediction.** The lower bound on explained variance clears the link-shuffle reference and the upper bound on remaining carry falls below one half.

**Source and sample.** Class P. Original openESM diary 0039. Loneliness and feeling left out. COVID anxiety stands in for stress and is reported separately. 492 people, 27,726 person-days and 23,768 consecutive-day pairs after the operator's support checks.

**Registered quantities.** Fit daily stress on shortfalls in other people. Compare lag-one carry before and after the fit. Use 2,000 whole-person resamples and 200 shuffles each of days and of the stress-to-need link.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Fraction of day-to-day carry remaining | 0.967542 [0.956958, 0.977726] | 492 people | 23768 | Descriptive |
| Held-out within-person variance explained | 0.0130441 [0.00776648, 0.0182068] | 492 people | 23768 | Descriptive |
| Original day-to-day carry | 0.35298 [0.323806, 0.384823] | 492 people | 23768 | Descriptive |
| Carry after accounting for shortfalls | 0.341523 [0.311735, 0.373782] | 492 people | 23768 | Descriptive |
| carry_s / upper shuffle reference | 0.000160963 | 492 people | — | Control |
| explained / upper shuffle reference | 0.000252674 | 492 people | — | Control |
| shuffles / positive calls | 0 | 492 people | 200 | Control |
| shuffles_link / positive calls | 0 | 492 people | 200 | Control |

**Verdict — missed.** More than half the carry remained throughout the interval.

**Limit.** Only the measured items enter the fit. Omitted needs could explain some of the remaining carry. The rule recovered 60/60 planted worlds and passed in 0/20 unrelated-stress worlds.

**Withholding and release condition.** All four estimates, both shuffle bands and both positive-shuffle counts are filed.

[Released table](W10-STR1-0039-standin.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/STR1-0039-standin.json)
