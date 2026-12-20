# W14-LOOK-two-resolved-task · Does an optional second reveal add to the one-look model on the resolved view with task exclusion?

**Registered prediction.** Allowing a second purchase contingent on the first answer may improve on one-look value by more than .005 nats per held action.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Optional second disclosure](../../design/stage-15/week14/LOOK_TWO.md). Callaway Experiment 5, random-price trials on exposed paths. Timed stops retained. View resolved.

**Registered quantities.** Compare flexible cues and one-look value with the same conditional logit plus the training-projected premium for an optional second reveal. Exclude task folds. Score legal actions first and switches conditional on continuing separately. Resample people and tasks 2,000 times each. [Operator](../../../runners/drive/cards/week14_two.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| All trials | 2500 |  trials | — | Descriptive |
| Trials reaching view | 1535 |  trials | — | Descriptive |
| Trial coverage | 0.614 |  fraction | — | Descriptive |
| Trials without timed stop | 0 |  trials | — | Descriptive |
| Held actions | 6820 |  decisions | — | Descriptive |
| Test groups | 5 |  folds | — | Descriptive |
| Held residual variance | 3.45571 |  squared payoff units | — | Descriptive |
| Eligible exchanges | 0 |  states | — | Descriptive |
| Stop | 1519 |  choices | — | Descriptive |
| Repeat payment | 0 |  choices | — | Descriptive |
| Other cell same option | 1333 |  choices | — | Descriptive |
| Other option | 3968 |  choices | — | Descriptive |
| Action by person direct | 2.03929 | 183 nats per decision | — | Descriptive |
| Action by person augmented | 2.03824 | 183 nats per decision | — | Descriptive |
| Action by person gain | 0.00104881 [-0.000390425, 0.00287385] | 183 nats per decision | — | Descriptive |
| Action by task direct | 1.9772 | 776 nats per decision | — | Descriptive |
| Action by task augmented | 1.9775 | 776 nats per decision | — | Descriptive |
| Action by task gain | -0.000298705 [-0.00131616, 0.000901767] | 776 nats per decision | — | Descriptive |
| Switch given continuation by person direct | 0.56188 | 175 nats per decision | — | Descriptive |
| Switch given continuation by person augmented | 0.56168 | 175 nats per decision | — | Descriptive |
| Switch given continuation by person gain | 0.000199558 [-0.000110111, 0.000491839] | 175 nats per decision | — | Descriptive |
| Switch given continuation by task direct | 0.536395 | 726 nats per decision | — | Descriptive |
| Switch given continuation by task augmented | 0.53611 | 726 nats per decision | — | Descriptive |
| Switch given continuation by task gain | 0.000285082 [1.3422e-05, 0.000571455] | 726 nats per decision | — | Descriptive |

**Verdict — description.** The rival has the same nonlinear cues and the exact one-look value. Compare legal actions including stop before interpreting switches. The path is selected and previously examined. No new process claim.

**Limit.** Descriptive only. Conditioning selects paths. No exchangeable perturbation, regenerated trajectory or mechanism claim. The prior transfer stays void.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-LOOK-two-resolved-task.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/LOOK-two-resolved-task.json)
