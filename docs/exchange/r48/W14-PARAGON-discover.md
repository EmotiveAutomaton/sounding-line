# W14-PARAGON-discover · Does a third direction improve the anonymous rating reference in 0057?

**Registered prediction.** A third direction may reduce simultaneous rating error beyond two directions.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). OpenESM 0057 and 0056, provider Wave 1 codebooks and item releases · 0057, six or more complete interactions.

**Registered quantities.** Five held-person folds. Predict simultaneous ordinal item means using a centered ridge fit with penalty 10 and training-only singular directions. Include rank zero and full fit. Average over items, reports within person, then people. Bootstrap fitted person averages 2,000 times. [Operator](../../../runners/drive/cards/week14_diary.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Third direction gain | 0.00433638 [0.00327963, 0.00540715] | 1429 squared rating units | — | Descriptive |
| Respondents | 1429 |  people | — | Descriptive |
| Complete interactions | 37997 |  reports | — | Descriptive |
| Anonymous targets | 14 |  items | — | Descriptive |
| Rank 0 loss | 1.31517 |  squared rating units | — | Descriptive |
| Rank 1 loss | 1.18918 |  squared rating units | — | Descriptive |
| Rank 2 loss | 1.12912 |  squared rating units | — | Descriptive |
| Rank 3 loss | 1.12478 |  squared rating units | — | Descriptive |
| Rank 6 loss | 1.12065 |  squared rating units | — | Descriptive |

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** Ordinal means are a screening reference. This is a within-source refit. It cannot establish transport, independent emotions or action prediction.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-PARAGON-discover.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/PARAGON-discover.json)
