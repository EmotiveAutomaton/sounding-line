# W14-OVERLAY-history-lead · Does a personal feedback interaction beat a selected history rival on the lead clock?

**Registered prediction.** Future draws cannot support a forecast. Similar improvement would weaken timing specificity.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Comparison and exclusions](../../design/stage-15/week14/HISTORY.md). Returning game players with at least four plays. Hold out people. Evaluate trials 13 through 29 from play four onward on the original scaled panel.

**Registered quantities.** Use earlier offers and choices to estimate early and replacement policies. Choose a short or fuller history model and penalty in an inner person fold. Rebuild using the other four folds. Compare personal and donor displacements interacted with the signed draw. Resample 2,000 player means. Opposed requires a nonzero shock and disagreement with population, chance and donor. [Operator](../../../runners/drive/cards/week14_history.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Players | 4240 |  players | — | Descriptive |
| Decisions | 359227 |  decisions | — | Descriptive |
| Prior to filter | 15463 |  players | — | Descriptive |
| Opposed nonzero shocks | 27331 |  decisions | — | Descriptive |
| Full history selected | 5 |  folds | — | Descriptive |
| All contributors | 4240 |  players | — | Descriptive |
| All rival loss | 0.44752 |  nats per decision | — | Descriptive |
| All personal loss | 0.447524 |  nats per decision | — | Descriptive |
| All donor loss | 0.447523 |  nats per decision | — | Descriptive |
| All personal gain | -3.49593e-06 [-8.90025e-06, 1.93393e-06] | 4240 nats per decision | — | Descriptive |
| All advantage over donor | -4.51948e-07 [-1.17673e-05, 1.0481e-05] | 4240 nats per decision | — | Descriptive |
| Opposed contributors | 777 |  players | — | Descriptive |
| Opposed rival loss | 0.451299 |  nats per decision | — | Descriptive |
| Opposed personal loss | 0.451335 |  nats per decision | — | Descriptive |
| Opposed donor loss | 0.451281 |  nats per decision | — | Descriptive |
| Opposed personal gain | -3.55968e-05 [-6.92555e-05, -2.92285e-06] | 777 nats per decision | — | Descriptive |
| Opposed advantage over donor | -5.3949e-05 [-0.000120959, 1.3523e-05] | 777 nats per decision | — | Descriptive |
| Fold 1 model | 1 |  full history indicator | — | Descriptive |
| Fold 1 c | 0.003 |  ridge C | — | Descriptive |
| Fold 2 model | 1 |  full history indicator | — | Descriptive |
| Fold 2 c | 0.3 |  ridge C | — | Descriptive |
| Fold 3 model | 1 |  full history indicator | — | Descriptive |
| Fold 3 c | 0.003 |  ridge C | — | Descriptive |
| Fold 4 model | 1 |  full history indicator | — | Descriptive |
| Fold 4 c | 0.3 |  ridge C | — | Descriptive |
| Fold 5 model | 1 |  full history indicator | — | Descriptive |
| Fold 5 c | 0.3 |  ridge C | — | Descriptive |

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** The future draw is unavailable at choice time. This is a timing falsification only. Decisions after return are selected. Donors share a training pool. Intervals describe the evaluated players conditional on the fitted policies. No causal, effort or retrieval claim.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-OVERLAY-history-lead.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/OVERLAY-history-lead.json)
