# W14-LOOK-flex-resolved-joint · Does exact reveal value add to flexible visible clues on the resolved view with joint exclusion?

**Registered prediction.** On held legal actions the residual one-look value may cut mean log loss by more than .005 nats relative to the flexible visible-state rival.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Visible-state controls](../../design/stage-15/week14/LOOK_FLEX.md). Callaway Experiment 5, random-price trials on exposed paths. Timed stops retained. View resolved.

**Registered quantities.** Compare conditional logit to the same fit plus the training-projected residual of discrete expected improvement. Exclude joint folds. Score legal actions first and switches conditional on continuing separately. Resample people and tasks 2,000 times each. [Operator](../../../runners/drive/cards/week14_flex.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| All trials | 2500 |  trials | — | Descriptive |
| Trials reaching view | 1535 |  trials | — | Descriptive |
| Trial coverage | 0.614 |  fraction | — | Descriptive |
| Trials without timed stop | 0 |  trials | — | Descriptive |
| Held actions | 6820 |  decisions | — | Descriptive |
| Test groups | 25 |  folds | — | Descriptive |
| Held residual variance | 0.313298 |  squared payoff units | — | Descriptive |
| Eligible exchanges | 0 |  states | — | Descriptive |
| Stop | 1519 |  choices | — | Descriptive |
| Repeat payment | 0 |  choices | — | Descriptive |
| Other cell same option | 1333 |  choices | — | Descriptive |
| Other option | 3968 |  choices | — | Descriptive |
| Action by person direct | 2.04377 | 183 nats per decision | — | Descriptive |
| Action by person augmented | 2.04324 | 183 nats per decision | — | Descriptive |
| Action by person gain | 0.000523141 [-0.00131763, 0.00239993] | 183 nats per decision | — | Descriptive |
| Action by task direct | 1.9859 | 776 nats per decision | — | Descriptive |
| Action by task augmented | 1.98505 | 776 nats per decision | — | Descriptive |
| Action by task gain | 0.000853064 [-0.00117386, 0.00284703] | 776 nats per decision | — | Descriptive |
| Switch given continuation by person direct | 0.563997 | 175 nats per decision | — | Descriptive |
| Switch given continuation by person augmented | 0.564454 | 175 nats per decision | — | Descriptive |
| Switch given continuation by person gain | -0.000457109 [-0.0017526, 0.000872363] | 175 nats per decision | — | Descriptive |
| Switch given continuation by task direct | 0.537133 | 726 nats per decision | — | Descriptive |
| Switch given continuation by task augmented | 0.537941 | 726 nats per decision | — | Descriptive |
| Switch given continuation by task gain | -0.000808143 [-0.00172509, 8.35622e-05] | 726 nats per decision | — | Descriptive |

**Verdict — description.** Exploratory on previously examined choices. The legal-action score includes stop. Switching is conditional on continuation. A deterministic screen value supplies no exchangeable perturbation. The original transfer remains void.

**Limit.** Descriptive only. Conditioning selects paths. No exchangeable perturbation, regenerated trajectory or mechanism claim. The prior transfer stays void.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-LOOK-flex-resolved-joint.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/LOOK-flex-resolved-joint.json)
