# W14-PARAGON-acts · Does reported activity, partner and help improve the next form forecast?

**Registered prediction.** Reported context could predict the next form beyond prompt order and past frequency.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). OpenESM 0057 and 0056, provider Wave 1 codebooks and item releases · 0057. Only classified same-day successors created after submission.

**Registered quantities.** Five held-person folds. Compare a logistic model of day, beep with a missing indicator and personal interaction frequency through this prompt with the same model adding current partner category, activity and reported help. Code missing categories as all-zero indicators. Bootstrap fitted person averages 2,000 times. [Operator](../../../runners/drive/cards/week14_diary.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Context gain | 0.00626831 [0.0035029, 0.00912347] | 1787 nats per prompt | — | Descriptive |
| Frequency loss | 0.624296 |  nats per prompt | — | Descriptive |
| Context loss | 0.618028 |  nats per prompt | — | Descriptive |
| Missing beep number | 25430 |  prompts | — | Descriptive |
| Eligible | 25430 |  prompts | — | Descriptive |
| Excluded | 13028 |  prompts | — | Descriptive |
| Respondents | 1787 |  people | — | Descriptive |
| Next interaction | 16990 |  reports | — | Descriptive |

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** This predicts the next answered form, not verified helping or a choice among known alternatives. No population transfer or mechanism claim.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-PARAGON-acts.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/PARAGON-acts.json)
