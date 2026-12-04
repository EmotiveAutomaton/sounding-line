# W9-INV1-own · Do personal carry settings predict a last play better than another player’s settings?

**Registered prediction.** The personal settings beat another player’s for the simple carry, with the published base.

**Source and sample.** Class P. Rutledge et al., Great Brain Experiment, released repeat-play archive. 15,463 repeat players and 59,291 plays. Each row names the frequency band and its contributing players.

**Registered quantities.** Hold out the last play in each frequency band. Compare mean squared error for own, group and other-player settings with 2,000 whole-player draws. Positive gains favour the personal settings.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| 2 plays / with_base / b / own_beats_group | -6.5774 [-11.8573, -1.56329] | 8229 people | 98748 | Descriptive |
| 2 plays / with_base / b / own_beats_stranger | 29.3028 [22.671, 36.6916] | 8229 people | 98748 | Predicted direction |
| 2 plays / without_base / b / own_beats_group | -6.12411 [-11.3459, -1.10597] | 8229 people | 98748 | Descriptive |
| 2 plays / without_base / b / own_beats_stranger | 29.948 [23.4893, 37.0117] | 8229 people | 98748 | Descriptive |
| 3 plays / with_base / b / own_beats_group | -8.18245 [-16.9762, 0.204278] | 2994 people | 35928 | Descriptive |
| 3 plays / with_base / b / own_beats_stranger | 44.4477 [31.7058, 57.7742] | 2994 people | 35928 | Predicted direction |
| 3 plays / without_base / b / own_beats_group | -8.31407 [-16.7253, -0.0606047] | 2994 people | 35928 | Descriptive |
| 3 plays / without_base / b / own_beats_stranger | 45.3303 [32.7277, 58.0178] | 2994 people | 35928 | Descriptive |
| 4+ plays / with_base / b / own_beats_group | 0.697307 [-6.00642, 6.95702] | 4240 people | 50880 | Descriptive |
| 4+ plays / with_base / b / own_beats_stranger | 36.1524 [28.2771, 44.0632] | 4240 people | 50880 | Predicted direction |
| 4+ plays / with_base / b_k / own_beats_group | 4.54236 [0.432585, 8.61475] | 4240 people | 50880 | Descriptive |
| 4+ plays / with_base / b_k / own_beats_stranger | 31.524 [26.2088, 36.6487] | 4240 people | 50880 | Descriptive |
| 4+ plays / without_base / b / own_beats_group | 1.23233 [-5.3836, 7.59404] | 4240 people | 50880 | Descriptive |
| 4+ plays / without_base / b / own_beats_stranger | 36.9465 [29.0907, 44.8717] | 4240 people | 50880 | Descriptive |
| 4+ plays / without_base / b_k / own_beats_group | 3.44823 [-0.770029, 7.54921] | 4240 people | 50880 | Descriptive |
| 4+ plays / without_base / b_k / own_beats_stranger | 32.5213 [27.0007, 37.861] | 4240 people | 50880 | Descriptive |

**Verdict — 3 of 3 registered comparisons met.** 2 plays / with_base / b / own_beats_stranger met. 3 plays / with_base / b / own_beats_stranger met. 4+ plays / with_base / b / own_beats_stranger met.

**Limit.** The game lasts minutes. The update model passed calibration only in the four-or-more band. Its settings can trade off.

**Withholding and release condition.** Only the approved aggregate table and its scope are reported.

[Released table](W9-INV1-own.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK9/INV1-own.json)
