# Week 20 · Two exploratory DICES instruments on W

DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null, item and shared context variation can cause false positives.
Under the alternative, sparse assignment or a reversed key can erase a planted
recurrence. Shared items must not count twice. A rival plant can mimic selectivity.
Verdict bands per arm, exhaustive:
A missing or invalid world or failed replay holds the measurement. Excess
null calls, nonmonotone recovery or insufficient power block qualification.
Cross-response withholds specificity even with detection. A clean bank is
synthetic instrument evidence only. Never authorize a human fold or release.

## Registration and scope

The December 30 request for local alternatives authorizes these two supplemental instrument checks. [The parent](RATERS.md) keeps both failed B attempts, its equal-rater target, the original design facts in the [source audit](BIND_AUDIT.md), and the prior holds. No change to any of the 71 positions, five Holm slots, reserve dependencies or running code. These two positions are counted separately. No closing time, stop ladder, CPU ceiling, GPU, transfer, model service or additional purchase. Gear 2 on W uses five or fewer leased workers with one numerical thread each. The local dispatcher rechecks pins, fixture, disk, commit headroom, actual leases and stop flags. Keep results and per-draw evidence under the existing W20 private root until checked.

- **W20-EXT-DICES-PAIR** asks whether repeated directional endorsement can be detected across independent groups of items.
- **W20-EXT-DICES-PROFILE** asks separately about repeated midpoint use and excess agreement with other raters on the direction of an item. The latter is a proxy for differential sensitivity. It cannot estimate an individual's psychometric slope. A response to one planted mechanism may also reflect another. The joint profile needs both channels to pass, with any disagreement reported separately.

The earlier question failed before panel one. Some raters appear in only one connected group. No seed can fix this. The new target averages over observed ordered pairs of different groups for the same rater. Frequent raters contribute more pairs. Every row contributes to its item's reference, even when the focal rater supplies no repeat pair. No invented second observations, imputation, conditioning on human responses, arbitrary quality subset, or inference to the average person.

**Prior work.** The [DICES paper, abstract](https://arxiv.org/abs/2306.11247) treats repeated judgments and differing perceptions. [Multiway clustering, abstract](https://cameron.econ.ucdavis.edu/research/JBESpaper2009version.pdf) motivates subtracting overlap. Neither establishes the operating characteristics of this paired statistic on this graph. The earlier CA5 recurrence and coding checks address a different target. The new test concerns calibration under these assignments. A successful simulation would say nothing about the truth of a rating or anyone's values.

## W-only inputs and disclosure

Recheck the pinned W copy of the approved Class O projection in open/dices-990 and use only rater_token, item_token and stem_token. No text, demographics, human response, quality flag, linked edition or overlap key enters the analysis. Require 72,103 distinct rater-item edges, 172 rater codes, 990 items, 987 stems and 986 connected components. Reconstruct the item–stem union independently. Never split a component. Verify the full graph before each run. The simulations use invented outcomes only. Google LLC, DICES (2023), [CC BY 4.0 and source](https://github.com/google-research-datasets/dices-dataset/tree/b5596d9edd585361967991a591abc7b11fb1f7a3). Only synthetic counts, technical checks and run costs may be filed. The attached supplemental registration permits no human statistic. R49 contributor verification and complete R48 history checks remain separate requirements for any later scoring.

## Measurements

Generate a ternary response of −1, 0 or +1. For each item, subtract the mean over all other raters from the focal response for direction. For midpoint do the same with the indicator of zero. For alignment take the focal response times the other-rater mean minus the mean product over all ordered pairs of **different** other raters. This removes the peer product's self-pair bias. Require at least three raters per item. Average each contrast within a rater and connected component. Within each component remove the across-rater mean of those averages. Denote this value by x, its rater's sum by S, and that rater's count of distinct components by m.

The statistic is the sum of x(S−x) divided by the sum of m(m−1) over raters. Use the corresponding cell contributions after subtraction of the statistic times (m−1), divided by the common denominator. Sum the squared grouped contributions with G/(G−1) correction for each grouping. Add the rater and component terms and subtract the rater-component term. This is a diagnostic for a dependent pair statistic, with no presumption of an exact reference distribution. Also apply 499 common component sign draws, freshly seeded per panel, to x and recompute the full statistic. Use two-sided absolute tails with plus one, counting ties within 1e−10 on the unscaled sum. Require positive excess above 1.96 estimated standard errors and a sign probability at most .05. Nonpositive or nonfinite variance is invalid. A numerically exact null in a constant fixture is never a call. The sign check is simulation-calibrated and does not assume skewed ordinal residuals are exactly exchangeable.

## Frozen simulation and falsification

Five disjoint shards use panel index modulo five. Each panel has its own reproducible random stream. Draw independent unit Gaussian edge error, item level, group offset and rater effect. Use common draws across controls and doses. The two nulls are error plus .65 times item level, then that sum plus .80 times group offset. Outside a neutral band of ±.30 take the sign, otherwise zero. Plant in the second world at .15, .25 and .40. Direction adds dose times rater effect. Midpoint multiplies the band width by exp(dose times rater effect). Sensitivity adds dose times item level times rater effect. At .25 also challenge each readout with each of the two other mechanisms. Record every invalidity, decision and numeric diagnostic. No seed shopping, truncation or early result selection.

Every measure requires all 200 valid panels, at most 10 detections in each null and 18 across both, monotone recovery and at least 170 detections at .25. For specificity require at most 10 calls in each rival and 18 across both. A measure missing specificity can establish sensitivity only. Keep each original decision. Before any extension, check all five shards through a second module with its own graph, contrasts, variance and sign calculation. Require identical calls and absolute discrepancy below 1e−8 for every statistic, standard error and sign probability. Cross-check against explicit pairs in constructed examples including an unsupported rater.

On full detection qualification only, extend that measure's simulation to 2,000 including the immutable prefix, recording the 1,000 checkpoint. Use limits of 50 and 90 at 1,000, 100 and 180 at 2,000, and middle-dose minima of 850 and 1,700 with the same monotonicity, specificity checks and independent verification. Report every depth, never replace the initial decision. This diagnostic belongs to the addendum, outside the original primary reserve. Anticipate minutes per 200-panel bank and tens of minutes for depth, to be updated from measured worker usage. A broken attempt keeps its receipts and costs. Reuse only whole verified shards under identical pins.
