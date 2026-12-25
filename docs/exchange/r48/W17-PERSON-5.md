# W17-PERSON-5 · Could the switch test rule out habit and missing observations?

**Registered prediction.** Under each simulated null the procedure should make at most ten calls in 200 panels.

**Source and sample.** Class P. Week 17 synthetic controls. The checks used no human outcomes. The check covers 400 simulated panels.

**Registered quantities.** Recount the binary decisions from every saved panel and compare each count separately with its registered limit.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Habit · false calls | 11 | 200 simulated panels | — | Control |
| Missing observations · false calls | 12 | 200 simulated panels | — | Control |

**Verdict — Held by calibration.** The control limit was exceeded in Habit, Missing observations.

**Limit.** This measures false alarms. It cannot establish or rule out changes in attention after a rule or setting change.

**Withholding and release condition.** No human effect was estimated. A new qualified test would be required.

[Released table](W17-PERSON-5.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK17/PERSON-5.json)
