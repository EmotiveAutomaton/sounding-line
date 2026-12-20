# W14-LOOK-flex-leader-person · Does exact reveal value add to flexible visible clues on the leader view with person exclusion?

**Registered prediction.** On held legal actions the residual one-look value may cut mean log loss by more than .005 nats relative to the flexible visible-state rival.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Visible-state controls](../../design/stage-15/week14/LOOK_FLEX.md). Callaway Experiment 5, random-price trials on exposed paths. Timed stops retained. View leader.

**Registered quantities.** Compare conditional logit to the same fit plus the training-projected residual of discrete expected improvement. Exclude person folds. Score legal actions first and switches conditional on continuing separately. Resample people and tasks 2,000 times each. [Operator](../../../runners/drive/cards/week14_flex.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| All trials | 2500 |  trials | — | Descriptive |
| Trials reaching view | 1287 |  trials | — | Descriptive |
| Trial coverage | 0.5148 |  fraction | — | Descriptive |
| Trials without timed stop | 0 |  trials | — | Descriptive |
| Held actions | 1287 |  decisions | — | Descriptive |
| Test groups | 5 |  folds | — | Descriptive |
| Held residual variance | 0.385307 |  squared payoff units | — | Descriptive |
| Eligible exchanges | 0 |  states | — | Descriptive |
| Stop | 346 |  choices | — | Descriptive |
| Repeat payment | 0 |  choices | — | Descriptive |
| Other cell same option | 279 |  choices | — | Descriptive |
| Other option | 662 |  choices | — | Descriptive |
| Action by person direct | 1.88971 | 175 nats per decision | — | Descriptive |
| Action by person augmented | 1.8842 | 175 nats per decision | — | Descriptive |
| Action by person gain | 0.00551814 [-0.00166906, 0.0128386] | 175 nats per decision | — | Descriptive |
| Action by task direct | 1.84518 | 701 nats per decision | — | Descriptive |
| Action by task augmented | 1.83882 | 701 nats per decision | — | Descriptive |
| Action by task gain | 0.00635669 [-0.000489686, 0.0138366] | 701 nats per decision | — | Descriptive |
| Switch given continuation by person direct | 0.54847 | 168 nats per decision | — | Descriptive |
| Switch given continuation by person augmented | 0.547079 | 168 nats per decision | — | Descriptive |
| Switch given continuation by person gain | 0.00139044 [-0.00256315, 0.00553862] | 168 nats per decision | — | Descriptive |
| Switch given continuation by task direct | 0.531794 | 594 nats per decision | — | Descriptive |
| Switch given continuation by task augmented | 0.531789 | 594 nats per decision | — | Descriptive |
| Switch given continuation by task gain | 5.69172e-06 [-0.00373302, 0.00353828] | 594 nats per decision | — | Descriptive |

**Verdict — description.** Exploratory on previously examined choices. The legal-action score includes stop. Switching is conditional on continuation. A deterministic screen value supplies no exchangeable perturbation. The original transfer remains void.

**Limit.** Descriptive only. Conditioning selects paths. No exchangeable perturbation, regenerated trajectory or mechanism claim. The prior transfer stays void.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-LOOK-flex-leader-person.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/LOOK-flex-leader-person.json)
