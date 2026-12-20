# W14-PARAGON-simplex-0056 · How well does the simplex model predict a new person in a held situation in 0056?

**Registered prediction.** A training-only map may improve held log probability by more than .005 nats per item over the marginal on new people in new situations.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Reserve comparisons](../../design/stage-15/week14/RESERVE.md). OpenESM 0057 and 0056, provider Wave 1 codebooks and item releases. Diary 0056, five shared predictors and twelve simultaneous ordinal items on complete forms from people with six or more interactions.

**Registered quantities.** Hold out each of five groups of people crossed with each of five groups of binary midpoint contexts. Compare frozen probabilities with the training marginal. Average over items, forms and then contributors. Gain intervals resample people 2,000 times. Match all-low-centered grid contributions across 100 independent person splits. Cosine ranges cover the middle 95% of splits. [Operator](../../../runners/drive/cards/week14_geometry.py). Size indexes the number of components. The ordinal arm uses a reduced-rank map. The other arms use hard centers, convex archetypes, sparse nonnegative factors or soft centers as named in the title.

Contributors: 296 ( people).

<details><summary>All 76 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Contributors | 296 |  people | — | Descriptive |
| Complete forms | 17969 |  reports | — | Descriptive |
| Excluded forms | 65 |  reports | — | Descriptive |
| Empty intersections | 0 |  folds | — | Descriptive |
| Size 1 scored | 17969 |  reports | — | Descriptive |
| Size 1 gain | -0.045435 [-0.0507295, -0.0402454] | 296 nats per item | — | Descriptive |
| Size 1 episode gain | -0.0433909 |  nats per item | — | Descriptive |
| Size 2 scored | 17969 |  reports | — | Descriptive |
| Size 2 gain | -0.00938918 [-0.0124293, -0.00651847] | 296 nats per item | — | Descriptive |
| Size 2 episode gain | -0.00975454 |  nats per item | — | Descriptive |
| Size 3 scored | 17969 |  reports | — | Descriptive |
| Size 3 gain | -0.0100712 [-0.0116755, -0.00833813] | 296 nats per item | — | Descriptive |
| Size 3 episode gain | -0.0103803 |  nats per item | — | Descriptive |
| Size 4 scored | 17969 |  reports | — | Descriptive |
| Size 4 gain | -0.00526591 [-0.00762174, -0.00281266] | 296 nats per item | — | Descriptive |
| Size 4 episode gain | -0.00612915 |  nats per item | — | Descriptive |
| Size 5 scored | 17969 |  reports | — | Descriptive |
| Size 5 gain | -0.00891356 [-0.0102659, -0.00752291] | 296 nats per item | — | Descriptive |
| Size 5 episode gain | -0.00896134 |  nats per item | — | Descriptive |
| Size 6 scored | 17969 |  reports | — | Descriptive |
| Size 6 gain | -0.00829577 [-0.0105213, -0.00607992] | 296 nats per item | — | Descriptive |
| Size 6 episode gain | -0.00864887 |  nats per item | — | Descriptive |
| Size 8 scored | 17969 |  reports | — | Descriptive |
| Size 8 gain | -0.00233415 [-0.00415451, -0.00055639] | 296 nats per item | — | Descriptive |
| Size 8 episode gain | -0.00318387 |  nats per item | — | Descriptive |
| Size 10 scored | 17969 |  reports | — | Descriptive |
| Size 10 gain | -0.00338884 [-0.00501721, -0.00170269] | 296 nats per item | — | Descriptive |
| Size 10 episode gain | -0.00368213 |  nats per item | — | Descriptive |
| Size 12 scored | 17969 |  reports | — | Descriptive |
| Size 12 gain | -0.00446107 [-0.00579326, -0.00308193] | 296 nats per item | — | Descriptive |
| Size 12 episode gain | -0.00491438 |  nats per item | — | Descriptive |
| Size 1 paired fits | 100 |  splits | — | Descriptive |
| Size 1 median match | 0 [0, 0] | 100 cosine | — | Descriptive |
| Size 1 collapsed share | 1 |  fraction | — | Descriptive |
| Size 1 largest angle median | 90 |  degrees | — | Descriptive |
| Size 1 active coefficient share | 1 |  fraction | — | Descriptive |
| Size 2 paired fits | 100 |  splits | — | Descriptive |
| Size 2 median match | 0.0217339 [-0.337824, 0.480716] | 100 cosine | — | Descriptive |
| Size 2 collapsed share | 0 |  fraction | — | Descriptive |
| Size 2 largest angle median | 82.7803 |  degrees | — | Descriptive |
| Size 2 active coefficient share | 1 |  fraction | — | Descriptive |
| Size 3 paired fits | 100 |  splits | — | Descriptive |
| Size 3 median match | 0.074223 [-0.179584, 0.474541] | 100 cosine | — | Descriptive |
| Size 3 collapsed share | 0 |  fraction | — | Descriptive |
| Size 3 largest angle median | 87.954 |  degrees | — | Descriptive |
| Size 3 active coefficient share | 1 |  fraction | — | Descriptive |
| Size 4 paired fits | 100 |  splits | — | Descriptive |
| Size 4 median match | 0.119306 [-0.0547332, 0.365154] | 100 cosine | — | Descriptive |
| Size 4 collapsed share | 0 |  fraction | — | Descriptive |
| Size 4 largest angle median | 88.4702 |  degrees | — | Descriptive |
| Size 4 active coefficient share | 1 |  fraction | — | Descriptive |
| Size 5 paired fits | 100 |  splits | — | Descriptive |
| Size 5 median match | 0.180597 [-0.0045352, 0.480734] | 100 cosine | — | Descriptive |
| Size 5 collapsed share | 0 |  fraction | — | Descriptive |
| Size 5 largest angle median | 88.7989 |  degrees | — | Descriptive |
| Size 5 active coefficient share | 1 |  fraction | — | Descriptive |
| Size 6 paired fits | 100 |  splits | — | Descriptive |
| Size 6 median match | 0.215846 [0.0580028, 0.411955] | 100 cosine | — | Descriptive |
| Size 6 collapsed share | 0 |  fraction | — | Descriptive |
| Size 6 largest angle median | 88.644 |  degrees | — | Descriptive |
| Size 6 active coefficient share | 1 |  fraction | — | Descriptive |
| Size 8 paired fits | 100 |  splits | — | Descriptive |
| Size 8 median match | 0.242863 [0.117213, 0.47595] | 100 cosine | — | Descriptive |
| Size 8 collapsed share | 0 |  fraction | — | Descriptive |
| Size 8 largest angle median | 88.4466 |  degrees | — | Descriptive |
| Size 8 active coefficient share | 1 |  fraction | — | Descriptive |
| Size 10 paired fits | 100 |  splits | — | Descriptive |
| Size 10 median match | 0.270472 [0.137625, 0.471593] | 100 cosine | — | Descriptive |
| Size 10 collapsed share | 0 |  fraction | — | Descriptive |
| Size 10 largest angle median | 88.796 |  degrees | — | Descriptive |
| Size 10 active coefficient share | 1 |  fraction | — | Descriptive |
| Size 12 paired fits | 100 |  splits | — | Descriptive |
| Size 12 median match | 0.299917 [0.174032, 0.477141] | 100 cosine | — | Descriptive |
| Size 12 collapsed share | 0 |  fraction | — | Descriptive |
| Size 12 largest angle median | 89.0261 |  degrees | — | Descriptive |
| Size 12 active coefficient share | 1 |  fraction | — | Descriptive |

</details>

**Verdict — description.** Common-field comparison only. These are reported ratings. Agreement without a calibrated null search does not identify a corner or the number of feelings.

**Limit.** Exposed simultaneous reports only. Activity and role are outside this common-field comparison. Similarity alone cannot establish a reproducible corner. Size is model capacity. Collapsed or indistinguishable components supply no count of human feelings.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-PARAGON-simplex-0056.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/PARAGON-simplex-0056.json)
