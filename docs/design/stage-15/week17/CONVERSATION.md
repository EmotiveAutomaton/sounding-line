# SOCIAL-4 support dialogue arms

## DESIGN CHECK (2026-12-24)

Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.

Gates, null/alternative/direction: role alias errors, oversampled annotators and shorter dialogues can distort or reverse a late expression contrast. Test disjoint windows, role aliases, agreement on utterance identity, ordering and minimum support.

Verdict bands per arm, exhaustive: refuse schema, calibration, source or role drift. Withhold sparse or degenerate contrasts. Otherwise retain local descriptions for the parent. No score here identifies a speaker's feelings or proves that support caused an outcome.

## Before outcome analysis

Read the two ESConv files as different editions. In the main file pair seeker with supporter. In the failed file pair speaker with listener. Restrict to sadness or depression topics. Take supporter responses among turns one through four and the final third starting at zero-based floor of two thirds of length. Both windows must be present and disjoint. Map Question and Questions together, Approval and Reassurance with Affirmation and Reassurance, and Direct Guidance with Providing Suggestions. Use those three categories for care, the last for advice, and a separate fixed sadness or helplessness word marker. The latter includes attributed feelings and may reflect empathy.

Compare early care with sadness markers separately in each file. Contrast late minus early expression between files on common initial intensity levels with exact level fixed effects and a dialogue length adjustment. The main file is a comparison source, with no presumption that every conversation succeeded. Keep total opportunity coverage. Do not condition on final distress.

Order AnnoMI by transcript and utterance. A repeated annotation does not create a new turn. Require unique annotators at a key, identical text, time and speaker, and the known inventory of 9,271 single and 428 ten-annotation turns. Average labels per turn. Compare client distress language with next therapist reflection and majority reflection with the subsequent change-minus-sustain fraction, adjusting for prior stance and session length, plus prior distress in the second comparison. Use consecutive client–therapist–client triples. These two proxies differ from the file contrast above.

Use the calibrated fixed nuisance regression and 2,000 whole-dialogue draws. Refuse insufficient group support or zero-width intervals. Execute the focused fixtures, then `python -m tools.week17_companion_slots --run conversation` on two local Gear 2 slots with one thread, three GiB and 150 CPU seconds forecast per source. No GPU, clock or cap. Check terminal bytes, charges and replay. No raw text or session identifiers leave the worker. The independent couple arms remain open.
