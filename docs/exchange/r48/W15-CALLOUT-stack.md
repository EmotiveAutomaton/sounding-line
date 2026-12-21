# W15-CALLOUT-stack · Which edits better predict later behavior by the same owner?

**Registered prediction.** The two diagonal gains may differ in either direction. The practical threshold is .005 nats per edit.

**Source and sample.** Class P. [Registered design](../../design/stage-15/week15/SHEET_2026-12-21.md). Stack Exchange, five previously projected public revision histories. Site-specific author identifiers.

**Registered quantities.** Withhold editors in five folds. Fit the smoothing strength on training editors. Compare later-edit weighted gains with site-regime rates and bootstrap 2,000 editor panels. Compare own sets with other authors on the same site matched by set size.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| routine to routine prior | 1.58398 |  nats per edit | — | Descriptive |
| routine to routine gain | 0.017851 [0.00604996, 0.0328586] |  nats per edit | — | Descriptive |
| routine to routine fraction | 0.0112697 |  share | — | Descriptive |
| routine to routine prefers own | 0.657658 |  share | — | Descriptive |
| routine to prompted prior | 1.58655 |  nats per edit | — | Descriptive |
| routine to prompted gain | 0.011621 [-0.00201707, 0.0255779] |  nats per edit | — | Descriptive |
| routine to prompted fraction | 0.00732465 |  share | — | Descriptive |
| routine to prompted prefers own | 0.644144 |  share | — | Descriptive |
| prompted to routine prior | 1.58398 |  nats per edit | — | Descriptive |
| prompted to routine gain | 0.00889454 [-0.0024707, 0.0197501] |  nats per edit | — | Descriptive |
| prompted to routine fraction | 0.0056153 |  share | — | Descriptive |
| prompted to routine prefers own | 0.738739 |  share | — | Descriptive |
| prompted to prompted prior | 1.58655 |  nats per edit | — | Descriptive |
| prompted to prompted gain | 0.00837197 [-0.000251718, 0.0181647] |  nats per edit | — | Descriptive |
| prompted to prompted fraction | 0.00527683 |  share | — | Descriptive |
| prompted to prompted prefers own | 0.599099 |  share | — | Descriptive |
| Diagonal difference | -0.00947902 [-0.0242838, 0.0047496] |  nats per edit | — | Descriptive |
| As extreme in signed direction | 25 |  of 200 | — | Descriptive |

**Verdict — description.** The interval includes zero. The paired comparison cannot settle which regime predicts better. Pursuit OPENED. Warrant DESCRIPTIVE ONLY.

**Limit.** Prompts are selected by owners and are not randomly assigned.

**Withholding and release condition.** Only aggregates across the eligible contributors are released. Source records, text, grouping keys and fitted weights stay local.

[Released table](W15-CALLOUT-stack.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK15/CALLOUT-stack.json)
