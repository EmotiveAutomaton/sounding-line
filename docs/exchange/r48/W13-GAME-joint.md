# W13-GAME-joint · Is a forecast gain carried by choice or by timing conditional on choice?

**Registered prediction.** An earlier rating might improve the next decision forecast after controlling for choices and outcomes.

**Source and sample.** Class P. [Source and design](../../design/stage-15/week13/DESIGN.md). Rutledge game. 15,463 players, 30 final decisions each. No separate first-play panel.

**Registered quantities.** Five disjoint player folds. Re-estimate shrunk choice and reward sensitivity from earlier plays and current visible history only. Include offer, balance, practice, time since rating and prior outcomes. Fit conditional log-time densities under both choices in each training fold. Use the actual choice only to evaluate its joint likelihood. Compare lognormal, heavy-tailed and shifted inverse Gaussian timing. Retain all positive times. Bootstrap player means 2,000 times and check exact offer groups. [Operator](../../../runners/drive/cards/week13_game.py).

lognormal joint gain: 0.000574424 [0.000296149, 0.000845709] (15463 nats per decision).

<details><summary>All 40 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| choice gain | 3.43043e-05 [-4.21489e-07, 6.8211e-05] | 15463 nats per decision | — | Descriptive |
| choice gain half 1 | 2.68717e-05 | 7732 nats per decision | — | Descriptive |
| choice gain half 2 | 4.17378e-05 | 7731 nats per decision | — | Descriptive |
| choice gain task check | 3.7393e-05 [3.21131e-06, 7.25239e-05] | 251 nats per decision | — | Descriptive |
| direct choice loss | 0.517162 |  nats | — | Descriptive |
| own rating loss | 0.517128 |  nats | — | Descriptive |
| nonpositive or missing excluded | 0 |  trials | — | Descriptive |
| lognormal direct | 0.805648 |  log-time loss | — | Descriptive |
| lognormal rating | 0.805108 |  log-time loss | — | Descriptive |
| lognormal timing gain | 0.000540119 [0.000266728, 0.00080217] | 15463 nats per decision | — | Descriptive |
| lognormal timing gain half 1 | 0.000403142 | 7732 nats per decision | — | Descriptive |
| lognormal timing gain half 2 | 0.000677114 | 7731 nats per decision | — | Descriptive |
| lognormal timing gain task check | 0.000458669 [0.000329821, 0.000581701] | 251 nats per decision | — | Descriptive |
| lognormal joint gain | 0.000574424 [0.000296149, 0.000845709] | 15463 nats per decision | — | Descriptive |
| lognormal joint gain half 1 | 0.000450608 | 7732 nats per decision | — | Descriptive |
| lognormal joint gain half 2 | 0.000698256 | 7731 nats per decision | — | Descriptive |
| lognormal joint gain task check | 0.000496062 [0.000361429, 0.000633964] | 251 nats per decision | — | Descriptive |
| lognormal coverage 10 | 0.0649227 |  observed fraction | — | Descriptive |
| Student direct | 0.767268 |  log-time loss | — | Descriptive |
| Student rating | 0.766602 |  log-time loss | — | Descriptive |
| Student timing gain | 0.000666024 [0.000392268, 0.000936348] | 15463 nats per decision | — | Descriptive |
| Student timing gain half 1 | 0.000625061 | 7732 nats per decision | — | Descriptive |
| Student timing gain half 2 | 0.000706993 | 7731 nats per decision | — | Descriptive |
| Student timing gain task check | 0.000519974 [0.000380132, 0.000656556] | 251 nats per decision | — | Descriptive |
| Student joint gain | 0.000700329 [0.000400368, 0.000991369] | 15463 nats per decision | — | Descriptive |
| Student joint gain half 1 | 0.000569514 | 7732 nats per decision | — | Descriptive |
| Student joint gain half 2 | 0.00083116 | 7731 nats per decision | — | Descriptive |
| Student joint gain task check | 0.000557367 [0.000419978, 0.000700219] | 251 nats per decision | — | Descriptive |
| lognormal coverage 50 | 0.54672 |  observed fraction | — | Descriptive |
| shifted inverse Gaussian direct | 2.79027 |  log-time loss | — | Descriptive |
| shifted inverse Gaussian rating | 2.80915 |  log-time loss | — | Descriptive |
| shifted inverse Gaussian timing gain | -0.0188777 [-0.0549887, 0.0081026] | 15463 nats per decision | — | Descriptive |
| shifted inverse Gaussian timing gain half 1 | -0.011139 | 7732 nats per decision | — | Descriptive |
| shifted inverse Gaussian timing gain half 2 | -0.0266174 | 7731 nats per decision | — | Descriptive |
| shifted inverse Gaussian timing gain task check | -0.00441974 [-0.0336011, 0.0259717] | 251 nats per decision | — | Descriptive |
| shifted inverse Gaussian joint gain | -0.0188434 [-0.0562102, 0.00869179] | 15463 nats per decision | — | Descriptive |
| shifted inverse Gaussian joint gain half 1 | -0.0128896 | 7732 nats per decision | — | Descriptive |
| shifted inverse Gaussian joint gain half 2 | -0.0247979 | 7731 nats per decision | — | Descriptive |
| shifted inverse Gaussian joint gain task check | -0.00438235 [-0.0335023, 0.0255331] | 251 nats per decision | — | Descriptive |
| lognormal coverage 90 | 0.907103 |  observed fraction | — | Descriptive |

</details>

**Verdict — description.** The source was already inspected. This comparison carries no fresh confirmation.

**Limit.** Exposed sample. A timing association cannot identify attention or a latent process. The full simulation gate is required before any new reading.

**Withholding and release condition.** Source records, private keys and individual predictions stay local. Only aggregates and invented examples are released.

[Released table](W13-GAME-joint.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK13/GAME-joint.json)
