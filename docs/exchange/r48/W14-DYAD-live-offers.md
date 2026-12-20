# W14-DYAD-live-offers · Do earlier proposals help predict the other negotiator’s highest priority beyond literal issue counts?

**Registered prediction.** An earlier proposal or refusal may help identify the highest priority beyond literal mentions.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Comparison and exclusions](../../design/stage-15/week14/DECISIONS.md). Chawla et al., CaSiNo (CC BY 4.0). Start at four public records. Keep both roles and all subsequent prefixes through the last preterminal state.

**Registered quantities.** Use a training prior, multinomial ridge on length, activity and mentions, then proposal totals, latest requests and rejected quantities. Hold out dialogues in five folds and repeat. Average within dialogue. Resample 2,000 dialogue means. The four-record slice uses the same models. [Operator](../../../runners/drive/cards/week14_decision.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Dialogues | 1030 |  dialogues | — | Descriptive |
| Role prefixes | 20354 |  prefixes | — | Descriptive |
| No earlier rejection at four | 2060 |  roles | — | Descriptive |
| With own proposal | 1768 |  prefixes | — | Descriptive |
| All offer gain | 0.00899056 [0.00515621, 0.0131828] | 1030 nats per role prefix | — | Descriptive |
| All Prior loss | 1.09991 |  nats per role prefix | — | Descriptive |
| All Mentions loss | 0.969343 |  nats per role prefix | — | Descriptive |
| All With offers loss | 0.960352 |  nats per role prefix | — | Descriptive |
| At four offer gain | 0.00377147 [0.00238871, 0.00512293] | 1030 nats per role prefix | — | Descriptive |
| At four Prior loss | 1.09991 |  nats per role prefix | — | Descriptive |
| At four Mentions loss | 0.955842 |  nats per role prefix | — | Descriptive |
| At four With offers loss | 0.952071 |  nats per role prefix | — | Descriptive |
| All repeated gain | 0.0093345 |  nats per role prefix | — | Descriptive |
| At four repeated gain | 0.00289914 |  nats per role prefix | — | Descriptive |

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** Records differ in length and offer opportunities. Repeated people cannot be separated. No randomization, welfare or strategic inference.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-DYAD-live-offers.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/DYAD-live-offers.json)
