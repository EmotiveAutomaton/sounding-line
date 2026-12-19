# W13-CHECK-look · Can the principal purchase and stop estimates be rebuilt without the original fitted operator?

**Registered prediction.** The alternate reconstruction must match counts and agree at the registered precision.

**Source and sample.** Class P. [Source and design](../../design/stage-15/week13/DESIGN.md). [Additional checks](../../design/stage-15/week13/CHECKS.md). [Experiment 5](https://github.com/fredcallaway/optimal-nudging/tree/f8d1719725b23851078dc137dff242a0a97b8af0). Random-price Experiment 5 trials only. Include no click and censor unobserved endings. The same frozen input, order and participant folds enter both fits.

**Registered quantities.** Rebuild payment states and enumerate bounded prizes with a separate probability calculation. Refit a rescaled conditional logit. Check paired held-person mean gain to three decimals with 2,000 resamples. For 200 controls, exchange only gross-value trajectories within person and observed length, retaining recipient prices, legal cells and unchanged rival. Void at 21 positive controls. [Operator](../../../runners/drive/cards/week13_replay.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| first exchanged opportunities | 2500 | 2500 of 2500 decisions | — | Descriptive |
| first held support | 2500 |  decisions | — | Descriptive |
| LOOK-start independent gain | -2.70847e-06 [-2.09236e-05, 1.43925e-05] | 250 nats per decision | — | Descriptive |
| LOOK-start original gain | -2.8553e-06 |  nats per decision | — | Descriptive |
| LOOK-start difference | 1.4683e-07 |  nats per decision | — | Descriptive |
| LOOK-start control passes | 0 | 200 of 200 exchanges | — | Descriptive |
| LOOK-start control pass rate | 0 [0, 0.0182753] |  fraction | — | Descriptive |
| LOOK-start audit clear | 1 |  one for yes | — | Descriptive |
| sequence exchanged opportunities | 7868 | 14561 of 14561 decisions | — | Descriptive |
| sequence held support | 14561 |  decisions | — | Descriptive |
| LOOK-next independent gain | 0.000665318 [-0.000147214, 0.00144842] | 250 nats per decision | — | Descriptive |
| LOOK-next original gain | 0.000665638 |  nats per decision | — | Descriptive |
| LOOK-next difference | -3.2045e-07 |  nats per decision | — | Descriptive |
| LOOK-next control passes | 0 | 200 of 200 exchanges | — | Descriptive |
| LOOK-next control pass rate | 0 [0, 0.0182753] |  fraction | — | Descriptive |
| LOOK-next audit clear | 1 |  one for yes | — | Descriptive |
| LOOK-stop independent gain | 0.000219706 [-4.22579e-06, 0.000461168] | 250 nats per decision | — | Descriptive |
| LOOK-stop original gain | 0.000222038 |  nats per decision | — | Descriptive |
| LOOK-stop difference | -2.3321e-06 |  nats per decision | — | Descriptive |
| LOOK-stop control passes | 0 | 200 of 200 exchanges | — | Descriptive |
| LOOK-stop control pass rate | 0 [0, 0.0182753] |  fraction | — | Descriptive |
| LOOK-stop audit clear | 1 |  one for yes | — | Descriptive |

**Verdict — description.** The source was already inspected. This comparison carries no fresh confirmation.

**Limit.** Matching on duration makes the exchange an implementation check only. Unmatched paths stay in place. The exposed sample cannot establish a mechanism.

**Withholding and release condition.** Source records, private keys and individual predictions stay local. Only aggregates and invented examples are released.

[Released table](W13-CHECK-look.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK13/CHECK-look.json)
