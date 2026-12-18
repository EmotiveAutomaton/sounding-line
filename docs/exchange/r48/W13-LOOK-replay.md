# W13-LOOK-replay · Which cheap rules match the first completed reveal?

**Registered prediction.** A value calculation might outperform cheapest then most important. Silence and incomplete attempts count.

**Source and sample.** Class P. [Source and design](../../design/stage-15/week13/DESIGN.md). [Experiment 5](https://github.com/fredcallaway/optimal-nudging/tree/f8d1719725b23851078dc137dff242a0a97b8af0). Callaway, Hardy and Griffiths, Experiment 5. 7500 nonpractice trials from 250 participants.

**Registered quantities.** Decrement the displayed price once per attempt in row-major order. Match the complete ordered list and final earnings. Split ties equally among maxima. Separate targeted layouts. [Operator](../../../runners/drive/cards/week13_heads.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| random uniform | 0.04 | 1535 share of 1535 first reveals | — | Descriptive |
| random upper left | 0.0703583 | 1535 share of 1535 first reveals | — | Descriptive |
| random weight | 0.122541 | 1535 share of 1535 first reveals | — | Descriptive |
| random price | 0.143757 | 1535 share of 1535 first reveals | — | Descriptive |
| random weight then price | 0.402649 | 1535 share of 1535 first reveals | — | Descriptive |
| random Gaussian | 0.41798 | 1535 share of 1535 first reveals | — | Descriptive |
| random ratio | 0.425072 | 1535 share of 1535 first reveals | — | Descriptive |
| random price then weight | 0.425939 | 1535 share of 1535 first reveals | — | Descriptive |
| random disjoint net and ratio | 165 |  revealing trials | — | Descriptive |
| greedy uniform | 0.04 | 1545 share of 1545 first reveals | — | Descriptive |
| greedy upper left | 0.0783172 | 1545 share of 1545 first reveals | — | Descriptive |
| greedy weight | 0.122104 | 1545 share of 1545 first reveals | — | Descriptive |
| greedy price | 0.145415 | 1545 share of 1545 first reveals | — | Descriptive |
| greedy weight then price | 0.424283 | 1545 share of 1545 first reveals | — | Descriptive |
| greedy Gaussian | 0.434703 | 1545 share of 1545 first reveals | — | Descriptive |
| greedy ratio | 0.446026 | 1545 share of 1545 first reveals | — | Descriptive |
| greedy price then weight | 0.447724 | 1545 share of 1545 first reveals | — | Descriptive |
| greedy disjoint net and ratio | 119 |  revealing trials | — | Descriptive |
| extreme uniform | 0.04 | 1529 share of 1529 first reveals | — | Descriptive |
| extreme upper left | 0.088947 | 1529 share of 1529 first reveals | — | Descriptive |
| extreme weight | 0.122128 | 1529 share of 1529 first reveals | — | Descriptive |
| extreme price | 0.141378 | 1529 share of 1529 first reveals | — | Descriptive |
| extreme weight then price | 0.379355 | 1529 share of 1529 first reveals | — | Descriptive |
| extreme Gaussian | 0.393296 | 1529 share of 1529 first reveals | — | Descriptive |
| extreme ratio | 0.405372 | 1529 share of 1529 first reveals | — | Descriptive |
| extreme price then weight | 0.404415 | 1529 share of 1529 first reveals | — | Descriptive |
| extreme disjoint net and ratio | 172 |  revealing trials | — | Descriptive |

**Verdict — description.** The source was already inspected. This comparison carries no fresh confirmation.

**Limit.** Previously inspected. Payment can require three clicks. Trial duration in milliseconds cannot date a particular click.

**Withholding and release condition.** Source records, private keys and individual predictions stay local. Only aggregates and invented examples are released.

[Released table](W13-LOOK-replay.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK13/LOOK-replay.json)
