# Week 14 · Change between adjacent reports

DESIGN CHECK (2026-12-20)

Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.

Gates, null/alternative/direction: under the null the lag-specific cue terms give no additional prediction beyond the reported cue, prior feelings, elapsed time and inertia. Under the alternative smooth interactions may improve held log loss by more than .005 nats per item with a positive lower limit and outperform the free lag bins. The direction of this error is a false positive when scale persistence is read as recovery. Subtracting another affected outcome can erase a genuine change.

Verdict bands per arm, exhaustive: hold broken clocks, overlaps entering the sample, out-of-scale ratings, invalid reference slopes and failed exclusions. Under 20 contributors in any band give only support. All valid comparisons stay descriptive. No unaffected reference, known onset or independently timed perturbation is assumed. No recovery time or response mechanism is identified.

## The conditional trajectory fallback of section 6

The earlier [0057 clock audit](../../../exchange/r48/W14-REPAIR-paired0057.md) has 20,905 pairs. Retain the identical adjacency rule on that diary, then repeat separately on 0056. Use the previously bound Wave 1 items in [the earlier trace design](TRACES.md). Earlier criticism is paired with later anger and earlier disregard with later sadness. For each comparison the other feeling is a deliberately vulnerable reference, with possible response to the same event. Keep complete pairs with both within-report clocks ordered, a strictly positive gap up to 1,440 minutes between submission and the next creation and ratings in the six valid levels. This broader endpoint differs from the earlier three-prior-report requirement.

Predict the next rating at prompt creation, conditioning on the still unobserved response being recorded and on the realized gap. No later cue or outcome enters the predictor. Use both earlier cues, both earlier feelings, the square of the focal rating, its interaction with the earlier cue, log of one plus elapsed minutes and its interaction with the earlier focal rating. Contrast a four-rate basis with scales 30, 90, 240 and 720 minutes and free bands with boundaries at 90, 240 and 720 minutes. Each adds its own main terms plus interactions with the focal cue and rating. For each forecast, select a cumulative ridge penalty from eight powers of ten from .0001 to 1000 on separate training people, then refit on all four training folds. Give each person equal weight in fitting and scoring. Use the same five groups within each diary.

Separately describe change following an earlier cue rated four or higher on the original one-to-six scale. Estimate the association between focal and companion ratings from earlier reports where both cues were at most two, weighting source people equally and excluding evaluation people. Subtract zero, .8, 1 or 1.2 times that slope times the companion change. This diagnostic deliberately uses the later companion answer. Keep it out of every forecast. Describe each lag band and move all labels one band earlier or later with saturation at the ends. This is sensitivity to bin assignment only. Resample contributor means 2,000 times conditional on the fitted transformations. No false-positive qualification of a latent process.

Allow 480 forecast seconds and cap at 1,200 CPU-seconds and 4 GiB per unit for source binding, all nested fits and the descriptive resamples. Four units in one Gear 2 block. Preserve the existing CPU reserve, held simulations and Sunday clock.
