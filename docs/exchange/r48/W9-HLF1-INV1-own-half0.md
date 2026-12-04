# W9-HLF1-INV1-own-half0 · Do personal carry settings predict a last play better than another player’s settings?

**Registered prediction.** The personal settings beat another player’s for the simple carry, with the published base.

**Source and sample.** Class P. Rutledge et al., Great Brain Experiment, released repeat-play archive. 7,763 repeat players and 29,732 plays. Each row names the frequency band and its contributing players.

**Registered quantities.** Hold out the last play in each frequency band. Compare mean squared error for own, group and other-player settings with 2,000 whole-player draws. Positive gains favour the personal settings. Use the registered source-player SHA-256 split and the published base.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| 2 plays / with_base / b / own_beats_group | -11.2279 [-19.1315, -3.71535] | 4128 people | 49536 | Descriptive |
| 2 plays / with_base / b / own_beats_stranger | 28.4948 [19.9034, 37.075] | 4128 people | 49536 | Predicted direction |
| 3 plays / with_base / b / own_beats_group | -8.56834 [-20.5388, 3.24785] | 1528 people | 18336 | Descriptive |
| 3 plays / with_base / b / own_beats_stranger | 47.5372 [32.0975, 64.8634] | 1528 people | 18336 | Predicted direction |
| 4+ plays / with_base / b / own_beats_group | -2.42617 [-11.0857, 5.82338] | 2107 people | 25284 | Descriptive |
| 4+ plays / with_base / b / own_beats_stranger | 26.6838 [16.1744, 37.2832] | 2107 people | 25284 | Predicted direction |
| 4+ plays / with_base / b_k / own_beats_group | 3.25491 [-1.89928, 8.32703] | 2107 people | 25284 | Descriptive |
| 4+ plays / with_base / b_k / own_beats_stranger | 26.2553 [19.0203, 33.3177] | 2107 people | 25284 | Descriptive |

**Verdict — 3 of 3 registered comparisons met.** 2 plays / with_base / b / own_beats_stranger met. 3 plays / with_base / b / own_beats_stranger met. 4+ plays / with_base / b / own_beats_stranger met.

**Limit.** The game lasts minutes. The update model passed calibration only in the four-or-more band. Its settings can trade off. Halving the roster widens uncertainty.

**Withholding and release condition.** Only the approved aggregate table and its scope are reported.

[Released table](W9-HLF1-INV1-own-half0.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK9/HLF1-INV1-own-half0.json)
