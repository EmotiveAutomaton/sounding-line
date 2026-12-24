# SOCIAL-1 · Speech timing qualification

## DESIGN CHECK (2026-12-24)

Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.

Gates, null/alternative/direction: sharing frames across speakers can create a false positive restriction under the null. Partner contamination can falsely depress recovery under the alternative. Test overlap, missing channels and rank separately.

Verdict bands per arm, exhaustive: reject key or clock errors, withhold sparse or ambiguous measurements and use matching readers only as preparation for the joint analysis.

This is a synthetic interface check for [SOCIAL-1](SOCIAL_1.md). No archive read, human comparison, release, extra Holm position or additional study. A source adapter must supply native same-edition integer clock ticks, all turns in their original order, speaker and session folds, and explicit pre-outcome context keys. Use 1 for evaluative, 0 for collaborative and an explicit missing label otherwise. Never infer context from the file name, voice or target rating.

Keep only positive finite voiced frames fully inside a single turn on the correct side. Follow the ten-frame minimum of the waveform reader. Compute the mean and sample standard deviation of semitone pitch. The local partner term uses only the immediately preceding other speaker's observed mean, with no bridging across unknown or overlapping turns. This waveform rule does not qualify the one-second private projection. That projection needs its own resolution check. Never infer a silent pause from an absent timestamp.

Compare the [ordered traversal](../../../../runners/drive/cards/week17_pitch.py) with a [separate interval count](../../../../runners/drive/cards/week17_pitch_audit.py). Test both within-person projections on planted effects and demand refusal for a context that never varies within speaker. Production still needs source-specific labels and clocks, exclusion and disclosure checks, final contributions, the independent implementation and the six-test audit.
