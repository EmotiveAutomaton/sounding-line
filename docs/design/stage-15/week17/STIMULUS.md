# DERIVE-2 stimulus-relative temporal alignment

## DESIGN CHECK (2026-12-24)

Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.

Gates, null/alternative/direction: conditioning on the device clock can remove valid off-grid records. Replacing missing samples can invent a signal. Use synthetic fractional preroll and clock jumps and require independent event support. Do not infer physiology from a missing epoch.

Verdict bands per arm, exhaustive: refuse a changed input, unknown timing or unsafe release. Preserve every missing join, irregular run, incomplete window and timing objection. Retain only clocked measurements for disjoint transfer.

## Justification and registration

The first [clock check](FILM.md) found 87 of 418 candidate viewer runs outside a quarter-sample tolerance on a global zero-phase grid. The event files record film onset after rest, including fractional milliseconds. The following alignment replaces global snapping for all 418 records, before any outcome fit. Keep the original coverage check distinct. Do not select clocks based on fit quality.

Pair the same subject and session stem with the exact scan acquisition and canonical film. Permit the documented case-only variation. Require a unique events table, increasing rest, film and rest times, positive durations, no material overlap and duration within a second of the independent annotation record. Define time zero from the actual film onset. Keep only complete one-second half-open bins of native samples. Require endpoint coverage to 1.01 milliseconds, 999 to 1,001 samples, and every adjacent increment within 10 microseconds of one millisecond. No padding or interpolation. Measure pulse signal deviation and respiratory mean and deviation independently. No signal after the film enters the prediction history. Use the shorter complete duration when the physical presentation ends before a nominal endpoint.

Use ten independent three-viewer assignments. No source identifiers or traces leave the workstation. Recheck all 14 film lengths, 418 candidate bindings, signed files and aggregate eligibility before training. Retain room for the other workers. Gear 2, one thread, four GiB, 2,600 CPU seconds forecast each with no ceiling or deadline. Run fixtures and `python -m tools.week17_companion_slots --run episode`. Check costs, replays and event hashes. No extension of a scientific claim.
