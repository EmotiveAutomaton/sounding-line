# W10-SEN2-THM1-hinge3 · Does thermal sensation change slope beyond 3 degrees from neutral (all)?

**Registered prediction.** A far-to-near slope ratio above one indicates steepening. A ratio below one indicates dulling. The registered equivalence interval runs from 1/1.2 to 1.2.

**Source and sample.** Class P. Földváry Ličina et al., ASHRAE Global Thermal Comfort Database II (2018), version 2.1.0. CC BY 4.0. The SP3 projection contains operative temperatures and sensation votes. 38,982 responses across 213 buildings before operator eligibility. The retained fields establish building counts only. 55 buildings contributed a bend.

**Registered quantities.** Fit the ordered vote within each building on either side of its estimated neutral temperature. Pool the added far slope relative to the near slope. Bootstrap buildings and shuffle within buildings. The operator rounds fractional sensation votes to the nearest category.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| kappa_ratio_within | 0.898808 [0.628793, 1.22011] | 55 buildings | — | Descriptive |
| kappa_within | -0.101192 [-0.371207, 0.220105] | 55 buildings | — | Descriptive |
| kappa_within_wmean | 0.196364 [-0.218319, 0.685492] | 55 buildings | — | Descriptive |
| n_obs | 36662 | 213 source buildings | — | Support |
| n_buildings | 153 | 213 source buildings | — | Support |
| n_left_slope | 6 | 213 source buildings | — | Support |
| n_left_range | 26 | 213 source buildings | — | Support |
| n_left_far | 63 | 213 source buildings | — | Support |
| n_left_fit | 0 | 213 source buildings | — | Support |
| n_left_near_slope | 3 | 213 source buildings | — | Support |
| n_used | 55 | 213 source buildings | — | Support |
| steeper_far shuffled passes | 0 | 200 shuffled copies | — | Control |
| duller_far shuffled passes | 0 | 200 shuffled copies | — | Control |
| Void shuffled fits | 200 | 200 shuffled copies | — | Control |

**Verdict — undecided.** duller far undecided; steeper far undecided. 200 of 200 shuffled fits lacked sufficient buildings. The made-world calibration bears on sensitivity.

**Limit.** Different people can contribute the near and far votes. Occupants who stay in an uncomfortable building may differ from those who leave. The handoff's flat and steep simulations showed a small upward ratio bias.

**Withholding and release condition.** Aggregate rates, intervals and support counts are reported. Building-level fits stay in the job.

[Released table](W10-SEN2-THM1-hinge3.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/SEN2-THM1-hinge3.json)
