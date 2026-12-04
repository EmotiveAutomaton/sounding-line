# W9-HLF1-INV1-own-half1 · Do personal carry settings predict a last play better than another player’s settings?

**Registered prediction.** The personal settings beat another player’s for the simple carry, with the published base.

**Source and sample.** Class P. Rutledge et al., Great Brain Experiment, released repeat-play archive. 7,700 repeat players and 29,559 plays. Each row names the frequency band and its contributing players.

**Registered quantities.** Hold out the last play in each frequency band. Compare mean squared error for own, group and other-player settings with 2,000 whole-player draws. Positive gains favour the personal settings. Use the registered source-player SHA-256 split and the published base.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| 2 plays / with_base / b / own_beats_group | -1.79713 [-8.80676, 4.83095] | 4101 people | 49212 | Descriptive |
| 2 plays / with_base / b / own_beats_stranger | 37.7781 [29.2557, 45.8086] | 4101 people | 49212 | Predicted direction |
| 3 plays / with_base / b / own_beats_group | -7.5596 [-19.7356, 3.98834] | 1466 people | 17592 | Descriptive |
| 3 plays / with_base / b / own_beats_stranger | 30.0864 [14.8426, 45.107] | 1466 people | 17592 | Predicted direction |
| 4+ plays / with_base / b / own_beats_group | 2.88363 [-7.12556, 12.4678] | 2133 people | 25596 | Descriptive |
| 4+ plays / with_base / b / own_beats_stranger | 45.1425 [32.3195, 57.5166] | 2133 people | 25596 | Predicted direction |
| 4+ plays / with_base / b_k / own_beats_group | 4.50683 [-1.47384, 10.6289] | 2133 people | 25596 | Descriptive |
| 4+ plays / with_base / b_k / own_beats_stranger | 33.7265 [25.3252, 42.3116] | 2133 people | 25596 | Descriptive |

**Verdict — 3 of 3 registered comparisons met.** 2 plays / with_base / b / own_beats_stranger met. 3 plays / with_base / b / own_beats_stranger met. 4+ plays / with_base / b / own_beats_stranger met.

**Limit.** The game lasts minutes. The update model passed calibration only in the four-or-more band. Its settings can trade off. Halving the roster widens uncertainty.

**Withholding and release condition.** Only the approved aggregate table and its scope are reported.

[Released table](W9-HLF1-INV1-own-half1.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK9/HLF1-INV1-own-half1.json)
