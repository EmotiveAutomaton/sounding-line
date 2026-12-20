# W14-LOOK-flex-revealed-person · Does exact reveal value add to flexible visible clues on the revealed view with person exclusion?

**Registered prediction.** On held legal actions the residual one-look value may cut mean log loss by more than .005 nats relative to the flexible visible-state rival.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Visible-state controls](../../design/stage-15/week14/LOOK_FLEX.md). Callaway Experiment 5, random-price trials on exposed paths. Timed stops retained. View revealed.

**Registered quantities.** Compare conditional logit to the same fit plus the training-projected residual of discrete expected improvement. Exclude person folds. Score legal actions first and switches conditional on continuing separately. Resample people and tasks 2,000 times each. [Operator](../../../runners/drive/cards/week14_flex.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| All trials | 2500 |  trials | — | Descriptive |
| Trials reaching view | 1535 |  trials | — | Descriptive |
| Trial coverage | 0.614 |  fraction | — | Descriptive |
| Trials without timed stop | 0 |  trials | — | Descriptive |
| Held actions | 11524 |  decisions | — | Descriptive |
| Test groups | 5 |  folds | — | Descriptive |
| Held residual variance | 0.317321 |  squared payoff units | — | Descriptive |
| Eligible exchanges | 0 |  states | — | Descriptive |
| Stop | 1535 |  choices | — | Descriptive |
| Repeat payment | 4602 |  choices | — | Descriptive |
| Other cell same option | 1366 |  choices | — | Descriptive |
| Other option | 4021 |  choices | — | Descriptive |
| Action by person direct | 1.47388 | 183 nats per decision | — | Descriptive |
| Action by person augmented | 1.47341 | 183 nats per decision | — | Descriptive |
| Action by person gain | 0.000467529 [-0.000996083, 0.00201571] | 183 nats per decision | — | Descriptive |
| Action by task direct | 1.3932 | 776 nats per decision | — | Descriptive |
| Action by task augmented | 1.39225 | 776 nats per decision | — | Descriptive |
| Action by task gain | 0.000948823 [-0.000663968, 0.00266582] | 776 nats per decision | — | Descriptive |
| Switch given continuation by person direct | 0.366345 | 175 nats per decision | — | Descriptive |
| Switch given continuation by person augmented | 0.366344 | 175 nats per decision | — | Descriptive |
| Switch given continuation by person gain | 9.89975e-07 [-0.00101377, 0.0011059] | 175 nats per decision | — | Descriptive |
| Switch given continuation by task direct | 0.339256 | 726 nats per decision | — | Descriptive |
| Switch given continuation by task augmented | 0.339487 | 726 nats per decision | — | Descriptive |
| Switch given continuation by task gain | -0.000231197 [-0.000888548, 0.000477725] | 726 nats per decision | — | Descriptive |

**Verdict — description.** Exploratory on previously examined choices. The legal-action score includes stop. Switching is conditional on continuation. A deterministic screen value supplies no exchangeable perturbation. The original transfer remains void.

**Limit.** Descriptive only. Conditioning selects paths. No exchangeable perturbation, regenerated trajectory or mechanism claim. The prior transfer stays void.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-LOOK-flex-revealed-person.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/LOOK-flex-revealed-person.json)
