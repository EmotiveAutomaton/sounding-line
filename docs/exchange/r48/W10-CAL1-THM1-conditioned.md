# W10-CAL1-THM1-conditioned · At the observed building sizes (air conditioned), how often does the thermal fit detect a bend?

**Registered prediction.** Flat slopes should seldom meet either directional rule. The registered steepening and dulling settings should be distinguishable.

**Source and sample.** Class P. Round 41 pf_sensor_gap.py, using building counts from the ASHRAE Global Thermal Comfort Database II, version 2.1.0 (Földváry Ličina et al., 2018). 116 buildings and 11,738 votes define each simulated roster. Nine conditions, 30 repetitions per condition.

**Registered quantities.** Preserve the number of responses in each source building and simulate nine conditions, with 30 repetitions each. Use the supplied within-building ordered fit, a hinge at 2.5 degrees, 200 building bootstraps and 20 within-building shuffles on an estimable fit.

STEEP_1.2 / steep_met: 0.4 (30 simulated repetitions).

<details><summary>All 216 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| FLAT / dull_met | 0 | 30 simulated repetitions | — | Control |
| FLAT / dull_void | 0 | 30 simulated repetitions | — | Control |
| FLAT / kmed_med | -0.008639 | 30 simulated repetitions | — | Control |
| FLAT / kw_above | 0 | 30 simulated repetitions | — | Control |
| FLAT / kw_below | 0 | 30 simulated repetitions | — | Control |
| FLAT / kw_hi_med | 0.127398 | 30 simulated repetitions | — | Control |
| FLAT / kw_lo_med | -0.151001 | 30 simulated repetitions | — | Control |
| FLAT / kw_med | -0.019367 | 30 simulated repetitions | — | Control |
| FLAT / kw_true | -0 | 30 simulated repetitions | — | Control |
| FLAT / kwm_med | 0.085443 | 30 simulated repetitions | — | Control |
| FLAT / left_far_med | 22 | 30 simulated repetitions | — | Control |
| FLAT / left_nslope_med | 0 | 30 simulated repetitions | — | Control |
| FLAT / left_range_med | 2 | 30 simulated repetitions | — | Control |
| FLAT / left_slope_med | 0 | 30 simulated repetitions | — | Control |
| FLAT / missed_m02 | 0.466667 | 30 simulated repetitions | — | Control |
| FLAT / missed_m05 | 0.966667 | 30 simulated repetitions | — | Control |
| FLAT / ratio | 1 | 30 simulated repetitions | — | Control |
| FLAT / sh_dull_max | 0 | 30 simulated repetitions | — | Control |
| FLAT / sh_steep_max | 0 | 30 simulated repetitions | — | Control |
| FLAT / sh_void_mean | 20 | 30 simulated repetitions | — | Control |
| FLAT / steep_met | 0 | 30 simulated repetitions | — | Control |
| FLAT / steep_void | 0 | 30 simulated repetitions | — | Control |
| FLAT / used_med | 50 | 30 simulated repetitions | — | Control |
| FLAT / used_min | 45 | 30 simulated repetitions | — | Control |
| STEEP_1.1 / dull_met | 0 | 30 simulated repetitions | — | Control |
| STEEP_1.1 / dull_void | 0 | 30 simulated repetitions | — | Control |
| STEEP_1.1 / kmed_med | 0.061371 | 30 simulated repetitions | — | Control |
| STEEP_1.1 / kw_above | 0.2 | 30 simulated repetitions | — | Control |
| STEEP_1.1 / kw_below | 0 | 30 simulated repetitions | — | Control |
| STEEP_1.1 / kw_hi_med | 0.239439 | 30 simulated repetitions | — | Control |
| STEEP_1.1 / kw_lo_med | -0.058044 | 30 simulated repetitions | — | Control |
| STEEP_1.1 / kw_med | 0.085052 | 30 simulated repetitions | — | Control |
| STEEP_1.1 / kw_true | 0.059416 | 30 simulated repetitions | — | Control |
| STEEP_1.1 / kwm_med | 0.232588 | 30 simulated repetitions | — | Control |
| STEEP_1.1 / left_far_med | 23 | 30 simulated repetitions | — | Control |
| STEEP_1.1 / left_nslope_med | 0 | 30 simulated repetitions | — | Control |
| STEEP_1.1 / left_range_med | 2 | 30 simulated repetitions | — | Control |
| STEEP_1.1 / left_slope_med | 0 | 30 simulated repetitions | — | Control |
| STEEP_1.1 / missed_m02 | 0.233333 | 30 simulated repetitions | — | Control |
| STEEP_1.1 / missed_m05 | 0.766667 | 30 simulated repetitions | — | Control |
| STEEP_1.1 / ratio | 1.1 | 30 simulated repetitions | — | Control |
| STEEP_1.1 / sh_dull_max | 0 | 30 simulated repetitions | — | Control |
| STEEP_1.1 / sh_steep_max | 0 | 30 simulated repetitions | — | Control |
| STEEP_1.1 / sh_void_mean | 20 | 30 simulated repetitions | — | Control |
| STEEP_1.1 / steep_met | 0.2 | 30 simulated repetitions | — | Control |
| STEEP_1.1 / steep_void | 0 | 30 simulated repetitions | — | Control |
| STEEP_1.1 / used_med | 50 | 30 simulated repetitions | — | Control |
| STEEP_1.1 / used_min | 42 | 30 simulated repetitions | — | Control |
| STEEP_1.2 / dull_met | 0 | 30 simulated repetitions | — | Control |
| STEEP_1.2 / dull_void | 0 | 30 simulated repetitions | — | Control |
| STEEP_1.2 / kmed_med | 0.154272 | 30 simulated repetitions | — | Control |
| STEEP_1.2 / kw_above | 0.4 | 30 simulated repetitions | — | Control |
| STEEP_1.2 / kw_below | 0 | 30 simulated repetitions | — | Control |
| STEEP_1.2 / kw_hi_med | 0.307397 | 30 simulated repetitions | — | Control |
| STEEP_1.2 / kw_lo_med | -0.010675 | 30 simulated repetitions | — | Control |
| STEEP_1.2 / kw_med | 0.141479 | 30 simulated repetitions | — | Control |
| STEEP_1.2 / kw_true | 0.117262 | 30 simulated repetitions | — | Control |
| STEEP_1.2 / kwm_med | 0.282874 | 30 simulated repetitions | — | Control |
| STEEP_1.2 / left_far_med | 22.5 | 30 simulated repetitions | — | Control |
| STEEP_1.2 / left_nslope_med | 0 | 30 simulated repetitions | — | Control |
| STEEP_1.2 / left_range_med | 2 | 30 simulated repetitions | — | Control |
| STEEP_1.2 / left_slope_med | 0 | 30 simulated repetitions | — | Control |
| STEEP_1.2 / missed_m02 | 0.066667 | 30 simulated repetitions | — | Control |
| STEEP_1.2 / missed_m05 | 0.566667 | 30 simulated repetitions | — | Control |
| STEEP_1.2 / ratio | 1.2 | 30 simulated repetitions | — | Control |
| STEEP_1.2 / sh_dull_max | 0 | 30 simulated repetitions | — | Control |
| STEEP_1.2 / sh_steep_max | 0 | 30 simulated repetitions | — | Control |
| STEEP_1.2 / sh_void_mean | 20 | 30 simulated repetitions | — | Control |
| STEEP_1.2 / steep_met | 0.4 | 30 simulated repetitions | — | Control |
| STEEP_1.2 / steep_void | 0 | 30 simulated repetitions | — | Control |
| STEEP_1.2 / used_med | 50 | 30 simulated repetitions | — | Control |
| STEEP_1.2 / used_min | 45 | 30 simulated repetitions | — | Control |
| STEEP_1.5 / dull_met | 0 | 30 simulated repetitions | — | Control |
| STEEP_1.5 / dull_void | 0 | 30 simulated repetitions | — | Control |
| STEEP_1.5 / kmed_med | 0.325631 | 30 simulated repetitions | — | Control |
| STEEP_1.5 / kw_above | 0.966667 | 30 simulated repetitions | — | Control |
| STEEP_1.5 / kw_below | 0 | 30 simulated repetitions | — | Control |
| STEEP_1.5 / kw_hi_med | 0.500469 | 30 simulated repetitions | — | Control |
| STEEP_1.5 / kw_lo_med | 0.193042 | 30 simulated repetitions | — | Control |
| STEEP_1.5 / kw_med | 0.326956 | 30 simulated repetitions | — | Control |
| STEEP_1.5 / kw_true | 0.276797 | 30 simulated repetitions | — | Control |
| STEEP_1.5 / kwm_med | 0.449123 | 30 simulated repetitions | — | Control |
| STEEP_1.5 / left_far_med | 23 | 30 simulated repetitions | — | Control |
| STEEP_1.5 / left_nslope_med | 0 | 30 simulated repetitions | — | Control |
| STEEP_1.5 / left_range_med | 2 | 30 simulated repetitions | — | Control |
| STEEP_1.5 / left_slope_med | 0 | 30 simulated repetitions | — | Control |
| STEEP_1.5 / missed_m02 | 0 | 30 simulated repetitions | — | Control |
| STEEP_1.5 / missed_m05 | 0.033333 | 30 simulated repetitions | — | Control |
| STEEP_1.5 / ratio | 1.5 | 30 simulated repetitions | — | Control |
| STEEP_1.5 / sh_dull_max | 0 | 30 simulated repetitions | — | Control |
| STEEP_1.5 / sh_steep_max | 0 | 30 simulated repetitions | — | Control |
| STEEP_1.5 / sh_void_mean | 20 | 30 simulated repetitions | — | Control |
| STEEP_1.5 / steep_met | 0.966667 | 30 simulated repetitions | — | Control |
| STEEP_1.5 / steep_void | 0 | 30 simulated repetitions | — | Control |
| STEEP_1.5 / used_med | 49 | 30 simulated repetitions | — | Control |
| STEEP_1.5 / used_min | 45 | 30 simulated repetitions | — | Control |
| STEEP_2.0 / dull_met | 0 | 30 simulated repetitions | — | Control |
| STEEP_2.0 / dull_void | 0 | 30 simulated repetitions | — | Control |
| STEEP_2.0 / kmed_med | 0.606293 | 30 simulated repetitions | — | Control |
| STEEP_2.0 / kw_above | 1 | 30 simulated repetitions | — | Control |
| STEEP_2.0 / kw_below | 0 | 30 simulated repetitions | — | Control |
| STEEP_2.0 / kw_hi_med | 0.798577 | 30 simulated repetitions | — | Control |
| STEEP_2.0 / kw_lo_med | 0.46433 | 30 simulated repetitions | — | Control |
| STEEP_2.0 / kw_med | 0.611514 | 30 simulated repetitions | — | Control |
| STEEP_2.0 / kw_true | 0.509558 | 30 simulated repetitions | — | Control |
| STEEP_2.0 / kwm_med | 0.760944 | 30 simulated repetitions | — | Control |
| STEEP_2.0 / left_far_med | 23 | 30 simulated repetitions | — | Control |
| STEEP_2.0 / left_nslope_med | 0 | 30 simulated repetitions | — | Control |
| STEEP_2.0 / left_range_med | 2 | 30 simulated repetitions | — | Control |
| STEEP_2.0 / left_slope_med | 0 | 30 simulated repetitions | — | Control |
| STEEP_2.0 / missed_m02 | 0 | 30 simulated repetitions | — | Control |
| STEEP_2.0 / missed_m05 | 0 | 30 simulated repetitions | — | Control |
| STEEP_2.0 / ratio | 2 | 30 simulated repetitions | — | Control |
| STEEP_2.0 / sh_dull_max | 0 | 30 simulated repetitions | — | Control |
| STEEP_2.0 / sh_steep_max | 0 | 30 simulated repetitions | — | Control |
| STEEP_2.0 / sh_void_mean | 20 | 30 simulated repetitions | — | Control |
| STEEP_2.0 / steep_met | 1 | 30 simulated repetitions | — | Control |
| STEEP_2.0 / steep_void | 0 | 30 simulated repetitions | — | Control |
| STEEP_2.0 / used_med | 50 | 30 simulated repetitions | — | Control |
| STEEP_2.0 / used_min | 46 | 30 simulated repetitions | — | Control |
| DULL_0.8 / dull_met | 0.333333 | 30 simulated repetitions | — | Control |
| DULL_0.8 / dull_void | 0 | 30 simulated repetitions | — | Control |
| DULL_0.8 / kmed_med | -0.131346 | 30 simulated repetitions | — | Control |
| DULL_0.8 / kw_above | 0 | 30 simulated repetitions | — | Control |
| DULL_0.8 / kw_below | 0.333333 | 30 simulated repetitions | — | Control |
| DULL_0.8 / kw_hi_med | 0.013972 | 30 simulated repetitions | — | Control |
| DULL_0.8 / kw_lo_med | -0.28315 | 30 simulated repetitions | — | Control |
| DULL_0.8 / kw_med | -0.146075 | 30 simulated repetitions | — | Control |
| DULL_0.8 / kw_true | -0.126307 | 30 simulated repetitions | — | Control |
| DULL_0.8 / kwm_med | -0.01758 | 30 simulated repetitions | — | Control |
| DULL_0.8 / left_far_med | 21.5 | 30 simulated repetitions | — | Control |
| DULL_0.8 / left_nslope_med | 1 | 30 simulated repetitions | — | Control |
| DULL_0.8 / left_range_med | 2 | 30 simulated repetitions | — | Control |
| DULL_0.8 / left_slope_med | 0 | 30 simulated repetitions | — | Control |
| DULL_0.8 / missed_m02 | 0.033333 | 30 simulated repetitions | — | Control |
| DULL_0.8 / missed_m05 | 0.8 | 30 simulated repetitions | — | Control |
| DULL_0.8 / ratio | 0.8 | 30 simulated repetitions | — | Control |
| DULL_0.8 / sh_dull_max | 0 | 30 simulated repetitions | — | Control |
| DULL_0.8 / sh_steep_max | 0 | 30 simulated repetitions | — | Control |
| DULL_0.8 / sh_void_mean | 20 | 30 simulated repetitions | — | Control |
| DULL_0.8 / steep_met | 0 | 30 simulated repetitions | — | Control |
| DULL_0.8 / steep_void | 0 | 30 simulated repetitions | — | Control |
| DULL_0.8 / used_med | 50 | 30 simulated repetitions | — | Control |
| DULL_0.8 / used_min | 47 | 30 simulated repetitions | — | Control |
| COMPOSITION / dull_met | 0.033333 | 30 simulated repetitions | — | Control |
| COMPOSITION / dull_void | 0 | 30 simulated repetitions | — | Control |
| COMPOSITION / kmed_med | -0.024901 | 30 simulated repetitions | — | Control |
| COMPOSITION / kw_above | 0.066667 | 30 simulated repetitions | — | Control |
| COMPOSITION / kw_below | 0.033333 | 30 simulated repetitions | — | Control |
| COMPOSITION / kw_hi_med | 0.194649 | 30 simulated repetitions | — | Control |
| COMPOSITION / kw_lo_med | -0.165768 | 30 simulated repetitions | — | Control |
| COMPOSITION / kw_med | 0.005622 | 30 simulated repetitions | — | Control |
| COMPOSITION / kw_true | — | 30 simulated repetitions | — | Control |
| COMPOSITION / kwm_med | 0.059533 | 30 simulated repetitions | — | Control |
| COMPOSITION / left_far_med | 27 | 30 simulated repetitions | — | Control |
| COMPOSITION / left_nslope_med | 1 | 30 simulated repetitions | — | Control |
| COMPOSITION / left_range_med | 3.5 | 30 simulated repetitions | — | Control |
| COMPOSITION / left_slope_med | 2 | 30 simulated repetitions | — | Control |
| COMPOSITION / missed_m02 | 0.166667 | 30 simulated repetitions | — | Control |
| COMPOSITION / missed_m05 | 0.866667 | 30 simulated repetitions | — | Control |
| COMPOSITION / ratio | 1 | 30 simulated repetitions | — | Control |
| COMPOSITION / sh_dull_max | 0 | 30 simulated repetitions | — | Control |
| COMPOSITION / sh_steep_max | 0 | 30 simulated repetitions | — | Control |
| COMPOSITION / sh_void_mean | 20 | 30 simulated repetitions | — | Control |
| COMPOSITION / steep_met | 0.066667 | 30 simulated repetitions | — | Control |
| COMPOSITION / steep_void | 0 | 30 simulated repetitions | — | Control |
| COMPOSITION / used_med | 42 | 30 simulated repetitions | — | Control |
| COMPOSITION / used_min | 33 | 30 simulated repetitions | — | Control |
| NARROW / dull_met | 0 | 30 simulated repetitions | — | Control |
| NARROW / dull_void | 1 | 30 simulated repetitions | — | Control |
| NARROW / kmed_med | — | 30 simulated repetitions | — | Control |
| NARROW / kw_above | 0 | 30 simulated repetitions | — | Control |
| NARROW / kw_below | 0 | 30 simulated repetitions | — | Control |
| NARROW / kw_hi_med | — | 30 simulated repetitions | — | Control |
| NARROW / kw_lo_med | — | 30 simulated repetitions | — | Control |
| NARROW / kw_med | — | 30 simulated repetitions | — | Control |
| NARROW / kw_true | — | 30 simulated repetitions | — | Control |
| NARROW / kwm_med | — | 30 simulated repetitions | — | Control |
| NARROW / left_far_med | 73 | 30 simulated repetitions | — | Control |
| NARROW / left_nslope_med | 0 | 30 simulated repetitions | — | Control |
| NARROW / left_range_med | 1 | 30 simulated repetitions | — | Control |
| NARROW / left_slope_med | 0 | 30 simulated repetitions | — | Control |
| NARROW / missed_m02 | 0 | 30 simulated repetitions | — | Control |
| NARROW / missed_m05 | 0 | 30 simulated repetitions | — | Control |
| NARROW / ratio | 1 | 30 simulated repetitions | — | Control |
| NARROW / sh_dull_max | — | 30 simulated repetitions | — | Control |
| NARROW / sh_steep_max | — | 30 simulated repetitions | — | Control |
| NARROW / sh_void_mean | — | 30 simulated repetitions | — | Control |
| NARROW / steep_met | 0 | 30 simulated repetitions | — | Control |
| NARROW / steep_void | 1 | 30 simulated repetitions | — | Control |
| NARROW / used_med | 0 | 30 simulated repetitions | — | Control |
| NARROW / used_min | 0 | 30 simulated repetitions | — | Control |
| NONE / dull_met | 0 | 30 simulated repetitions | — | Control |
| NONE / dull_void | 1 | 30 simulated repetitions | — | Control |
| NONE / kmed_med | — | 30 simulated repetitions | — | Control |
| NONE / kw_above | 0 | 30 simulated repetitions | — | Control |
| NONE / kw_below | 0 | 30 simulated repetitions | — | Control |
| NONE / kw_hi_med | — | 30 simulated repetitions | — | Control |
| NONE / kw_lo_med | — | 30 simulated repetitions | — | Control |
| NONE / kw_med | — | 30 simulated repetitions | — | Control |
| NONE / kw_true | — | 30 simulated repetitions | — | Control |
| NONE / kwm_med | — | 30 simulated repetitions | — | Control |
| NONE / left_far_med | 8 | 30 simulated repetitions | — | Control |
| NONE / left_nslope_med | 10 | 30 simulated repetitions | — | Control |
| NONE / left_range_med | 10 | 30 simulated repetitions | — | Control |
| NONE / left_slope_med | 37.5 | 30 simulated repetitions | — | Control |
| NONE / missed_m02 | 0 | 30 simulated repetitions | — | Control |
| NONE / missed_m05 | 0 | 30 simulated repetitions | — | Control |
| NONE / ratio | 1 | 30 simulated repetitions | — | Control |
| NONE / sh_dull_max | — | 30 simulated repetitions | — | Control |
| NONE / sh_steep_max | — | 30 simulated repetitions | — | Control |
| NONE / sh_void_mean | — | 30 simulated repetitions | — | Control |
| NONE / steep_met | 0 | 30 simulated repetitions | — | Control |
| NONE / steep_void | 1 | 30 simulated repetitions | — | Control |
| NONE / used_med | 8 | 30 simulated repetitions | — | Control |
| NONE / used_min | 4 | 30 simulated repetitions | — | Control |

</details>

**Verdict — constructed sensitivity check.** With the air conditioned counts, the rule detected the 1.2 steepening setting in 12/30 simulations and the 0.8 dulling setting in 10/30. On flat slopes it called steepening in 0/30 and dulling in 0/30. With different building slopes but no bend inside a building, the corresponding counts were 2/30 and 1/30. Both directions fell below the sheet's one-half recovery threshold.

**Limit.** The simulation preserves vote counts. It generates temperatures and votes, so it can retain a different number of informative buildings from the survey. One repetition represents 3.3 percentage points. Where fitted, all 20 shuffled copies were void on average. The narrow-range and no-signal conditions were void throughout. Schweiker et al. (2017) found that people interpret thermal sensation scale steps unequally.

**Withholding and release condition.** All native numerical columns are filed. An empty estimate indicates an undefined simulation summary. The files contain aggregate statistics.

[Released table](W10-CAL1-THM1-conditioned.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/CAL1-THM1-conditioned.json)
