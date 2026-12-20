# W14-PARAGON-mixture-0056 · How well does the mixture model predict a new person in a held situation in 0056?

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
| Size 1 gain | 0.00765592 [0.00629251, 0.00912992] | 296 nats per item | — | Descriptive |
| Size 1 episode gain | 0.00811452 |  nats per item | — | Descriptive |
| Size 2 scored | 17969 |  reports | — | Descriptive |
| Size 2 gain | 0.00692865 [0.00382105, 0.00982867] | 296 nats per item | — | Descriptive |
| Size 2 episode gain | 0.00771779 |  nats per item | — | Descriptive |
| Size 3 scored | 17969 |  reports | — | Descriptive |
| Size 3 gain | 0.0147338 [0.0115853, 0.0176893] | 296 nats per item | — | Descriptive |
| Size 3 episode gain | 0.0156204 |  nats per item | — | Descriptive |
| Size 4 scored | 17969 |  reports | — | Descriptive |
| Size 4 gain | 0.0168904 [0.0143249, 0.0193001] | 296 nats per item | — | Descriptive |
| Size 4 episode gain | 0.0173261 |  nats per item | — | Descriptive |
| Size 5 scored | 17969 |  reports | — | Descriptive |
| Size 5 gain | 0.0172192 [0.0144965, 0.0197913] | 296 nats per item | — | Descriptive |
| Size 5 episode gain | 0.0173135 |  nats per item | — | Descriptive |
| Size 6 scored | 17969 |  reports | — | Descriptive |
| Size 6 gain | 0.0179839 [0.0153105, 0.0205178] | 296 nats per item | — | Descriptive |
| Size 6 episode gain | 0.0182113 |  nats per item | — | Descriptive |
| Size 8 scored | 17969 |  reports | — | Descriptive |
| Size 8 gain | 0.0186774 [0.0162601, 0.0210638] | 296 nats per item | — | Descriptive |
| Size 8 episode gain | 0.019079 |  nats per item | — | Descriptive |
| Size 10 scored | 17969 |  reports | — | Descriptive |
| Size 10 gain | 0.0201076 [0.0181338, 0.0221607] | 296 nats per item | — | Descriptive |
| Size 10 episode gain | 0.0202751 |  nats per item | — | Descriptive |
| Size 12 scored | 17969 |  reports | — | Descriptive |
| Size 12 gain | 0.0182675 [0.0160033, 0.0205173] | 296 nats per item | — | Descriptive |
| Size 12 episode gain | 0.0185253 |  nats per item | — | Descriptive |
| Size 1 paired fits | 100 |  splits | — | Descriptive |
| Size 1 median match | 0 [0, 0] | 100 cosine | — | Descriptive |
| Size 1 collapsed share | 1 |  fraction | — | Descriptive |
| Size 1 largest angle median | 90 |  degrees | — | Descriptive |
| Size 1 active coefficient share | 1 |  fraction | — | Descriptive |
| Size 2 paired fits | 100 |  splits | — | Descriptive |
| Size 2 median match | 0.827995 [0.472215, 0.962546] | 100 cosine | — | Descriptive |
| Size 2 collapsed share | 0 |  fraction | — | Descriptive |
| Size 2 largest angle median | 34.1067 |  degrees | — | Descriptive |
| Size 2 active coefficient share | 0.961172 |  fraction | — | Descriptive |
| Size 3 paired fits | 100 |  splits | — | Descriptive |
| Size 3 median match | 0.853987 [0.484065, 0.946185] | 100 cosine | — | Descriptive |
| Size 3 collapsed share | 0 |  fraction | — | Descriptive |
| Size 3 largest angle median | 36.8239 |  degrees | — | Descriptive |
| Size 3 active coefficient share | 0.91224 |  fraction | — | Descriptive |
| Size 4 paired fits | 100 |  splits | — | Descriptive |
| Size 4 median match | 0.697163 [0.452973, 0.931413] | 100 cosine | — | Descriptive |
| Size 4 collapsed share | 0 |  fraction | — | Descriptive |
| Size 4 largest angle median | 62.7914 |  degrees | — | Descriptive |
| Size 4 active coefficient share | 0.910781 |  fraction | — | Descriptive |
| Size 5 paired fits | 100 |  splits | — | Descriptive |
| Size 5 median match | 0.681971 [0.268534, 0.914942] | 100 cosine | — | Descriptive |
| Size 5 collapsed share | 0 |  fraction | — | Descriptive |
| Size 5 largest angle median | 58.3747 |  degrees | — | Descriptive |
| Size 5 active coefficient share | 0.915594 |  fraction | — | Descriptive |
| Size 6 paired fits | 100 |  splits | — | Descriptive |
| Size 6 median match | 0.742457 [0.321346, 0.938253] | 100 cosine | — | Descriptive |
| Size 6 collapsed share | 0 |  fraction | — | Descriptive |
| Size 6 largest angle median | 67.4169 |  degrees | — | Descriptive |
| Size 6 active coefficient share | 0.91276 |  fraction | — | Descriptive |
| Size 8 paired fits | 100 |  splits | — | Descriptive |
| Size 8 median match | 0.769651 [0.134344, 0.963988] | 100 cosine | — | Descriptive |
| Size 8 collapsed share | 0 |  fraction | — | Descriptive |
| Size 8 largest angle median | 69.541 |  degrees | — | Descriptive |
| Size 8 active coefficient share | 0.917246 |  fraction | — | Descriptive |
| Size 10 paired fits | 100 |  splits | — | Descriptive |
| Size 10 median match | 0.781949 [0.162965, 0.949182] | 100 cosine | — | Descriptive |
| Size 10 collapsed share | 0 |  fraction | — | Descriptive |
| Size 10 largest angle median | 72.3176 |  degrees | — | Descriptive |
| Size 10 active coefficient share | 0.926469 |  fraction | — | Descriptive |
| Size 12 paired fits | 100 |  splits | — | Descriptive |
| Size 12 median match | 0.783479 [0.0441728, 0.953] | 100 cosine | — | Descriptive |
| Size 12 collapsed share | 0 |  fraction | — | Descriptive |
| Size 12 largest angle median | 71.6052 |  degrees | — | Descriptive |
| Size 12 active coefficient share | 0.930273 |  fraction | — | Descriptive |

</details>

**Verdict — description.** Common-field comparison only. These are reported ratings. Agreement without a calibrated null search does not identify a corner or the number of feelings.

**Limit.** Exposed simultaneous reports only. Activity and role are outside this common-field comparison. Similarity alone cannot establish a reproducible corner. Size is model capacity. Collapsed or indistinguishable components supply no count of human feelings.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-PARAGON-mixture-0056.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/PARAGON-mixture-0056.json)
