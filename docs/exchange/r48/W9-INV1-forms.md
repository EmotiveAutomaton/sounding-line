# W9-INV1-forms · Does a carry weighted by distance from a player’s own reference predict ratings on their last play better than the three registered alternatives?

**Registered prediction.** With the published base included, the distance-weighted carry beats each of the three competing forms on held-out ratings.

**Source and sample.** Class P. Rutledge et al., Great Brain Experiment, released repeat-play archive. 15,463 repeat players, 59,291 plays and 711,492 ratings. 14,544 players had consecutive plays.

**Registered quantities.** Hold out each player’s last play. Fit the five registered carries with and without the certain and expected-value histories fitted on training plays. Compare held-out gains under 2,000 whole-player draws. The three primary contrasts compare form d with b, c and e respectively.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| published base / b_beats_level | 0.100259 [0.0956225, 0.104496] | 15463 people | 185556 | Descriptive |
| published base / b_k_beats_level | 0.0638983 [0.0604691, 0.0672421] | 15463 people | 185556 | Descriptive |
| published base / base_beats_level | 0.0191555 [0.0179091, 0.0203941] | 15463 people | 185556 | Descriptive |
| published base / bk_beats_b | -0.0363604 [-0.0386671, -0.0341467] | 15463 people | 185556 | Descriptive |
| published base / c_beats_b | -0.00125483 [-0.00231885, -0.00030846] | 15463 people | 185556 | Descriptive |
| published base / c_beats_level | 0.0990039 [0.0944858, 0.103269] | 15463 people | 185556 | Descriptive |
| published base / d_beats_b | -0.032418 [-0.0352118, -0.029517] | 15463 people | 185556 | Opposite direction |
| published base / d_beats_c | -0.0311632 [-0.0334607, -0.0287553] | 15463 people | 185556 | Opposite direction |
| published base / d_beats_e | -0.00790744 [-0.0109782, -0.00476906] | 15463 people | 185556 | Opposite direction |
| published base / d_beats_level | 0.0678407 [0.0640234, 0.0718042] | 15463 people | 185556 | Descriptive |
| published base / e_beats_b | -0.0245106 [-0.0266958, -0.0222573] | 15463 people | 185556 | Descriptive |
| published base / e_beats_bk | 0.0118498 [0.0109289, 0.0127442] | 15463 people | 185556 | Descriptive |
| published base / e_beats_level | 0.0757482 [0.0716976, 0.0796119] | 15463 people | 185556 | Descriptive |
| published base / r_beats_level | 0.117494 [0.112635, 0.121937] | 15463 people | 185556 | Descriptive |
| published base / g0 | 0.7 | 15463 people | — | Descriptive |
| published base / w_CR | 0.0677529 | 15463 people | — | Descriptive |
| published base / w_EV | 0.0447585 | 15463 people | — | Descriptive |
| published base / w_RPE | 0.113149 | 15463 people | — | Descriptive |
| without base / b_beats_level | 0.0989456 [0.0944491, 0.103136] | 15463 people | 185556 | Descriptive |
| without base / b_k_beats_level | 0.101813 [0.0970606, 0.106286] | 15463 people | 185556 | Descriptive |
| without base / bk_beats_b | 0.00286758 [0.000569061, 0.00530064] | 15463 people | 185556 | Descriptive |
| without base / c_beats_b | -0.00266946 [-0.00371833, -0.00172019] | 15463 people | 185556 | Descriptive |
| without base / c_beats_level | 0.0962762 [0.0918895, 0.100452] | 15463 people | 185556 | Descriptive |
| without base / d_beats_b | -0.0239576 [-0.0273037, -0.0206085] | 15463 people | 185556 | Descriptive |
| without base / d_beats_c | -0.0212881 [-0.0243607, -0.0181891] | 15463 people | 185556 | Descriptive |
| without base / d_beats_e | -0.0439049 [-0.0471941, -0.0404239] | 15463 people | 185556 | Descriptive |
| without base / d_beats_level | 0.074988 [0.0701557, 0.079539] | 15463 people | 185556 | Descriptive |
| without base / e_beats_b | 0.0199473 [0.0174226, 0.0225375] | 15463 people | 185556 | Descriptive |
| without base / e_beats_bk | 0.0170797 [0.015934, 0.0181676] | 15463 people | 185556 | Descriptive |
| without base / e_beats_level | 0.118893 [0.113738, 0.123983] | 15463 people | 185556 | Descriptive |

**Verdict — missed.** The registered three-way comparison was missed. The independent check covered 256 plays, with 0 disagreements between the two reconstructed histories.

**Limit.** This points game lasts minutes. The fitted reference and play outcomes can covary. The update share and the fading rate can trade off. The group fit does not settle repeatability within individual players.

**Withholding and release condition.** Only the approved aggregate table and its scope are reported.

[Released table](W9-INV1-forms.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK9/INV1-forms.json)
