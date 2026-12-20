# W14-REPAIR-reactivation-0057 · Does earlier cue history improve the reactivation comparison in 0057?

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
| Criticism shift over base | 0.00098039 [-0.000506081, 0.00300485] | 799 nats per report | — | Descriptive |
| Criticism gain over base | -0.000535434 [-0.00334461, 0.00225361] | 799 nats per report | — | Descriptive |
| Criticism gain over base 0 to under 90 | 3.61558e-05 [-0.00263931, 0.00321787] | 369 nats per report | — | Descriptive |
| Criticism gain over base 90 to under 240 | 0.00059232 [-0.00276409, 0.00415231] | 692 nats per report | — | Descriptive |
| Criticism gain over base 240 to under 720 | -0.00382198 [-0.00995553, 0.00111575] | 353 nats per report | — | Descriptive |
| Criticism unrelated over base | -0.0101893 [-0.0318117, 0.00212155] | 799 nats per report | — | Descriptive |
| Criticism gain over shift | -0.00151582 [-0.00399321, 0.000697649] | 799 nats per report | — | Descriptive |
| Criticism reverse over reverse base | -0.00211758 [-0.00699364, 0.00137945] | 799 nats per report | — | Descriptive |
| Disregard shift over base | -0.000712917 [-0.0023505, 0.000720271] | 799 nats per report | — | Descriptive |
| Disregard gain over base | -0.00315435 [-0.0118886, 0.00491329] | 799 nats per report | — | Descriptive |
| Disregard gain over base 0 to under 90 | 0.01544 [-0.000896024, 0.0468183] | 369 nats per report | — | Descriptive |
| Disregard gain over base 90 to under 240 | -0.00475369 [-0.0118182, 0.000231032] | 692 nats per report | — | Descriptive |
| Disregard gain over base 240 to under 720 | -0.00475197 [-0.0176523, 0.00242013] | 353 nats per report | — | Descriptive |
| Disregard unrelated over base | -0.00390986 [-0.0103363, 0.00390398] | 799 nats per report | — | Descriptive |
| Disregard gain over shift | -0.00244143 [-0.0107075, 0.0054088] | 799 nats per report | — | Descriptive |
| Disregard reverse over reverse base | 0.00143527 [-0.00194432, 0.00651152] | 799 nats per report | — | Descriptive |

**Verdict — description.** Within-day associations only. Timing, selection and a stable response style can explain an apparent increment. No validated threshold or resolution marker.

**Limit.** The prompt gap measures observation time. No independent onset or resolved goal is known. Roles are categories in 0057 and unavailable in this comparison in 0056. Sparse bands retain counts only. The analysis cannot identify a mechanism.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-REPAIR-reactivation-0057.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/REPAIR-reactivation-0057.json)
