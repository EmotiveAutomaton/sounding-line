# SOCIAL-4 paired diary arms

## DESIGN CHECK (2026-12-24)

Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.

Gates, null/alternative/direction: missing-day jumps and treating two partners as independent can overstate an association. Missing observations and changed item codes can obscure one. Verify known conditional odds, refusing duplicate keys, gaps and out-of-range binary targets.

Verdict bands per arm, exhaustive: refuse source, calibration or key changes. Withhold unsupported, singular, separated or degenerate contrasts. Retain eligible descriptions locally only. No causal, physiological or hypothesis decision.

## Register before running

Keep exactly one opposite member at the same couple and diary index. Drop missing keys and negative day codes. Build any next-day outcome by equality to the respondent's date index plus one before the partner join. Use complete cases separately by comparison, excluding missing hassle opportunity. Keep whole couples together for 2,000 draws. Ignore all demographic fields.

For hassles regress respondent listening and closeness on partner disclosure times each of mean down-hearted and nervous ratings and anger. Include the two component exposures, disclosure, trial and the respondent’s three affect ratings. Retain the transformed closeness scale separately. For the first daily sample compare partner non-conflict sadness (mean hopeless, discouraged and sad) with anger (annoyed, resentful and angry) and cheerful, adjusting for raw sadness, both partners’ conflict and energy. Use positive relationship feelings for warmth. For the second sample use the partner's negative and positive relationship feelings together, the respondent's negative feelings as a control and perceived responsiveness as the warmth outcome. No unlabeled second-study mood fields.

Use within-respondent fixed effects for continuous measures and the listening probability. Fit matched pair conditional log odds for the activity item, separately for same-day and exactly next-day observations. Compare each respondent’s event days with their non-event days in a composite conditional likelihood. Include within-respondent centered warmth and its interaction with vulnerability. Refit on each whole-couple draw. Adjust daily models for linear diary trend and cyclic seven-day phase. Phase is relative to enrolment. Weekday, fatigue and illness are unverified, and energy is only a proxy. No reading on the full fatigue rival or on desire. Responses cover a preceding 24-hour period.

Run focused tests then `python -m tools.week17_companion_slots --run support_pairs`. Gear 2 with up to three local workers, one numerical thread each. Four GiB and 2,400 CPU seconds forecast each, no GPU, cutoff or ceiling. Verify the source SHA and disclosure metadata, retain failed attempts, and inspect terminal identity, charges and replay before receipt filing. Remain local pending the full parent check.
