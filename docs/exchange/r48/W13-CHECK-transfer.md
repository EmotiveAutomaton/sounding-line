# W13-CHECK-transfer · Does a separate calculation reproduce the failed transfer control?

**Registered prediction.** An independent reconstruction using the same saved fits should match the original gains and reproduce the control failure.

**Source and sample.** Class P. [Source and design](../../design/stage-15/week13/DESIGN.md). [Additional checks](../../design/stage-15/week13/CHECKS.md). [Control verification](../../design/stage-15/week13/TRANSFER_CHECK.md). [Experiment 5](https://github.com/fredcallaway/optimal-nudging/tree/f8d1719725b23851078dc137dff242a0a97b8af0). The same 7,500 exposed trials, 225 frozen coefficient sets and three price layouts. No new participants or fits.

**Registered quantities.** Recover the visible state from logged attempts with CHECK-look. Compute the cost relative to the chosen action. Rebuild the same participant and problem folds and the 200 within-person path rotations per layout. Verify a bijection, keep the original price and rival, compare counts exactly and require losses and gains within 0.00000001 nats. [Operator](../../../runners/drive/cards/week13_transfer_check.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| layouts reproduced | 3 | 3 layouts | — | Control |
| random maximum absolute difference | 1.12757e-17 |  nats per decision | — | Control |
| random controls reproduced | 200 | 200 exchanges | — | Control |
| random lowest control gain | 0.00522777 |  nats per decision | — | Control |
| random highest control gain | 0.00636577 |  nats per decision | — | Control |
| random reconciled | 1 |  one for yes | — | Control |
| greedy maximum absolute difference | 2.22045e-16 |  nats per decision | — | Control |
| greedy controls reproduced | 0 | 200 exchanges | — | Control |
| greedy lowest control gain | -0.0175753 |  nats per decision | — | Control |
| greedy highest control gain | -0.0159105 |  nats per decision | — | Control |
| greedy reconciled | 1 |  one for yes | — | Control |
| extreme maximum absolute difference | 1.04083e-17 |  nats per decision | — | Control |
| extreme controls reproduced | 0 | 200 exchanges | — | Control |
| extreme lowest control gain | 0.00149531 |  nats per decision | — | Control |
| extreme highest control gain | 0.00218782 |  nats per decision | — | Control |
| extreme reconciled | 1 |  one for yes | — | Control |

**Verdict — description.** All three layouts matched the recorded scores, support and control counts. The random-price control gains ranged from .00523 to .00637 nats per decision, above the .005 threshold throughout.

**Limit.** A match verifies the calculation only. A failed control still voids the original comparison. The control range is the minimum and maximum of exactly the same exchanges.

**Withholding and release condition.** Source records, private keys and individual predictions stay local. Only aggregates and invented examples are released.

[Released table](W13-CHECK-transfer.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK13/CHECK-transfer.json)
