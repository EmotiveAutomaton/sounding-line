# Acoustic model selection on constructed inputs

OPS-W21-SELECTION · 31 December UTC · Week 20 MY under Week 21 NR

The [earlier check](../week20/ACOUSTIC_READOUT_TEST.md) supplied fixed directions. It could agree even if the fitting code selected the wrong order, weighted longer recordings more heavily in validation, or used a held speaker during selection. Before the human replay, test the missing selection step using only generated numbers on W. This is a software qualification outside both scientific rosters. It cannot open an arm, change a hold or replace any registered control, human fit or independent CHECK20.

## Design check

Construction controls under LESSONS §§2–5 and CONTROLS §6. Under correct implementation, independent reconstruction must select the same method, order, smooth rival and directions, using the same random stream. A repeated window can inflate an apparent gain. Dropping short recordings can hide one. A constructed imbalance must reverse a row-weighted preference, actor and carrier leaks must fail, and a changed winner, nonfinite comparison or discrepancy of at least 1e-8 must be rejected. Missing support or a failed check holds this qualification. Keep all attempts.

## Frozen work

Use the original artificial readout layouts with variable clip lengths and collinear nuisance columns. Check each outer mask and inner split against a second construction, including one-way decimal parity for the clip-only layout. Exclude the entire outer test set before model selection. Validate inner training residuals and validation transforms by a separate least-squares calculation. Use identical original residual bytes for both solver calls so that iterative instability cannot be mistaken for a change in selection.

Use all 59 outer folds across the five layouts. Order by layout c3b, crema, ravdess, c3, a2 and within each by original fold index. Give consecutive entries round-robin to lanes 0, 1 and 2. Use the seed tuple ('selection check', layout, fold) with the frozen geometry stream on both paths. Rebuild means, peaks and exact penalized segmentation with unpruned dynamic programming. Independently draw the 128 landmarks or all rows if smaller, rank 16 starts on the full training view, recompute the angular mixture likelihood, average by validation speaker, and compare both smooth ranks. Keep the first dictionary on a tie and the higher smooth rank on a tie. The 24 candidate generators, 150-update limit, floating-point conventions for ties and random number generator are shared. This tests selection conditional on those solvers. It does not validate the optimizers independently.

Require the complete 24 by 8 grid, exact winning identities and random-stream position, finite maximum absolute error strictly below 1e-8 on residuals, selected directions, selected score, and held validation likelihoods. Record the digest of every fold and verify every lane and the union before filing. Do not select a subset of successful folds.

## Admission

Use three independent Week 21 CPU leases at most, one numerical thread each and 3 GiB projected per worker. Expect tens of CPU minutes in total, with no closing time, stop ladder, or CPU ceiling. Keep two Week 20 callback positions protected. No GPU, network payload, paid calls, source corpus or human results. Use the normal Week 21 prepare and launch commands with module selection and the lane number. Verify REVIEW, START, NATIVE, usage and BLOCK_DONE plus the fold evidence before counting an attempt. Preserve failures and use a new attempt only after diagnosis. No automatic promotion or publication.
