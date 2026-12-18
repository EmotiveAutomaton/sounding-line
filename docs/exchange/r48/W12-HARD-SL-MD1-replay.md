# W12-HARD-SL-MD1-replay · Does the independent check preserve the earlier estimate or sign?

**Registered prediction.** A check of coverage or implementation. No claim about people is tested.

**Source and sample.** Class P. Rutledge et al., Great Brain Experiment. CC0. Dryad doi:10.5061/dryad.prr4xgxkk. Exclude the 5,000 exploratory players by the original seed and omit constant training ratings.

**Registered quantities.** Select a fading rate on each player’s first ten ratings pooled across players. Compare squared error on the last two ratings with and without accumulated reward. Report the reduction divided by baseline error. Refit the rate on every draw.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Filed estimate | 0.00928198 [0.00701671, 0.0119423] | 36685 players | 440220 | Descriptive |
| Independent replay | 0.00928198 [0.00704054, 0.0119692] | 36685 players | 440220 | Descriptive |

**Verdict — reproduces.** The original split was fixed by seed. Agreement uses three decimal places. The new 95% interval draws whole players 2,000 times.

**Limit.** The same short game and bounded rating scale are used again. Agreement checks the calculation only.

**Withholding and release condition.** All registered aggregate results are reported. Individual records remain private.

[Released table](W12-HARD-SL-MD1-replay.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK12/HARD-SL-MD1-replay.json)
