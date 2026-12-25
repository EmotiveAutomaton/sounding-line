# DERIVE-2 crossed film and rater forecasts

## DESIGN CHECK (2026-12-24)

Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.

Gates, null/alternative/direction: a rater in both folds or an unheld film can bias estimates upward. Filling missing scores or shifting the clock can erase a real prediction. Test disjoint strips, negative markers, complete held coverage, causal histories and finite scores.

Verdict bands per arm, exhaustive: stop on calibration, timing or support failure. Retain every eligible film and rater crossing in the local table. No winner or vote from a partition.

## Fixed layout

Use only the [checked annotation series](FILM.md). Before reading fold outcomes, assign 44 rater IDs to three disjoint panels using the file incidence graph. Require support for each of the 14 registered items within each film and each panel. Use the first exact coloring from seed 171605. Never use scores for assignment. Keep observed 0 to 100 ratings. Exclude unavailable values from panel means, reject origins with any missing mean, and keep zero separate from missingness.

Use every contiguous 16-second causal history and forecast five seconds forward. Keep four appraisal inputs (Standards, Controlled, Suddenly, GoalsOther), five action inputs (Stop, Undo, Oppose, Care, Command) and five feelings (Anger, Fear, Sad, Pride, WarmHeartedness). The latter five are the target. Retain all 14 channels for the smooth baseline. For the four-dimensional action bottleneck alone average Stop and Undo before supplying Oppose, Care and Command. Apply the original calibrated first ten estimators, two-axis projection and full smooth rival without pre-whitening. This is a specified item subset of the broader film analysis.

Run nine outer cells from three film folds by three rater panels. Test the intersection only. Train outside both held sets. Repeat the exclusion within training using three film by two rater folds. Select the baseline and additional penalties separately, with an omission option, and use shared training-only held variances under Student t with four degrees of freedom. The unit of transfer here is a held rater panel and film. No viewer pairing or claim from a within-film split.

Run unit tests and the real incidence-only check before `python -m tools.week17_companion_slots --run dialog_temporal`. Use at most five shared Gear 2 workers on W. One thread, five GiB and 5,400 CPU seconds forecast per job. No time limit, GPU or CPU ceiling. Verify 42 distinct intersections, checkpoint hashes, actual costs and replay. Keep all partition sums locally pending the complete comparison.
