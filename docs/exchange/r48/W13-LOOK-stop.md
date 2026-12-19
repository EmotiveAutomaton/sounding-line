# W13-LOOK-stop · Does exact decision value improve the hazard of terminating search?

**Registered prediction.** A value calculation might outperform cheapest then most important. Silence and incomplete attempts count.

**Source and sample.** Class P. [Source and design](../../design/stage-15/week13/DESIGN.md). [Experiment 5](https://github.com/fredcallaway/optimal-nudging/tree/f8d1719725b23851078dc137dff242a0a97b8af0). Experiment 5. Five disjoint participant folds, 250 people and 7,500 trials. Random prices lead, directed prices remain separate.

**Registered quantities.** Compare price and direct history conditional logits with Gaussian and exact value extensions. Stop is the reference. Mask revealed cells, carry partial payments, and fit all coefficients outside the held people. Repeat at completed reveals. Bootstrap held-person means 2,000 times and check tasks separately. Sequence losses sum decisions within trial. Elapsed time does not time individual moves. [Operator](../../../runners/drive/cards/week13_look.py).

random paid gain over history: 0.000222038 [-1.32967e-05, 0.000459525] (250 nats per decision).

<details><summary>All 111 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| random paid price first | 1.0533 |  nats per decision | — | Descriptive |
| random paid sequence price first | 2.82505 |  nats per trial | — | Descriptive |
| random paid history | 0.358372 |  nats per decision | — | Descriptive |
| random paid sequence history | 1.72126 |  nats per trial | — | Descriptive |
| random paid Gaussian | 0.358122 |  nats per decision | — | Descriptive |
| random paid sequence Gaussian | 1.72074 |  nats per trial | — | Descriptive |
| random paid exact | 0.35815 |  nats per decision | — | Descriptive |
| random paid sequence exact | 1.72085 |  nats per trial | — | Descriptive |
| random paid gain over history | 0.000222038 [-1.32967e-05, 0.000459525] | 250 nats per decision | — | Descriptive |
| random paid gain over history half 1 | 0.000184497 | 125 nats per decision | — | Descriptive |
| random paid gain over history half 2 | 0.00025958 | 125 nats per decision | — | Descriptive |
| random paid gain over history task check | 0.000184712 [-0.000116853, 0.000510598] | 914 nats per decision | — | Descriptive |
| random paid opportunities | 14561 |  decisions | — | Descriptive |
| random paid observed stop | 0.171692 |  fraction | — | Descriptive |
| random paid predicted stop | 0.171624 |  fraction | — | Descriptive |
| random paid person calibration gap | 0.104977 |  mean absolute difference | — | Descriptive |
| random paid post-entry gain | 0.000196867 |  nats per decision | — | Descriptive |
| random paid partially paid | 5391 |  opportunities | — | Descriptive |
| random paid continue same | 5030 |  decisions | — | Descriptive |
| random paid switch | 296 |  decisions | — | Descriptive |
| random seen price first | 0.922686 |  nats per decision | — | Descriptive |
| random seen sequence price first | 2.24801 |  nats per trial | — | Descriptive |
| random seen history | 0.442044 |  nats per decision | — | Descriptive |
| random seen sequence history | 1.65454 |  nats per trial | — | Descriptive |
| random seen Gaussian | 0.441771 |  nats per decision | — | Descriptive |
| random seen sequence Gaussian | 1.65414 |  nats per trial | — | Descriptive |
| random seen exact | 0.441794 |  nats per decision | — | Descriptive |
| random seen sequence exact | 1.65423 |  nats per trial | — | Descriptive |
| random seen gain over history | 0.000249554 [-8.50851e-05, 0.000579942] | 250 nats per decision | — | Descriptive |
| random seen gain over history half 1 | 0.000196787 | 125 nats per decision | — | Descriptive |
| random seen gain over history half 2 | 0.000302321 | 125 nats per decision | — | Descriptive |
| random seen gain over history task check | 0.000245489 [-0.000130147, 0.000636605] | 914 nats per decision | — | Descriptive |
| random seen opportunities | 9320 |  decisions | — | Descriptive |
| random seen observed stop | 0.26824 |  fraction | — | Descriptive |
| random seen predicted stop | 0.268112 |  fraction | — | Descriptive |
| random seen person calibration gap | 0.120617 |  mean absolute difference | — | Descriptive |
| random seen post-entry gain | 0.000354729 |  nats per decision | — | Descriptive |
| greedy paid price first | 0.992695 |  nats per decision | — | Descriptive |
| greedy paid sequence price first | 2.68827 |  nats per trial | — | Descriptive |
| greedy paid history | 0.385674 |  nats per decision | — | Descriptive |
| greedy paid sequence history | 1.68427 |  nats per trial | — | Descriptive |
| greedy paid Gaussian | 0.386168 |  nats per decision | — | Descriptive |
| greedy paid sequence Gaussian | 1.68475 |  nats per trial | — | Descriptive |
| greedy paid exact | 0.386056 |  nats per decision | — | Descriptive |
| greedy paid sequence exact | 1.68448 |  nats per trial | — | Descriptive |
| greedy paid gain over history | -0.000381877 [-0.000865405, 0.000105273] | 250 nats per decision | — | Descriptive |
| greedy paid gain over history half 1 | -0.000299057 | 125 nats per decision | — | Descriptive |
| greedy paid gain over history half 2 | -0.000464697 | 125 nats per decision | — | Descriptive |
| greedy paid gain over history task check | 0.000131385 [-0.000488124, 0.000695366] | 935 nats per decision | — | Descriptive |
| greedy paid opportunities | 13040 |  decisions | — | Descriptive |
| greedy paid observed stop | 0.191718 |  fraction | — | Descriptive |
| greedy paid predicted stop | 0.191455 |  fraction | — | Descriptive |
| greedy paid person calibration gap | 0.108362 |  mean absolute difference | — | Descriptive |
| greedy paid post-entry gain | -0.000461154 |  nats per decision | — | Descriptive |
| greedy paid partially paid | 4593 |  opportunities | — | Descriptive |
| greedy paid continue same | 4155 |  decisions | — | Descriptive |
| greedy paid switch | 380 |  decisions | — | Descriptive |
| greedy seen price first | 0.888729 |  nats per decision | — | Descriptive |
| greedy seen sequence price first | 2.16973 |  nats per trial | — | Descriptive |
| greedy seen history | 0.461575 |  nats per decision | — | Descriptive |
| greedy seen sequence history | 1.6247 |  nats per trial | — | Descriptive |
| greedy seen Gaussian | 0.462024 |  nats per decision | — | Descriptive |
| greedy seen sequence Gaussian | 1.62451 |  nats per trial | — | Descriptive |
| greedy seen exact | 0.46193 |  nats per decision | — | Descriptive |
| greedy seen sequence exact | 1.62435 |  nats per trial | — | Descriptive |
| greedy seen gain over history | -0.000354778 [-0.000936928, 0.000232217] | 250 nats per decision | — | Descriptive |
| greedy seen gain over history half 1 | -0.000452866 | 125 nats per decision | — | Descriptive |
| greedy seen gain over history half 2 | -0.00025669 | 125 nats per decision | — | Descriptive |
| greedy seen gain over history task check | 6.7843e-05 [-0.000596532, 0.000729999] | 935 nats per decision | — | Descriptive |
| greedy seen opportunities | 8617 |  decisions | — | Descriptive |
| greedy seen observed stop | 0.290124 |  fraction | — | Descriptive |
| greedy seen predicted stop | 0.289597 |  fraction | — | Descriptive |
| greedy seen person calibration gap | 0.119824 |  mean absolute difference | — | Descriptive |
| greedy seen post-entry gain | 0.000254665 |  nats per decision | — | Descriptive |
| extreme paid price first | 1.03381 |  nats per decision | — | Descriptive |
| extreme paid sequence price first | 2.79557 |  nats per trial | — | Descriptive |
| extreme paid history | 0.376654 |  nats per decision | — | Descriptive |
| extreme paid sequence history | 1.74732 |  nats per trial | — | Descriptive |
| extreme paid Gaussian | 0.376709 |  nats per decision | — | Descriptive |
| extreme paid sequence Gaussian | 1.74753 |  nats per trial | — | Descriptive |
| extreme paid exact | 0.376647 |  nats per decision | — | Descriptive |
| extreme paid sequence exact | 1.74747 |  nats per trial | — | Descriptive |
| extreme paid gain over history | 7.64461e-06 [-6.66913e-05, 8.33526e-05] | 250 nats per decision | — | Descriptive |
| extreme paid gain over history half 1 | 2.66233e-05 | 125 nats per decision | — | Descriptive |
| extreme paid gain over history half 2 | -1.13341e-05 | 125 nats per decision | — | Descriptive |
| extreme paid gain over history task check | -2.65022e-05 [-0.000115628, 6.22597e-05] | 915 nats per decision | — | Descriptive |
| extreme paid opportunities | 14156 |  decisions | — | Descriptive |
| extreme paid observed stop | 0.176604 |  fraction | — | Descriptive |
| extreme paid predicted stop | 0.177127 |  fraction | — | Descriptive |
| extreme paid person calibration gap | 0.111157 |  mean absolute difference | — | Descriptive |
| extreme paid post-entry gain | 2.6593e-06 |  nats per decision | — | Descriptive |
| extreme paid partially paid | 5135 |  opportunities | — | Descriptive |
| extreme paid continue same | 4814 |  decisions | — | Descriptive |
| extreme paid switch | 274 |  decisions | — | Descriptive |
| extreme seen price first | 0.910391 |  nats per decision | — | Descriptive |
| extreme seen sequence price first | 2.23357 |  nats per trial | — | Descriptive |
| extreme seen history | 0.460844 |  nats per decision | — | Descriptive |
| extreme seen sequence history | 1.691 |  nats per trial | — | Descriptive |
| extreme seen Gaussian | 0.460956 |  nats per decision | — | Descriptive |
| extreme seen sequence Gaussian | 1.69133 |  nats per trial | — | Descriptive |
| extreme seen exact | 0.46091 |  nats per decision | — | Descriptive |
| extreme seen sequence exact | 1.69128 |  nats per trial | — | Descriptive |
| extreme seen gain over history | -6.63957e-05 [-0.000165754, 2.93525e-05] | 250 nats per decision | — | Descriptive |
| extreme seen gain over history half 1 | -6.90825e-05 | 125 nats per decision | — | Descriptive |
| extreme seen gain over history half 2 | -6.3709e-05 | 125 nats per decision | — | Descriptive |
| extreme seen gain over history task check | -8.37149e-05 [-0.000193752, 3.28854e-05] | 915 nats per decision | — | Descriptive |
| extreme seen opportunities | 9138 |  decisions | — | Descriptive |
| extreme seen observed stop | 0.273583 |  fraction | — | Descriptive |
| extreme seen predicted stop | 0.274428 |  fraction | — | Descriptive |
| extreme seen person calibration gap | 0.126064 |  mean absolute difference | — | Descriptive |
| extreme seen post-entry gain | 5.93422e-05 |  nats per decision | — | Descriptive |

</details>

**Verdict — description.** The source was already inspected. This comparison carries no fresh confirmation.

**Limit.** Exposed data. Value is computed from the same visible inputs, so a gain identifies a representation advantage only. The first-action shuffle is an implementation check. No fresh human verdict or claim about unobserved thought.

**Withholding and release condition.** Source records, private keys and individual predictions stay local. Only aggregates and invented examples are released.

[Released table](W13-LOOK-stop.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK13/LOOK-stop.json)
