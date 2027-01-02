# W20-EXT-DICES-CONTINUOUS · Can a continuous response curve separate sensitivity and preference?

DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null, shared items can inflate the two recurrence counts above
ten per condition. Under the alternative, noisy axes and saturation can
push correct detections below 170 at the middle dose. Slope shifts can
also masquerade as a recurring preference. Test both kinds of error.
Verdict bands per arm, exhaustive:
Missing coverage, invalid uncertainty or replay mismatch withholds the arm.
A missed dose or excessive null, cross-call or alias rate denies separation.
Only a complete pass across all five item mixes qualifies that axis for the
specified simulation. No arm admits human scoring or engine use.


## Scope and motivation

Exploratory follow-up to [ANCHOR](DICES_ANCHOR.md), December 30. Keep the failed [parent audit](../../../../results/phase_2_4_stage_15/WEEK20/DICES_ANCHOR_AUDIT.json) intact. Peer estimates often called preference under sensitivity alone. Even a noisy external measurement falsely indicated separate preference in 23 of 200 right-skew panels with perfectly proportional effects. Saturation inside the parent’s five strength bins and subtraction of smoothed peer probabilities may contribute. A continuous fit could use information lost inside those bins. This tests a distinct instrument. A change in performance cannot be attributed uniquely to binning.

This is one further local, simulated, unprotected exploratory position outside the base 71 and the four earlier checks. No change to the allowance or the five lead slots. The same [DICES source, design keys, terms, coverage, assignment graph, two proxy axes, identification limits, generators and rival challenges](DICES_ANCHOR.md) apply verbatim. Use the identical two views with 141 equally weighted eligible codes. Preserve both zero-origin duplicates. Change only the independent seed namespace from 811 to 823 for these 200 panels and their 499 common sign reversals. No latent predictor, validation outcome, observed answer, text or other metadata enters either reader. The external measurement is hypothetical. The source materials give no calibrated reference of that precision.

## Frozen measurement

For each view standardize the continuous predictor across its eligible assignments, requiring positive variation within each code and view. The peer predictor excludes the focal answer. Fit each code and view separately with a cumulative normal response curve. Score each ordered response as 0, 1/2 or 1 in increasing order. Under a symmetric neutral band its conditional expectation is the average of two displaced normal distribution functions. Approximate that mean with a single normal distribution function of intercept plus slope times strength. This approximation can fail in the neutral-width control, in the tails and under error in strength. No grouping of strength or subtraction of a second curve. This is an estimating equation, with no claim of exact likelihood or convergence.

Start both coordinates at zero. For design rows d = (1, standardized strength), response y, predictor t = d times coefficients b, normal density f and distribution F, form H = I + sum f(t) d' d. Add inverse H times [sum d' (y − F(t)) − b] to b. Truncate each update to Euclidean length one. Use exactly four updates. The unit penalty and bounded steps stabilize separated answers. Recompute H at the end. For the row contribution take inverse H times d' (y − F(t)), remove its mean within code and view, and add the view-centered coefficient divided by the code's view size. Row contributions must sum to the centered coefficient. Use the previous two-way variance, code-only lower bound and identical sign procedure. As in the parent, remove the recurrent slope from preference when the unadjusted slope test calls it. This projection prevents counting a mere change in reference point twice. The variance treats the working curve and reference as fixed. Test the approximation directly.

## Error control and refusal

The main question is joint classification. Use a two-output Bonferroni screen within each panel, mix, axis and challenge. Require the same positive 1.96 standard-error threshold and a two-sided plus-one sign probability at most .025 for each call. Also retain the original .05 marginal screen separately on the identical fitted coefficients and projection, to disclose dependence on error protection. Both screens are fixed in advance. Only the joint screen determines qualification. This targets two chances for an erroneous interpretation in the same panel. Sign symmetry under the constructed rivals is an empirical question. Neither screen supplies a human probability.

Apply every [parent control](DICES_ANCHOR.md#independent-controls-and-decision) unchanged to each screen. Refuse invalid precision or incomplete records. Require 10 or fewer single false calls, at most 18 per specified pair, monotonically nondecreasing intended detections, at least 170 middle-dose and simultaneous detections, and at least 170 sensitivity and at most 10 preference detections in the proportional challenge. All five mixes must pass for an axis. Report finite-sample intervals, all failed controls and both decisions. A qualified external axis would establish a conditional simulation result only. An unqualified peer axis leaves the existing corpus unsupported. No selection among seeds, mixes or doses. End this simulation branch after this comparison. Reconsider with genuinely different measurement evidence.

Use two separately implemented readers including alternative normal functions, direct and matrix solves, influence terms and screen reconstruction. Reuse the two independently pinned parent generators and group splits with the new seed only. Require exact agreement of flags, numerical discrepancy below 1e−8, refusal of flat predictors and altered records, positive recovery and detection of an excessive false call. Run on W with five or fewer one-thread Gear 2 CPU workers. No GPU, remote dispatch, model calls, spending, deadline, stop ladder or CPU ceiling. Allow roughly 20–90 additional CPU minutes, below 100 MiB of summaries, with timing on the first two complete panels per shard. Log actual cost, preserve every attempt and review. No human successor or release.
