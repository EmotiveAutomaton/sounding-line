# W14-PARAGON-factors-0056 · How well does the factors model predict a new person in a held situation in 0056?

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
| Size 1 gain | 0.00597287 [0.00351374, 0.00821898] | 296 nats per item | — | Descriptive |
| Size 1 episode gain | 0.00651169 |  nats per item | — | Descriptive |
| Size 2 scored | 17969 |  reports | — | Descriptive |
| Size 2 gain | 0.00458626 [-0.000887136, 0.00862663] | 296 nats per item | — | Descriptive |
| Size 2 episode gain | 0.00480441 |  nats per item | — | Descriptive |
| Size 3 scored | 17969 |  reports | — | Descriptive |
| Size 3 gain | 0.0127723 [0.00910518, 0.0160321] | 296 nats per item | — | Descriptive |
| Size 3 episode gain | 0.0144976 |  nats per item | — | Descriptive |
| Size 4 scored | 17969 |  reports | — | Descriptive |
| Size 4 gain | -0.00285175 [-0.0152091, 0.00681204] | 296 nats per item | — | Descriptive |
| Size 4 episode gain | -0.00158371 |  nats per item | — | Descriptive |
| Size 5 scored | 17969 |  reports | — | Descriptive |
| Size 5 gain | 0.0175641 [0.0145757, 0.0208045] | 296 nats per item | — | Descriptive |
| Size 5 episode gain | 0.0185048 |  nats per item | — | Descriptive |
| Size 6 scored | 17969 |  reports | — | Descriptive |
| Size 6 gain | 0.0249976 [0.0221596, 0.0276967] | 296 nats per item | — | Descriptive |
| Size 6 episode gain | 0.025819 |  nats per item | — | Descriptive |
| Size 8 scored | 17969 |  reports | — | Descriptive |
| Size 8 gain | 0.00683308 [-0.00369137, 0.0157503] | 296 nats per item | — | Descriptive |
| Size 8 episode gain | 0.0111639 |  nats per item | — | Descriptive |
| Size 10 scored | 17969 |  reports | — | Descriptive |
| Size 10 gain | -8.2028e-05 [-0.00953305, 0.00888193] | 296 nats per item | — | Descriptive |
| Size 10 episode gain | -0.000683208 |  nats per item | — | Descriptive |
| Size 12 scored | 17969 |  reports | — | Descriptive |
| Size 12 gain | 0.0232093 [0.0192102, 0.0267301] | 296 nats per item | — | Descriptive |
| Size 12 episode gain | 0.023857 |  nats per item | — | Descriptive |
| Size 1 paired fits | 100 |  splits | — | Descriptive |
| Size 1 median match | 0.990604 [0.967687, 0.997163] | 100 cosine | — | Descriptive |
| Size 1 collapsed share | 0 |  fraction | — | Descriptive |
| Size 1 largest angle median | 7.86049 |  degrees | — | Descriptive |
| Size 1 active coefficient share | 1 |  fraction | — | Descriptive |
| Size 2 paired fits | 100 |  splits | — | Descriptive |
| Size 2 median match | 0.462559 [0.0232569, 0.912374] | 100 cosine | — | Descriptive |
| Size 2 collapsed share | 0 |  fraction | — | Descriptive |
| Size 2 largest angle median | 66.9986 |  degrees | — | Descriptive |
| Size 2 active coefficient share | 0.998984 |  fraction | — | Descriptive |
| Size 3 paired fits | 100 |  splits | — | Descriptive |
| Size 3 median match | 0.622943 [0.205906, 0.880657] | 100 cosine | — | Descriptive |
| Size 3 collapsed share | 0 |  fraction | — | Descriptive |
| Size 3 largest angle median | 76.1435 |  degrees | — | Descriptive |
| Size 3 active coefficient share | 0.996615 |  fraction | — | Descriptive |
| Size 4 paired fits | 100 |  splits | — | Descriptive |
| Size 4 median match | 0.634755 [0.312054, 0.864133] | 100 cosine | — | Descriptive |
| Size 4 collapsed share | 0 |  fraction | — | Descriptive |
| Size 4 largest angle median | 76.6885 |  degrees | — | Descriptive |
| Size 4 active coefficient share | 0.996797 |  fraction | — | Descriptive |
| Size 5 paired fits | 100 |  splits | — | Descriptive |
| Size 5 median match | 0.679228 [0.419292, 0.890959] | 100 cosine | — | Descriptive |
| Size 5 collapsed share | 0 |  fraction | — | Descriptive |
| Size 5 largest angle median | 79.6685 |  degrees | — | Descriptive |
| Size 5 active coefficient share | 0.995844 |  fraction | — | Descriptive |
| Size 6 paired fits | 100 |  splits | — | Descriptive |
| Size 6 median match | 0.681308 [0.483618, 0.828059] | 100 cosine | — | Descriptive |
| Size 6 collapsed share | 0 |  fraction | — | Descriptive |
| Size 6 largest angle median | 80.0021 |  degrees | — | Descriptive |
| Size 6 active coefficient share | 0.996354 |  fraction | — | Descriptive |
| Size 8 paired fits | 100 |  splits | — | Descriptive |
| Size 8 median match | 0.703953 [0.509595, 0.836652] | 100 cosine | — | Descriptive |
| Size 8 collapsed share | 0 |  fraction | — | Descriptive |
| Size 8 largest angle median | 83.0799 |  degrees | — | Descriptive |
| Size 8 active coefficient share | 0.995938 |  fraction | — | Descriptive |
| Size 10 paired fits | 100 |  splits | — | Descriptive |
| Size 10 median match | 0.725996 [0.533962, 0.859747] | 100 cosine | — | Descriptive |
| Size 10 collapsed share | 0 |  fraction | — | Descriptive |
| Size 10 largest angle median | 82.3376 |  degrees | — | Descriptive |
| Size 10 active coefficient share | 0.996031 |  fraction | — | Descriptive |
| Size 12 paired fits | 100 |  splits | — | Descriptive |
| Size 12 median match | 0.751168 [0.59437, 0.850802] | 100 cosine | — | Descriptive |
| Size 12 collapsed share | 0 |  fraction | — | Descriptive |
| Size 12 largest angle median | 82.759 |  degrees | — | Descriptive |
| Size 12 active coefficient share | 0.996003 |  fraction | — | Descriptive |

</details>

**Verdict — description.** Common-field comparison only. These are reported ratings. Agreement without a calibrated null search does not identify a corner or the number of feelings.

**Limit.** Exposed simultaneous reports only. Activity and role are outside this common-field comparison. Similarity alone cannot establish a reproducible corner. Size is model capacity. Collapsed or indistinguishable components supply no count of human feelings.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-PARAGON-factors-0056.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/PARAGON-factors-0056.json)
