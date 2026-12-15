# W11-T92-meter · Can sentence lengths and pleasantness recover revision purpose as accurately as the reader?

**Registered prediction.** The plain meter was expected to fall behind the reader.

**Source and sample.** Class P. ArgRewrite human revision records, archived pilot choices and ToMpathy G62 sentence appraisals. 616 revisions from 86 authors, balanced across eight purposes. Each test menu contains four purposes.

**Registered quantities.** Five folds kept each author together. Training folds supplied median pleasantness for empty sides and fitted a standardized multinomial logistic regression. The original pilot retained menu sizes. The meter averages over all 35 uniform sets of three distractors for each recorded purpose, with equal credit for tied leaders. Intervals resample whole authors 2,000 times, conditional on the fitted predictions. The meter used each side’s word count and pleasantness. Each control permuted purpose within author and refitted all five folds.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| historical blind reader | 0.232143 [0.195789, 0.271216] | 86 authors | 616 | Descriptive |
| length and pleasantness meter | 0.427968 [0.39972, 0.456695] | 86 authors | 616 | Descriptive |
| meter minus blind reader | 0.195826 [0.144655, 0.243581] | 86 authors | 616 | Descriptive |
| meter minus reader | -0.0493043 [-0.104271, 0.00641708] | 86 authors | 616 | Descriptive |
| historical reader | 0.477273 [0.432461, 0.523812] | 86 authors | 616 | Descriptive |
| appraised sentence sides | 971 | 1232 sentence sides | — | Support |
| empty sentence sides | 261 | 1232 sentence sides | — | Support |
| unanswered nonempty sides | 0 | 1232 sentence sides | — | Support |
| shuffled fits at least as accurate as the meter | 0 | 200 shuffles | — | Control |
| mean shuffled meter accuracy | 0.270844 | 200 shuffles | — | Control |

**Verdict — could not distinguish.** The meter beat the blind reader. Its estimated deficit against the revision reader has an interval that includes zero.

**Limit.** The unrecorded pilot distractor identities prevent an exact same-menu comparison. The interval allows a meaningful reader advantage. Equivalence was not tested.

**Withholding and release condition.** Only aggregate scores and counts are released. Sentences, appraisals and author keys stay local.

[Released table](W11-T92-meter.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/T92-meter.json)
