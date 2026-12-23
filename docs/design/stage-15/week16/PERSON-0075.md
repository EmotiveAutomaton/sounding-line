# W16-PERSON-0075 · Daily satisfaction and frustration

Use Ballou and colleagues, [openESM 0075](https://doi.org/10.5281/zenodo.21495794), under the modified CC0 licence with no reidentification or identity linkage. Take the native daily needs_autonomy, needs_competence and needs_relatedness fields ending _satisfied and _frustrated, each from 1 to 7. Treat relatedness as a Belonging proxy. Keep complete pairs exactly one day apart within id with no failed attention check at either end. Use identical link support for all three needs. Require six adjacent pairs per person. Describe satisfaction and frustration separately. Use no stressor substitution, clinical interpretation or personality grouping.

Within each person center the current and following day columns on their respective link means. Average their sample covariance matrices across people with equal weights. Predict negative same-day correlation and negative opposite-side cross-lags after controlling the target's own persistence. Fit both directional linear projections by the two-predictor normal equations. Also report both own-lag slopes. Resample whole people, including all their links. These centered associations can contain short-panel bias.

For the rating-error rival posit independent errors across dates, with one tenth of the pooled within-person variance on each item and same-day error correlation −0.10. Subtract this error matrix from each within-day block. Correct the cross block for reuse of an observation in adjacent links, which contributes negative centered covariance proportional to the number of shared dates divided by n times n minus one. Use only positive definite corrected predictor covariance. Also compare observed mean absolute same-day co-fluctuation to 200 smooth Gaussian panels matched separately to each person's four-link-column covariance and sample size. Project centered Gaussian draws onto random orthonormal bases to match sample moments exactly. The interval on the excess uses the person bootstrap conditional on that bank. The linear estimates alone cannot separate a smooth matched rival.

Follow the [common checks](R46.md). Consecutive self-reports among frequent respondents cannot distinguish a causal effect from correlated measurement error, omitted experiences or short-panel bias.

Use a common error standard deviation per item equal to the mean of the two link-end standard deviations times the square root of 0.10. The overlap denominator is n × (n − 1).

## DESIGN CHECK (2026-12-23)

Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.

Gates, null/alternative/direction: Treating a missing day as adjacent would give a false positive under the null. Reverse coding a native frustration item could yield a false negative under the alternative. Check skipped days, plant opposite directions, test the covariance algebra and preserve all four sample moments under rotation.

Verdict bands per arm, exhaustive: reject identity changes, withhold failed or unsupported arms and report the other eligible estimates descriptively.
