# W14-LOOK-two-leader-task · Does an optional second reveal add to the one-look model on the leader view with task exclusion?

**Registered prediction.** Allowing a second purchase contingent on the first answer may improve on one-look value by more than .005 nats per held action.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Optional second disclosure](../../design/stage-15/week14/LOOK_TWO.md). Callaway Experiment 5, random-price trials on exposed paths. Timed stops retained. View leader.

**Registered quantities.** Compare flexible cues and one-look value with the same conditional logit plus the training-projected premium for an optional second reveal. Exclude task folds. Score legal actions first and switches conditional on continuing separately. Resample people and tasks 2,000 times each. [Operator](../../../runners/drive/cards/week14_two.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| All trials | 2500 |  trials | — | Descriptive |
| Trials reaching view | 1287 |  trials | — | Descriptive |
| Trial coverage | 0.5148 |  fraction | — | Descriptive |
| Trials without timed stop | 0 |  trials | — | Descriptive |
| Held actions | 1287 |  decisions | — | Descriptive |
| Test groups | 5 |  folds | — | Descriptive |
| Held residual variance | 2.08464 |  squared payoff units | — | Descriptive |
| Eligible exchanges | 0 |  states | — | Descriptive |
| Stop | 346 |  choices | — | Descriptive |
| Repeat payment | 0 |  choices | — | Descriptive |
| Other cell same option | 279 |  choices | — | Descriptive |
| Other option | 662 |  choices | — | Descriptive |
| Action by person direct | 1.88711 | 175 nats per decision | — | Descriptive |
| Action by person augmented | 1.88631 | 175 nats per decision | — | Descriptive |
| Action by person gain | 0.000799658 [-0.0046691, 0.00599862] | 175 nats per decision | — | Descriptive |
| Action by task direct | 1.84297 | 701 nats per decision | — | Descriptive |
| Action by task augmented | 1.84327 | 701 nats per decision | — | Descriptive |
| Action by task gain | -0.000297998 [-0.00485368, 0.0038508] | 701 nats per decision | — | Descriptive |
| Switch given continuation by person direct | 0.550516 | 168 nats per decision | — | Descriptive |
| Switch given continuation by person augmented | 0.551194 | 168 nats per decision | — | Descriptive |
| Switch given continuation by person gain | -0.000677218 [-0.00261091, 0.00114177] | 168 nats per decision | — | Descriptive |
| Switch given continuation by task direct | 0.535769 | 594 nats per decision | — | Descriptive |
| Switch given continuation by task augmented | 0.535951 | 594 nats per decision | — | Descriptive |
| Switch given continuation by task gain | -0.000182151 [-0.00178831, 0.00142098] | 594 nats per decision | — | Descriptive |

**Verdict — description.** The rival has the same nonlinear cues and the exact one-look value. Compare legal actions including stop before interpreting switches. The path is selected and previously examined. No new process claim.

**Limit.** Descriptive only. Conditioning selects paths. No exchangeable perturbation, regenerated trajectory or mechanism claim. The prior transfer stays void.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-LOOK-two-leader-task.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/LOOK-two-leader-task.json)
