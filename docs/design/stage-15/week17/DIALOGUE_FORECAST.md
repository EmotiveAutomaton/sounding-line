# DERIVE-2 · Next-speaker language in AnnoMI

## DESIGN CHECK (2026-12-24)

Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.

Gates, null/alternative/direction: duplicate raters, a missing turn or test-session reuse can inflate apparent cross-speaker persistence. Conditioning on a completed exchange can omit nonresponses. Exercise order, identity, dropout and held-session fixtures before scoring.

Verdict bands per arm, exhaustive: reject any inventory, control, clock or identity drift. Hold unsupported or constant contrasts. Retain other comparisons solely as local descriptions for the cross-timescale parent.

## Scope and limits

Use the dialogue horizon of the original 200-panel banks, retaining M2 through M8, M10, M12 and M13. Exclude M1 on its dialogue null control. No appraisal scale, multi-rater distribution comparison, group of four or paired audio enters here. Use the two fitted references, training-only variance shared by all terms and separate base and addition penalties. A two-coordinate numerical reference does not validate a valence or arousal scale.

Collapse the same authenticated turns as in [SOCIAL-4](CONVERSATION.md). Retain 16 sequential turns, with at least two turns from each source and a consecutive next utterance from the other speaker. Include speaker switches only. Within each direction predict the next speaker's log word count and markers of questions, interrogatives, hypothetical wording, intention, negation, self, other, support and reasons. The history adds the previously declared distress marker and change, sustain and reflection fractions. The two latest observed partner utterances supply the partner terms. A known role at the origin selects a direction. No future text enters the predictors. The response is conditional on a switch. It cannot describe the probability of receiving an answer, emotional states or clinical benefit.

Use four outer session folds per direction and three inner session folds. Keep the sessions intact and resample total paired log differences with their denominators by whole session for 2,000 draws in the parent. No new primary or independent vote. Release no transcript, token, person or per-session result.

Run the focused dialogue forecast fixtures and admit the eight partitions via the annomi adapter in the sequence dispatcher. One numerical thread, three GiB and 600 CPU seconds forecast per job. Gear 2 local CPU under live checks. No GPU, closing clock or CPU ceiling. Preserve failures and verify each replay, charge and owner. Remaining cohorts proceed separately.
