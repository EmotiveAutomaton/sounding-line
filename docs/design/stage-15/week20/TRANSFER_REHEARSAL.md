# Week 20 transfer and atlas rehearsal on constructed inputs

OPS-W20-TRANSFER-REHEARSAL · December 30

The earlier [mask test](../../../../results/phase_2_4_stage_15/WEEK20/MASK_REHEARSAL.json) checked the source layouts. The earlier transfer fixture checked side assignments and a single rank-20 fit. Before the five controls return, check whether the [transfer](TRANSFER.md) implementation works for every ordered source and destination pair and whether the [atlas](VOICE_READOUT.md) can refuse unsupported geometry.

## Transfer fixture

Use five local CPU lanes, one row per source under ordinary Gear 2 dispatch, one numerical thread each. Use generated arrays only. Retain the registered speaker and sentence counts with smaller artificial clip inventories, variable burst counts and a one-vector common view on every route touching the projection. All waveforms, projected human features, human candidates and archive files stay unopened. The artificial speaker codes for the fixed projection are the integers 1 to 357.

Rehearse all 25 directions, ranks 6 through 20, 16 starts and 500 matched references per fit. Force successive projection as a known nomination. This isolates transfer from the still-running method selection. For diagonal cells require each speaker and carrier holdout, with no crossover. For projection routes require the even training and odd evaluation sides. Require exact, single coverage of all eligible observations and equal weight for each speaker. Independently enumerate the masks, reconstruct the paired scores and density ratios at the rank endpoints from the same seeded draws and compare grouped gains at every rank. Refuse missing data, nonfinite scores or absolute discrepancies of 1e-8 or larger. Check a layout error, a score change and a missing cell on invented examples. All 375 rank cells must verify for a complete engineering receipt.

## Atlas fixture

Verify the deterministic method and rank tie rule, three-plane orientation, Lambert coordinates against a separate inverse, ridge support and the sign of a constructed density deficit. Refuse degenerate projection, antipodes, missing assignments and groups of ten. Distinguish a supported relative deficit from no observations. Check a full-population positive control and two separate admissible groups whose joint intersection has one contributor. Check the proposed cells together against the joint partition and both existing selection paths in their allowed form. A failed or missing gate suppresses output. These checks can only prepare private candidates.

## Limits and recovery

This is operational qualification only. No calibration world, human score, fitted atlas, scientific release, registration change or authority to move any reserve forward follows. The earlier dependency and publication gates stay in force. Expect minutes of work per lane, less than 2 GiB per worker and small local receipts. No GPU or paid service. The supervisor binds code, design and native identity. Keep a digest per completed rank, per direction and per result. On failure preserve the attempt and cost, identify the failing case and requalify just the affected source under a fresh attempt name. No partial row earns credit. Reconcile usage, digests, worker ownership and complete coverage in the operations record.
