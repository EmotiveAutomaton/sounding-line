# W19-WASH-1 · Direct measures

## 1. Question and claim

Does atomoxetine raise baseline pupil size and reduce previous-choice persistence? Does decision or feedback dilation track uncertainty, with higher tonic pupil weakening the feedback effect on the next choice? Positive numbers follow those predictions. These are descriptive comparisons.

## 2. Source, sample and form

Class P. [de Gee et al.](https://zenodo.org/records/16779024) and [Urai, Braun and Donner](https://doi.org/10.6084/m9.figshare.4300043.v8), CC BY 4.0. We derived trial histories, participant coefficients and new summaries. Every released measure includes the whole subject roster. People receive equal weight. The two samples and their scales are distinct.

## 3. Synthetic calibration and confound controls

Calls per 200 simulations. Drift includes practice and response time. Shift preserves circular order within runs. The limits are 10 calls per null and 18 combined. Recovery must reach 180 at 0.30 and must not fall at a larger dose.

| Measure | Drift | Shift | 0.25 | 0.30 | 0.40 | Decision |
|---|---:|---:|---:|---:|---:|---|
| Drug minus placebo, raw baseline pupil | 10 | 8 | 200 | 200 | 200 | pass |
| Reduction in signed choice persistence | 6 | 9 | 200 | 200 | 200 | pass |
| Decision pupil against uncertainty | 9 | 8 | 200 | 200 | 200 | pass |
| Feedback pupil against uncertainty | 24 | 8 | 200 | 200 | 200 | held |
| Attenuation of the previous feedback interaction | 9 | 5 | 200 | 200 | 200 | pass |

## 4. Estimates and 95% intervals

Studentized intervals use 2,000 draws of whole participants. C1 measures original pupil units and the difference in signed choice coefficients. Urai uses standardized negative absolute coherence for uncertainty. Attenuation reverses the sign of the prior baseline by prior feedback coefficient for the next switch.

| Source | Measure | Estimate | Interval | People | Trials | Reading |
|---|---|---:|---:|---:|---:|---|
| C1 | Drug minus placebo, raw baseline pupil | 651.0541 | [223.8873, 1057.612] | 19 | 72670 | positive |
| C1 | Reduction in signed choice persistence | 0.03182419 | [0.009089962, 0.05830648] | 19 | 72670 | positive |
| Urai | Decision pupil against uncertainty | 0.03112413 | [0.02061267, 0.04447732] | 27 | 62838 | positive |
| Urai | Attenuation of the previous feedback interaction | 0.0006782934 | [-0.001747471, 0.002880319] | 27 | 62838 | unresolved |

## 5. Independent check

The second reader rebuilt trial order, exclusions, lags and scores from the source. Singular-value projection agreed with pivoted QR on signs, estimates and both interval endpoints to 0.00000001. Both whole-roster disclosure implementations agreed. [Table](../../../results/phase_2_4_stage_15/WEEK19/WASH_DIRECT.json) · [Generator](../../../runners/drive/cards/week19_direct_release.py) · [Control and estimand plan](../../design/stage-15/week19/WASH_DIRECT.md).

## 6. What changes in ToMpathy

No parameter update. Keep decision-time uncertainty distinct from the effect of feedback on a later choice. See also the [separate interaction estimates](W19-WASH-1.md).

## 7. Hard limit

**Descriptive.** A shift within a run largely preserves a visit mean. The drift control therefore matters for the treatment comparison. A row marked held has no human estimate because its controls failed. Only a separately validated instrument could reopen it. The [C1b hold](W19-WASH-1-hold.md) remains in place. Neither concurrent associations nor the cross-visit difference establishes a learning mechanism.
