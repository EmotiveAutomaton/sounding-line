# W14-LOOK-flex-leader-joint · Does exact reveal value add to flexible visible clues on the leader view with joint exclusion?

**Registered prediction.** On held legal actions the residual one-look value may cut mean log loss by more than .005 nats relative to the flexible visible-state rival.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Visible-state controls](../../design/stage-15/week14/LOOK_FLEX.md). Callaway Experiment 5, random-price trials on exposed paths. Timed stops retained. View leader.

**Registered quantities.** Compare conditional logit to the same fit plus the training-projected residual of discrete expected improvement. Exclude joint folds. Score legal actions first and switches conditional on continuing separately. Resample people and tasks 2,000 times each. [Operator](../../../runners/drive/cards/week14_flex.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| All trials | 2500 |  trials | — | Descriptive |
| Trials reaching view | 1287 |  trials | — | Descriptive |
| Trial coverage | 0.5148 |  fraction | — | Descriptive |
| Trials without timed stop | 0 |  trials | — | Descriptive |
| Held actions | 1287 |  decisions | — | Descriptive |
| Test groups | 25 |  folds | — | Descriptive |
| Held residual variance | 0.380649 |  squared payoff units | — | Descriptive |
| Eligible exchanges | 0 |  states | — | Descriptive |
| Stop | 346 |  choices | — | Descriptive |
| Repeat payment | 0 |  choices | — | Descriptive |
| Other cell same option | 279 |  choices | — | Descriptive |
| Other option | 662 |  choices | — | Descriptive |
| Action by person direct | 1.89295 | 175 nats per decision | — | Descriptive |
| Action by person augmented | 1.88653 | 175 nats per decision | — | Descriptive |
| Action by person gain | 0.00641953 [-0.00057896, 0.0139179] | 175 nats per decision | — | Descriptive |
| Action by task direct | 1.85064 | 701 nats per decision | — | Descriptive |
| Action by task augmented | 1.84315 | 701 nats per decision | — | Descriptive |
| Action by task gain | 0.00749754 [-0.000153418, 0.0151233] | 701 nats per decision | — | Descriptive |
| Switch given continuation by person direct | 0.549007 | 168 nats per decision | — | Descriptive |
| Switch given continuation by person augmented | 0.547616 | 168 nats per decision | — | Descriptive |
| Switch given continuation by person gain | 0.00139172 [-0.00239766, 0.0056881] | 168 nats per decision | — | Descriptive |
| Switch given continuation by task direct | 0.533222 | 594 nats per decision | — | Descriptive |
| Switch given continuation by task augmented | 0.533384 | 594 nats per decision | — | Descriptive |
| Switch given continuation by task gain | -0.000161977 [-0.00385477, 0.00361317] | 594 nats per decision | — | Descriptive |

**Verdict — description.** Exploratory on previously examined choices. The legal-action score includes stop. Switching is conditional on continuation. A deterministic screen value supplies no exchangeable perturbation. The original transfer remains void.

**Limit.** Descriptive only. Conditioning selects paths. No exchangeable perturbation, regenerated trajectory or mechanism claim. The prior transfer stays void.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-LOOK-flex-leader-joint.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/LOOK-flex-leader-joint.json)
