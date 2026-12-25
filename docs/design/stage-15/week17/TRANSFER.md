# DERIVE-2 disjoint viewer physiology transfer

## DESIGN CHECK (2026-12-24)

Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.

Gates, null/alternative/direction: reusing a held viewer or film, a future annotation or the viewer’s own physiology in fitting can inflate stimulus transfer. Dropping unmeasured seconds without preserving time can mask it. Check both strips and synthetic gaps before any fold is admitted.

Verdict bands per arm, exhaustive: hold missing or malformed clocks, incomplete input records, any shared held unit or degenerate training variance. Preserve all valid local contributions through final aggregation. No verdict from an individual phase, film or viewer.

## Registration before scoring

Predict one second of pulse waveform standard deviation and respiratory mean and deviation, five seconds after the last annotation bin. Use the event-relative BIDS time, without rounding a missing interval to its successor. Treat each human annotation series as external to every viewer. Restrict to the [clock-verified](STIMULUS.md) opportunities in the 418-file inventory. Each of the 14 canonical items needs three or more source trajectories per film. Take available 0–100 annotations from the disjoint panel at each second. Require a complete 16-second history. Never link participants across datasets. The target is waveform variation, with no claim about pulse rate or subjective emotion.

Use the same ten applicable calibrated methods and two references as the [crossed rating comparison](CROSSFILM.md). Use the shared residual scale and independently optimized penalties. Train outside the held viewer and held film sets and score only the intersection. Repeat for the inner folds. Keep all five start phases modulo five so every eligible second enters a single complementary time slice. Within each phase fit nine disjoint outer cells. These 45 partitions are engineering work for a single companion. Recombine contributions by viewer and film, keeping all phases of any intersection together. Do not add multiplicity votes or claim questionnaire transfer from this result.

Run `python -m unittest tests.test_week17_transfer`, inspect complete clocks and outer and inner coverage, then use the existing `diffusion` adapter in the Gear 2 dispatcher. Recheck designs, source pins, measured costs, native thread records and replays. Forecast 5,400 CPU seconds with five GiB per worker and one numerical thread. No ceiling, clock, paid work, GPU or new data. Monitor by native completion and a single active-work fallback.
