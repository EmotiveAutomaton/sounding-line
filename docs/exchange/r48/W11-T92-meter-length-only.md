# W11-T92-meter-length-only · Does pleasantness improve purpose prediction beyond sentence length alone?

**Registered prediction.** Exploratory follow-up to T92. Compare four features with the two sentence lengths on identical revisions and folds.

**Source and sample.** Class P. ArgRewrite human revision records, archived pilot choices and ToMpathy G62 sentence appraisals. 616 revisions from 86 authors, balanced across eight purposes. Each test menu contains four purposes.

**Registered quantities.** Five folds kept each author together. Training folds supplied median pleasantness for empty sides and fitted a standardized multinomial logistic regression. The original pilot retained menu sizes. The meter averages over all 35 uniform sets of three distractors for each recorded purpose, with equal credit for tied leaders. Intervals resample whole authors 2,000 times, conditional on the fitted predictions. Both models used the same held-out authors, outcomes and menus.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| gain from adding pleasantness | 0.0263451 [-0.00299961, 0.0539585] | 86 authors | 616 | Descriptive |
| length and pleasantness meter | 0.427968 [0.39972, 0.456695] | 86 authors | 616 | Descriptive |
| length alone | 0.401623 [0.368576, 0.433257] | 86 authors | 616 | Descriptive |

**Verdict — could not distinguish.** The estimate favored adding pleasantness. The paired interval includes zero.

**Limit.** The contrast concerns incremental prediction in this corpus. One-sided edits and word counts can identify revision patterns independently of a pleasantness reading.

**Withholding and release condition.** Only aggregate scores and counts are released. Sentences, appraisals and author keys stay local.

[Released table](W11-T92-meter-length-only.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/T92-meter-length-only.json)
