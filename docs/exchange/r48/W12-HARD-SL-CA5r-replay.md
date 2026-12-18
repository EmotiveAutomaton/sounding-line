# W12-HARD-SL-CA5r-replay · Does the independent check preserve the earlier estimate or sign?

**Registered prediction.** A check of coverage or implementation. No claim about people is tested.

**Source and sample.** Class P. Jester full-population rating matrix and frozen lexical-topic weights. All original raters with both item halves.

**Registered quantities.** Split jokes by odd and even positions. Remove rater and joke effects separately in each half by alternating mean subtraction on observed ratings. Average residuals using the eight fixed topic weights. Take each person’s correlation across topics and average over raters, retaining constant profiles as zero.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Filed estimate | 0.0246695 [0.0208845, 0.0284796] | 50691 raters | — | Descriptive |
| Independent replay | 0.0246695 [0.0208471, 0.0281875] | 50691 raters | — | Descriptive |

**Verdict — reproduces.** Agreement uses the mean rounded to three decimal places. The independent 95% interval draws whole raters 2,000 times from the fitted profiles.

**Limit.** Both fits use the same jokes and lexical weights. They cannot establish whether preferences transfer to new material.

**Withholding and release condition.** All registered aggregate results are reported. Individual records remain private.

[Released table](W12-HARD-SL-CA5r-replay.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK12/HARD-SL-CA5r-replay.json)
