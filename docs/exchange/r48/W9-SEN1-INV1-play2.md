# W9-SEN1-INV1-play2 · Does the distance-weighted form still beat all three other carry forms under this setting?

**Registered prediction.** The original prediction requires three positive lower interval bounds. The sensitivity check has no separate prediction.

**Source and sample.** Class P. Rutledge et al., Great Brain Experiment, original repeat-play archive. 15,463 players and 185,556 held-out ratings.

**Registered quantities.** Hold out repeat play 2 and train on earlier plays only. Retain the published reward histories and resample whole players 2,000 times.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| b_beats_level | 0.113167 [0.108767, 0.117161] | 15463 people | 185556 | Descriptive |
| b_k_beats_level | 0.0388702 [0.036851, 0.0407055] | 15463 people | 185556 | Descriptive |
| bk_beats_b | -0.0742966 [-0.0775017, -0.0710623] | 15463 people | 185556 | Descriptive |
| c_beats_b | -0.00093981 [-0.00190157, 4.5306e-05] | 15463 people | 185556 | Descriptive |
| c_beats_level | 0.112227 [0.107944, 0.116257] | 15463 people | 185556 | Descriptive |
| d_beats_b | -0.0367507 [-0.0396494, -0.0337532] | 15463 people | 185556 | Descriptive |
| d_beats_c | -0.0358109 [-0.0382207, -0.0333434] | 15463 people | 185556 | Descriptive |
| d_beats_e | -0.00272147 [-0.00575216, 0.00024477] | 15463 people | 185556 | Descriptive |
| d_beats_level | 0.076416 [0.072469, 0.0804122] | 15463 people | 185556 | Descriptive |
| e_beats_b | -0.0340293 [-0.0362057, -0.0318607] | 15463 people | 185556 | Descriptive |
| e_beats_bk | 0.0402673 [0.0380671, 0.0423477] | 15463 people | 185556 | Descriptive |
| e_beats_level | 0.0791375 [0.0758434, 0.0822726] | 15463 people | 185556 | Descriptive |
| g0 | 0.7 | 15463 people | — | Descriptive |
| w_CR | 0.0668331 | 15463 people | — | Descriptive |
| w_EV | 0.0452664 | 15463 people | — | Descriptive |
| w_RPE | 0.107429 | 15463 people | — | Descriptive |

**Verdict — missed.** The joint result was missed. The registered parent was missed.

**Limit.** Players who return for later plays are a selected group. Each check changes just one setting.

**Withholding and release condition.** Only the approved aggregate table and its scope are reported.

[Released table](W9-SEN1-INV1-play2.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK9/SEN1-INV1-play2.json)
