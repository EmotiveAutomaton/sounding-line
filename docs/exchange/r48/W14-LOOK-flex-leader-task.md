# W14-LOOK-flex-leader-task · Does exact reveal value add to flexible visible clues on the leader view with task exclusion?

**Registered prediction.** On held legal actions the residual one-look value may cut mean log loss by more than .005 nats relative to the flexible visible-state rival.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Visible-state controls](../../design/stage-15/week14/LOOK_FLEX.md). Callaway Experiment 5, random-price trials on exposed paths. Timed stops retained. View leader.

**Registered quantities.** Compare conditional logit to the same fit plus the training-projected residual of discrete expected improvement. Exclude task folds. Score legal actions first and switches conditional on continuing separately. Resample people and tasks 2,000 times each. [Operator](../../../runners/drive/cards/week14_flex.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| All trials | 2500 |  trials | — | Descriptive |
| Trials reaching view | 1287 |  trials | — | Descriptive |
| Trial coverage | 0.5148 |  fraction | — | Descriptive |
| Trials without timed stop | 0 |  trials | — | Descriptive |
| Held actions | 1287 |  decisions | — | Descriptive |
| Test groups | 5 |  folds | — | Descriptive |
| Held residual variance | 0.379989 |  squared payoff units | — | Descriptive |
| Eligible exchanges | 0 |  states | — | Descriptive |
| Stop | 346 |  choices | — | Descriptive |
| Repeat payment | 0 |  choices | — | Descriptive |
| Other cell same option | 279 |  choices | — | Descriptive |
| Other option | 662 |  choices | — | Descriptive |
| Action by person direct | 1.89277 | 175 nats per decision | — | Descriptive |
| Action by person augmented | 1.88711 | 175 nats per decision | — | Descriptive |
| Action by person gain | 0.00566342 [-0.00138176, 0.0128954] | 175 nats per decision | — | Descriptive |
| Action by task direct | 1.84956 | 701 nats per decision | — | Descriptive |
| Action by task augmented | 1.84297 | 701 nats per decision | — | Descriptive |
| Action by task gain | 0.00658572 [-0.000897335, 0.0140127] | 701 nats per decision | — | Descriptive |
| Switch given continuation by person direct | 0.551691 | 168 nats per decision | — | Descriptive |
| Switch given continuation by person augmented | 0.550516 | 168 nats per decision | — | Descriptive |
| Switch given continuation by person gain | 0.00117499 [-0.00313871, 0.00531653] | 168 nats per decision | — | Descriptive |
| Switch given continuation by task direct | 0.53547 | 594 nats per decision | — | Descriptive |
| Switch given continuation by task augmented | 0.535769 | 594 nats per decision | — | Descriptive |
| Switch given continuation by task gain | -0.000298765 [-0.00386629, 0.00322167] | 594 nats per decision | — | Descriptive |

**Verdict — description.** Exploratory on previously examined choices. The legal-action score includes stop. Switching is conditional on continuation. A deterministic screen value supplies no exchangeable perturbation. The original transfer remains void.

**Limit.** Descriptive only. Conditioning selects paths. No exchangeable perturbation, regenerated trajectory or mechanism claim. The prior transfer stays void.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-LOOK-flex-leader-task.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/LOOK-flex-leader-task.json)
