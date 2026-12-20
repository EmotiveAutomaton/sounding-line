# W14-LOOK-two-revealed-joint · Does an optional second reveal add to the one-look model on the revealed view with joint exclusion?

**Registered prediction.** Allowing a second purchase contingent on the first answer may improve on one-look value by more than .005 nats per held action.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Optional second disclosure](../../design/stage-15/week14/LOOK_TWO.md). Callaway Experiment 5, random-price trials on exposed paths. Timed stops retained. View revealed.

**Registered quantities.** Compare flexible cues and one-look value with the same conditional logit plus the training-projected premium for an optional second reveal. Exclude joint folds. Score legal actions first and switches conditional on continuing separately. Resample people and tasks 2,000 times each. [Operator](../../../runners/drive/cards/week14_two.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| All trials | 2500 |  trials | — | Descriptive |
| Trials reaching view | 1535 |  trials | — | Descriptive |
| Trial coverage | 0.614 |  fraction | — | Descriptive |
| Trials without timed stop | 0 |  trials | — | Descriptive |
| Held actions | 11524 |  decisions | — | Descriptive |
| Test groups | 25 |  folds | — | Descriptive |
| Held residual variance | 3.73907 |  squared payoff units | — | Descriptive |
| Eligible exchanges | 0 |  states | — | Descriptive |
| Stop | 1535 |  choices | — | Descriptive |
| Repeat payment | 4602 |  choices | — | Descriptive |
| Other cell same option | 1366 |  choices | — | Descriptive |
| Other option | 4021 |  choices | — | Descriptive |
| Action by person direct | 1.47417 | 183 nats per decision | — | Descriptive |
| Action by person augmented | 1.47322 | 183 nats per decision | — | Descriptive |
| Action by person gain | 0.000951028 [-0.00082549, 0.00309046] | 183 nats per decision | — | Descriptive |
| Action by task direct | 1.3929 | 776 nats per decision | — | Descriptive |
| Action by task augmented | 1.39362 | 776 nats per decision | — | Descriptive |
| Action by task gain | -0.000716796 [-0.00195032, 0.000955702] | 776 nats per decision | — | Descriptive |
| Switch given continuation by person direct | 0.366458 | 175 nats per decision | — | Descriptive |
| Switch given continuation by person augmented | 0.366296 | 175 nats per decision | — | Descriptive |
| Switch given continuation by person gain | 0.000162378 [-1.16427e-05, 0.000340101] | 175 nats per decision | — | Descriptive |
| Switch given continuation by task direct | 0.339506 | 726 nats per decision | — | Descriptive |
| Switch given continuation by task augmented | 0.339327 | 726 nats per decision | — | Descriptive |
| Switch given continuation by task gain | 0.000179031 [1.11389e-05, 0.000347534] | 726 nats per decision | — | Descriptive |

**Verdict — description.** The rival has the same nonlinear cues and the exact one-look value. Compare legal actions including stop before interpreting switches. The path is selected and previously examined. No new process claim.

**Limit.** Descriptive only. Conditioning selects paths. No exchangeable perturbation, regenerated trajectory or mechanism claim. The prior transfer stays void.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-LOOK-two-revealed-joint.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/LOOK-two-revealed-joint.json)
