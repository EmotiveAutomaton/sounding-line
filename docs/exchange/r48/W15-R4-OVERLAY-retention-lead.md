# W15-R4-OVERLAY-retention-lead · Does an independent implementation recover the Week 14 OVERLAY-retention-lead comparison?

**Registered prediction.** Independent reconstruction must preserve the denominator, sign and three-place estimates.

**Source and sample.** Class P. [Registered design](../../design/stage-15/week15/SHEET_2026-12-21_B.md). Returning players with at least four plays in the archived game projection.

**Registered quantities.** Choose a penalty on training players, predict fourth-play return from the first three plays, and bootstrap both the observed and inverse-probability weighted contrasts. Recompute 2,000 player resamples.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Quantities differing at registered precision | 0 |  quantities | — | Control |
| Three plays available | 7234 |  players | — | Control |
| Returned | 4240 |  players | — | Control |
| Fourth play decisions | 72080 |  decisions | — | Control |
| Adverse windows | 19534 |  decisions | — | Control |
| Nonzero signals | 39559 |  decisions | — | Control |
| Personal gain observed | 1.47911e-05 [-2.84162e-05, 5.88178e-05] | 4240 clipped nats per decision | — | Control |
| Personal gain weighted | 1.91622e-05 [-2.5448e-05, 6.18567e-05] | 4240 clipped nats per decision | — | Control |
| Advantage over donor observed | 5.46687e-05 [5.37923e-06, 0.000108564] | 4240 clipped nats per decision | — | Control |
| Advantage over donor weighted | 5.52022e-05 [1.6427e-06, 0.000109477] | 4240 clipped nats per decision | — | Control |

**Verdict — description.** The reconstruction agreed on the checked quantities. Pursuit OPENED. Warrant DESCRIPTIVE ONLY.

**Limit.** Support, signs and rounded interval estimates agree. Return is selective and donor fits share players. A lead uses information unavailable at choice time. This is a technical check on a reused source.

**Withholding and release condition.** Only aggregates across the eligible contributors are released. Source records, text, grouping keys and fitted weights stay local.

[Released table](W15-R4-OVERLAY-retention-lead.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK15/R4-OVERLAY-retention-lead.json)
