# W14-PARAGON-simplex-0057 · How well does the simplex model predict a new person in a held situation in 0057?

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
| Size 1 gain | -0.0350125 [-0.0388371, -0.0310677] | 1429 nats per item | — | Descriptive |
| Size 1 episode gain | -0.0368376 |  nats per item | — | Descriptive |
| Size 2 scored | 37997 |  reports | — | Descriptive |
| Size 2 gain | -0.0327416 [-0.0352538, -0.0301321] | 1429 nats per item | — | Descriptive |
| Size 2 episode gain | -0.0344685 |  nats per item | — | Descriptive |
| Size 3 scored | 37997 |  reports | — | Descriptive |
| Size 3 gain | -0.0125891 [-0.0146097, -0.0106472] | 1429 nats per item | — | Descriptive |
| Size 3 episode gain | -0.0136965 |  nats per item | — | Descriptive |
| Size 4 scored | 37997 |  reports | — | Descriptive |
| Size 4 gain | -0.0257502 [-0.0284494, -0.0230767] | 1429 nats per item | — | Descriptive |
| Size 4 episode gain | -0.0273528 |  nats per item | — | Descriptive |
| Size 5 scored | 37997 |  reports | — | Descriptive |
| Size 5 gain | -0.0391456 [-0.0421405, -0.036206] | 1429 nats per item | — | Descriptive |
| Size 5 episode gain | -0.0418058 |  nats per item | — | Descriptive |
| Size 6 scored | 37997 |  reports | — | Descriptive |
| Size 6 gain | -0.00799155 [-0.0103758, -0.00549057] | 1429 nats per item | — | Descriptive |
| Size 6 episode gain | -0.00891731 |  nats per item | — | Descriptive |
| Size 8 scored | 37997 |  reports | — | Descriptive |
| Size 8 gain | -0.00704503 [-0.00936117, -0.00459475] | 1429 nats per item | — | Descriptive |
| Size 8 episode gain | -0.00842861 |  nats per item | — | Descriptive |
| Size 10 scored | 37997 |  reports | — | Descriptive |
| Size 10 gain | -0.0149039 [-0.0177434, -0.0119184] | 1429 nats per item | — | Descriptive |
| Size 10 episode gain | -0.0167102 |  nats per item | — | Descriptive |
| Size 12 scored | 37997 |  reports | — | Descriptive |
| Size 12 gain | -0.0101001 [-0.0122835, -0.00783544] | 1429 nats per item | — | Descriptive |
| Size 12 episode gain | -0.01166 |  nats per item | — | Descriptive |
| Size 1 paired fits | 100 |  splits | — | Descriptive |
| Size 1 median match | 0 [0, 0] | 100 cosine | — | Descriptive |
| Size 1 collapsed share | 1 |  fraction | — | Descriptive |
| Size 1 largest angle median | 90 |  degrees | — | Descriptive |
| Size 1 active coefficient share | 1 |  fraction | — | Descriptive |
| Size 2 paired fits | 100 |  splits | — | Descriptive |
| Size 2 median match | 0.0344671 [-0.314802, 0.46065] | 100 cosine | — | Descriptive |
| Size 2 collapsed share | 0 |  fraction | — | Descriptive |
| Size 2 largest angle median | 83.6302 |  degrees | — | Descriptive |
| Size 2 active coefficient share | 1 |  fraction | — | Descriptive |
| Size 3 paired fits | 100 |  splits | — | Descriptive |
| Size 3 median match | 0.0714778 [-0.112616, 0.438322] | 100 cosine | — | Descriptive |
| Size 3 collapsed share | 0 |  fraction | — | Descriptive |
| Size 3 largest angle median | 88.1437 |  degrees | — | Descriptive |
| Size 3 active coefficient share | 1 |  fraction | — | Descriptive |
| Size 4 paired fits | 100 |  splits | — | Descriptive |
| Size 4 median match | 0.145821 [-0.0498685, 0.385258] | 100 cosine | — | Descriptive |
| Size 4 collapsed share | 0 |  fraction | — | Descriptive |
| Size 4 largest angle median | 88.2128 |  degrees | — | Descriptive |
| Size 4 active coefficient share | 1 |  fraction | — | Descriptive |
| Size 5 paired fits | 100 |  splits | — | Descriptive |
| Size 5 median match | 0.171028 [-0.0581586, 0.436636] | 100 cosine | — | Descriptive |
| Size 5 collapsed share | 0 |  fraction | — | Descriptive |
| Size 5 largest angle median | 88.6291 |  degrees | — | Descriptive |
| Size 5 active coefficient share | 1 |  fraction | — | Descriptive |
| Size 6 paired fits | 100 |  splits | — | Descriptive |
| Size 6 median match | 0.204829 [0.0588661, 0.413272] | 100 cosine | — | Descriptive |
| Size 6 collapsed share | 0 |  fraction | — | Descriptive |
| Size 6 largest angle median | 88.3456 |  degrees | — | Descriptive |
| Size 6 active coefficient share | 0.999974 |  fraction | — | Descriptive |
| Size 8 paired fits | 100 |  splits | — | Descriptive |
| Size 8 median match | 0.227737 [0.0938384, 0.424528] | 100 cosine | — | Descriptive |
| Size 8 collapsed share | 0 |  fraction | — | Descriptive |
| Size 8 largest angle median | 88.6577 |  degrees | — | Descriptive |
| Size 8 active coefficient share | 0.99998 |  fraction | — | Descriptive |
| Size 10 paired fits | 100 |  splits | — | Descriptive |
| Size 10 median match | 0.26994 [0.141669, 0.42477] | 100 cosine | — | Descriptive |
| Size 10 collapsed share | 0 |  fraction | — | Descriptive |
| Size 10 largest angle median | 88.8125 |  degrees | — | Descriptive |
| Size 10 active coefficient share | 0.999984 |  fraction | — | Descriptive |
| Size 12 paired fits | 100 |  splits | — | Descriptive |
| Size 12 median match | 0.300043 [0.181021, 0.461839] | 100 cosine | — | Descriptive |
| Size 12 collapsed share | 0 |  fraction | — | Descriptive |
| Size 12 largest angle median | 88.7066 |  degrees | — | Descriptive |
| Size 12 active coefficient share | 1 |  fraction | — | Descriptive |

</details>

**Verdict — description.** Common-field comparison only. These are reported ratings. Agreement without a calibrated null search does not identify a corner or the number of feelings.

**Limit.** Exposed simultaneous reports only. Activity and role are outside this common-field comparison. Similarity alone cannot establish a reproducible corner. Size is model capacity. Collapsed or indistinguishable components supply no count of human feelings.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-PARAGON-simplex-0057.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/PARAGON-simplex-0057.json)
