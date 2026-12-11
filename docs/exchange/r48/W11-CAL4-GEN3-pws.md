# W11-CAL4-GEN3-pws · Can the cleaning-game schedule detect a planted opposing contribution from earlier progress?

**Registered prediction.** At most one tenth of null worlds and at least half of worlds at the smallest plant should pass. Use the larger of 0.10 and the 95th percentile of the null opposing-weight ratio.

**Source and sample.** Class P. PowerWash Simulator Research Edition, Vuorre and colleagues, CC0 1.0. The calibration uses the Round 42 invented progress world. 1,024 distinct players contributed 9,485 scheduled mood ratings in 1,622 eligible sessions.

**Registered quantities.** Use the observed counts, response positions, shared players and within-session signal fraction. Shuffle only actual progress intervals within their own session. The dated return identifies the exact simulation script and difference whenever the simulation ran.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Eligible players | 1024 | 1024 people | 9485 | Support |
| Eligible sessions | 1622 | 1024 people | 9485 | Support |
| Within-session signal share used to set simulation noise | 0.0012936 | 1024 people | 9485 | Descriptive |
| Calibrated negative-lobe margin | 0.961642 | 1024 invented players per world | — | Descriptive |
| Plant 0.0 / Worlds meeting the criterion | 0.02 | 100 invented worlds | — | Control |
| Plant 0.0 / Void worlds | 0.06 | 100 invented worlds | — | Control |
| Plant 0.0 / shuffled passes | 0 | 2000 shuffles | — | Control |
| Plant 0.1 / Worlds meeting the criterion | 0.05 | 100 invented worlds | — | Control |
| Plant 0.1 / Void worlds | 0.06 | 100 invented worlds | — | Control |
| Plant 0.1 / shuffled passes | 1 | 2000 shuffles | — | Control |
| Plant 0.2 / Worlds meeting the criterion | 0.09 | 100 invented worlds | — | Control |
| Plant 0.2 / Void worlds | 0.12 | 100 invented worlds | — | Control |
| Plant 0.2 / shuffled passes | 2 | 2000 shuffles | — | Control |
| Plant 0.4 / Worlds meeting the criterion | 0.11 | 100 invented worlds | — | Control |
| Plant 0.4 / Void worlds | 0.11 | 100 invented worlds | — | Control |
| Plant 0.4 / shuffled passes | 4 | 2000 shuffles | — | Control |

**Verdict — source calibration filed.** The null passed in 2 of 100 worlds. The smallest plant passed in 5 of 100.

**Limit.** Only scheduled mood responses are sampled. Uniform simulated progress and a linear immediate signal are assumptions of the supplied world.

**Withholding and release condition.** The released table contains group summaries. The dated record preserves the operator output, including unavailable estimates.

[Released table](W11-CAL4-GEN3-pws.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/CAL4-GEN3-pws.json)
