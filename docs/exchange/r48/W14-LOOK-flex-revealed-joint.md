# W14-LOOK-flex-revealed-joint · Does exact reveal value add to flexible visible clues on the revealed view with joint exclusion?

**Registered prediction.** On held legal actions the residual one-look value may cut mean log loss by more than .005 nats relative to the flexible visible-state rival.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Visible-state controls](../../design/stage-15/week14/LOOK_FLEX.md). Callaway Experiment 5, random-price trials on exposed paths. Timed stops retained. View revealed.

**Registered quantities.** Compare conditional logit to the same fit plus the training-projected residual of discrete expected improvement. Exclude joint folds. Score legal actions first and switches conditional on continuing separately. Resample people and tasks 2,000 times each. [Operator](../../../runners/drive/cards/week14_flex.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| All trials | 2500 |  trials | — | Descriptive |
| Trials reaching view | 1535 |  trials | — | Descriptive |
| Trial coverage | 0.614 |  fraction | — | Descriptive |
| Trials without timed stop | 0 |  trials | — | Descriptive |
| Held actions | 11524 |  decisions | — | Descriptive |
| Test groups | 25 |  folds | — | Descriptive |
| Held residual variance | 0.316465 |  squared payoff units | — | Descriptive |
| Eligible exchanges | 0 |  states | — | Descriptive |
| Stop | 1535 |  choices | — | Descriptive |
| Repeat payment | 4602 |  choices | — | Descriptive |
| Other cell same option | 1366 |  choices | — | Descriptive |
| Other option | 4021 |  choices | — | Descriptive |
| Action by person direct | 1.47461 | 183 nats per decision | — | Descriptive |
| Action by person augmented | 1.47417 | 183 nats per decision | — | Descriptive |
| Action by person gain | 0.00044082 [-0.0010455, 0.00188154] | 183 nats per decision | — | Descriptive |
| Action by task direct | 1.3939 | 776 nats per decision | — | Descriptive |
| Action by task augmented | 1.3929 | 776 nats per decision | — | Descriptive |
| Action by task gain | 0.00099699 [-0.00070413, 0.00282424] | 776 nats per decision | — | Descriptive |
| Switch given continuation by person direct | 0.366546 | 175 nats per decision | — | Descriptive |
| Switch given continuation by person augmented | 0.366458 | 175 nats per decision | — | Descriptive |
| Switch given continuation by person gain | 8.72688e-05 [-0.000909532, 0.00116016] | 175 nats per decision | — | Descriptive |
| Switch given continuation by task direct | 0.339361 | 726 nats per decision | — | Descriptive |
| Switch given continuation by task augmented | 0.339506 | 726 nats per decision | — | Descriptive |
| Switch given continuation by task gain | -0.000144681 [-0.000839478, 0.000583018] | 726 nats per decision | — | Descriptive |

**Verdict — description.** Exploratory on previously examined choices. The legal-action score includes stop. Switching is conditional on continuation. A deterministic screen value supplies no exchangeable perturbation. The original transfer remains void.

**Limit.** Descriptive only. Conditioning selects paths. No exchangeable perturbation, regenerated trajectory or mechanism claim. The prior transfer stays void.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-LOOK-flex-revealed-joint.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/LOOK-flex-revealed-joint.json)
