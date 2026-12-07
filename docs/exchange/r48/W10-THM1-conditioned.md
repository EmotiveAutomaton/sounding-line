# W10-THM1-conditioned · Does thermal sensation change slope beyond 2.5 degrees from neutral (air conditioned)?

**Registered prediction.** A far-to-near slope ratio above one indicates steepening. A ratio below one indicates dulling. The registered equivalence interval runs from 1/1.2 to 1.2.

**Source and sample.** Class P. Földváry Ličina et al., ASHRAE Global Thermal Comfort Database II (2018), version 2.1.0. CC BY 4.0. The SP3 projection contains operative temperatures and sensation votes. 11,738 responses across 116 buildings before operator eligibility. The retained fields establish building counts only. 18 buildings contributed a bend.

**Registered quantities.** Fit the ordered vote within each building on either side of its estimated neutral temperature. Pool the added far slope relative to the near slope. Bootstrap buildings and shuffle within buildings. The operator rounds fractional sensation votes to the nearest category.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| n_obs | 10151 | 116 source buildings | — | Support |
| n_buildings | 75 | 116 source buildings | — | Support |
| n_left_slope | 4 | 116 source buildings | — | Support |
| n_left_range | 12 | 116 source buildings | — | Support |
| n_left_far | 41 | 116 source buildings | — | Support |
| n_left_fit | 0 | 116 source buildings | — | Support |
| n_left_near_slope | 0 | 116 source buildings | — | Support |
| n_used | 18 | 116 source buildings | — | Support |

**Verdict — void.** Only 18 buildings contributed a usable bend. The operator requires 30.

**Limit.** Different people can contribute the near and far votes. Occupants who stay in an uncomfortable building may differ from those who leave. The handoff's flat and steep simulations showed a small upward ratio bias.

**Withholding and release condition.** Aggregate rates, intervals and support counts are reported. Building-level fits stay in the job.

[Released table](W10-THM1-conditioned.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/THM1-conditioned.json)
