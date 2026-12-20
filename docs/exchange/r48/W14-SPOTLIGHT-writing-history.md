# W14-SPOTLIGHT-writing-history · Does strictly earlier handling help predict a new menu decision for a held writer?

**Registered prediction.** Resolved earlier decisions may reduce held menu loss beyond the visible features.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Comparison and exclusions](../../design/stage-15/week14/SUNDAY.md). CoAuthor canonical menus. Retain unchanged uptake, editing, dismissal and ignore as four distinct outcomes, including cold starts.

**Registered quantities.** Compare a smoothed prior, an opening-only multinomial logit with position, draft length, menu size, lengths and punctuation, then add earlier resolution counts and last resolution. Train preprocessing within five writer folds. Repeat the split once. Bootstrap 2,000 writer means on the first split. [Operator](../../../runners/drive/cards/week14_menu.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Writers | 61 |  writers | — | Descriptive |
| Menus | 16855 |  menus | — | Descriptive |
| Sessions | 1399 |  sessions | — | Descriptive |
| Resolved history gain | 0.0293358 [0.0162699, 0.0425858] | 61 nats per menu | — | Descriptive |
| Second split gain | 0.0271869 |  nats per menu | — | Descriptive |
| Cold starts | 2768 |  menus | — | Descriptive |
| Training prior loss | 1.0437 |  nats per menu | — | Descriptive |
| Visible menu loss | 1.02182 |  nats per menu | — | Descriptive |
| With history loss | 0.992484 |  nats per menu | — | Descriptive |

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** Menu handling only. Earlier actions can reflect task or menu changes. No manual effort, persistence of text, semantic endorsement or causal effect. The interval describes a fitted panel. The sequential histories cannot be freely exchanged.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-SPOTLIGHT-writing-history.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/SPOTLIGHT-writing-history.json)
