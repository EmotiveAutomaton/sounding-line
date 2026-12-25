# R1 · Exact repeats after the companion wave

## DESIGN CHECK (2026-12-25)

Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.

Gates, null/alternative/direction: duplicated null panels can lower apparent Monte Carlo error. Under the alternative, selective omission of weak panels can raise apparent recovery. Require all passing banks, every original world and a consecutive extension of the same random streams.

Verdict bands per arm, exhaustive: refuse any changed original, failed control or missing dependency. Hold a world if its replay is incomplete. Complete worlds describe false-call and recovery frequencies only. The original pass decision and both multiplicity families remain unchanged.

The [extension runner](../../../../runners/drive/cards/week17_reserve_bank.py) checks the earlier 200 decisions in order against authenticated checkpoints. For each passing bank and world it appends indices 200 through 999 using the original unit, world, seed and generator. Each ten-panel checkpoint is frozen, verified on replay and included exactly once. Preserve diagnostic distributions, including per-method results for DERIVE-2. The first 200 cost no second production charge. This step keeps the original bootstrap count for comparability. The six lead resampling sensitivities, four reliability levels and [addendum controls](R1_ADDENDUM.md) are distinct obligations. No R1 closure follows from this step alone.

The constructed boundary and replay tests and an inventory of prior checkpoints are permitted now. Production uses the observed dispatcher only after all companion and active intake receipts pass. Use one numerical thread, 6 GiB and 10,000 CPU seconds as a planning estimate per world, with no ceiling, deadline, GPU or remote job. Never add a new source or replay an earlier human outcome in the reserve bank.
