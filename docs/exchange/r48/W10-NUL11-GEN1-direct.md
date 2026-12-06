# W10-NUL11-GEN1-direct · Does the prediction-error gain survive the longer shuffle check?

**Registered prediction.** Adding first and second differences increases held-out skill above the registered 0.002 margin with a positive interval.

**Source and sample.** Class P. Rutledge phone-game data, using the same players and repeat plays as GEN1. The original 14,808 repeat players.

**Registered quantities.** Repeat the parent estimates and extend the control to 2,000 shuffles. Add first and second differences of the prediction-error history to its level. Compare matched held-out ratings on all three baselines. Resample whole players and shuffle the difference columns together within each play.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Fixed rate / all players | 0.0103026 [0.00935986, 0.0112621] | 14808 people | — | Predicted direction |
| Fixed rate / all players / shuffled passes | 0 | 14808 people | 2000 | Control |
| Training-selected rate / all players | 0.00721896 [0.00651415, 0.0079329] | 14808 people | — | Predicted direction |
| Training-selected rate / all players / shuffled passes | 0 | 14808 people | 2000 | Control |
| Two rates / all players | 0.0111847 [0.0101769, 0.0122143] | 14808 people | — | Predicted direction |
| Two rates / all players / shuffled passes | 0 | 14808 people | 2000 | Control |

**Verdict — met on all three bases.** All three estimates reproduced the parent. Zero of 2,000 shuffled copies met the rule for each baseline.

**Limit.** The same game and players supplied the original finding. A repeat play provides twelve ratings, and changes are derived from the same reward histories.

**Withholding and release condition.** All registered comparisons and control counts are included.

[Released table](W10-NUL11-GEN1-direct.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/NUL11-GEN1-direct.json)
