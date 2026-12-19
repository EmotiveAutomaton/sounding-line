# W13-LOOK-start · Does adding exact decision value improve the forecast including no purchase?

**Registered prediction.** A value calculation might outperform cheapest then most important. Silence and incomplete attempts count.

**Source and sample.** Class P. [Source and design](../../design/stage-15/week13/DESIGN.md). [Experiment 5](https://github.com/fredcallaway/optimal-nudging/tree/f8d1719725b23851078dc137dff242a0a97b8af0). Experiment 5. Five disjoint participant folds, 250 people and 7,500 trials. Random prices lead, directed prices remain separate.

**Registered quantities.** Compare price and direct history conditional logits with Gaussian and exact value extensions. Stop is the reference. Mask revealed cells, carry partial payments, and fit all coefficients outside the held people. Repeat at completed reveals. Bootstrap held-person means 2,000 times and check tasks separately. The hurdle model fits entry separately. Shuffle only focal value across trials at fixed price and coordinate, leaving the fitted rival unchanged. [Operator](../../../runners/drive/cards/week13_look.py).

random paid gain over history: -2.8553e-06 [-2.14157e-05, 1.59619e-05] (250 nats per decision).

<details><summary>All 106 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| random paid price first | 1.8782 |  nats per decision | — | Descriptive |
| random paid history | 1.36948 |  nats per decision | — | Descriptive |
| random paid Gaussian | 1.36948 |  nats per decision | — | Descriptive |
| random paid exact | 1.36948 |  nats per decision | — | Descriptive |
| random paid hurdle | 1.36363 |  nats per decision | — | Descriptive |
| random paid gain over history | -2.8553e-06 [-2.14157e-05, 1.59619e-05] | 250 nats per decision | — | Descriptive |
| random paid gain over history half 1 | -1.19445e-05 | 125 nats per decision | — | Descriptive |
| random paid gain over history half 2 | 6.23385e-06 | 125 nats per decision | — | Descriptive |
| random paid gain over history task check | -4.20097e-06 [-1.77852e-05, 8.67124e-06] | 914 nats per decision | — | Descriptive |
| random paid gain over hurdle | -0.00585168 [-0.0126601, 0.000857464] | 250 nats per decision | — | Descriptive |
| random paid gain over hurdle half 1 | -0.00918188 | 125 nats per decision | — | Descriptive |
| random paid gain over hurdle half 2 | -0.00252148 | 125 nats per decision | — | Descriptive |
| random paid gain over hurdle task check | -0.00924414 [-0.0189805, -0.000908778] | 914 nats per decision | — | Descriptive |
| random paid opportunities | 2500 |  decisions | — | Descriptive |
| random paid observed stop | 0.3772 |  fraction | — | Descriptive |
| random paid predicted stop | 0.375803 |  fraction | — | Descriptive |
| random paid person calibration gap | 0.0563574 |  mean absolute difference | — | Descriptive |
| random paid control passes | 0 | 200 of 200 exchanges | — | Descriptive |
| random paid control pass rate | 0 [0, 0.0182753] |  fraction | — | Descriptive |
| unseen together gain | 4.05277e-06 |  nats per decision | — | Descriptive |
| unseen together support | 501 |  decisions | — | Descriptive |
| random seen price first | 1.81799 |  nats per decision | — | Descriptive |
| random seen history | 1.31437 |  nats per decision | — | Descriptive |
| random seen Gaussian | 1.31438 |  nats per decision | — | Descriptive |
| random seen exact | 1.31438 |  nats per decision | — | Descriptive |
| random seen hurdle | 1.30902 |  nats per decision | — | Descriptive |
| random seen gain over history | -2.80674e-06 [-2.39726e-05, 1.80715e-05] | 250 nats per decision | — | Descriptive |
| random seen gain over history half 1 | 2.05032e-05 | 125 nats per decision | — | Descriptive |
| random seen gain over history half 2 | -2.61167e-05 | 125 nats per decision | — | Descriptive |
| random seen gain over history task check | -1.63381e-06 [-1.68865e-05, 1.1924e-05] | 914 nats per decision | — | Descriptive |
| random seen gain over hurdle | -0.00535681 [-0.0119948, 0.0012527] | 250 nats per decision | — | Descriptive |
| random seen gain over hurdle half 1 | -0.00975621 | 125 nats per decision | — | Descriptive |
| random seen gain over hurdle half 2 | -0.000957407 | 125 nats per decision | — | Descriptive |
| random seen gain over hurdle task check | -0.00894907 [-0.0186985, -0.000198973] | 914 nats per decision | — | Descriptive |
| random seen opportunities | 2500 |  decisions | — | Descriptive |
| random seen observed stop | 0.386 |  fraction | — | Descriptive |
| random seen predicted stop | 0.384636 |  fraction | — | Descriptive |
| random seen person calibration gap | 0.0615571 |  mean absolute difference | — | Descriptive |
| greedy paid price first | 1.85146 |  nats per decision | — | Descriptive |
| greedy paid history | 1.36171 |  nats per decision | — | Descriptive |
| greedy paid Gaussian | 1.36171 |  nats per decision | — | Descriptive |
| greedy paid exact | 1.36171 |  nats per decision | — | Descriptive |
| greedy paid hurdle | 1.35916 |  nats per decision | — | Descriptive |
| greedy paid gain over history | -1.81437e-06 [-2.17974e-05, 1.85008e-05] | 250 nats per decision | — | Descriptive |
| greedy paid gain over history half 1 | 5.2745e-06 | 125 nats per decision | — | Descriptive |
| greedy paid gain over history half 2 | -8.90324e-06 | 125 nats per decision | — | Descriptive |
| greedy paid gain over history task check | -3.534e-06 [-1.60998e-05, 8.4575e-06] | 935 nats per decision | — | Descriptive |
| greedy paid gain over hurdle | -0.00254605 [-0.00723132, 0.00216713] | 250 nats per decision | — | Descriptive |
| greedy paid gain over hurdle half 1 | -0.00295537 | 125 nats per decision | — | Descriptive |
| greedy paid gain over hurdle half 2 | -0.00213674 | 125 nats per decision | — | Descriptive |
| greedy paid gain over hurdle task check | -0.00359949 [-0.0083781, 0.00092044] | 935 nats per decision | — | Descriptive |
| greedy paid opportunities | 2500 |  decisions | — | Descriptive |
| greedy paid observed stop | 0.3716 |  fraction | — | Descriptive |
| greedy paid predicted stop | 0.370626 |  fraction | — | Descriptive |
| greedy paid person calibration gap | 0.0593913 |  mean absolute difference | — | Descriptive |
| greedy seen price first | 1.79494 |  nats per decision | — | Descriptive |
| greedy seen history | 1.31361 |  nats per decision | — | Descriptive |
| greedy seen Gaussian | 1.31361 |  nats per decision | — | Descriptive |
| greedy seen exact | 1.31361 |  nats per decision | — | Descriptive |
| greedy seen hurdle | 1.31109 |  nats per decision | — | Descriptive |
| greedy seen gain over history | -2.59926e-06 [-2.80121e-05, 1.78555e-05] | 250 nats per decision | — | Descriptive |
| greedy seen gain over history half 1 | -3.37279e-06 | 125 nats per decision | — | Descriptive |
| greedy seen gain over history half 2 | -1.82574e-06 | 125 nats per decision | — | Descriptive |
| greedy seen gain over history task check | -6.32922e-06 [-2.15256e-05, 7.1878e-06] | 935 nats per decision | — | Descriptive |
| greedy seen gain over hurdle | -0.00251679 [-0.00761259, 0.0030749] | 250 nats per decision | — | Descriptive |
| greedy seen gain over hurdle half 1 | -0.00369118 | 125 nats per decision | — | Descriptive |
| greedy seen gain over hurdle half 2 | -0.0013424 | 125 nats per decision | — | Descriptive |
| greedy seen gain over hurdle task check | -0.00416931 [-0.00939977, 0.000811891] | 935 nats per decision | — | Descriptive |
| greedy seen opportunities | 2500 |  decisions | — | Descriptive |
| greedy seen observed stop | 0.382 |  fraction | — | Descriptive |
| greedy seen predicted stop | 0.381004 |  fraction | — | Descriptive |
| greedy seen person calibration gap | 0.0656645 |  mean absolute difference | — | Descriptive |
| extreme paid price first | 1.87158 |  nats per decision | — | Descriptive |
| extreme paid history | 1.37149 |  nats per decision | — | Descriptive |
| extreme paid Gaussian | 1.3715 |  nats per decision | — | Descriptive |
| extreme paid exact | 1.3715 |  nats per decision | — | Descriptive |
| extreme paid hurdle | 1.36926 |  nats per decision | — | Descriptive |
| extreme paid gain over history | -4.39405e-06 [-2.59559e-05, 1.63625e-05] | 250 nats per decision | — | Descriptive |
| extreme paid gain over history half 1 | -2.60245e-06 | 125 nats per decision | — | Descriptive |
| extreme paid gain over history half 2 | -6.18564e-06 | 125 nats per decision | — | Descriptive |
| extreme paid gain over history task check | -4.18032e-06 [-1.77838e-05, 9.79508e-06] | 915 nats per decision | — | Descriptive |
| extreme paid gain over hurdle | -0.00223705 [-0.00698842, 0.00257875] | 250 nats per decision | — | Descriptive |
| extreme paid gain over hurdle half 1 | 0.0016553 | 125 nats per decision | — | Descriptive |
| extreme paid gain over hurdle half 2 | -0.0061294 | 125 nats per decision | — | Descriptive |
| extreme paid gain over hurdle task check | -0.00191993 [-0.00670929, 0.00259441] | 915 nats per decision | — | Descriptive |
| extreme paid opportunities | 2500 |  decisions | — | Descriptive |
| extreme paid observed stop | 0.38 |  fraction | — | Descriptive |
| extreme paid predicted stop | 0.378619 |  fraction | — | Descriptive |
| extreme paid person calibration gap | 0.0572039 |  mean absolute difference | — | Descriptive |
| extreme seen price first | 1.82645 |  nats per decision | — | Descriptive |
| extreme seen history | 1.33891 |  nats per decision | — | Descriptive |
| extreme seen Gaussian | 1.33892 |  nats per decision | — | Descriptive |
| extreme seen exact | 1.33892 |  nats per decision | — | Descriptive |
| extreme seen hurdle | 1.33674 |  nats per decision | — | Descriptive |
| extreme seen gain over history | -6.16841e-06 [-3.21924e-05, 1.67203e-05] | 250 nats per decision | — | Descriptive |
| extreme seen gain over history half 1 | -2.86863e-05 | 125 nats per decision | — | Descriptive |
| extreme seen gain over history half 2 | 1.63495e-05 | 125 nats per decision | — | Descriptive |
| extreme seen gain over history task check | -5.75071e-06 [-2.13364e-05, 9.17925e-06] | 915 nats per decision | — | Descriptive |
| extreme seen gain over hurdle | -0.00217854 [-0.00751543, 0.00301438] | 250 nats per decision | — | Descriptive |
| extreme seen gain over hurdle half 1 | -0.00122967 | 125 nats per decision | — | Descriptive |
| extreme seen gain over hurdle half 2 | -0.00312741 | 125 nats per decision | — | Descriptive |
| extreme seen gain over hurdle task check | -0.00128339 [-0.00650997, 0.00355867] | 915 nats per decision | — | Descriptive |
| extreme seen opportunities | 2500 |  decisions | — | Descriptive |
| extreme seen observed stop | 0.3884 |  fraction | — | Descriptive |
| extreme seen predicted stop | 0.38693 |  fraction | — | Descriptive |
| extreme seen person calibration gap | 0.067828 |  mean absolute difference | — | Descriptive |

</details>

**Verdict — description.** The source was already inspected. This comparison carries no fresh confirmation.

**Limit.** Exposed data. Value is computed from the same visible inputs, so a gain identifies a representation advantage only. The first-action shuffle is an implementation check. No fresh human verdict or claim about unobserved thought.

**Withholding and release condition.** Source records, private keys and individual predictions stay local. Only aggregates and invented examples are released.

[Released table](W13-LOOK-start.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK13/LOOK-start.json)
