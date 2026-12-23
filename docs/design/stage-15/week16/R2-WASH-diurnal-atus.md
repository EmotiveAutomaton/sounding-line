# W16-R2-WASH-diurnal-atus · How do clock time, waking and film timing relate to experience?

Use [ATUS](https://www.bls.gov/tus/) 2010, 2012, 2013 and 2021. Reproduce the 121,644 positive-weight episodes with both meaning and happiness coded 0 through 6. Fit all four ratings on common valid support. Keep positive durations after an observed sleep episode (010101, starting in the first diary hour from 04:00 and lasting at least an hour). Exclude unknown company and mixed alone or self codes. Remove activity by full distinct company set by year means within strata of at least eleven diarists. Normalize episode weights to equal years. Fit 24-hour sine and cosine at episode midpoint and 1 minus exp(−hours since that sleep / 18), scaled per tenth. Use whole-person one-step score resampling with the weighted fixed effects projected out.

Use [OpenNeuro ds004892](https://openneuro.org/datasets/ds004892) with the [ds004872](https://openneuro.org/datasets/ds004872) one-second annotation series. Require matched film event and name ignoring case, duration within 15 seconds, continuous 1 kHz time, matched signals and at least 330 seconds. Compare the recorded time column with the sidecar sampling clock, retaining the same runs for both. Compare standardized positive EDA changes one to four seconds after surprise with the four seconds before it, adjusting for anxiety and drift. Scale positive increments by median within-second range and apply inverse hyperbolic sine. Drop flat and extreme range windows. Fit current and preceding 30-second anxiety blocks and preceding log pulse RMSSD to current log RMSSD with drift. Report one minus the unstandardized autoregressive coefficient as descriptive loss of persistence. Filter pulse 0.6 to 3.6 Hz after averaging to 100 Hz. Require 18 peaks spanning at least 26.5 seconds per block, 85% of intervals within 330 to 1500 ms and 35% of their median, 14 adjacent differences, nine usable block pairs and 70% coverage. Average supported fits within viewer, then across viewers. No cross-source subject links, clinical inference or identification of endogenous processes.

Apply the [operating order and checks](RESERVE.md).

## DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: a broken join under the null can cause a false positive.
Reversed key order under the alternative risks a false negative.
The failure direction for a lower bound that is too high is false retention.
Check source pins, timing, labels and invented positive cases.
Verdict bands per arm, exhaustive: reject bad keys, withhold thin or
undocumented contrasts, otherwise report descriptions with no decision.
