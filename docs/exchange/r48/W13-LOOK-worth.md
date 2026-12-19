# W13-LOOK-worth · When do the exact prize calculation and the Gaussian approximation disagree?

**Registered prediction.** A value calculation might outperform cheapest then most important. Silence and incomplete attempts count.

**Source and sample.** Class P. [Source and design](../../design/stage-15/week13/DESIGN.md). [Experiment 5](https://github.com/fredcallaway/optimal-nudging/tree/f8d1719725b23851078dc137dff242a0a97b8af0). Experiment 5. Each paid prefix and final decision, stratified by price assignment.

**Registered quantities.** Enumerate integers zero to ten, charge remaining price, compare with stopping and the continuous approximation. A two-reveal rollout allows a second best look or immediate termination on a fixed prefix of 250 trials per arm. [Operator](../../../runners/drive/cards/week13_look.py).

random states: 14561 ( decision opportunities).

<details><summary>All 33 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| random states | 14561 |  decision opportunities | — | Descriptive |
| random later states | 12061 |  opportunities | — | Descriptive |
| random disjoint optima | 141 |  states | — | Descriptive |
| random exact net | 4.35563 |  expected points | — | Descriptive |
| random Gaussian net | 4.40856 |  expected points | — | Descriptive |
| random exact observed agreement | 0.327648 |  tie credit | — | Descriptive |
| random two-look net | 11.7282 |  first 250 initial states | — | Descriptive |
| random matched one-look net | 7.38062 |  first 250 initial states | — | Descriptive |
| random different best cell | 0.036 |  first 250 initial states | — | Descriptive |
| random disagreement / exact | 0.20331 | 141 141 disjoint states | — | Descriptive |
| random disagreement / Gaussian | 0.308747 | 141 141 disjoint states | — | Descriptive |
| greedy states | 13040 |  decision opportunities | — | Descriptive |
| greedy later states | 10540 |  opportunities | — | Descriptive |
| greedy disjoint optima | 120 |  states | — | Descriptive |
| greedy exact net | 3.8339 |  expected points | — | Descriptive |
| greedy Gaussian net | 3.87557 |  expected points | — | Descriptive |
| greedy exact observed agreement | 0.315308 |  tie credit | — | Descriptive |
| greedy two-look net | 12.1284 |  first 250 initial states | — | Descriptive |
| greedy matched one-look net | 7.6184 |  first 250 initial states | — | Descriptive |
| greedy different best cell | 0.024 |  first 250 initial states | — | Descriptive |
| greedy disagreement / exact | 0.137083 | 120 120 disjoint states | — | Descriptive |
| greedy disagreement / Gaussian | 0.336111 | 120 120 disjoint states | — | Descriptive |
| extreme states | 14156 |  decision opportunities | — | Descriptive |
| extreme later states | 11656 |  opportunities | — | Descriptive |
| extreme disjoint optima | 114 |  states | — | Descriptive |
| extreme exact net | 4.15809 |  expected points | — | Descriptive |
| extreme Gaussian net | 4.2101 |  expected points | — | Descriptive |
| extreme exact observed agreement | 0.310037 |  tie credit | — | Descriptive |
| extreme two-look net | 11.8916 |  first 250 initial states | — | Descriptive |
| extreme matched one-look net | 7.40913 |  first 250 initial states | — | Descriptive |
| extreme different best cell | 0.008 |  first 250 initial states | — | Descriptive |
| extreme disagreement / exact | 0.171053 | 114 114 disjoint states | — | Descriptive |
| extreme disagreement / Gaussian | 0.261696 | 114 114 disjoint states | — | Descriptive |

</details>

**Verdict — description.** The source was already inspected. This comparison carries no fresh confirmation.

**Limit.** Modelled points exclude motor time. Targeted price can itself signal value. Agreement on disagreement trials is conditional.

**Withholding and release condition.** Source records, private keys and individual predictions stay local. Only aggregates and invented examples are released.

[Released table](W13-LOOK-worth.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK13/LOOK-worth.json)
