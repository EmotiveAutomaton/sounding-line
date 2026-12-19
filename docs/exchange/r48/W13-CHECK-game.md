# W13-CHECK-game · Do earlier-rating increments survive an independent reconstruction with the recipient offer fixed?

**Registered prediction.** The alternate reconstruction must match counts and agree at the registered precision.

**Source and sample.** Class P. [Source and design](../../design/stage-15/week13/DESIGN.md). [Additional checks](../../design/stage-15/week13/CHECKS.md). Returning game panel. Final plays only. Identical play-count digest and source, 15,463 players in five folds.

**Registered quantities.** Rebuild the prefix in trial order and use an independent Newton solver. Check choice and normal log-time gains to three decimals. Resample people 2,000 times. In 200 exchanges move only prior ratings within play count, recomputing all interactions at the recipient offer and prompt schedule. Keep both direct scores fixed. [Operator](../../../runners/drive/cards/week13_independent.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| held players | 15463 |  players | — | Descriptive |
| decisions | 463890 |  choices | — | Descriptive |
| valid times | 463890 |  decisions | — | Descriptive |
| singleton strata | 20 |  people left in place | — | Descriptive |
| choice gain | 3.43043e-05 [1.6097e-06, 6.8995e-05] | 15463 nats per decision | — | Descriptive |
| choice gain initial | 3.43043e-05 |  nats per decision | — | Descriptive |
| choice gain difference | -8.81947e-15 |  nats per decision | — | Descriptive |
| choice gain control passes | 0 | 200 of 200 exchanges | — | Descriptive |
| choice gain control pass rate | 0 [0, 0.0182753] |  fraction | — | Descriptive |
| lognormal timing gain | 0.000540119 [0.000287541, 0.00080633] | 15463 nats per decision | — | Descriptive |
| lognormal timing gain initial | 0.000540119 |  nats per decision | — | Descriptive |
| lognormal timing gain difference | -1.03541e-16 |  nats per decision | — | Descriptive |
| lognormal timing gain control passes | 0 | 200 of 200 exchanges | — | Descriptive |
| lognormal timing gain control pass rate | 0 [0, 0.0182753] |  fraction | — | Descriptive |
| lognormal joint gain | 0.000574424 [0.00030252, 0.000843991] | 15463 nats per decision | — | Descriptive |
| lognormal joint gain initial | 0.000574424 |  nats per decision | — | Descriptive |
| lognormal joint gain difference | -8.92309e-15 |  nats per decision | — | Descriptive |
| lognormal joint gain control passes | 0 | 200 of 200 exchanges | — | Descriptive |
| lognormal joint gain control pass rate | 0 [0, 0.0182753] |  fraction | — | Descriptive |
| all estimates agree | 1 |  one for yes | — | Descriptive |

**Verdict — description.** The source was already inspected. This comparison carries no fresh confirmation.

**Limit.** Use these control counts in place of the original diagnostic interaction swap. No assignment of attention. Unmatched strata stay fixed. A discrepancy holds the affected estimate.

**Withholding and release condition.** Source records, private keys and individual predictions stay local. Only aggregates and invented examples are released.

[Released table](W13-CHECK-game.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK13/CHECK-game.json)
