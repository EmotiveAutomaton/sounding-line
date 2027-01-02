# W20-EXT-DICES-PROFILE · Can midpoint use and sensitivity to item differences be told apart?

**Registered prediction.** The midpoint measure should respond to wider or narrower neutral categories. Agreement with other raters should respond to differences in item sensitivity. Each measure should rarely respond to a different mechanism.

**Source and sample.** Class P. Google LLC, Aroyo et al., [DICES (2023), CC BY 4.0](https://github.com/google-research-datasets/dices-dataset/tree/b5596d9edd585361967991a591abc7b11fb1f7a3). The study used the local projection of assignments. All responses were simulated. We kept all assignments as item references. The statistic gives equal weight to each ordered pair of distinct connected item groups for the same rater code. A rater with more groups contributes more pairs. A code with only one group contributes no pair.

**Registered quantities.** We scored middle-category use and agreement beyond the agreement of distinct peers separately. Agreement is a proxy for sensitivity. For each simulated panel we compared the responses to the other raters on the same item, centered within connected groups, and tested recurrence across pairs. Detection required a positive excess above 1.96 standard errors with clustering by rater and group, plus a two-sided sign test on 499 group flips. A second implementation rebuilt the graph and reproduced every decision. Each estimate below counts detections. Size is the number of simulated panels in that checkpoint, including earlier panels. Observations repeat that denominator. Dose measures the strength of the planted rater effect. The two nulls have item differences alone or with group offsets. Rival rows switch on a different effect at dose 0.25. No human estimate or interval applies. Within each checkpoint, the limits for nulls and separately for rivals were 5% each and 9% combined. At least 85% of the middle dose had to be detected, with no drop across the three doses. [Registration](../../design/stage-15/week20/DICES_PAIRS.md).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Midpoint · 200 · null with items | 1 | 200 simulated panels | 200 | Control |
| Midpoint · 200 · null with groups | 2 | 200 simulated panels | 200 | Control |
| Midpoint · 200 · low dose 0.15 | 200 | 200 simulated panels | 200 | Control |
| Midpoint · 200 · middle dose 0.25 | 200 | 200 simulated panels | 200 | Control |
| Midpoint · 200 · high dose 0.40 | 199 | 200 simulated panels | 200 | Control |
| Midpoint · 200 · rival endorsement | 3 | 200 simulated panels | 200 | Control |
| Midpoint · 200 · rival item sensitivity | 179 | 200 simulated panels | 200 | Control |
| Agreement · 200 · null with items | 2 | 200 simulated panels | 200 | Control |
| Agreement · 200 · null with groups | 1 | 200 simulated panels | 200 | Control |
| Agreement · 200 · low dose 0.15 | 200 | 200 simulated panels | 200 | Control |
| Agreement · 200 · middle dose 0.25 | 200 | 200 simulated panels | 200 | Control |
| Agreement · 200 · high dose 0.40 | 200 | 200 simulated panels | 200 | Control |
| Agreement · 200 · rival endorsement | 52 | 200 simulated panels | 200 | Control |
| Agreement · 200 · rival neutral width | 17 | 200 simulated panels | 200 | Control |
| Agreement · 1000 · null with items | 10 | 1000 simulated panels | 1000 | Control |
| Agreement · 1000 · null with groups | 5 | 1000 simulated panels | 1000 | Control |
| Agreement · 1000 · low dose 0.15 | 999 | 1000 simulated panels | 1000 | Control |
| Agreement · 1000 · middle dose 0.25 | 1000 | 1000 simulated panels | 1000 | Control |
| Agreement · 1000 · high dose 0.40 | 999 | 1000 simulated panels | 1000 | Control |
| Agreement · 1000 · rival endorsement | 237 | 1000 simulated panels | 1000 | Control |
| Agreement · 1000 · rival neutral width | 87 | 1000 simulated panels | 1000 | Control |
| Agreement · 2000 · null with items | 21 | 2000 simulated panels | 2000 | Control |
| Agreement · 2000 · null with groups | 17 | 2000 simulated panels | 2000 | Control |
| Agreement · 2000 · low dose 0.15 | 1993 | 2000 simulated panels | 2000 | Control |
| Agreement · 2000 · middle dose 0.25 | 1995 | 2000 simulated panels | 2000 | Control |
| Agreement · 2000 · high dose 0.40 | 1995 | 2000 simulated panels | 2000 | Control |
| Agreement · 2000 · rival endorsement | 487 | 2000 simulated panels | 2000 | Control |
| Agreement · 2000 · rival neutral width | 153 | 2000 simulated panels | 2000 | Control |

**Verdict — Profile withheld.** Midpoint recovery fell from 200 to 199 at the highest dose. Sensitivity alone caused 179 midpoint calls in 200 panels. Agreement initially passed detection, missed monotonicity at 1,000 and passed detection at 2,000. At that depth endorsement alone caused 487 agreement calls and a change in neutral width caused 153. No checkpoint cleared both profile requirements.

**Limit.** More frequent agreement need not reflect greater sensitivity. This proxy cannot identify a person's discrimination slope.

**Withholding and release condition.** Only aggregate instrument checks are reported. No observed answer entered either implementation. Scoring people would require its own registration, evidence of stable contributor identities, disclosure review and an admissible instrument. Both original split tests retain their coverage stops.

[Released table](W20-EXT-DICES-PROFILE.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK20/DICES_PAIRS_AUDIT.json)
