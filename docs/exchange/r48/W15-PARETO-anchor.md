# W15-PARETO-anchor · Does the four-record bargaining reference reproduce at three decimals?

**Registered prediction.** The four-record gain should reproduce 0.188058 to three decimal places.

**Source and sample.** Class P. [Registered design](../../design/stage-15/week15/SHEET_2026-12-21.md). Chawla et al., CaSiNo, CC BY 4.0. Original full corpus only, both roles per dialogue.

**Registered quantities.** Count literal food, water and firewood mentions in the role’s own turns through record four. Preserve silence. Predict the role’s high priority from the other side of the table. Compare prior, add-one counts and multinomial logistic calibration in five dialogue folds. Bootstrap 2,000 dialogue means.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Calibrated mention gain | 0.188058 [0.161304, 0.214868] | 1030 nats per role | — | Control |
| Dialogues | 1030 |  dialogues | — | Control |
| Role records | 2060 |  roles | — | Control |
| No early issue mentions | 570 |  roles | — | Control |
| Prior loss | 1.10074 |  nats per role | — | Control |
| Raw counts loss | 0.964892 |  nats per role | — | Control |
| Calibrated counts loss | 0.912678 |  nats per role | — | Control |

**Verdict — description.** The reconstruction agreed on the checked quantities. Pursuit OPENED. Warrant DESCRIPTIVE ONLY.

**Limit.** Reproduction on the original dialogue folds checks the implementation. A repeated negotiator can still appear on both sides.

**Withholding and release condition.** Only aggregates across the eligible contributors are released. Source records, text, grouping keys and fitted weights stay local.

[Released table](W15-PARETO-anchor.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK15/PARETO-anchor.json)
