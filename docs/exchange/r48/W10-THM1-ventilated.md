# W10-THM1-ventilated · Does thermal sensation change slope beyond 2.5 degrees from neutral (naturally ventilated)?

**Registered prediction.** A far-to-near slope ratio above one indicates steepening. A ratio below one indicates dulling. The registered equivalence interval runs from 1/1.2 to 1.2.

**Source and sample.** Class P. Földváry Ličina et al., ASHRAE Global Thermal Comfort Database II (2018), version 2.1.0. CC BY 4.0. The SP3 projection contains operative temperatures and sensation votes. 21,974 responses across 74 buildings before operator eligibility. The retained fields establish building counts only. 37 buildings contributed a bend.

**Registered quantities.** Fit the ordered vote within each building on either side of its estimated neutral temperature. Pool the added far slope relative to the near slope. Bootstrap buildings and shuffle within buildings. The operator rounds fractional sensation votes to the nearest category.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| kappa_ratio_within | 0.914316 [0.614059, 1.24936] | 37 buildings | — | Descriptive |
| kappa_within | -0.0856838 [-0.385941, 0.249365] | 37 buildings | — | Descriptive |
| kappa_within_wmean | 0.270807 [-0.101056, 0.693161] | 37 buildings | — | Descriptive |
| n_obs | 21556 | 74 source buildings | — | Support |
| n_buildings | 63 | 74 source buildings | — | Support |
| n_left_slope | 2 | 74 source buildings | — | Support |
| n_left_range | 13 | 74 source buildings | — | Support |
| n_left_far | 10 | 74 source buildings | — | Support |
| n_left_fit | 0 | 74 source buildings | — | Support |
| n_left_near_slope | 1 | 74 source buildings | — | Support |
| n_used | 37 | 74 source buildings | — | Support |
| steeper_far shuffled passes | 0 | 200 shuffled copies | — | Control |
| duller_far shuffled passes | 0 | 200 shuffled copies | — | Control |
| Void shuffled fits | 200 | 200 shuffled copies | — | Control |

**Verdict — undecided.** duller far undecided; steeper far undecided. 200 of 200 shuffled fits lacked sufficient buildings. The made-world calibration bears on sensitivity.

**Limit.** Different people can contribute the near and far votes. Occupants who stay in an uncomfortable building may differ from those who leave. The handoff's flat and steep simulations showed a small upward ratio bias. With the naturally ventilated counts, the rule detected the 1.2 steepening setting in 25/30 simulations and the 0.8 dulling setting in 26/30. On flat slopes it called steepening in 2/30 and dulling in 1/30. With different building slopes but no bend inside a building, the corresponding counts were 1/30 and 1/30. Both directions exceeded the sheet's one-half recovery threshold. [Source-sized calibration](W10-CAL1-THM1-ventilated.md).

**Withholding and release condition.** Aggregate rates, intervals and support counts are reported. Building-level fits stay in the job.

[Released table](W10-THM1-ventilated.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/THM1-ventilated.json)
