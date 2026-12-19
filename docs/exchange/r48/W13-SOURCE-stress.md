# W13-SOURCE-stress · Can hidden copying reduce the value of an equally accurate archive?

**Registered prediction.** Treating a copy as independent can waste a purchase even if the archive remains equally accurate. Regret must vanish at independence.

**Source and sample.** Class P. [Source and design](../../design/stage-15/week13/DESIGN.md). [Additional checks](../../design/stage-15/week13/CHECKS.md). [Diagnostic design](../../design/stage-15/week13/RANK5.md). One first reading and one optional purchase. Six reread regimes crossed with four archive regimes, each cell weighted equally.

**Registered quantities.** Enumerate both faults and both messages. Keep archive accuracy at .78 by adjusting its independent branch. Price rereading at .02 and the archive at .03. Score the independence policy under the true law, including its final act. Give ties to stopping, then rereading. [Operator](../../../runners/drive/cards/week13_stress.py). Loss is expected payoff per decision. A source change means that the two policies make different first choices.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| average payoff loss | 0.003775 | 24 cells | — | Descriptive |
| changed first choices | 5 | 24 cells | — | Descriptive |
| informed ties | 1 | 24 cells | — | Descriptive |
| largest payoff loss | 0.0394 | 24 cells | — | Descriptive |
| copy 0 changes | 0 | 6 cells | — | Descriptive |
| copy 0 mean loss | 0 | 6 cells | — | Descriptive |
| copy 0.1 changes | 1 | 6 cells | — | Descriptive |
| copy 0.1 mean loss | 0.000166667 | 6 cells | — | Descriptive |
| copy 0.25 changes | 1 | 6 cells | — | Descriptive |
| copy 0.25 mean loss | 0.00256667 | 6 cells | — | Descriptive |
| copy 0.5 changes | 3 | 6 cells | — | Descriptive |
| copy 0.5 mean loss | 0.0123667 | 6 cells | — | Descriptive |

**Verdict — description.** Ignoring copying changes 5 of 24 first choices and costs 0.003775 payoff per decision on average.

**Limit.** The mixture weights, fallback and payoffs are stipulated. The exact grid carries no sampling uncertainty or human estimate.

**Withholding and release condition.** Source records, private keys and individual predictions stay local. Only aggregates and invented examples are released.

[Released table](W13-SOURCE-stress.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK13/SOURCE-stress.json)
