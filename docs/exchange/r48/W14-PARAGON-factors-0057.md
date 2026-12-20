# W14-PARAGON-factors-0057 · How well does the factors model predict a new person in a held situation in 0057?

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
| Size 1 gain | 0.00533267 [0.00263629, 0.008526] | 1429 nats per item | — | Descriptive |
| Size 1 episode gain | 0.0062638 |  nats per item | — | Descriptive |
| Size 2 scored | 37997 |  reports | — | Descriptive |
| Size 2 gain | -0.0177291 [-0.0238985, -0.0119735] | 1429 nats per item | — | Descriptive |
| Size 2 episode gain | -0.014212 |  nats per item | — | Descriptive |
| Size 3 scored | 37997 |  reports | — | Descriptive |
| Size 3 gain | -0.0246035 [-0.0336135, -0.0162453] | 1429 nats per item | — | Descriptive |
| Size 3 episode gain | -0.0173144 |  nats per item | — | Descriptive |
| Size 4 scored | 37997 |  reports | — | Descriptive |
| Size 4 gain | -0.010051 [-0.0186935, -0.0014048] | 1429 nats per item | — | Descriptive |
| Size 4 episode gain | -0.00463475 |  nats per item | — | Descriptive |
| Size 5 scored | 37997 |  reports | — | Descriptive |
| Size 5 gain | -0.036947 [-0.0472067, -0.0267125] | 1429 nats per item | — | Descriptive |
| Size 5 episode gain | -0.0290739 |  nats per item | — | Descriptive |
| Size 6 scored | 37997 |  reports | — | Descriptive |
| Size 6 gain | -0.00735497 [-0.0167599, 0.00133711] | 1429 nats per item | — | Descriptive |
| Size 6 episode gain | -0.00217438 |  nats per item | — | Descriptive |
| Size 8 scored | 37997 |  reports | — | Descriptive |
| Size 8 gain | 0.00586496 [-0.00103283, 0.0132256] | 1429 nats per item | — | Descriptive |
| Size 8 episode gain | 0.010682 |  nats per item | — | Descriptive |
| Size 10 scored | 37997 |  reports | — | Descriptive |
| Size 10 gain | 0.027502 [0.0223854, 0.03235] | 1429 nats per item | — | Descriptive |
| Size 10 episode gain | 0.0319557 |  nats per item | — | Descriptive |
| Size 12 scored | 37997 |  reports | — | Descriptive |
| Size 12 gain | 0.0185436 [0.0115138, 0.0250722] | 1429 nats per item | — | Descriptive |
| Size 12 episode gain | 0.0224872 |  nats per item | — | Descriptive |
| Size 1 paired fits | 100 |  splits | — | Descriptive |
| Size 1 median match | 0.983213 [0.918693, 0.99597] | 100 cosine | — | Descriptive |
| Size 1 collapsed share | 0 |  fraction | — | Descriptive |
| Size 1 largest angle median | 10.5133 |  degrees | — | Descriptive |
| Size 1 active coefficient share | 1 |  fraction | — | Descriptive |
| Size 2 paired fits | 100 |  splits | — | Descriptive |
| Size 2 median match | 0.49283 [0.12563, 0.882425] | 100 cosine | — | Descriptive |
| Size 2 collapsed share | 0 |  fraction | — | Descriptive |
| Size 2 largest angle median | 65.8042 |  degrees | — | Descriptive |
| Size 2 active coefficient share | 0.996328 |  fraction | — | Descriptive |
| Size 3 paired fits | 100 |  splits | — | Descriptive |
| Size 3 median match | 0.635392 [0.210724, 0.867303] | 100 cosine | — | Descriptive |
| Size 3 collapsed share | 0 |  fraction | — | Descriptive |
| Size 3 largest angle median | 74.8044 |  degrees | — | Descriptive |
| Size 3 active coefficient share | 0.990677 |  fraction | — | Descriptive |
| Size 4 paired fits | 100 |  splits | — | Descriptive |
| Size 4 median match | 0.617015 [0.340752, 0.823117] | 100 cosine | — | Descriptive |
| Size 4 collapsed share | 0 |  fraction | — | Descriptive |
| Size 4 largest angle median | 79.7385 |  degrees | — | Descriptive |
| Size 4 active coefficient share | 0.989648 |  fraction | — | Descriptive |
| Size 5 paired fits | 100 |  splits | — | Descriptive |
| Size 5 median match | 0.625734 [0.402723, 0.83902] | 100 cosine | — | Descriptive |
| Size 5 collapsed share | 0 |  fraction | — | Descriptive |
| Size 5 largest angle median | 81.8921 |  degrees | — | Descriptive |
| Size 5 active coefficient share | 0.989781 |  fraction | — | Descriptive |
| Size 6 paired fits | 100 |  splits | — | Descriptive |
| Size 6 median match | 0.643759 [0.426236, 0.799319] | 100 cosine | — | Descriptive |
| Size 6 collapsed share | 0 |  fraction | — | Descriptive |
| Size 6 largest angle median | 83.9539 |  degrees | — | Descriptive |
| Size 6 active coefficient share | 0.986979 |  fraction | — | Descriptive |
| Size 8 paired fits | 100 |  splits | — | Descriptive |
| Size 8 median match | 0.651512 [0.477402, 0.804885] | 100 cosine | — | Descriptive |
| Size 8 collapsed share | 0 |  fraction | — | Descriptive |
| Size 8 largest angle median | 84.7555 |  degrees | — | Descriptive |
| Size 8 active coefficient share | 0.986465 |  fraction | — | Descriptive |
| Size 10 paired fits | 100 |  splits | — | Descriptive |
| Size 10 median match | 0.683259 [0.48488, 0.802058] | 100 cosine | — | Descriptive |
| Size 10 collapsed share | 0 |  fraction | — | Descriptive |
| Size 10 largest angle median | 84.6602 |  degrees | — | Descriptive |
| Size 10 active coefficient share | 0.987047 |  fraction | — | Descriptive |
| Size 12 paired fits | 100 |  splits | — | Descriptive |
| Size 12 median match | 0.682945 [0.537254, 0.79631] | 100 cosine | — | Descriptive |
| Size 12 collapsed share | 0 |  fraction | — | Descriptive |
| Size 12 largest angle median | 85.8472 |  degrees | — | Descriptive |
| Size 12 active coefficient share | 0.986393 |  fraction | — | Descriptive |

</details>

**Verdict — description.** Common-field comparison only. These are reported ratings. Agreement without a calibrated null search does not identify a corner or the number of feelings.

**Limit.** Exposed simultaneous reports only. Activity and role are outside this common-field comparison. Similarity alone cannot establish a reproducible corner. Size is model capacity. Collapsed or indistinguishable components supply no count of human feelings.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-PARAGON-factors-0057.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/PARAGON-factors-0057.json)
