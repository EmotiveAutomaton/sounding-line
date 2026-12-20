# W14-REPAIR-certainty-0056 · Does earlier cue history improve the certainty comparison in 0056?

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
| Criticism surprise over base | 0.000838619 [-0.000737478, 0.00266179] | 256 nats per report | — | Descriptive |
| Criticism precision over base | -0.00088012 [-0.00947031, 0.00885203] | 256 nats per report | — | Descriptive |
| Criticism precision over base 0 to under 90 | -0.000886468 [-0.0151726, 0.0173682] | 191 nats per report | — | Descriptive |
| Criticism precision over base 90 to under 240 | -0.0027487 [-0.0145109, 0.00777581] | 248 nats per report | — | Descriptive |
| Criticism precision over base 240 to under 720 | -0.00424319 [-0.021537, 0.0164041] | 156 nats per report | — | Descriptive |
| Criticism precision over surprise | -0.00171874 [-0.0113718, 0.00771567] | 256 nats per report | — | Descriptive |
| Criticism reverse over reverse base | -0.00191777 [-0.0117768, 0.0092559] | 256 nats per report | — | Descriptive |
| Disregard surprise over base | -0.000349201 [-0.00165176, 0.000784638] | 256 nats per report | — | Descriptive |
| Disregard precision over base | -0.00293229 [-0.00724135, 0.00035625] | 256 nats per report | — | Descriptive |
| Disregard precision over base 0 to under 90 | 0.000644286 [-0.00175797, 0.00315581] | 191 nats per report | — | Descriptive |
| Disregard precision over base 90 to under 240 | -0.00313498 [-0.00642396, -0.000342753] | 248 nats per report | — | Descriptive |
| Disregard precision over base 240 to under 720 | -0.00303098 [-0.0156677, 0.00712361] | 156 nats per report | — | Descriptive |
| Disregard precision over surprise | -0.00258309 [-0.00670929, 0.000966469] | 256 nats per report | — | Descriptive |
| Disregard reverse over reverse base | -0.00110165 [-0.00322098, 0.000956993] | 256 nats per report | — | Descriptive |

**Verdict — description.** Within-day associations only. Timing, selection and a stable response style can explain an apparent increment. No validated threshold or resolution marker.

**Limit.** The prompt gap measures observation time. No independent onset or resolved goal is known. Roles are categories in 0057 and unavailable in this comparison in 0056. Sparse bands retain counts only. The analysis cannot identify a mechanism.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-REPAIR-certainty-0056.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/REPAIR-certainty-0056.json)
