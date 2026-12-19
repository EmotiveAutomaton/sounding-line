# W13-CW-probe · Does correcting the inserted option change a local history forecast?

**Registered prediction.** Correcting an insertion can alter the history available before the target. The archived pilot stays out.

**Source and sample.** Class P. [Source and design](../../design/stage-15/week13/DESIGN.md). CoAuthor. Four-way handling prediction for 234 targets from 31 writers. Twelve excluded pilot targets.

**Registered quantities.** Keep each archived menu, donor and renderer. Apply the same add-one action-frequency ranker in every arm, weighting earlier decisions by character-trigram overlap with the draft and available menu. H0 is the uniform prior. Bootstrap mean loss differences over writers 2,000 times. [Operator](../../../runners/drive/cards/week13_writer.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| excluded pilot | 12 |  targets | — | Descriptive |
| H0 canonical loss | 1.38629 |  nats per decision | — | Descriptive |
| H0 changed | 0 | 234 of 234 prompts | — | Descriptive |
| H0 gain over archive | 0 [0, 0] | 31 nats per decision | — | Descriptive |
| H0 gain over H0 | 0 [0, 0] | 31 nats per decision | — | Descriptive |
| H1 canonical loss | 1.1749 |  nats per decision | — | Descriptive |
| H1 changed | 10 | 234 of 234 prompts | — | Descriptive |
| H1 gain over archive | -0.000217798 [-0.000499296, 0] | 31 nats per decision | — | Descriptive |
| H1 gain over H0 | 0.211392 [0.123423, 0.304248] | 31 nats per decision | — | Descriptive |
| H2 canonical loss | 1.19361 |  nats per decision | — | Descriptive |
| H2 changed | 50 | 234 of 234 prompts | — | Descriptive |
| H2 gain over archive | 0.000481497 [-0.000341597, 0.00165332] | 31 nats per decision | — | Descriptive |
| H2 gain over H0 | 0.192686 [0.0916842, 0.284738] | 31 nats per decision | — | Descriptive |
| H3 canonical loss | 1.24656 |  nats per decision | — | Descriptive |
| H3 changed | 103 | 234 of 234 prompts | — | Descriptive |
| H3 gain over archive | 0.000470422 [-0.000262013, 0.0013972] | 31 nats per decision | — | Descriptive |
| H3 gain over H0 | 0.139739 [0.0295686, 0.250986] | 31 nats per decision | — | Descriptive |

**Verdict — description.** The source was already inspected. This comparison carries no fresh confirmation.

**Limit.** This is a CPU retrieval comparator. No frontier or substitute language model ran. Reusing inspected targets cannot confirm a mechanism.

**Withholding and release condition.** Source records, private keys and individual predictions stay local. Only aggregates and invented examples are released.

[Released table](W13-CW-probe.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK13/CW-probe.json)
