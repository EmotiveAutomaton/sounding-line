# W16-WASH-urai · Pupil response and serial choice

Urai, Braun and Donner (2017), [version 8](https://doi.org/10.6084/m9.figshare.4300043.v8), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use all 27 participants. Pair a choice only with its immediately preceding ordinal trial within participant, session and block. Compare repeat probability per standard deviation of preceding feedback_pupil within session. Predict a negative effect in repeaters and a positive effect in alternators. Assign direction using the other session parity alone and average the two oriented slopes within each person. A negative oriented slope indicates weaker history. Also report the unoriented slope, unadjusted association, baseline competitor and a sign consistency check.

Use linear probability regressions of repetition on previous response side, current and previous signed coherence aligned to the prior response, current and previous motion evidence aligned the same way, preceding correctness, log response time, trial index, prior baseline_pupil, decision_pupil, feedback_pupil and session intercepts. Determine the held history sign at zero evidence after centering nuisance terms, averaging the session intercepts. Check the feedback slope by residualizing against all remaining columns. Run 200 invented subject histories with randomized evidence, a nuisance path and injected pupil effects before fitting. These measure sign recovery, without changing the protected tests.

Follow the [common checks](R46.md). A pupil association in a perceptual task cannot identify norepinephrine, establish a causal reset or measure Meaning.

## Response clock qualification

The first attempt stopped before fitting because 581 recorded response times were nonpositive. Retain the raw source and the charged failure. Before the retry, require both times in each original adjacent pair to be positive. Identify adjacent trials before filtering. Do not log a nonpositive time or bridge a removed trial. The contrast is conditional on two positive response times.

## DESIGN CHECK (2026-12-23)

Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.

Gates, null/alternative/direction: Linking across a gap can give a false positive under the null. Orienting alternators like repeaters risks a false negative under the alternative. Require gap and nuisance-only fixtures to cancel, and both opposing signs to recover.

Verdict bands per arm, exhaustive: reject identity changes, withhold failed or unsupported arms and report the other eligible estimates descriptively.
