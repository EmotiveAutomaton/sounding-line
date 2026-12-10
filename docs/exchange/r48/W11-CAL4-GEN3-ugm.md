# W11-CAL4-GEN3-ugm · Can the offers-game kernel detect a planted older-offer effect?

**Registered prediction.** False positives at most 0.10 and at least 0.50 recovery at the smallest plant. Use the greater of 0.10 and the null 95th percentile.

**Source and sample.** Class P. Round 42 every-trial made world matched to Heffner, Son and FeldmanHall Study 1. 201 invented responders in each world, 20 trials per responder. The real source contributes only its shape and noise setting.

**Registered quantities.** Use the supplied every-trial world at the original responder count, trial length and observed current-offer signal share. Run the four registered plants with their original seeds.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Calibrated negative-lobe margin | 0.1 | 201 invented responders per world | — | Descriptive |
| Real within-play signal fraction used to set noise | 0.741261 | 201 people | 4020 | Descriptive |
| Simulation noise standard deviation | 1.70551 | 201 invented responders per world | — | Descriptive |
| Plant 0.0 / worlds meeting criterion | 0.05 | 201 invented responders per world | 100 | Control |
| Plant 0.0 / worlds void | 0 | 201 invented responders per world | 100 | Control |
| Plant 0.0 / shuffled passes | 1 | 201 invented responders per world | 2000 | Control |
| Plant 0.1 / worlds meeting criterion | 1 | 201 invented responders per world | 100 | Control |
| Plant 0.1 / worlds void | 0 | 201 invented responders per world | 100 | Control |
| Plant 0.1 / shuffled passes | 16 | 201 invented responders per world | 2000 | Control |
| Plant 0.2 / worlds meeting criterion | 1 | 201 invented responders per world | 100 | Control |
| Plant 0.2 / worlds void | 0 | 201 invented responders per world | 100 | Control |
| Plant 0.2 / shuffled passes | 31 | 201 invented responders per world | 2000 | Control |
| Plant 0.4 / worlds meeting criterion | 1 | 201 invented responders per world | 100 | Control |
| Plant 0.4 / worlds void | 0 | 201 invented responders per world | 100 | Control |
| Plant 0.4 / shuffled passes | 31 | 201 invented responders per world | 2000 | Control |

**Verdict — source calibration filed.** The no-plant world met in 5 of 100 simulations and the smallest plant met in 100 of 100. The margin and shuffle counts are shown in the table.

**Limit.** The offer alone estimates the within-player signal in this one-session game.

**Withholding and release condition.** Only group summaries are filed. Participant keys and trial histories are absent. The closest actual-offer comparison is UGM1; the phone-game precedent is Rutledge et al. (2014).

[Released table](W11-CAL4-GEN3-ugm.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/CAL4-GEN3-ugm.json)
