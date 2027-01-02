# W20-EXT-DICES-PAIR · Can the test distinguish repeated endorsement from other response patterns?

**Registered prediction.** A consistent shift toward one end of the response scale should recur across unrelated items. Changing the width of the middle category or sensitivity to item differences should rarely trigger this test.

**Source and sample.** Class P. Google LLC, Aroyo et al., [DICES (2023), CC BY 4.0](https://github.com/google-research-datasets/dices-dataset/tree/b5596d9edd585361967991a591abc7b11fb1f7a3). The study used the local projection of assignments. All responses were simulated. We kept all assignments as item references. The statistic gives equal weight to each ordered pair of distinct connected item groups for the same rater code. A rater with more groups contributes more pairs. A code with only one group contributes no pair.

**Registered quantities.** For each simulated panel we compared the responses to the other raters on the same item, centered within connected groups, and tested recurrence across pairs. Detection required a positive excess above 1.96 standard errors with clustering by rater and group, plus a two-sided sign test on 499 group flips. A second implementation rebuilt the graph and reproduced every decision. Each estimate below counts detections. Size is the number of simulated panels in that checkpoint, including earlier panels. Observations repeat that denominator. Dose measures the strength of the planted rater effect. The two nulls have item differences alone or with group offsets. Rival rows switch on a different effect at dose 0.25. No human estimate or interval applies. Within each checkpoint, the limits for nulls and separately for rivals were 5% each and 9% combined. At least 85% of the middle dose had to be detected, with no drop across the three doses. [Registration](../../design/stage-15/week20/DICES_PAIRS.md).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Direction · 200 · null with items | 1 | 200 simulated panels | 200 | Control |
| Direction · 200 · null with groups | 4 | 200 simulated panels | 200 | Control |
| Direction · 200 · low dose 0.15 | 200 | 200 simulated panels | 200 | Control |
| Direction · 200 · middle dose 0.25 | 200 | 200 simulated panels | 200 | Control |
| Direction · 200 · high dose 0.40 | 200 | 200 simulated panels | 200 | Control |
| Direction · 200 · rival neutral width | 2 | 200 simulated panels | 200 | Control |
| Direction · 200 · rival item sensitivity | 2 | 200 simulated panels | 200 | Control |
| Direction · 1000 · null with items | 13 | 1000 simulated panels | 1000 | Control |
| Direction · 1000 · null with groups | 15 | 1000 simulated panels | 1000 | Control |
| Direction · 1000 · low dose 0.15 | 1000 | 1000 simulated panels | 1000 | Control |
| Direction · 1000 · middle dose 0.25 | 1000 | 1000 simulated panels | 1000 | Control |
| Direction · 1000 · high dose 0.40 | 1000 | 1000 simulated panels | 1000 | Control |
| Direction · 1000 · rival neutral width | 13 | 1000 simulated panels | 1000 | Control |
| Direction · 1000 · rival item sensitivity | 12 | 1000 simulated panels | 1000 | Control |
| Direction · 2000 · null with items | 19 | 2000 simulated panels | 2000 | Control |
| Direction · 2000 · null with groups | 30 | 2000 simulated panels | 2000 | Control |
| Direction · 2000 · low dose 0.15 | 2000 | 2000 simulated panels | 2000 | Control |
| Direction · 2000 · middle dose 0.25 | 2000 | 2000 simulated panels | 2000 | Control |
| Direction · 2000 · high dose 0.40 | 2000 | 2000 simulated panels | 2000 | Control |
| Direction · 2000 · rival neutral width | 22 | 2000 simulated panels | 2000 | Control |
| Direction · 2000 · rival item sensitivity | 23 | 2000 simulated panels | 2000 | Control |

**Verdict — Qualified in simulation.** At 2,000 panels the two nulls produced 19 and 30 calls. The three planted doses each produced 2,000. Changing the middle category or item sensitivity alone gave 22 and 23. Every earlier checkpoint also passed.

**Limit.** Frequent raters dominate the available pairs. This cannot estimate the average person's tendency or establish what people actually judged.

**Withholding and release condition.** Only aggregate instrument checks are reported. No observed answer entered either implementation. Scoring people would require its own registration, evidence of stable contributor identities, disclosure review and an admissible instrument. Both original split tests retain their coverage stops.

[Released table](W20-EXT-DICES-PAIR.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK20/DICES_PAIRS_AUDIT.json)
