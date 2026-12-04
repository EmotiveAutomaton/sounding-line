# W9-INV1-first · Does distance-weighted carry beat the alternatives under this play selection?

**Registered prediction.** With the published base, distance weighting beats each of the three registered alternatives.

**Source and sample.** Class P. Rutledge et al., Great Brain Experiment, original repeat-play release. 15,463 eligible repeat players before the play selection. Each table row gives its contributing players and held-out ratings.

**Registered quantities.** Hold out the first play and fit on later plays. Compare held-out gains with and without the published reward histories, using 2,000 whole-player draws.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| first held out / with_base / b_beats_level | 0.108047 [0.103443, 0.11267] | 15463 people | 185556 | Descriptive |
| first held out / with_base / b_k_beats_level | 0.0651577 [0.0614749, 0.0686361] | 15463 people | 185556 | Descriptive |
| first held out / with_base / base_beats_level | 0.0178634 [0.0166327, 0.0191348] | 15463 people | 185556 | Descriptive |
| first held out / with_base / bk_beats_b | -0.0428894 [-0.0453012, -0.0405534] | 15463 people | 185556 | Descriptive |
| first held out / with_base / c_beats_b | -0.000617392 [-0.00170428, 0.000433542] | 15463 people | 185556 | Descriptive |
| first held out / with_base / c_beats_level | 0.10743 [0.102754, 0.11187] | 15463 people | 185556 | Descriptive |
| first held out / with_base / d_beats_b | -0.0414914 [-0.0448392, -0.0380208] | 15463 people | 185556 | Descriptive |
| first held out / with_base / d_beats_c | -0.040874 [-0.0435702, -0.0379534] | 15463 people | 185556 | Descriptive |
| first held out / with_base / d_beats_e | -0.0113218 [-0.014834, -0.0077641] | 15463 people | 185556 | Descriptive |
| first held out / with_base / d_beats_level | 0.0665557 [0.0619827, 0.0709583] | 15463 people | 185556 | Descriptive |
| first held out / with_base / e_beats_b | -0.0301696 [-0.0325071, -0.0278617] | 15463 people | 185556 | Descriptive |
| first held out / with_base / e_beats_bk | 0.0127198 [0.0116524, 0.0137251] | 15463 people | 185556 | Descriptive |
| first held out / with_base / e_beats_level | 0.0778775 [0.0736096, 0.0819992] | 15463 people | 185556 | Descriptive |
| first held out / with_base / r_beats_level | 0.12398 [0.119013, 0.128608] | 15463 people | 185556 | Descriptive |
| first held out / with_base / g0 | 0.7 | 15463 people | — | Descriptive |
| first held out / with_base / w_CR | 0.0692845 | 15463 people | — | Descriptive |
| first held out / with_base / w_EV | 0.0451908 | 15463 people | — | Descriptive |
| first held out / with_base / w_RPE | 0.115177 | 15463 people | — | Descriptive |
| first held out / without_base / b_beats_level | 0.105177 [0.100656, 0.109734] | 15463 people | 185556 | Descriptive |
| first held out / without_base / b_k_beats_level | 0.104199 [0.0993362, 0.108892] | 15463 people | 185556 | Descriptive |
| first held out / without_base / bk_beats_b | -0.000977782 [-0.00346411, 0.00143163] | 15463 people | 185556 | Descriptive |
| first held out / without_base / c_beats_b | 0 [-2.22045e-16, 2.22045e-16] | 15463 people | 185556 | Descriptive |
| first held out / without_base / c_beats_level | 0.105177 [0.100656, 0.109734] | 15463 people | 185556 | Descriptive |
| first held out / without_base / d_beats_b | -0.0334497 [-0.0373711, -0.0295179] | 15463 people | 185556 | Descriptive |
| first held out / without_base / d_beats_c | -0.0334497 [-0.0373711, -0.0295179] | 15463 people | 185556 | Descriptive |
| first held out / without_base / d_beats_e | -0.0515829 [-0.0554126, -0.047664] | 15463 people | 185556 | Descriptive |
| first held out / without_base / d_beats_level | 0.071727 [0.0664731, 0.0770508] | 15463 people | 185556 | Descriptive |
| first held out / without_base / e_beats_b | 0.0181332 [0.0155997, 0.0207779] | 15463 people | 185556 | Descriptive |
| first held out / without_base / e_beats_bk | 0.019111 [0.017845, 0.0203046] | 15463 people | 185556 | Descriptive |
| first held out / without_base / e_beats_level | 0.12331 [0.117844, 0.128495] | 15463 people | 185556 | Descriptive |

**Verdict — registered play selection.** first held out: missed (missed, missed, missed against b, c and e).

**Limit.** Play count selects people who returned to the game. Predicting an earlier play from later plays is a retrospective check.

**Withholding and release condition.** Only the approved aggregate table and its scope are reported.

[Released table](W9-INV1-first.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK9/INV1-first.json)
