# W14-REPAIR-reactivation-0056 · Does earlier cue history improve the reactivation comparison in 0056?

**Registered prediction.** A graded trace or a precision term may add more than .005 nats per report beyond prior exposure and response.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Reserve comparisons](../../design/stage-15/week14/RESERVE.md). [Prior cues](../../design/stage-15/week14/TRACES.md). OpenESM 0057 and 0056, provider Wave 1 codebooks and item releases. Diary 0056, complete nonoverlapping same-day interactions with at least three earlier reports.

**Registered quantities.** Predict a current six-level rating conditional on the current cue. Separate five person folds and tune penalties inside training. Compare equal-person held log loss with 2,000 fitted-person resamples. Reverse only earlier reports for a diagnostic. Use graded criticism and disregard separately. [Operator](../../../runners/drive/cards/week14_traces.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Interaction reports | 17538 |  reports | — | Descriptive |
| Eligible histories | 3438 |  reports | — | Descriptive |
| Distinct contributors | 256 |  people | — | Descriptive |
| 0 to under 90 minutes | 788 |  reports | — | Descriptive |
| 0 to under 90 contributors | 191 |  people | — | Descriptive |
| 90 to under 240 minutes | 2372 |  reports | — | Descriptive |
| 90 to under 240 contributors | 248 |  people | — | Descriptive |
| 240 to under 720 minutes | 278 |  reports | — | Descriptive |
| 240 to under 720 contributors | 156 |  people | — | Descriptive |
| 720 to 1440 minutes | 0 |  reports | — | Descriptive |
| 720 to 1440 contributors | 0 |  people | — | Descriptive |
| Criticism shift over base | 0.000136851 [-0.000515685, 0.000716885] | 256 nats per report | — | Descriptive |
| Criticism gain over base | -0.0047978 [-0.0106402, 0.000999296] | 256 nats per report | — | Descriptive |
| Criticism gain over base 0 to under 90 | 0.0031218 [-0.00908588, 0.0167095] | 191 nats per report | — | Descriptive |
| Criticism gain over base 90 to under 240 | -0.0107695 [-0.0189423, -0.00434991] | 248 nats per report | — | Descriptive |
| Criticism gain over base 240 to under 720 | 0.00150252 [-0.00749622, 0.0114771] | 156 nats per report | — | Descriptive |
| Criticism unrelated over base | -0.00703881 [-0.0141113, -0.000560061] | 256 nats per report | — | Descriptive |
| Criticism gain over shift | -0.00493465 [-0.0106115, 0.00122603] | 256 nats per report | — | Descriptive |
| Criticism reverse over reverse base | -0.000821183 [-0.00368945, 0.00248441] | 256 nats per report | — | Descriptive |
| Disregard shift over base | -0.000166683 [-0.00089919, 0.000544752] | 256 nats per report | — | Descriptive |
| Disregard gain over base | 0.000175309 [-0.000775817, 0.00128113] | 256 nats per report | — | Descriptive |
| Disregard gain over base 0 to under 90 | -0.000667351 [-0.0031433, 0.00184408] | 191 nats per report | — | Descriptive |
| Disregard gain over base 90 to under 240 | 0.000704194 [-0.000165479, 0.00160901] | 248 nats per report | — | Descriptive |
| Disregard gain over base 240 to under 720 | 0.000233356 [-0.00191042, 0.00276481] | 156 nats per report | — | Descriptive |
| Disregard unrelated over base | 0.00053878 [-0.00161448, 0.00262542] | 256 nats per report | — | Descriptive |
| Disregard gain over shift | 0.000341992 [-0.000472963, 0.00119634] | 256 nats per report | — | Descriptive |
| Disregard reverse over reverse base | -0.000285645 [-0.00241746, 0.00147081] | 256 nats per report | — | Descriptive |

**Verdict — description.** Within-day associations only. Timing, selection and a stable response style can explain an apparent increment. No validated threshold or resolution marker.

**Limit.** The prompt gap measures observation time. No independent onset or resolved goal is known. Roles are categories in 0057 and unavailable in this comparison in 0056. Sparse bands retain counts only. The analysis cannot identify a mechanism.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-REPAIR-reactivation-0056.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/REPAIR-reactivation-0056.json)
