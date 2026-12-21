# W15-PARETO-separate · Does early issue information transfer across separated negotiator roles?

**Registered prediction.** A lower confidence bound above .005 nats per target role supports transfer under the specified grouping.

**Source and sample.** Class P. [Registered design](../../design/stage-15/week15/SHEET_2026-12-21.md). CaSiNo, Chawla and colleagues, CC BY 4.0. Assigned priorities and logged deals. The same dialogues were studied in Week 14.

**Registered quantities.** Assign whole grouping keys to five folds in ten repeats. Exclude both held keys from training. Score each target and the subset with both roles in the same fold. Pair the baseline by dialogue with the same repeat weights. Use 2,000 dialogue draws and 2,000 key draws with product weights.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Target unique dialogues | 1030 |  dialogues | — | Descriptive |
| Target role tests | 20600 |  repeated role tests | — | Descriptive |
| Target prior loss | 1.09993 |  nats per role | — | Descriptive |
| Target calibrated loss | 0.914221 |  nats per role | — | Descriptive |
| Target gain by dialogue | 0.185709 [0.158419, 0.212482] |  nats per role | — | Descriptive |
| Target paired drop by dialogue | 0.00234964 [0.000853741, 0.0038609] |  nats per role | — | Descriptive |
| Both unique dialogues | 931 |  dialogues | — | Descriptive |
| Both role tests | 4216 |  repeated role tests | — | Descriptive |
| Both prior loss | 1.09967 |  nats per role | — | Descriptive |
| Both calibrated loss | 0.90233 |  nats per role | — | Descriptive |
| Both gain by dialogue | 0.197342 [0.165203, 0.229801] |  nats per role | — | Descriptive |
| Both paired drop by dialogue | 0.00154405 [-0.000748299, 0.00382445] |  nats per role | — | Descriptive |
| Target gain by key | 0.185709 [0.134011, 0.233961] |  nats per role | — | Descriptive |
| Target paired drop by key | 0.00234964 [-0.0002872, 0.00519595] |  nats per role | — | Descriptive |
| Both gain by key | 0.197342 [0.13713, 0.254664] |  nats per role | — | Descriptive |
| Both paired drop by key | 0.00154405 [-0.00203667, 0.00564146] |  nats per role | — | Descriptive |

**Verdict — description.** Previously inspected observations. The return keeps the protected tests together. Pursuit OPENED. Warrant DESCRIPTIVE ONLY.

**Limit.** Key equality is a proxy for repeated participation. Intervals condition on the ten fitted partitions. The null and independent reconstruction govern any transfer claim.

**Withholding and release condition.** Only aggregates across the eligible contributors are released. Source records, text, grouping keys and fitted weights stay local.

[Released table](W15-PARETO-separate.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK15/PARETO-separate.json)
