# W14-LOOK-postlead · Does one more look have predictive value at the first positive lead?

**Registered prediction.** The discrete reveal score may improve log loss after the first positive lead.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). Callaway Experiment 5. All random-price tasks, with choice prediction restricted to the first positive best-option gap.

**Registered quantities.** Replay legal actions with stop. Check the exact opening price and weight identity. Compare five held-person conditional logit fits with 15 direct columns against adding discrete expected improvement. Resample person means 2,000 times. [Operator](../../../runners/drive/cards/week14_look.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Single-reveal gain | 0.0037017 [-0.00161401, 0.00878634] | 175 nats per choice | — | Descriptive |
| Direct loss | 1.96122 |  nats per choice | — | Descriptive |
| Augmented loss | 1.95752 |  nats per choice | — | Descriptive |
| Random-price entries | 2500 |  tasks | — | Descriptive |
| Paid opportunities | 14561 |  states | — | Descriptive |
| Before reveal | 3037 |  states | — | Descriptive |
| After reveal | 11524 |  states | — | Descriptive |
| First positive gap | 1287 |  tasks | — | Descriptive |
| Excluded tasks | 1213 |  tasks | — | Descriptive |
| Stopped at first gap | 346 |  tasks | — | Descriptive |
| People | 175 |  people | — | Descriptive |

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** The selected gap follows earlier choices. The direct rival is linear. This exposed reference cannot decide whether people compute value. Stronger rivals and controls are outstanding.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-LOOK-postlead.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/LOOK-postlead.json)
