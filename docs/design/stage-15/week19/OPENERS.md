# W19-R4 · R49 measurement checks

These are descriptive openers under the three promoted source records. They do not alter any primary control, Holm position, Week 17 report or Week 18 instrument. They run on W only. Do not inspect labels or audio outcomes to select a measure. The six proposed diary editions are exact duplicates. The simulation bridge accepts published V42 JSON only.

## Repeated judgments

Test whether a rater's tendency to call a response unsafe (DICES-990) or ironic (MultiPICo) repeats on disjoint content. Use all available rater keys, including the twelve flagged DICES keys, without a quality split. Treat the DICES overall indicator as yes = 1, no = 0 and unsure = 0.5. For irony require exactly two integer labels. The sign-based repetition statistic is invariant to reversing both labels. Do not infer an individual's traits.

Tie DICES item and stem keys and MultiPICo pair and conversation keys by connected components. Split components deterministically into two halves. Subtract the other raters' mean for the same item. Average those deviations within each rater and half. Predict the sign on the second half from the first. The statistic averages sign times test deviation over the whole roster. Zero for a tie or an absent half. Condition on these fixed contents. Do not split a repeated label across keys or treat two published studies as one sample.

Use the original rating incidence, with labels generated independently given a shared item effect. The rival adds dispersion in conversation-level difficulty shared by linked items. Plant a stable rater effect of .15, .25 and .40 standard deviations on the latent scale. Use the same latent noise for all doses. A change in the average threshold is not itself a personal difference. Retain the directional test and two-sided 1.96 critical value.

## Eight laughter contexts

Use the single raw edition for production only. Do not merge the listener sessions. Does the relative duration pattern across eight contexts reproduce in other speakers? Use log seconds from sample counts and sample rate. Verify against the individual WAV headers before estimation. Remove each speaker's average, average repetitions within speaker and context, and normalize the resulting vector. Assign zero for unobserved positions. Split speakers deterministically into a fixed training set and an evaluation set. Normalize the training centroid and take its inner product with each evaluation profile. Keep training speakers as zeros in the full-roster average. Condition the description on the training speakers. This controls gross tempo. It cannot address recording order, spontaneous laughter or recipient judgments.

Simulate independent noise on the actual missing pattern. Add speaker tempo and heterogeneous variance as the rival. Plant a shared unit-RMS, zero-mean pattern at .15, .25 and .40 residual standard deviations. Use the same split, normalization and score in every panel.

## Common gates

Each opener uses two nulls and monotone planted recovery in 200 panels, at most 10 calls per null and 18 in total, with at least 170 at .25. Store separate per-panel evidence, verify independently and never pool to pass. Synthetic calibration requires the grouping layout only. A successful simulation cannot establish real contributor identities.

Before a human score require evidence for the distinct-contributor floor, a verified source-specific clustering unit, safe historical intersections and complements, and both release selectors. For 2,000 bootstrap draws, preserve whole evaluation contributors, fixed content and training templates. Require an independent reconstruction with matching decisions, signs and interval endpoints within 0.00000001. No subset figures, audio, texts or per-person values leave W. No claims about individual annotators or listeners.

Sources and changes follow the three archive reporting cards. Credit Google LLC and Aroyo et al. for DICES under CC BY 4.0, Casola et al. for MultiPICo under CC BY 4.0 and Daunay et al. for the laughter dataset under CDLA-Sharing 1.0. The projections remove direct identifiers, social text and demographic fields. The audio projection strips ancillary metadata and retains the samples. Keep all original notices.
