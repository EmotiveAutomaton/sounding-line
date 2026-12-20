# W14-PARAGON-centers-0057 · How well does the centers model predict a new person in a held situation in 0057?

**Registered prediction.** A training-only map may improve held log probability by more than .005 nats per item over the marginal on new people in new situations.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Reserve comparisons](../../design/stage-15/week14/RESERVE.md). OpenESM 0057 and 0056, provider Wave 1 codebooks and item releases. Diary 0057, five shared predictors and twelve simultaneous ordinal items on complete forms from people with six or more interactions.

**Registered quantities.** Hold out each of five groups of people crossed with each of five groups of binary midpoint contexts. Compare frozen probabilities with the training marginal. Average over items, forms and then contributors. Gain intervals resample people 2,000 times. Match all-low-centered grid contributions across 100 independent person splits. Cosine ranges cover the middle 95% of splits. [Operator](../../../runners/drive/cards/week14_geometry.py). Size indexes the number of components. The ordinal arm uses a reduced-rank map. The other arms use hard centers, convex archetypes, sparse nonnegative factors or soft centers as named in the title.

Contributors: 1429 ( people).

<details><summary>All 76 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Contributors | 1429 |  people | — | Descriptive |
| Complete forms | 37997 |  reports | — | Descriptive |
| Excluded forms | 1876 |  reports | — | Descriptive |
| Empty intersections | 0 |  folds | — | Descriptive |
| Size 1 scored | 37997 |  reports | — | Descriptive |
| Size 1 gain | 0.00362333 [0.00301635, 0.00422805] | 1429 nats per item | — | Descriptive |
| Size 1 episode gain | 0.00421112 |  nats per item | — | Descriptive |
| Size 2 scored | 37997 |  reports | — | Descriptive |
| Size 2 gain | 0.0180287 [0.0157643, 0.0202886] | 1429 nats per item | — | Descriptive |
| Size 2 episode gain | 0.0183536 |  nats per item | — | Descriptive |
| Size 3 scored | 37997 |  reports | — | Descriptive |
| Size 3 gain | 0.0200679 [0.0170911, 0.0232611] | 1429 nats per item | — | Descriptive |
| Size 3 episode gain | 0.0202146 |  nats per item | — | Descriptive |
| Size 4 scored | 37997 |  reports | — | Descriptive |
| Size 4 gain | 0.0272507 [0.0242758, 0.0303042] | 1429 nats per item | — | Descriptive |
| Size 4 episode gain | 0.0272747 |  nats per item | — | Descriptive |
| Size 5 scored | 37997 |  reports | — | Descriptive |
| Size 5 gain | 0.0321437 [0.0287096, 0.0355337] | 1429 nats per item | — | Descriptive |
| Size 5 episode gain | 0.0321348 |  nats per item | — | Descriptive |
| Size 6 scored | 37997 |  reports | — | Descriptive |
| Size 6 gain | 0.0449823 [0.0419608, 0.0481669] | 1429 nats per item | — | Descriptive |
| Size 6 episode gain | 0.0460146 |  nats per item | — | Descriptive |
| Size 8 scored | 37997 |  reports | — | Descriptive |
| Size 8 gain | 0.0328711 [0.0297547, 0.0361127] | 1429 nats per item | — | Descriptive |
| Size 8 episode gain | 0.0333319 |  nats per item | — | Descriptive |
| Size 10 scored | 37997 |  reports | — | Descriptive |
| Size 10 gain | 0.0383032 [0.0351865, 0.0416066] | 1429 nats per item | — | Descriptive |
| Size 10 episode gain | 0.0399227 |  nats per item | — | Descriptive |
| Size 12 scored | 37997 |  reports | — | Descriptive |
| Size 12 gain | 0.0450406 [0.0417, 0.0485777] | 1429 nats per item | — | Descriptive |
| Size 12 episode gain | 0.0458484 |  nats per item | — | Descriptive |
| Size 1 paired fits | 100 |  splits | — | Descriptive |
| Size 1 median match | 0 [0, 0] | 100 cosine | — | Descriptive |
| Size 1 collapsed share | 1 |  fraction | — | Descriptive |
| Size 1 largest angle median | 90 |  degrees | — | Descriptive |
| Size 1 active coefficient share | 1 |  fraction | — | Descriptive |
| Size 2 paired fits | 100 |  splits | — | Descriptive |
| Size 2 median match | 0.795841 [-0.121677, 0.953774] | 100 cosine | — | Descriptive |
| Size 2 collapsed share | 0 |  fraction | — | Descriptive |
| Size 2 largest angle median | 37.2646 |  degrees | — | Descriptive |
| Size 2 active coefficient share | 0.5 |  fraction | — | Descriptive |
| Size 3 paired fits | 100 |  splits | — | Descriptive |
| Size 3 median match | 0.832021 [0.58364, 0.942695] | 100 cosine | — | Descriptive |
| Size 3 collapsed share | 0 |  fraction | — | Descriptive |
| Size 3 largest angle median | 47.3609 |  degrees | — | Descriptive |
| Size 3 active coefficient share | 0.333333 |  fraction | — | Descriptive |
| Size 4 paired fits | 100 |  splits | — | Descriptive |
| Size 4 median match | 0.579341 [0.308664, 0.830111] | 100 cosine | — | Descriptive |
| Size 4 collapsed share | 0 |  fraction | — | Descriptive |
| Size 4 largest angle median | 81.2397 |  degrees | — | Descriptive |
| Size 4 active coefficient share | 0.25 |  fraction | — | Descriptive |
| Size 5 paired fits | 100 |  splits | — | Descriptive |
| Size 5 median match | 0.495256 [0.261672, 0.82722] | 100 cosine | — | Descriptive |
| Size 5 collapsed share | 0 |  fraction | — | Descriptive |
| Size 5 largest angle median | 83.1112 |  degrees | — | Descriptive |
| Size 5 active coefficient share | 0.2 |  fraction | — | Descriptive |
| Size 6 paired fits | 100 |  splits | — | Descriptive |
| Size 6 median match | 0.545511 [0.295007, 0.785873] | 100 cosine | — | Descriptive |
| Size 6 collapsed share | 0 |  fraction | — | Descriptive |
| Size 6 largest angle median | 87.3463 |  degrees | — | Descriptive |
| Size 6 active coefficient share | 0.166667 |  fraction | — | Descriptive |
| Size 8 paired fits | 100 |  splits | — | Descriptive |
| Size 8 median match | 0.553456 [0.361083, 0.794012] | 100 cosine | — | Descriptive |
| Size 8 collapsed share | 0.015 |  fraction | — | Descriptive |
| Size 8 largest angle median | 87.032 |  degrees | — | Descriptive |
| Size 8 active coefficient share | 0.125 |  fraction | — | Descriptive |
| Size 10 paired fits | 100 |  splits | — | Descriptive |
| Size 10 median match | 0.59322 [0.430052, 0.769151] | 100 cosine | — | Descriptive |
| Size 10 collapsed share | 0.068 |  fraction | — | Descriptive |
| Size 10 largest angle median | 87.4671 |  degrees | — | Descriptive |
| Size 10 active coefficient share | 0.1 |  fraction | — | Descriptive |
| Size 12 paired fits | 100 |  splits | — | Descriptive |
| Size 12 median match | 0.544059 [0.352854, 0.726358] | 100 cosine | — | Descriptive |
| Size 12 collapsed share | 0.171667 |  fraction | — | Descriptive |
| Size 12 largest angle median | 86.2217 |  degrees | — | Descriptive |
| Size 12 active coefficient share | 0.0833333 |  fraction | — | Descriptive |

</details>

**Verdict — description.** Common-field comparison only. These are reported ratings. Agreement without a calibrated null search does not identify a corner or the number of feelings.

**Limit.** Exposed simultaneous reports only. Activity and role are outside this common-field comparison. Similarity alone cannot establish a reproducible corner. Size is model capacity. Collapsed or indistinguishable components supply no count of human feelings.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-PARAGON-centers-0057.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/PARAGON-centers-0057.json)
