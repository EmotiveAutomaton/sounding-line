# W17-NONFUNG-2b-cal · Does retaining stops protect the earlier-game placebo from selection?

**Registered prediction.** At most ten calls per two hundred synthetic panels in each null.

**Source and sample.** Class P. Constructed controls. No human contrast or individual history enters the released table. Each world uses 200 panels. Supported contrasts use 2,000 whole-cluster draws.

**Registered quantities.** Replay the original artificial histories and vary how directly fatigue affects stopping. Test the prior observation without conditioning on another game. Match player and rating loss and adjust for clock phase, order and rating gap. Check that the four next actions partition every origin. Resample whole players.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| preceding · null · calls | 10 | 200 panels | — | Control |
| preceding · null · mean full | 9600 | 200 panels | — | Control |
| preceding · null · mean prior | 8800 | 200 panels | — | Control |
| preceding · null · selected calls | 14 | 200 panels | — | Control |
| preceding · null · mean stop | 2949.39 | 200 panels | — | Control |
| preceding · null · mean supported | 1 | 200 panels | — | Control |
| fatigue · null · calls | 10 | 200 panels | — | Control |
| fatigue · null · mean full | 9600 | 200 panels | — | Control |
| fatigue · null · mean prior | 8800 | 200 panels | — | Control |
| fatigue · null · selected calls | 15 | 200 panels | — | Control |
| fatigue · null · mean stop | 3906.47 | 200 panels | — | Control |
| fatigue · null · mean supported | 1 | 200 panels | — | Control |

**Verdict — calibration passed.** All registered controls passed.

**Limit.** Both unrestricted readings share the same past. They are a consistency check, not independent replications. A difference in call rates cannot identify the cause of the earlier failure.

**Withholding and release condition.** No individual rows or keys. Require eleven contributors and safe differences for each reported human cell.

[Released table](W17-NONFUNG-2b-cal.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK17/NONFUNG-2b-cal.json)
