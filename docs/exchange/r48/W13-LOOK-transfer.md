# W13-LOOK-transfer · Does bounded information value help when the price layout is absent from training?

**Registered prediction.** If the value of another look generalizes, it should reduce loss on random prices after training on the other two layouts with travel costs included.

**Source and sample.** Class P. [Source and design](../../design/stage-15/week13/DESIGN.md). [Additional checks](../../design/stage-15/week13/CHECKS.md). [Diagnostic design](../../design/stage-15/week13/RANK5.md). [Experiment 5](https://github.com/fredcallaway/optimal-nudging/tree/f8d1719725b23851078dc137dff242a0a97b8af0). Experiment 5. All 7,500 exposed trials, including immediate stops. Each forecast excludes the entire target layout and both the participant and problem folds. Unobserved endings are censored.

**Registered quantities.** Use five participant folds crossed with five problem folds. Compare linear travel, added squared travel, then the exact bounded value of one look. Omit earlier-trial summaries. Positive gains reduce log loss. Average by person with 2,000 resamples, halves and a task check. In 200 controls rotate only gross-value paths within person, layout and length. Retain recipient prices, masks, travel, fitted coefficients and rival. Singletons stay fixed. [Operator](../../../runners/drive/cards/week13_transfer.py). Each loss and gain is in nats per decision. Size counts people for the main comparison and its halves, and problems for each task check. Control rates are fractions of 200 exchanges.

random value gain: -0.000973491 [-0.00147438, -0.00048007] (250 people).

<details><summary>All 102 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| random held trials | 2500 |  trials | — | Descriptive |
| random decisions | 14561 |  decisions | — | Descriptive |
| random people | 250 |  people | — | Descriptive |
| random problems | 914 |  problems | — | Descriptive |
| random no purchase stops | 943 |  trials | — | Descriptive |
| random censored endings | 0 |  trials | — | Descriptive |
| random test folds | 25 |  intersections | — | Descriptive |
| random linear loss | 1.52649 |  nats per decision | — | Descriptive |
| random quadratic loss | 1.51966 |  nats per decision | — | Descriptive |
| random with value loss | 1.52063 |  nats per decision | — | Descriptive |
| random value decisions scored | 14561 |  decisions | — | Descriptive |
| random value gain | -0.000973491 [-0.00147438, -0.00048007] | 250 people | — | Descriptive |
| random value gain half 1 | -0.000908904 | 125 people | — | Descriptive |
| random value gain half 2 | -0.00103808 | 125 people | — | Descriptive |
| random value gain task check | -0.000597232 [-0.00102236, -0.00019008] | 914 problems | — | Descriptive |
| random motor decisions scored | 14561 |  decisions | — | Descriptive |
| random motor gain | 0.00682934 [0.00501824, 0.00869022] | 250 people | — | Descriptive |
| random motor gain half 1 | 0.00556793 | 125 people | — | Descriptive |
| random motor gain half 2 | 0.00809076 | 125 people | — | Descriptive |
| random motor gain task check | 0.003772 [0.00285393, 0.00475719] | 914 problems | — | Descriptive |
| random before reveal decisions scored | 3037 |  decisions | — | Descriptive |
| random before reveal gain | 0.000687071 [-0.000160348, 0.00148276] | 250 people | — | Descriptive |
| random before reveal gain half 1 | 0.000663324 | 125 people | — | Descriptive |
| random before reveal gain half 2 | 0.000710817 | 125 people | — | Descriptive |
| random before reveal gain task check | 0.00106308 [0.000577556, 0.00154197] | 914 problems | — | Descriptive |
| random after reveal decisions scored | 11524 |  decisions | — | Descriptive |
| random after reveal gain | -0.00165244 [-0.00251472, -0.00085808] | 183 people | — | Descriptive |
| random after reveal gain half 1 | -0.00237867 | 92 people | — | Descriptive |
| random after reveal gain half 2 | -0.000918237 | 91 people | — | Descriptive |
| random after reveal gain task check | -0.00126297 [-0.00184156, -0.000697894] | 776 problems | — | Descriptive |
| random exchangeable | 7868 |  decisions | — | Descriptive |
| random control passes | 200 | 200 exchanges | — | Control |
| random control pass rate | 1 [0.981725, 1] | 200 exchanges | — | Control |
| greedy held trials | 2500 |  trials | — | Descriptive |
| greedy decisions | 13040 |  decisions | — | Descriptive |
| greedy people | 250 |  people | — | Descriptive |
| greedy problems | 935 |  problems | — | Descriptive |
| greedy no purchase stops | 929 |  trials | — | Descriptive |
| greedy censored endings | 0 |  trials | — | Descriptive |
| greedy test folds | 25 |  intersections | — | Descriptive |
| greedy linear loss | 1.55149 |  nats per decision | — | Descriptive |
| greedy quadratic loss | 1.54212 |  nats per decision | — | Descriptive |
| greedy with value loss | 1.54284 |  nats per decision | — | Descriptive |
| greedy value decisions scored | 13040 |  decisions | — | Descriptive |
| greedy value gain | -0.00071353 [-0.00152859, 9.55862e-05] | 250 people | — | Descriptive |
| greedy value gain half 1 | -5.49917e-05 | 125 people | — | Descriptive |
| greedy value gain half 2 | -0.00137207 | 125 people | — | Descriptive |
| greedy value gain task check | -0.00169361 [-0.0023805, -0.000991053] | 935 problems | — | Descriptive |
| greedy motor decisions scored | 13040 |  decisions | — | Descriptive |
| greedy motor gain | 0.009365 [0.00664997, 0.0120188] | 250 people | — | Descriptive |
| greedy motor gain half 1 | 0.00696557 | 125 people | — | Descriptive |
| greedy motor gain half 2 | 0.0117644 | 125 people | — | Descriptive |
| greedy motor gain task check | 0.00520311 [0.0039167, 0.00644906] | 935 problems | — | Descriptive |
| greedy before reveal decisions scored | 2994 |  decisions | — | Descriptive |
| greedy before reveal gain | 0.000495238 [-0.000631554, 0.00171422] | 250 people | — | Descriptive |
| greedy before reveal gain half 1 | 0.000267152 | 125 people | — | Descriptive |
| greedy before reveal gain half 2 | 0.000723325 | 125 people | — | Descriptive |
| greedy before reveal gain task check | 0.000234603 [-0.000476002, 0.000963313] | 935 problems | — | Descriptive |
| greedy after reveal decisions scored | 10046 |  decisions | — | Descriptive |
| greedy after reveal gain | -0.00256907 [-0.00410373, -0.000881709] | 188 people | — | Descriptive |
| greedy after reveal gain half 1 | -0.00228226 | 94 people | — | Descriptive |
| greedy after reveal gain half 2 | -0.00285588 | 94 people | — | Descriptive |
| greedy after reveal gain task check | -0.00374664 [-0.00479663, -0.00274144] | 794 problems | — | Descriptive |
| greedy exchangeable | 7184 |  decisions | — | Descriptive |
| greedy control passes | 0 | 200 exchanges | — | Control |
| greedy control pass rate | 0 [0, 0.0182753] | 200 exchanges | — | Control |
| extreme held trials | 2500 |  trials | — | Descriptive |
| extreme decisions | 14156 |  decisions | — | Descriptive |
| extreme people | 250 |  people | — | Descriptive |
| extreme problems | 915 |  problems | — | Descriptive |
| extreme no purchase stops | 950 |  trials | — | Descriptive |
| extreme censored endings | 0 |  trials | — | Descriptive |
| extreme test folds | 25 |  intersections | — | Descriptive |
| extreme linear loss | 1.51076 |  nats per decision | — | Descriptive |
| extreme quadratic loss | 1.50435 |  nats per decision | — | Descriptive |
| extreme with value loss | 1.50465 |  nats per decision | — | Descriptive |
| extreme value decisions scored | 14156 |  decisions | — | Descriptive |
| extreme value gain | -0.000302315 [-0.000577242, -2.67583e-05] | 250 people | — | Descriptive |
| extreme value gain half 1 | -0.00011811 | 125 people | — | Descriptive |
| extreme value gain half 2 | -0.000486521 | 125 people | — | Descriptive |
| extreme value gain task check | -0.00031712 [-0.000603977, -2.98183e-05] | 915 problems | — | Descriptive |
| extreme motor decisions scored | 14156 |  decisions | — | Descriptive |
| extreme motor gain | 0.00641298 [0.00477833, 0.00816897] | 250 people | — | Descriptive |
| extreme motor gain half 1 | 0.00500236 | 125 people | — | Descriptive |
| extreme motor gain half 2 | 0.00782359 | 125 people | — | Descriptive |
| extreme motor gain task check | 0.00396789 [0.00314937, 0.00482797] | 915 problems | — | Descriptive |
| extreme before reveal decisions scored | 3060 |  decisions | — | Descriptive |
| extreme before reveal gain | 0.000403111 [-0.000101175, 0.000850152] | 250 people | — | Descriptive |
| extreme before reveal gain half 1 | 0.000463677 | 125 people | — | Descriptive |
| extreme before reveal gain half 2 | 0.000342546 | 125 people | — | Descriptive |
| extreme before reveal gain task check | 0.000418413 [0.000122318, 0.000714739] | 915 problems | — | Descriptive |
| extreme after reveal decisions scored | 11096 |  decisions | — | Descriptive |
| extreme after reveal gain | -0.000460161 [-0.000920416, 2.22059e-05] | 181 people | — | Descriptive |
| extreme after reveal gain half 1 | -0.000889998 | 91 people | — | Descriptive |
| extreme after reveal gain half 2 | -2.55481e-05 | 90 people | — | Descriptive |
| extreme after reveal gain task check | -0.00048949 [-0.000902444, -6.12828e-05] | 775 problems | — | Descriptive |
| extreme exchangeable | 7837 |  decisions | — | Descriptive |
| extreme control passes | 0 | 200 exchanges | — | Control |
| extreme control pass rate | 0 [0, 0.0182753] | 200 exchanges | — | Control |
| random control clear | 0 |  one for yes | — | Control |
| greedy control clear | 1 |  one for yes | — | Control |
| extreme control clear | 1 |  one for yes | — | Control |

</details>

**Verdict — void.** All 200 exchanges cleared the test on random prices. The limit was 20. This voids the primary comparison. Neither secondary layout had a positive control. Their estimates are descriptive only.

**Limit.** The primary layout is random prices. A layout with no exchange or at least 21 control passes is void. Matching on duration makes this an implementation check. Exposure prevents fresh confirmation or a claim about mental computation.

**Withholding and release condition.** Source records, private keys and individual predictions stay local. Only aggregates and invented examples are released.

[Released table](W13-LOOK-transfer.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK13/LOOK-transfer.json)
