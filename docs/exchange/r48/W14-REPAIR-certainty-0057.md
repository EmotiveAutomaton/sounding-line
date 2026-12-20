# W14-REPAIR-certainty-0057 · Does earlier cue history improve the certainty comparison in 0057?

**Registered prediction.** A graded trace or a precision term may add more than .005 nats per report beyond prior exposure and response.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Reserve comparisons](../../design/stage-15/week14/RESERVE.md). [Prior cues](../../design/stage-15/week14/TRACES.md). OpenESM 0057 and 0056, provider Wave 1 codebooks and item releases. Diary 0057, complete nonoverlapping same-day interactions with at least three earlier reports.

**Registered quantities.** Predict a current six-level rating conditional on the current cue. Separate five person folds and tune penalties inside training. Compare equal-person held log loss with 2,000 fitted-person resamples. Reverse only earlier reports for a diagnostic. Use graded criticism and disregard separately. [Operator](../../../runners/drive/cards/week14_traces.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Interaction reports | 38458 |  reports | — | Descriptive |
| Eligible histories | 4090 |  reports | — | Descriptive |
| Distinct contributors | 799 |  people | — | Descriptive |
| 0 to under 90 minutes | 765 |  reports | — | Descriptive |
| 0 to under 90 contributors | 369 |  people | — | Descriptive |
| 90 to under 240 minutes | 2788 |  reports | — | Descriptive |
| 90 to under 240 contributors | 692 |  people | — | Descriptive |
| 240 to under 720 minutes | 537 |  reports | — | Descriptive |
| 240 to under 720 contributors | 353 |  people | — | Descriptive |
| 720 to 1440 minutes | 0 |  reports | — | Descriptive |
| 720 to 1440 contributors | 0 |  people | — | Descriptive |
| Criticism surprise over base | 0.0089658 [-1.20957e-05, 0.021276] | 799 nats per report | — | Descriptive |
| Criticism precision over base | 0.012739 [0.00227764, 0.0253534] | 799 nats per report | — | Descriptive |
| Criticism precision over base 0 to under 90 | 0.00469414 [-0.0010398, 0.0119248] | 369 nats per report | — | Descriptive |
| Criticism precision over base 90 to under 240 | 0.0124756 [0.00171513, 0.0273422] | 692 nats per report | — | Descriptive |
| Criticism precision over base 240 to under 720 | 0.00773575 [-0.00553038, 0.0256022] | 353 nats per report | — | Descriptive |
| Criticism precision over surprise | 0.00377324 [-0.00265169, 0.00978684] | 799 nats per report | — | Descriptive |
| Criticism reverse over reverse base | 0.00751252 [-0.000736651, 0.0150034] | 799 nats per report | — | Descriptive |
| Disregard surprise over base | -0.00101401 [-0.00668749, 0.00489705] | 799 nats per report | — | Descriptive |
| Disregard precision over base | -0.00491511 [-0.0129322, 0.00198511] | 799 nats per report | — | Descriptive |
| Disregard precision over base 0 to under 90 | -0.00562802 [-0.0325446, 0.0111738] | 369 nats per report | — | Descriptive |
| Disregard precision over base 90 to under 240 | -0.00970921 [-0.0220482, 0.00129142] | 692 nats per report | — | Descriptive |
| Disregard precision over base 240 to under 720 | 0.00189162 [-0.00470591, 0.00908518] | 353 nats per report | — | Descriptive |
| Disregard precision over surprise | -0.0039011 [-0.0127249, 0.00370604] | 799 nats per report | — | Descriptive |
| Disregard reverse over reverse base | 0.00167216 [-0.00387942, 0.00797819] | 799 nats per report | — | Descriptive |

**Verdict — description.** Within-day associations only. Timing, selection and a stable response style can explain an apparent increment. No validated threshold or resolution marker.

**Limit.** The prompt gap measures observation time. No independent onset or resolved goal is known. Roles are categories in 0057 and unavailable in this comparison in 0056. Sparse bands retain counts only. The analysis cannot identify a mechanism.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-REPAIR-certainty-0057.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/REPAIR-certainty-0057.json)
