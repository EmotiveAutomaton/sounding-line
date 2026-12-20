# W14-PARAGON-centers-0056 · How well does the centers model predict a new person in a held situation in 0056?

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
| Size 1 gain | 0.00765592 [0.00623029, 0.00902228] | 296 nats per item | — | Descriptive |
| Size 1 episode gain | 0.00811452 |  nats per item | — | Descriptive |
| Size 2 scored | 17969 |  reports | — | Descriptive |
| Size 2 gain | 0.00273038 [-0.0011376, 0.00659759] | 296 nats per item | — | Descriptive |
| Size 2 episode gain | 0.00171392 |  nats per item | — | Descriptive |
| Size 3 scored | 17969 |  reports | — | Descriptive |
| Size 3 gain | 0.00543992 [0.000940318, 0.00980583] | 296 nats per item | — | Descriptive |
| Size 3 episode gain | 0.00654282 |  nats per item | — | Descriptive |
| Size 4 scored | 17969 |  reports | — | Descriptive |
| Size 4 gain | 0.00314041 [-0.00218753, 0.00827398] | 296 nats per item | — | Descriptive |
| Size 4 episode gain | 0.00211829 |  nats per item | — | Descriptive |
| Size 5 scored | 17969 |  reports | — | Descriptive |
| Size 5 gain | 3.06545e-05 [-0.00526559, 0.0051987] | 296 nats per item | — | Descriptive |
| Size 5 episode gain | 0.00046311 |  nats per item | — | Descriptive |
| Size 6 scored | 17969 |  reports | — | Descriptive |
| Size 6 gain | 0.000610038 [-0.00471412, 0.00560421] | 296 nats per item | — | Descriptive |
| Size 6 episode gain | 0.00235503 |  nats per item | — | Descriptive |
| Size 8 scored | 17969 |  reports | — | Descriptive |
| Size 8 gain | -0.00324785 [-0.00946046, 0.00292056] | 296 nats per item | — | Descriptive |
| Size 8 episode gain | -0.00214849 |  nats per item | — | Descriptive |
| Size 10 scored | 17969 |  reports | — | Descriptive |
| Size 10 gain | -0.0099361 [-0.0162602, -0.00375864] | 296 nats per item | — | Descriptive |
| Size 10 episode gain | -0.00720998 |  nats per item | — | Descriptive |
| Size 12 scored | 17969 |  reports | — | Descriptive |
| Size 12 gain | -0.0123571 [-0.0190692, -0.0059539] | 296 nats per item | — | Descriptive |
| Size 12 episode gain | -0.0100934 |  nats per item | — | Descriptive |
| Size 1 paired fits | 100 |  splits | — | Descriptive |
| Size 1 median match | 0 [0, 0] | 100 cosine | — | Descriptive |
| Size 1 collapsed share | 1 |  fraction | — | Descriptive |
| Size 1 largest angle median | 90 |  degrees | — | Descriptive |
| Size 1 active coefficient share | 1 |  fraction | — | Descriptive |
| Size 2 paired fits | 100 |  splits | — | Descriptive |
| Size 2 median match | 0.750746 [0.0734487, 0.897885] | 100 cosine | — | Descriptive |
| Size 2 collapsed share | 0 |  fraction | — | Descriptive |
| Size 2 largest angle median | 41.3449 |  degrees | — | Descriptive |
| Size 2 active coefficient share | 0.5 |  fraction | — | Descriptive |
| Size 3 paired fits | 100 |  splits | — | Descriptive |
| Size 3 median match | 0.801439 [0.469261, 0.934966] | 100 cosine | — | Descriptive |
| Size 3 collapsed share | 0 |  fraction | — | Descriptive |
| Size 3 largest angle median | 47.0249 |  degrees | — | Descriptive |
| Size 3 active coefficient share | 0.333333 |  fraction | — | Descriptive |
| Size 4 paired fits | 100 |  splits | — | Descriptive |
| Size 4 median match | 0.633814 [0.338339, 0.883272] | 100 cosine | — | Descriptive |
| Size 4 collapsed share | 0 |  fraction | — | Descriptive |
| Size 4 largest angle median | 81.5925 |  degrees | — | Descriptive |
| Size 4 active coefficient share | 0.25 |  fraction | — | Descriptive |
| Size 5 paired fits | 100 |  splits | — | Descriptive |
| Size 5 median match | 0.6635 [0.35773, 0.870199] | 100 cosine | — | Descriptive |
| Size 5 collapsed share | 0.002 |  fraction | — | Descriptive |
| Size 5 largest angle median | 87.6258 |  degrees | — | Descriptive |
| Size 5 active coefficient share | 0.2 |  fraction | — | Descriptive |
| Size 6 paired fits | 100 |  splits | — | Descriptive |
| Size 6 median match | 0.550113 [0.338084, 0.723484] | 100 cosine | — | Descriptive |
| Size 6 collapsed share | 0.0466667 |  fraction | — | Descriptive |
| Size 6 largest angle median | 88.1665 |  degrees | — | Descriptive |
| Size 6 active coefficient share | 0.166667 |  fraction | — | Descriptive |
| Size 8 paired fits | 100 |  splits | — | Descriptive |
| Size 8 median match | 0.501416 [0.205908, 0.752868] | 100 cosine | — | Descriptive |
| Size 8 collapsed share | 0.1525 |  fraction | — | Descriptive |
| Size 8 largest angle median | 88.1734 |  degrees | — | Descriptive |
| Size 8 active coefficient share | 0.125 |  fraction | — | Descriptive |
| Size 10 paired fits | 100 |  splits | — | Descriptive |
| Size 10 median match | 0.330093 [0.066585, 0.606843] | 100 cosine | — | Descriptive |
| Size 10 collapsed share | 0.3 |  fraction | — | Descriptive |
| Size 10 largest angle median | 87.7609 |  degrees | — | Descriptive |
| Size 10 active coefficient share | 0.1 |  fraction | — | Descriptive |
| Size 12 paired fits | 100 |  splits | — | Descriptive |
| Size 12 median match | 0.220227 [0, 0.517506] | 100 cosine | — | Descriptive |
| Size 12 collapsed share | 0.404167 |  fraction | — | Descriptive |
| Size 12 largest angle median | 86.5088 |  degrees | — | Descriptive |
| Size 12 active coefficient share | 0.0833333 |  fraction | — | Descriptive |

</details>

**Verdict — description.** Common-field comparison only. These are reported ratings. Agreement without a calibrated null search does not identify a corner or the number of feelings.

**Limit.** Exposed simultaneous reports only. Activity and role are outside this common-field comparison. Similarity alone cannot establish a reproducible corner. Size is model capacity. Collapsed or indistinguishable components supply no count of human feelings.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-PARAGON-centers-0056.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/PARAGON-centers-0056.json)
