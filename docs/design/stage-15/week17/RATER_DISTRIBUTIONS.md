# DERIVE-2 · disagreement between raters

The registered GoEmotions comparison is static. There is no temporal score. Ask whether the mix of votes on a comment predicts a new annotator more accurately than one underlying category with noisy judgments. Neither answer can establish what a writer felt.

## Eligibility and controls

The bound import has 211,225 unique comment and rater pairs and 82 raters. Its ID column contains 58,011 distinct keys, two more than the sheet's 58,009. The [original intake](../../../../results/phase_2_4_stage_15/THEORY_DAYS/SETUP_AND_SOURCE_INTAKE_20261106.md) independently recorded 58,011 and the exact same file digest is in the intake results. Use all observed keys. Seventy singleton comments cannot predict another vote. Use the assignment matrix only. No outcomes, comment text, author, topic or demographics enter the controls. Use the current bind, original M11 calibration and completed Holm review.

Use five fixed random groups on each axis. Fit the prior and the one-category noise rate outside both the held comment and held rater folds. Each test annotation is removed before forming the comment's context. Keep the other distinct judges on that same comment. For the one-category rival, infer independent error from same-comment pair agreement corrected for chance and clip it to [.005, 1]. Integrate the unknown category exactly under the training prior. The alternative is a Dirichlet-multinomial with that same prior carrying one vote. Score the held label with equal comment weights. Also retain the gain against the training marginal as a diagnostic.

## Tests before opening the labels

Generate 200 full assignment panels under each of four nulls, independent noise and one latent category with 70%, 40% or 10% noise, then six two-category worlds with the same three error levels and a 20% or 50% second component. Pair seeds across worlds. Share the class distribution across train and test without giving it to the estimator. Freeze batches of five and replay each receipt. More than ten gains of .005 nats or larger in any null disqualifies the static contrast. Report sensitivity separately. There is no additional vote in the protected family. A static comparison cannot change any of the separate dynamic calibration decisions.

## Local implementation

Use the existing sequence dispatcher with module `distributions`, with up to five CPU slots in Gear 2. The terminal is COMPLETE.json or FAILED.json per attempt. Check each five-panel record, all 200 indices, raw call counts, costs, leases and the immutable review at replay. Preserve failures on repair. A later human stage requires all ten checks, a new review and the verified source mapping. Use one label sampled uniformly among each ballot's marks with a fixed independent seed, and check sensitivity to multiple marks. Keep the same votes for both predictors and use whole-comment and whole-rater uncertainty. Withhold cells below eleven raters and any degenerate interval. Publish aggregate summaries only through the parent record.
