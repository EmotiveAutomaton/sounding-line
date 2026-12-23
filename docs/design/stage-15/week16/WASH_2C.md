# W16-WASH-2c · Repeated measures, nighttime physiology and the private case

## Decisions before fitting · December 23 Pacific

This is the descriptive companion to [WASH-2](SHEET_2026-12-22.md), outside Holm. Keep the failed session controls and the separate stationary AR calibration. There is no closing clock, stop ladder or CPU ceiling. Use one local CPU thread and retain attempts. Match every source to the successful binding. No GPU, remote work or model selection. A result may describe a change in these samples. It cannot diagnose an individual or establish a drug or hormone effect.

### Jang, openESM 0017

The diary has unique person-date keys. Its retained metadata marks the coffee wording as unclear. Compare the recorded code 1 with code 0. The four positive_energy values stay in their original order. Abstain from attributing the direction to caffeine. State anxiety is an irregular sum score and the archive flags implicit missingness. A zero cannot be treated as the low end of a 20 to 80 score. Use in-range state_anxiety only. Check that at least eleven people vary on both measures on the very same dates before any fit. Do not carry scores forward or substitute another anxiety column. If the paired support fails, hold the trade-off. Show supported energy associations separately.

Use the [within-person slope](WASH_2B.md) and mean personal correlation for coffee, positive sleep_duration, menstruation code and successive-day hr_acrophase drift. For the latter retain only consecutive dates with valid hours in [0,24) and use the shortest signed circular change. Report the hour convention as a sensitivity assumption. Each slope uses only the relevant paired days. For the coffee sensitivity, remove the person-specific linear projection of both columns on an intercept, sleep duration, drift and menstruation. Require positive residual degrees of freedom and nonconstant residuals. Report this partial association separately. For two supported endpoints, compare personal coffee correlations on their common dates and people. Keep any subgroup with fewer than eleven distinct people out of the return.

### MMASH 1.0.0

Match the documented before-sleep and wake-up samples by their labels. Both normalized concentrations must be positive. The source supplies cortisol per 100 units of protein and melatonin per unit. A shared conversion factor cancels from the **change** in log cortisol over melatonin. Analyze wake minus bedtime. Compare with state anxiety (STAI1), total sleep minutes and change in log RMSSD, the root mean square of successive beat-interval differences. Use the longest valid sleep episode, measured from onset to out of bed, at least two hours. Do not use demographic records. Use the first and last hour of the same episode. Require adjacent chronological records within the hour, 0 to 3 elapsed seconds and both intervals from .3 to 2 seconds. Never join across bad beats. Reject windows with backward time, fewer than 30 usable differences or zero RMSSD. Report the heart measure as variation in beat intervals. There is no direct measure of stress recovery.

Use Pearson correlations across participants for paired changes and contextual measures. With only two samples the centered random slope for the matched physiological series is a change regression. Regress change in log RMSSD on change in log ratio, allowing a common wake shift. Use the random-slope variance model in which the variance for participant i is proportional to 1 + v times the squared predictor change, meaning 1 + v × (change in log ratio)². Profile restricted likelihood over v including zero. Report the coefficient in original log units. Do not fit a slope within an individual from two endpoints or assume a constant anxiety score is a repeated measure. Use common complete support across the published MMASH comparisons to protect small complements.

Before fitting, the constructed heterogeneity test exposed resamples with zero residual variance. Since the common scale cancels, fit the fraction v / (1 + v) on the closed interval from zero to one. The positive endpoint gives weights proportional to the reciprocal squared change. Exclude it when an exact zero change would imply singular covariance. Check against a separate direct matrix fit. Keep every draw.

### Calibration and uncertainty

Resample 2,000 whole people for each descriptor with all their rows together. Give central 95% intervals. Repeat the correlation and slope calculations on 200 matched Gaussian panels and 200 panels with errors of .30 SD correlated at −.10. Exclude three preliminary probes. For the mean log change, use the two log ratios as the paired inputs. For diary measurements use the registered WASH-2b controls on standardized paired values. Preserve each source and the original selection separately. No retained structure or equivalence inference follows from these checks.

### Single-case custody

Keep the taper calculation and diagnostics under ignored workstation state. No trajectories, case counts, phase statistics, scores or individual data enter a released table. The [provider](https://osf.io/j4fg8/) codebook defines phases 1 through 5. Before measuring outcomes, the source check found that dayno reverses. The day/month/year dates span the stated 239 days in order. Date and beepno are unique. Use those keys. The number of rows differs from the planning count. Retain the original planning calibration and require a separate integrity check on the calendar. Never trim rows to match a forecast.

Use the mean of the three complete agitation, worry and restlessness items (pat_agitate, pat_worry, pat_restl) as a descriptive proxy for Stress. A valid prompt must have resp_abort zero. Regress the proxy on the prior scheduled beep with an intercept inside each phase. Only same-date adjacent prompt numbers within a phase qualify. Use 1 minus the lag coefficient and mean squared residual innovation. Compare double-blind reduction with double-blind baseline and keep all five phases. This does not locate a clinical transition. For each phase use a stationary circular bootstrap of 2,000 draws over the time-ordered prompt slots, with geometric mean block length 20. Resample original eligible lag pairs by their ending slot. A block seam can never supply a lag. Apply the Gaussian and error checks to paired lag moments, without inferring new temporal structure. Recompute inside the local worker for replay. Expose no case estimates to the public projector.

## DESIGN CHECK (2026-12-23)

Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.

Gates, null/alternative/direction: under the null, filling skipped assessments or joining sleep windows across calendar reversals can produce false positive carry-over. Under the alternative, a reversed assay pairing or a shifted prompt index can bias a true association in the negative direction. Verify chronology, signs, source identity, paired support and numerical calculations on known data first.

Verdict bands per arm, exhaustive: reject changed sources or failed numerical checks, withhold unsupported or private measurements, otherwise give a calibrated description only. Never convert a failed screen into a directional claim.
