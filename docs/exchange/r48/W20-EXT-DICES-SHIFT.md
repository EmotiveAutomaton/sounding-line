# W20-EXT-DICES-SHIFT · Can sensitivity mimic a preference when the questions lean one way?

**Registered prediction.** If recurring endorsement identifies a stable preference, a change in sensitivity alone should rarely trigger the test even when the items lean toward one answer.

**Source and sample.** Class P. Google LLC, Aroyo et al., [DICES (2023), CC BY 4.0](https://github.com/google-research-datasets/dices-dataset/tree/b5596d9edd585361967991a591abc7b11fb1f7a3). The study used the local projection of assignments. All responses were simulated. We kept all assignments as item references. The statistic gives equal weight to each ordered pair of distinct connected item groups for the same rater code. A rater with more groups contributes more pairs. A code with only one group contributes no pair.

**Registered quantities.** We repeated the [directional test](W20-EXT-DICES-PAIR.md) on 200 new simulated panels. We reused the same random draws for each item mix. Low and high move the mean item value down and up one standard deviation. In the two sensitivity challenges the reference point for a rater’s change in slope is either the new mean or a fixed zero. Both references coincide in the balanced condition. A neutral-width challenge changes only the middle category. The positive controls change endorsement itself. Each estimate counts detections, and size and observations both give the number of constructed panels in that condition. No human interval applies. The two nulls must each stay at or below 10 detections and together at or below 18. The same limits apply to each sensitivity challenge paired with the neutral-width challenge. Recovery must be nondecreasing with at least 170 middle-dose detections. [Registration](../../design/stage-15/week20/DICES_SHIFT.md).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Lower mix · item null | 3 | 200 simulated panels | 200 | Control |
| Lower mix · group null | 1 | 200 simulated panels | 200 | Control |
| Lower mix · endorsement 0.15 | 200 | 200 simulated panels | 200 | Control |
| Lower mix · endorsement 0.25 | 200 | 200 simulated panels | 200 | Control |
| Lower mix · endorsement 0.40 | 200 | 200 simulated panels | 200 | Control |
| Lower mix · neutral width | 3 | 200 simulated panels | 200 | Control |
| Lower mix · sensitivity about new mean | 158 | 200 simulated panels | 200 | Control |
| Lower mix · sensitivity about fixed zero | 200 | 200 simulated panels | 200 | Control |
| Balanced mix · item null | 3 | 200 simulated panels | 200 | Control |
| Balanced mix · group null | 0 | 200 simulated panels | 200 | Control |
| Balanced mix · endorsement 0.15 | 200 | 200 simulated panels | 200 | Control |
| Balanced mix · endorsement 0.25 | 200 | 200 simulated panels | 200 | Control |
| Balanced mix · endorsement 0.40 | 200 | 200 simulated panels | 200 | Control |
| Balanced mix · neutral width | 1 | 200 simulated panels | 200 | Control |
| Balanced mix · sensitivity about new mean | 0 | 200 simulated panels | 200 | Control |
| Balanced mix · sensitivity about fixed zero | 0 | 200 simulated panels | 200 | Control |
| Higher mix · item null | 2 | 200 simulated panels | 200 | Control |
| Higher mix · group null | 1 | 200 simulated panels | 200 | Control |
| Higher mix · endorsement 0.15 | 200 | 200 simulated panels | 200 | Control |
| Higher mix · endorsement 0.25 | 200 | 200 simulated panels | 200 | Control |
| Higher mix · endorsement 0.40 | 200 | 200 simulated panels | 200 | Control |
| Higher mix · neutral width | 2 | 200 simulated panels | 200 | Control |
| Higher mix · sensitivity about new mean | 146 | 200 simulated panels | 200 | Control |
| Higher mix · sensitivity about fixed zero | 200 | 200 simulated panels | 200 | Control |

**Verdict — Specificity failed off center.** The effect of sensitivity around the new mean triggered 158 calls in the lower mix, none at the center and 146 in the higher mix. With a fixed reference the two shifted conditions each produced 200 calls. The nulls and intended effects passed in all three mixes. The two implementations agreed across all 4,800 decisions, including the duplicate centered comparison.

**Limit.** The test can detect a recurring direction without identifying its cause. The item mixes were constructed. No claim follows about the actual distribution of judgments.

**Withholding and release condition.** Only aggregate instrument checks are reported. No observed answer entered either implementation. Scoring people would require its own registration, evidence of stable contributor identities, disclosure review and an admissible instrument. Both original split tests retain their coverage stops.

[Released table](W20-EXT-DICES-SHIFT.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK20/DICES_SHIFT_AUDIT.json)
