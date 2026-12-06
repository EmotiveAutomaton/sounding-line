# W10-HLF2-GEN1-combined · Does the reward-history gain recur in both player halves?

**Registered prediction.** Adding first and second differences increases held-out skill above the registered 0.002 margin with a positive interval.

**Source and sample.** Class P. Rutledge phone-game data, using the same players and repeat plays as GEN1. Two disjoint groups of 7,428 and 7,380 repeat players.

**Registered quantities.** Split by a fixed hash of player ID. Add first and second differences of reward histories to their levels. Compare matched held-out ratings on all three baselines. Resample whole players and shuffle the difference columns together within each play.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Fixed rate / player half 0 | 0.0143177 [0.0128086, 0.0158899] | 7428 people | — | Predicted direction |
| Fixed rate / player half 0 / shuffled passes | 0 | 7428 people | 200 | Control |
| Training-selected rate / player half 0 | 0.00612337 [0.00546814, 0.00678617] | 7428 people | — | Predicted direction |
| Training-selected rate / player half 0 / shuffled passes | 0 | 7428 people | 200 | Control |
| Two rates / player half 0 | 0.0116322 [0.0102759, 0.0129865] | 7428 people | — | Predicted direction |
| Two rates / player half 0 / shuffled passes | 0 | 7428 people | 200 | Control |
| Fixed rate / player half 1 | 0.0115766 [0.0100859, 0.0130259] | 7380 people | — | Predicted direction |
| Fixed rate / player half 1 / shuffled passes | 0 | 7380 people | 200 | Control |
| Training-selected rate / player half 1 | 0.00813233 [0.00702696, 0.0092101] | 7380 people | — | Predicted direction |
| Training-selected rate / player half 1 / shuffled passes | 0 | 7380 people | 200 | Control |
| Two rates / player half 1 | 0.0121515 [0.0106759, 0.0136314] | 7380 people | — | Predicted direction |
| Two rates / player half 1 / shuffled passes | 0 | 7380 people | 200 | Control |

**Verdict — met on all three bases.** All three gains cleared the margin in both player groups. No shuffled copy met the rule.

**Limit.** The same game and players supplied the original finding. A repeat play provides twelve ratings, and changes are derived from the same reward histories.

**Withholding and release condition.** All registered comparisons and control counts are included.

[Released table](W10-HLF2-GEN1-combined.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/HLF2-GEN1-combined.json)
