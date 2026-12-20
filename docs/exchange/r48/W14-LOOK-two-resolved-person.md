# W14-LOOK-two-resolved-person · Does an optional second reveal add to the one-look model on the resolved view with person exclusion?

**Registered prediction.** Allowing a second purchase contingent on the first answer may improve on one-look value by more than .005 nats per held action.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Optional second disclosure](../../design/stage-15/week14/LOOK_TWO.md). Callaway Experiment 5, random-price trials on exposed paths. Timed stops retained. View resolved.

**Registered quantities.** Compare flexible cues and one-look value with the same conditional logit plus the training-projected premium for an optional second reveal. Exclude person folds. Score legal actions first and switches conditional on continuing separately. Resample people and tasks 2,000 times each. [Operator](../../../runners/drive/cards/week14_two.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| All trials | 2500 |  trials | — | Descriptive |
| Trials reaching view | 1535 |  trials | — | Descriptive |
| Trial coverage | 0.614 |  fraction | — | Descriptive |
| Trials without timed stop | 0 |  trials | — | Descriptive |
| Held actions | 6820 |  decisions | — | Descriptive |
| Test groups | 5 |  folds | — | Descriptive |
| Held residual variance | 3.43699 |  squared payoff units | — | Descriptive |
| Eligible exchanges | 0 |  states | — | Descriptive |
| Stop | 1519 |  choices | — | Descriptive |
| Repeat payment | 0 |  choices | — | Descriptive |
| Other cell same option | 1333 |  choices | — | Descriptive |
| Other option | 3968 |  choices | — | Descriptive |
| Action by person direct | 2.04126 | 183 nats per decision | — | Descriptive |
| Action by person augmented | 2.03987 | 183 nats per decision | — | Descriptive |
| Action by person gain | 0.00139255 [-0.000524308, 0.0039197] | 183 nats per decision | — | Descriptive |
| Action by task direct | 1.98342 | 776 nats per decision | — | Descriptive |
| Action by task augmented | 1.984 | 776 nats per decision | — | Descriptive |
| Action by task gain | -0.000579624 [-0.00177973, 0.000877162] | 776 nats per decision | — | Descriptive |
| Switch given continuation by person direct | 0.564132 | 175 nats per decision | — | Descriptive |
| Switch given continuation by person augmented | 0.563996 | 175 nats per decision | — | Descriptive |
| Switch given continuation by person gain | 0.000135538 [-0.000154195, 0.000406572] | 175 nats per decision | — | Descriptive |
| Switch given continuation by task direct | 0.537476 | 726 nats per decision | — | Descriptive |
| Switch given continuation by task augmented | 0.537195 | 726 nats per decision | — | Descriptive |
| Switch given continuation by task gain | 0.000280649 [2.37371e-05, 0.000535137] | 726 nats per decision | — | Descriptive |

**Verdict — description.** The rival has the same nonlinear cues and the exact one-look value. Compare legal actions including stop before interpreting switches. The path is selected and previously examined. No new process claim.

**Limit.** Descriptive only. Conditioning selects paths. No exchangeable perturbation, regenerated trajectory or mechanism claim. The prior transfer stays void.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-LOOK-two-resolved-person.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/LOOK-two-resolved-person.json)
