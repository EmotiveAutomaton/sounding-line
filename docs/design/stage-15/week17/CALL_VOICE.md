# DERIVE-candor · Full-call acoustic support

## DESIGN CHECK (2026-12-25)

Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.

Gates, null/alternative/direction: under the null, treating missing f0 as a measurement could inflate vocal differences. Under the alternative, centering a single call per speaker removes all variation. Measure support before opening any numeric endpoint.

Verdict bands per arm, exhaustive: refuse a different source, channel, roster, duplicate tick or invalid value. Hold unsupported sides. Require repeated speakers, 250 sides, eleven speakers, eleven independent networks and five folds in the surviving subcohort. This check releases nothing and cannot establish replication.

Use the full registered one-second prosody table, the authenticated survey keys and schema names only, with the original five-fold connected-speaker split. On seconds assigned to the speaker compute semitone pitch median, interquartile range and standard deviation from finite positive f0. Use separate finite channel masks for median jitter, median shimmer, energy interquartile range and median onset strength. Require two measurements per channel. Include the share of seconds assigned to the side. This flag measures turn ownership and can include pauses. There is no inferred silence or pitch on an unmeasured tick. These eight measures support a lower-resolution companion only. A one-second file cannot establish a final 200 ms pitch slope or reproduce waveform tilt.

Verify support in two charged passes under the sealed read limit. No survey responses, raw audio, intervals, per-side features or text persist. The [reader](../../../../runners/drive/cards/week17_derive_table.py) runs on W with one numerical thread and 6 GiB, forecast 360 CPU seconds. Use the [dispatcher](../../../../tools/week17_observed_slots.py) and verify the receipt before the text comparison. No deadline, GPU or CPU ceiling. Fine, coarse and pooled exports are empty. The full comparison separately needs same-edition lexical features and historical disclosure review.
