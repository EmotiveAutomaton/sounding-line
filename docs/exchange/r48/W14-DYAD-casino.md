# W14-DYAD-casino · How much does a negotiator reveal in the first four records?

**Registered prediction.** Early mentions may beat a prior on a different dialogue.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). Chawla et al., CaSiNo, CC BY 4.0. Original full corpus only, both roles per dialogue.

**Registered quantities.** Count literal food, water and firewood mentions in the role’s own turns through record four. Preserve silence. Predict the role’s high priority from the other side of the table. Compare prior, add-one counts and multinomial logistic calibration in five dialogue folds. Bootstrap 2,000 dialogue means. [Operator](../../../runners/drive/cards/week14_casino.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Calibrated mention gain | 0.188058 [0.161304, 0.214868] | 1030 nats per role | — | Descriptive |
| Dialogues | 1030 |  dialogues | — | Descriptive |
| Role records | 2060 |  roles | — | Descriptive |
| No early issue mentions | 570 |  roles | — | Descriptive |
| Prior loss | 1.10074 |  nats per role | — | Descriptive |
| Raw counts loss | 0.964892 |  nats per role | — | Descriptive |
| Calibrated counts loss | 0.912678 |  nats per role | — | Descriptive |

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** Task priority is an assigned role attribute. Repeated people cannot be excluded. No personal transfer, trade benefit, strategy or causal inference.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-DYAD-casino.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/DYAD-casino.json)
