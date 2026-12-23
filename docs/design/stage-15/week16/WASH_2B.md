# WASH-2b · Repeated visits and ratings

## Locked before fitting

The [shared calibration](../../../exchange/r48/W16-WASH-2-cal.md) exceeded the registered false-call allowance in both session shuffles. Keep both failures. This companion reports descriptive bounds even when an interval is narrow. It cannot make a hormone or equivalence claim. No deadline, stop ladder or CPU limit applies. Use one local CPU thread and count attempts, verification and replay.

The [face table](https://osf.io/9b4y7/) contains 598 people and 3,842 person-dates. The [disgust table](https://osf.io/93n2d/) contains 375 people and 2,276 person-dates. The two sources may overlap. Never pool them as independent samples. The unit is one participant across all her visits within a release. Preserve the source's response coding. No demographic fields are read.

Check every assay, block and pill code for consistency within person and date. Keep only visits coded pill zero. Missing codes never imply zero. The cohort may include people who used the pill at another visit. Compute the mean available rating on each date, for the whole task and separately for each manipulation. Face codes are health, avg, sexdim and sym. Preserve these raw labels without guessing a preference direction. Keep pathogen, moral and sexual ratings separate on the disgust task. Use the observed task mean as the pooled rating within source, as in the original calibration.

## Analysis

Fit progesterone, estradiol, testosterone and cortisol separately on paired available dates. Require at least two dates and nonzero variance in both measures for a personal correlation. Center and divide each measure by its sample standard deviation within person on exactly those dates. Count dates and distinct contributors separately. Suppress any released cell below eleven people. Report the mean personal correlation and its two-sided 95% interval. For the registered progesterone band of ±.06, report the magnitude of the more distant endpoint. A bound below .06 would fit inside the planned band. A failed calibration precludes interpreting this as equivalence. Two-date correlations have only two possible values, so also show the same mean and interval for contributors with at least three dates.

Use a Gaussian random slope for each participant on the centered within-person contrasts. The personal intercept drops out under centering. The standardized assay and response both have squared norm k, the visit count less one. Let r be their correlation. With random-slope to residual variance ratio v, the participant contributes weight k/(1 + vk). Estimate the common slope as the weighted mean of r. Fit v by restricted maximum likelihood, including the zero-variance boundary. The residual sum is the sum of k(1 − r²) plus the weighted squared deviations of r from the common slope. The restricted criterion adds the log determinant and log total weight to the residual degrees of freedom times the log residual mean square. Verify the reduction against a full covariance calculation. For all intervals use 2,000 whole-person draws with replacement. Refit the common slope and variance ratio on every draw.

For the JV checks, generate 200 paired panels at the observed person lengths. Compare the slope and personal mean with a continuous bivariate Gaussian matched to the pooled within-person standardized covariance, and separately add errors of .30 standardized units with pairwise correlation −.10. Center and standardize each panel again. Three preliminary probes per rival are excluded. Report the mean and central range of the diagnostics. Neither diagnostic can replace the failed session permutations.

## DESIGN CHECK (2026-12-22)

Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.

Gates, null/alternative/direction: under the null, counting repeated items as separate dates can narrow intervals in the positive direction. Under the alternative, inconsistent assay links, uniform answers or reversed coding can bias recovery in the negative direction. Require one unambiguous date-level exposure, preserve all repeated dates in each draw, reject nonfinite values and verify the positive and negative planted signs against a direct matrix calculation.

Verdict bands per arm, exhaustive: reject changed inputs or numerical disagreement. Withhold insufficient cells. Report all supported estimates descriptively, with the original screen visible. No endocrine mechanism, individual prediction or causal effect is inferred.
