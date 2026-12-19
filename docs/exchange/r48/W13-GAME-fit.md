# W13-GAME-fit · Does a previous rating improve the next choice forecast?

**Registered prediction.** An earlier rating might improve the next decision forecast after controlling for choices and outcomes.

**Source and sample.** Class P. [Source and design](../../design/stage-15/week13/DESIGN.md). Rutledge game. 15,463 players, 30 final decisions each. No separate first-play panel.

**Registered quantities.** Five disjoint player folds. Re-estimate shrunk choice and reward sensitivity from earlier plays and current visible history only. Include offer, balance, practice, time since rating and prior outcomes. Compare direct history with the same model plus the earlier rating and its offer interactions. Exchange only complete rating paths within play-count strata 200 times, preserving trial order and offers. Singleton strata stay fixed. Bootstrap player means 2,000 times and check exact offer groups. [Operator](../../../runners/drive/cards/week13_game.py). **Correction to the operator description.** The main fit used each player’s own offers. The diagnostic exchange retained the direct offer predictors but moved the interaction with the donor offer along with the rating. Its control count cannot qualify the increment. See CHECK-game for the exchange with the original offer held fixed.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| choice gain | 3.43043e-05 [-4.21489e-07, 6.8211e-05] | 15463 nats per decision | — | Descriptive |
| choice gain half 1 | 2.68717e-05 | 7732 nats per decision | — | Descriptive |
| choice gain half 2 | 4.17378e-05 | 7731 nats per decision | — | Descriptive |
| choice gain task check | 3.7393e-05 [3.21131e-06, 7.25239e-05] | 251 nats per decision | — | Descriptive |
| direct choice loss | 0.517162 |  nats | — | Descriptive |
| own rating loss | 0.517128 |  nats | — | Descriptive |
| prior rating control passes | 0 | 200 of 200 exchanges | — | Descriptive |
| prior rating control pass rate | 0 [0, 0.0182753] |  fraction | — | Descriptive |
| matched donor loss | 0.517222 |  nats | — | Descriptive |
| offer loss | 0.605474 |  nats | — | Descriptive |
| balance and inertia loss | 0.587159 |  nats | — | Descriptive |
| post only loss | 0.517151 |  nats | — | Descriptive |
| last rating only loss | 0.517157 |  nats | — | Descriptive |
| scalar confidence loss | 0.517088 |  nats | — | Descriptive |
| fixed projection loss | 0.517045 |  nats | — | Descriptive |
| gain support | 170093 |  decisions | — | Descriptive |
| gain gain | -5.39999e-05 |  nats | — | Descriptive |
| loss support | 170093 |  decisions | — | Descriptive |
| loss gain | 6.16678e-05 |  nats | — | Descriptive |
| mixed support | 123704 |  decisions | — | Descriptive |
| mixed gain | 0.000118098 |  nats | — | Descriptive |
| unseen player and offer | -1.66469e-05 |  nats per decision | — | Descriptive |

**Verdict — description.** The source was already inspected. This comparison carries no fresh confirmation.

**Limit.** Exposed sample. A timing association cannot identify attention or a latent process. The full simulation gate is required before any new reading.

**Withholding and release condition.** Source records, private keys and individual predictions stay local. Only aggregates and invented examples are released.

[Released table](W13-GAME-fit.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK13/GAME-fit.json)
