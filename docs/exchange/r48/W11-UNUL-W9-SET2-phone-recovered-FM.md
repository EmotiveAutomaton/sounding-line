# W11-UNUL-W9-SET2-phone-recovered-FM · Does fitting each returning player’s response to surprise improve prediction of withheld mood ratings?

**Registered prediction.** A personal response should reduce prediction error beyond a shared response. The original interval must lie above the simulated margin to support that prediction.

**Source and sample.** Class P. Rutledge et al., Great Brain Experiment. Repeat, first-play and frequent-player panels. The main comparison covers 15,463 returning players, including 4,240 who played at least four times. The first-play comparison covers 12,715 players.

**Registered quantities.** Kept the recorded reward histories, clocks and train/test split. Simulated a common response to surprise with no personal slope. Refit every held-out comparison on each population. Each margin uses the 95th percentile of 20 absolute estimates. Both fits include a personal baseline. A positive gain means less prediction error when the response to surprise can vary by player. Each panel uses the same 20 simulated populations for all three models.

repeat_surprise / could not say: 0.21949 [-0.858137, 1.03433] (15463 people).

<details><summary>All 36 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| repeat_surprise / could not say | 0.21949 [-0.858137, 1.03433] | 15463 people | 711492 | Descriptive |
| repeat_surprise / absolute chance margin | 0.000166958 | 20 worlds | — | Control |
| repeat_surprise / signed null median | 0 | 20 worlds | — | Control |
| repeat_surprise / defined refits | 20 | 20 worlds | — | Control |
| heldout_first_surprise / kept | 0.895365 [0.301906, 1.28038] | 12715 people | 152580 | Descriptive |
| heldout_first_surprise / absolute chance margin | 0.00681798 | 20 worlds | — | Control |
| heldout_first_surprise / signed null median | 0 | 20 worlds | — | Control |
| heldout_first_surprise / defined refits | 20 | 20 worlds | — | Control |
| heldout_first_standard / gone | 0.520116 [0.381959, 0.669694] | 12715 people | 152580 | Descriptive |
| heldout_first_standard / absolute chance margin | 1.32841 | 20 worlds | — | Control |
| heldout_first_standard / signed null median | -0.795524 | 20 worlds | — | Control |
| heldout_first_standard / defined refits | 20 | 20 worlds | — | Control |
| heldout_first_gains_losses / kept | 0.624238 [0.492719, 0.747978] | 12715 people | 152580 | Descriptive |
| heldout_first_gains_losses / absolute chance margin | 0.207516 | 20 worlds | — | Control |
| heldout_first_gains_losses / signed null median | -0.0162592 | 20 worlds | — | Control |
| heldout_first_gains_losses / defined refits | 20 | 20 worlds | — | Control |
| repeat_standard / kept | 0.332903 [0.0485311, 0.608116] | 15463 people | 711492 | Descriptive |
| repeat_standard / absolute chance margin | 0.0417175 | 20 worlds | — | Control |
| repeat_standard / signed null median | -0.00153964 | 20 worlds | — | Control |
| repeat_standard / defined refits | 20 | 20 worlds | — | Control |
| repeat_gains_losses / could not say | -0.0370872 [-0.94938, 0.594775] | 15463 people | 711492 | Descriptive |
| repeat_gains_losses / absolute chance margin | 0.000220927 | 20 worlds | — | Control |
| repeat_gains_losses / signed null median | -3.46945e-18 | 20 worlds | — | Control |
| repeat_gains_losses / defined refits | 20 | 20 worlds | — | Control |
| four_or_more_surprise / kept | 0.54699 [0.261689, 0.889052] | 4240 people | 406212 | Descriptive |
| four_or_more_surprise / absolute chance margin | 0.000128328 | 20 worlds | — | Control |
| four_or_more_surprise / signed null median | -3.71248e-05 | 20 worlds | — | Control |
| four_or_more_surprise / defined refits | 20 | 20 worlds | — | Control |
| four_or_more_standard / could not say | 0.404389 [-0.330822, 0.995003] | 4240 people | 406212 | Descriptive |
| four_or_more_standard / absolute chance margin | 0.0115783 | 20 worlds | — | Control |
| four_or_more_standard / signed null median | -0.00160932 | 20 worlds | — | Control |
| four_or_more_standard / defined refits | 20 | 20 worlds | — | Control |
| four_or_more_gains_losses / could not say | 0.238182 [-0.355783, 0.669833] | 4240 people | 406212 | Descriptive |
| four_or_more_gains_losses / absolute chance margin | 0.000531485 | 20 worlds | — | Control |
| four_or_more_gains_losses / signed null median | -0.000130946 | 20 worlds | — | Control |
| four_or_more_gains_losses / defined refits | 20 | 20 worlds | — | Control |

</details>

**Verdict — could not say.** The repeat-player interval includes both gains and losses beyond the simulated margin. The subset with at least four plays cleared its margin. The main comparison remains inconclusive.

**Limit.** Only the surprise model matches the generator directly. Extra predictor fits are sensitivity checks. The subset overlaps the main sample. This comparison cannot tell us whether playing more helped.

**Withholding and release condition.** Only aggregate evidence is released. Individual records and scores stay local.

[Released table](W11-UNUL-W9-SET2-phone-recovered-FM.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/UNUL-W9-SET2-phone-recovered-FM.json)
