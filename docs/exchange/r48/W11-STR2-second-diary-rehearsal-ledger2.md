# W11-STR2-second-diary-rehearsal-ledger2 · Can the waiting stress comparison read both invented long diaries at both registered thresholds?

**Registered prediction.** Needs-driven stress and stress with an autonomous component should yield different carry ratios.

**Source and sample.** Class P. Round 42 preflight stress generator and original stress operator. Constructed data only. Two invented diaries of 500 people over 60 days, with six needs and 10% random day loss.

**Registered quantities.** One fixed seed per case. The OWN case gives 25% of stress variance to an autonomous component. Each call uses 2,000 person resamples and 200 shuffles of each kind. Carry is the association of stress across adjacent days. Its ratio compares carry after accounting for needs with carry before adjustment.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| OWN / explained | 0.287474 [0.276803, 0.298136] | 500 simulated people | 23931 | Descriptive |
| OWN / carry_s | 0.394305 [0.381495, 0.407243] | 500 simulated people | 23931 | Descriptive |
| OWN / carry_e | 0.237411 [0.223999, 0.251225] | 500 simulated people | 23931 | Descriptive |
| OWN / ratio | 0.602101 [0.577929, 0.626567] | 500 simulated people | 23931 | Descriptive |
| OWN / shuffles: positive at 0.5 | 0 | 200 shuffles | — | Control |
| OWN / shuffles_link: positive at 0.5 | 0 | 200 shuffles | — | Control |
| RESIDUAL / explained | 0.379982 [0.36957, 0.390387] | 500 simulated people | 23928 | Descriptive |
| RESIDUAL / carry_s | 0.323181 [0.310991, 0.336716] | 500 simulated people | 23928 | Descriptive |
| RESIDUAL / carry_e | 0.0439541 [0.0317011, 0.0565943] | 500 simulated people | 23928 | Descriptive |
| RESIDUAL / ratio | 0.136004 [0.100804, 0.170843] | 500 simulated people | 23928 | Descriptive |
| RESIDUAL / shuffles: positive at 0.5 | 0 | 200 shuffles | — | Control |
| RESIDUAL / shuffles_link: positive at 0.5 | 0 | 200 shuffles | — | Control |

**Verdict — constructed rehearsal completed.** OWN gave missed at 0.5 and missed at 0.25. RESIDUAL gave met at 0.5 and met at 0.25.

**Limit.** One generated diary per case exercises the input and decision rules. Detection rates and the behavior of human stress remain unknown.

**Withholding and release condition.** Only generated group statistics are reported.

[Released table](W11-STR2-second-diary-rehearsal-ledger2.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/STR2-second-diary-rehearsal-ledger2.json)
