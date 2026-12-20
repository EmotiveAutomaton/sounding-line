# W14-LOOK-flex-resolved-person · Does exact reveal value add to flexible visible clues on the resolved view with person exclusion?

**Registered prediction.** On held legal actions the residual one-look value may cut mean log loss by more than .005 nats relative to the flexible visible-state rival.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Visible-state controls](../../design/stage-15/week14/LOOK_FLEX.md). Callaway Experiment 5, random-price trials on exposed paths. Timed stops retained. View resolved.

**Registered quantities.** Compare conditional logit to the same fit plus the training-projected residual of discrete expected improvement. Exclude person folds. Score legal actions first and switches conditional on continuing separately. Resample people and tasks 2,000 times each. [Operator](../../../runners/drive/cards/week14_flex.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| All trials | 2500 |  trials | — | Descriptive |
| Trials reaching view | 1535 |  trials | — | Descriptive |
| Trial coverage | 0.614 |  fraction | — | Descriptive |
| Trials without timed stop | 0 |  trials | — | Descriptive |
| Held actions | 6820 |  decisions | — | Descriptive |
| Test groups | 5 |  folds | — | Descriptive |
| Held residual variance | 0.313671 |  squared payoff units | — | Descriptive |
| Eligible exchanges | 0 |  states | — | Descriptive |
| Stop | 1519 |  choices | — | Descriptive |
| Repeat payment | 0 |  choices | — | Descriptive |
| Other cell same option | 1333 |  choices | — | Descriptive |
| Other option | 3968 |  choices | — | Descriptive |
| Action by person direct | 2.04176 | 183 nats per decision | — | Descriptive |
| Action by person augmented | 2.04126 | 183 nats per decision | — | Descriptive |
| Action by person gain | 0.000496623 [-0.00138916, 0.00234027] | 183 nats per decision | — | Descriptive |
| Action by task direct | 1.98416 | 776 nats per decision | — | Descriptive |
| Action by task augmented | 1.98342 | 776 nats per decision | — | Descriptive |
| Action by task gain | 0.000745646 [-0.0011327, 0.00279627] | 776 nats per decision | — | Descriptive |
| Switch given continuation by person direct | 0.563556 | 175 nats per decision | — | Descriptive |
| Switch given continuation by person augmented | 0.564132 | 175 nats per decision | — | Descriptive |
| Switch given continuation by person gain | -0.000576339 [-0.00184328, 0.000723014] | 175 nats per decision | — | Descriptive |
| Switch given continuation by task direct | 0.536582 | 726 nats per decision | — | Descriptive |
| Switch given continuation by task augmented | 0.537476 | 726 nats per decision | — | Descriptive |
| Switch given continuation by task gain | -0.000894322 [-0.00186433, 5.99685e-05] | 726 nats per decision | — | Descriptive |

**Verdict — description.** Exploratory on previously examined choices. The legal-action score includes stop. Switching is conditional on continuation. A deterministic screen value supplies no exchangeable perturbation. The original transfer remains void.

**Limit.** Descriptive only. Conditioning selects paths. No exchangeable perturbation, regenerated trajectory or mechanism claim. The prior transfer stays void.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-LOOK-flex-resolved-person.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/LOOK-flex-resolved-person.json)
