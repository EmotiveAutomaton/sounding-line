# W14-LOOK-two-leader-joint · Does an optional second reveal add to the one-look model on the leader view with joint exclusion?

**Registered prediction.** Allowing a second purchase contingent on the first answer may improve on one-look value by more than .005 nats per held action.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Optional second disclosure](../../design/stage-15/week14/LOOK_TWO.md). Callaway Experiment 5, random-price trials on exposed paths. Timed stops retained. View leader.

**Registered quantities.** Compare flexible cues and one-look value with the same conditional logit plus the training-projected premium for an optional second reveal. Exclude joint folds. Score legal actions first and switches conditional on continuing separately. Resample people and tasks 2,000 times each. [Operator](../../../runners/drive/cards/week14_two.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| All trials | 2500 |  trials | — | Descriptive |
| Trials reaching view | 1287 |  trials | — | Descriptive |
| Trial coverage | 0.5148 |  fraction | — | Descriptive |
| Trials without timed stop | 0 |  trials | — | Descriptive |
| Held actions | 1287 |  decisions | — | Descriptive |
| Test groups | 25 |  folds | — | Descriptive |
| Held residual variance | 2.10531 |  squared payoff units | — | Descriptive |
| Eligible exchanges | 0 |  states | — | Descriptive |
| Stop | 346 |  choices | — | Descriptive |
| Repeat payment | 0 |  choices | — | Descriptive |
| Other cell same option | 279 |  choices | — | Descriptive |
| Other option | 662 |  choices | — | Descriptive |
| Action by person direct | 1.88653 | 175 nats per decision | — | Descriptive |
| Action by person augmented | 1.88674 | 175 nats per decision | — | Descriptive |
| Action by person gain | -0.000217952 [-0.00537847, 0.00426175] | 175 nats per decision | — | Descriptive |
| Action by task direct | 1.84315 | 701 nats per decision | — | Descriptive |
| Action by task augmented | 1.84384 | 701 nats per decision | — | Descriptive |
| Action by task gain | -0.000693696 [-0.00520855, 0.00366806] | 701 nats per decision | — | Descriptive |
| Switch given continuation by person direct | 0.547616 | 168 nats per decision | — | Descriptive |
| Switch given continuation by person augmented | 0.548712 | 168 nats per decision | — | Descriptive |
| Switch given continuation by person gain | -0.00109619 [-0.00305095, 0.000769505] | 168 nats per decision | — | Descriptive |
| Switch given continuation by task direct | 0.533384 | 594 nats per decision | — | Descriptive |
| Switch given continuation by task augmented | 0.534135 | 594 nats per decision | — | Descriptive |
| Switch given continuation by task gain | -0.000750963 [-0.0025199, 0.000896271] | 594 nats per decision | — | Descriptive |

**Verdict — description.** The rival has the same nonlinear cues and the exact one-look value. Compare legal actions including stop before interpreting switches. The path is selected and previously examined. No new process claim.

**Limit.** Descriptive only. Conditioning selects paths. No exchangeable perturbation, regenerated trajectory or mechanism claim. The prior transfer stays void.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-LOOK-two-leader-joint.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/LOOK-two-leader-joint.json)
