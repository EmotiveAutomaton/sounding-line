# W14-PARAGON-next-help · Do earlier appraisals help anticipate the next help rating beyond role and earlier behavior?

**Registered prediction.** Earlier appraisals could improve prediction of later help reports conditional on the observed route.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Comparison and exclusions](../../design/stage-15/week14/PAIRED_SUNDAY.md). OpenESM 0057. Use ordered answered forms on one day with the first submitted before the second was created. Keep noninteraction in availability only.

**Registered quantities.** Separate availability from the six recorded help codes. Compare clock, role and earlier help with the same controls plus anger, sadness, respect and criticism. Fit ridge logits within five participant folds twice. Resample 2,000 participant means for the first split. [Operator](../../../runners/drive/cards/week14_paired.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Same day prior interactions | 25430 |  pairs | — | Descriptive |
| Nonoverlap with known route | 25430 |  pairs | — | Descriptive |
| Next form without interaction | 8440 |  pairs | — | Descriptive |
| Next help observed | 16990 |  pairs | — | Descriptive |
| Availability contributors | 1787 |  people | — | Descriptive |
| Availability gain | -0.000386368 [-0.00139761, 0.000689162] | 1787 nats per pair | — | Descriptive |
| Availability rival | 0.637849 |  nats per pair | — | Descriptive |
| Availability augmented | 0.638236 |  nats per pair | — | Descriptive |
| Availability repeat gain | -0.000187226 |  nats per pair | — | Descriptive |
| Help code contributors | 1643 |  people | — | Descriptive |
| Help code gain | 0.00333848 [-0.00119114, 0.00755054] | 1643 nats per pair | — | Descriptive |
| Help code rival | 1.62505 |  nats per pair | — | Descriptive |
| Help code augmented | 1.62171 |  nats per pair | — | Descriptive |
| Help code repeat gain | 0.00323441 |  nats per pair | — | Descriptive |

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** Form order does not establish episode onset. This forecasts reports on two different supports. Earlier behavior and selection can both contribute.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-PARAGON-next-help.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/PARAGON-next-help.json)
