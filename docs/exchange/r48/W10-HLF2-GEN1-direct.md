# W10-HLF2-GEN1-direct · Does the prediction-error gain recur in both player halves?

**Registered prediction.** Adding first and second differences increases held-out skill above the registered 0.002 margin with a positive interval.

**Source and sample.** Class P. Rutledge phone-game data, using the same players and repeat plays as GEN1. Two disjoint groups of 7,428 and 7,380 repeat players.

**Registered quantities.** Split by a fixed hash of player ID. Add first and second differences of the prediction-error history to its level. Compare matched held-out ratings on all three baselines. Resample whole players and shuffle the difference columns together within each play.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Fixed rate / player half 0 | 0.011141 [0.00984399, 0.0124965] | 7428 people | — | Predicted direction |
| Fixed rate / player half 0 / shuffled passes | 0 | 7428 people | 200 | Control |
| Training-selected rate / player half 0 | 0.00464176 [0.00411366, 0.00518646] | 7428 people | — | Predicted direction |
| Training-selected rate / player half 0 / shuffled passes | 0 | 7428 people | 200 | Control |
| Two rates / player half 0 | 0.00931067 [0.00811258, 0.010543] | 7428 people | — | Predicted direction |
| Two rates / player half 0 / shuffled passes | 0 | 7428 people | 200 | Control |
| Fixed rate / player half 1 | 0.00924122 [0.00795321, 0.0105008] | 7380 people | — | Predicted direction |
| Fixed rate / player half 1 / shuffled passes | 0 | 7380 people | 200 | Control |
| Training-selected rate / player half 1 | 0.00633893 [0.00537263, 0.00726202] | 7380 people | — | Predicted direction |
| Training-selected rate / player half 1 / shuffled passes | 0 | 7380 people | 200 | Control |
| Two rates / player half 1 | 0.0102436 [0.00887516, 0.0115909] | 7380 people | — | Predicted direction |
| Two rates / player half 1 / shuffled passes | 0 | 7380 people | 200 | Control |

**Verdict — met on all three bases.** All three gains cleared the margin in both player groups. No shuffled copy met the rule.

**Limit.** The same game and players supplied the original finding. A repeat play provides twelve ratings, and changes are derived from the same reward histories.

**Withholding and release condition.** All registered comparisons and control counts are included.

[Released table](W10-HLF2-GEN1-direct.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/HLF2-GEN1-direct.json)
