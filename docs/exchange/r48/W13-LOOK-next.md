# W13-LOOK-next · Does exact decision value improve prediction of the next paid action?

**Registered prediction.** A value calculation might outperform cheapest then most important. Silence and incomplete attempts count.

**Source and sample.** Class P. [Source and design](../../design/stage-15/week13/DESIGN.md). [Experiment 5](https://github.com/fredcallaway/optimal-nudging/tree/f8d1719725b23851078dc137dff242a0a97b8af0). Experiment 5. Five disjoint participant folds, 250 people and 7,500 trials. Random prices lead, directed prices remain separate.

**Registered quantities.** Compare price and direct history conditional logits with Gaussian and exact value extensions. Stop is the reference. Mask revealed cells, carry partial payments, and fit all coefficients outside the held people. Repeat at completed reveals. Bootstrap held-person means 2,000 times and check tasks separately. Sequence losses sum decisions within trial. Elapsed time does not time individual moves. [Operator](../../../runners/drive/cards/week13_look.py).

random paid gain over history: 0.000665638 [-0.000132782, 0.00152693] (250 nats per decision).

<details><summary>All 113 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| random paid price first | 2.21532 |  nats per decision | — | Descriptive |
| random paid sequence price first | 12.6027 |  nats per trial | — | Descriptive |
| random paid history | 1.18479 |  nats per decision | — | Descriptive |
| random paid sequence history | 7.84659 |  nats per trial | — | Descriptive |
| random paid Gaussian | 1.18418 |  nats per decision | — | Descriptive |
| random paid sequence Gaussian | 7.84593 |  nats per trial | — | Descriptive |
| random paid exact | 1.18413 |  nats per decision | — | Descriptive |
| random paid sequence exact | 7.84541 |  nats per trial | — | Descriptive |
| random paid gain over history | 0.000665638 [-0.000132782, 0.00152693] | 250 nats per decision | — | Descriptive |
| random paid gain over history half 1 | 0.000985245 | 125 nats per decision | — | Descriptive |
| random paid gain over history half 2 | 0.000346032 | 125 nats per decision | — | Descriptive |
| random paid gain over history task check | 0.000501753 [-0.000199324, 0.00122666] | 914 nats per decision | — | Descriptive |
| random paid opportunities | 14561 |  decisions | — | Descriptive |
| random paid observed stop | 0.171692 |  fraction | — | Descriptive |
| random paid predicted stop | 0.171624 |  fraction | — | Descriptive |
| random paid person calibration gap | 0.104977 |  mean absolute difference | — | Descriptive |
| random paid post-entry gain | 0.00160972 |  nats per decision | — | Descriptive |
| random paid partially paid | 5391 |  opportunities | — | Descriptive |
| random paid continue same | 5030 |  decisions | — | Descriptive |
| random paid switch | 296 |  decisions | — | Descriptive |
| unseen together gain | 0.000480766 |  nats per decision | — | Descriptive |
| unseen together support | 2656 |  decisions | — | Descriptive |
| random seen price first | 2.06994 |  nats per decision | — | Descriptive |
| random seen sequence price first | 8.464 |  nats per trial | — | Descriptive |
| random seen history | 1.48617 |  nats per decision | — | Descriptive |
| random seen sequence history | 7.25899 |  nats per trial | — | Descriptive |
| random seen Gaussian | 1.48573 |  nats per decision | — | Descriptive |
| random seen sequence Gaussian | 7.25826 |  nats per trial | — | Descriptive |
| random seen exact | 1.48564 |  nats per decision | — | Descriptive |
| random seen sequence exact | 7.2577 |  nats per trial | — | Descriptive |
| random seen gain over history | 0.000524286 [-0.000631119, 0.0016517] | 250 nats per decision | — | Descriptive |
| random seen gain over history half 1 | 0.000577985 | 125 nats per decision | — | Descriptive |
| random seen gain over history half 2 | 0.000470588 | 125 nats per decision | — | Descriptive |
| random seen gain over history task check | 0.000349722 [-0.00068147, 0.00132302] | 914 nats per decision | — | Descriptive |
| random seen opportunities | 9320 |  decisions | — | Descriptive |
| random seen observed stop | 0.26824 |  fraction | — | Descriptive |
| random seen predicted stop | 0.268112 |  fraction | — | Descriptive |
| random seen person calibration gap | 0.120617 |  mean absolute difference | — | Descriptive |
| random seen post-entry gain | 0.00219222 |  nats per decision | — | Descriptive |
| greedy paid price first | 2.15126 |  nats per decision | — | Descriptive |
| greedy paid sequence price first | 11.4954 |  nats per trial | — | Descriptive |
| greedy paid history | 1.20968 |  nats per decision | — | Descriptive |
| greedy paid sequence history | 7.36353 |  nats per trial | — | Descriptive |
| greedy paid Gaussian | 1.20939 |  nats per decision | — | Descriptive |
| greedy paid sequence Gaussian | 7.35738 |  nats per trial | — | Descriptive |
| greedy paid exact | 1.20942 |  nats per decision | — | Descriptive |
| greedy paid sequence exact | 7.35823 |  nats per trial | — | Descriptive |
| greedy paid gain over history | 0.000260779 [-0.00115141, 0.00177414] | 250 nats per decision | — | Descriptive |
| greedy paid gain over history half 1 | 0.000307489 | 125 nats per decision | — | Descriptive |
| greedy paid gain over history half 2 | 0.00021407 | 125 nats per decision | — | Descriptive |
| greedy paid gain over history task check | 0.00119702 [-9.13303e-05, 0.00249548] | 935 nats per decision | — | Descriptive |
| greedy paid opportunities | 13040 |  decisions | — | Descriptive |
| greedy paid observed stop | 0.191718 |  fraction | — | Descriptive |
| greedy paid predicted stop | 0.191455 |  fraction | — | Descriptive |
| greedy paid person calibration gap | 0.108362 |  mean absolute difference | — | Descriptive |
| greedy paid post-entry gain | -0.000493619 |  nats per decision | — | Descriptive |
| greedy paid partially paid | 4593 |  opportunities | — | Descriptive |
| greedy paid continue same | 4155 |  decisions | — | Descriptive |
| greedy paid switch | 380 |  decisions | — | Descriptive |
| greedy seen price first | 1.99841 |  nats per decision | — | Descriptive |
| greedy seen sequence price first | 7.71128 |  nats per trial | — | Descriptive |
| greedy seen history | 1.47275 |  nats per decision | — | Descriptive |
| greedy seen sequence history | 6.63067 |  nats per trial | — | Descriptive |
| greedy seen Gaussian | 1.47156 |  nats per decision | — | Descriptive |
| greedy seen sequence Gaussian | 6.62378 |  nats per trial | — | Descriptive |
| greedy seen exact | 1.47171 |  nats per decision | — | Descriptive |
| greedy seen sequence exact | 6.62481 |  nats per trial | — | Descriptive |
| greedy seen gain over history | 0.00104335 [-0.00116272, 0.00312911] | 250 nats per decision | — | Descriptive |
| greedy seen gain over history half 1 | 0.000212035 | 125 nats per decision | — | Descriptive |
| greedy seen gain over history half 2 | 0.00187466 | 125 nats per decision | — | Descriptive |
| greedy seen gain over history task check | 0.001675 [-0.000177058, 0.00345105] | 935 nats per decision | — | Descriptive |
| greedy seen opportunities | 8617 |  decisions | — | Descriptive |
| greedy seen observed stop | 0.290124 |  fraction | — | Descriptive |
| greedy seen predicted stop | 0.289597 |  fraction | — | Descriptive |
| greedy seen person calibration gap | 0.119824 |  mean absolute difference | — | Descriptive |
| greedy seen post-entry gain | 0.000564203 |  nats per decision | — | Descriptive |
| extreme paid price first | 2.19495 |  nats per decision | — | Descriptive |
| extreme paid sequence price first | 12.4253 |  nats per trial | — | Descriptive |
| extreme paid history | 1.17929 |  nats per decision | — | Descriptive |
| extreme paid sequence history | 7.72741 |  nats per trial | — | Descriptive |
| extreme paid Gaussian | 1.17949 |  nats per decision | — | Descriptive |
| extreme paid sequence Gaussian | 7.72906 |  nats per trial | — | Descriptive |
| extreme paid exact | 1.17944 |  nats per decision | — | Descriptive |
| extreme paid sequence exact | 7.72903 |  nats per trial | — | Descriptive |
| extreme paid gain over history | -0.000150744 [-0.000365396, 5.22427e-05] | 250 nats per decision | — | Descriptive |
| extreme paid gain over history half 1 | -0.00013541 | 125 nats per decision | — | Descriptive |
| extreme paid gain over history half 2 | -0.000166077 | 125 nats per decision | — | Descriptive |
| extreme paid gain over history task check | -0.000112565 [-0.000301715, 7.27363e-05] | 915 nats per decision | — | Descriptive |
| extreme paid opportunities | 14156 |  decisions | — | Descriptive |
| extreme paid observed stop | 0.176604 |  fraction | — | Descriptive |
| extreme paid predicted stop | 0.177127 |  fraction | — | Descriptive |
| extreme paid person calibration gap | 0.111157 |  mean absolute difference | — | Descriptive |
| extreme paid post-entry gain | -0.000400758 |  nats per decision | — | Descriptive |
| extreme paid partially paid | 5135 |  opportunities | — | Descriptive |
| extreme paid continue same | 4814 |  decisions | — | Descriptive |
| extreme paid switch | 274 |  decisions | — | Descriptive |
| extreme seen price first | 2.05429 |  nats per decision | — | Descriptive |
| extreme seen sequence price first | 8.31161 |  nats per trial | — | Descriptive |
| extreme seen history | 1.49191 |  nats per decision | — | Descriptive |
| extreme seen sequence history | 7.14033 |  nats per trial | — | Descriptive |
| extreme seen Gaussian | 1.49227 |  nats per decision | — | Descriptive |
| extreme seen sequence Gaussian | 7.14228 |  nats per trial | — | Descriptive |
| extreme seen exact | 1.49225 |  nats per decision | — | Descriptive |
| extreme seen sequence exact | 7.14225 |  nats per trial | — | Descriptive |
| extreme seen gain over history | -0.000338721 [-0.000643083, -3.15365e-05] | 250 nats per decision | — | Descriptive |
| extreme seen gain over history half 1 | -0.000566378 | 125 nats per decision | — | Descriptive |
| extreme seen gain over history half 2 | -0.000111064 | 125 nats per decision | — | Descriptive |
| extreme seen gain over history task check | -0.000331426 [-0.000611427, -5.06428e-05] | 915 nats per decision | — | Descriptive |
| extreme seen opportunities | 9138 |  decisions | — | Descriptive |
| extreme seen observed stop | 0.273583 |  fraction | — | Descriptive |
| extreme seen predicted stop | 0.274428 |  fraction | — | Descriptive |
| extreme seen person calibration gap | 0.126064 |  mean absolute difference | — | Descriptive |
| extreme seen post-entry gain | -0.00084421 |  nats per decision | — | Descriptive |

</details>

**Verdict — description.** The source was already inspected. This comparison carries no fresh confirmation.

**Limit.** Exposed data. Value is computed from the same visible inputs, so a gain identifies a representation advantage only. The first-action shuffle is an implementation check. No fresh human verdict or claim about unobserved thought.

**Withholding and release condition.** Source records, private keys and individual predictions stay local. Only aggregates and invented examples are released.

[Released table](W13-LOOK-next.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK13/LOOK-next.json)
