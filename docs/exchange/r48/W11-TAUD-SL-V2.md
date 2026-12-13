# W11-TAUD-SL-V2 · Do personal forecasts still outperform population forecasts after accounting for three session measures?

**Registered prediction.** The personal forecast retains a lower mean squared probability error on held-out writers.

**Source and sample.** Class P. CoAuthor. Frozen personal and population action forecasts and their original session clocks. Separate counts are reported for each fitted panel.

**Registered quantities.** Reconstructed the original difference in half-Brier loss. Adjusted both forecasts for the same three session measures using five whole-writer folds. Estimated uncertainty with 2,000 whole-writer bootstrap samples.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Original personal forecast gain | 0.0169478 [0.00820448, 0.0256312] | 61 people | 16855 | Descriptive |
| Adjusted personal forecast gain | 0.0134051 [0.00507951, 0.0248429] | 61 people | 16855 | Descriptive |

**Verdict — could not say.** The two forecasts use the same covariates and held-out writers. No matched null world was verified.

**Limit.** Full session length and count are known only after the last decision. The adjusted comparison is retrospective.

**Withholding and release condition.** Public group summaries. Source rows and individual fits stay on the workstation.

[Released table](W11-TAUD-SL-V2.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/TAUD-SL-V2.json)
