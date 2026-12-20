# W14-PARAGON-ordinal-0057 · How well does the ordinal model predict a new person in a held situation in 0057?

**Registered prediction.** A training-only map may improve held log probability by more than .005 nats per item over the marginal on new people in new situations.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Reserve comparisons](../../design/stage-15/week14/RESERVE.md). OpenESM 0057 and 0056, provider Wave 1 codebooks and item releases. Diary 0057, five shared predictors and twelve simultaneous ordinal items on complete forms from people with six or more interactions.

**Registered quantities.** Hold out each of five groups of people crossed with each of five groups of binary midpoint contexts. Compare frozen probabilities with the training marginal. Average over items, forms and then contributors. Gain intervals resample people 2,000 times. Match all-low-centered grid contributions across 100 independent person splits. Cosine ranges cover the middle 95% of splits. [Operator](../../../runners/drive/cards/week14_geometry.py). Size indexes the number of components. The ordinal arm uses a reduced-rank map. The other arms use hard centers, convex archetypes, sparse nonnegative factors or soft centers as named in the title.

Contributors: 1429 ( people).

<details><summary>All 85 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Contributors | 1429 |  people | — | Descriptive |
| Complete forms | 37997 |  reports | — | Descriptive |
| Excluded forms | 1876 |  reports | — | Descriptive |
| Empty intersections | 0 |  folds | — | Descriptive |
| Direct scored | 37997 |  reports | — | Descriptive |
| Direct gain | 0.0180648 [0.0109355, 0.025186] | 1429 nats per item | — | Descriptive |
| Direct episode gain | 0.0229262 |  nats per item | — | Descriptive |
| Quadratic 1 scored | 37997 |  reports | — | Descriptive |
| Quadratic 1 gain | -0.0180918 [-0.0230867, -0.0126836] | 1429 nats per item | — | Descriptive |
| Quadratic 1 episode gain | -0.01476 |  nats per item | — | Descriptive |
| Quadratic 2 scored | 37997 |  reports | — | Descriptive |
| Quadratic 2 gain | 0.0477286 [0.0431895, 0.0522976] | 1429 nats per item | — | Descriptive |
| Quadratic 2 episode gain | 0.0490338 |  nats per item | — | Descriptive |
| Size 1 scored | 37997 |  reports | — | Descriptive |
| Size 1 gain | 0.0282843 [0.0255638, 0.0312266] | 1429 nats per item | — | Descriptive |
| Size 1 episode gain | 0.0294131 |  nats per item | — | Descriptive |
| Size 2 scored | 37997 |  reports | — | Descriptive |
| Size 2 gain | 0.0548839 [0.0508218, 0.0588964] | 1429 nats per item | — | Descriptive |
| Size 2 episode gain | 0.0572874 |  nats per item | — | Descriptive |
| Size 3 scored | 37997 |  reports | — | Descriptive |
| Size 3 gain | 0.0583472 [0.0546466, 0.0622958] | 1429 nats per item | — | Descriptive |
| Size 3 episode gain | 0.0602637 |  nats per item | — | Descriptive |
| Size 4 scored | 37997 |  reports | — | Descriptive |
| Size 4 gain | 0.0488382 [0.0436067, 0.0540524] | 1429 nats per item | — | Descriptive |
| Size 4 episode gain | 0.051344 |  nats per item | — | Descriptive |
| Size 5 scored | 37997 |  reports | — | Descriptive |
| Size 5 gain | 0.0442628 [0.0386314, 0.0497405] | 1429 nats per item | — | Descriptive |
| Size 5 episode gain | 0.047631 |  nats per item | — | Descriptive |
| Size 6 scored | 37997 |  reports | — | Descriptive |
| Size 6 gain | 0.043972 [0.0383482, 0.0494485] | 1429 nats per item | — | Descriptive |
| Size 6 episode gain | 0.0480869 |  nats per item | — | Descriptive |
| Size 8 scored | 37997 |  reports | — | Descriptive |
| Size 8 gain | 0.0396902 [0.0340871, 0.0451891] | 1429 nats per item | — | Descriptive |
| Size 8 episode gain | 0.0436894 |  nats per item | — | Descriptive |
| Size 10 scored | 37997 |  reports | — | Descriptive |
| Size 10 gain | 0.0291803 [0.0226357, 0.0354531] | 1429 nats per item | — | Descriptive |
| Size 10 episode gain | 0.034039 |  nats per item | — | Descriptive |
| Size 12 scored | 37997 |  reports | — | Descriptive |
| Size 12 gain | 0.0218779 [0.0149197, 0.0286458] | 1429 nats per item | — | Descriptive |
| Size 12 episode gain | 0.0267554 |  nats per item | — | Descriptive |
| Size 1 paired fits | 100 |  splits | — | Descriptive |
| Size 1 median match | 0.956501 [0.846354, 0.986175] | 100 cosine | — | Descriptive |
| Size 1 collapsed share | 0 |  fraction | — | Descriptive |
| Size 1 largest angle median | 16.9615 |  degrees | — | Descriptive |
| Size 1 active coefficient share | 0.999844 |  fraction | — | Descriptive |
| Size 2 paired fits | 100 |  splits | — | Descriptive |
| Size 2 median match | 0.954366 [0.864982, 0.983633] | 100 cosine | — | Descriptive |
| Size 2 collapsed share | 0 |  fraction | — | Descriptive |
| Size 2 largest angle median | 18.9942 |  degrees | — | Descriptive |
| Size 2 active coefficient share | 0.999844 |  fraction | — | Descriptive |
| Size 3 paired fits | 100 |  splits | — | Descriptive |
| Size 3 median match | 0.945841 [0.844928, 0.981945] | 100 cosine | — | Descriptive |
| Size 3 collapsed share | 0 |  fraction | — | Descriptive |
| Size 3 largest angle median | 48.89 |  degrees | — | Descriptive |
| Size 3 active coefficient share | 0.999687 |  fraction | — | Descriptive |
| Size 4 paired fits | 100 |  splits | — | Descriptive |
| Size 4 median match | 0.810026 [0.574035, 0.931583] | 100 cosine | — | Descriptive |
| Size 4 collapsed share | 0 |  fraction | — | Descriptive |
| Size 4 largest angle median | 73.1303 |  degrees | — | Descriptive |
| Size 4 active coefficient share | 0.99957 |  fraction | — | Descriptive |
| Size 5 paired fits | 100 |  splits | — | Descriptive |
| Size 5 median match | 0.657179 [0.347054, 0.898752] | 100 cosine | — | Descriptive |
| Size 5 collapsed share | 0 |  fraction | — | Descriptive |
| Size 5 largest angle median | 80.3287 |  degrees | — | Descriptive |
| Size 5 active coefficient share | 0.999219 |  fraction | — | Descriptive |
| Size 6 paired fits | 100 |  splits | — | Descriptive |
| Size 6 median match | 0.570009 [0.311069, 0.807023] | 100 cosine | — | Descriptive |
| Size 6 collapsed share | 0 |  fraction | — | Descriptive |
| Size 6 largest angle median | 84.7706 |  degrees | — | Descriptive |
| Size 6 active coefficient share | 0.998932 |  fraction | — | Descriptive |
| Size 8 paired fits | 100 |  splits | — | Descriptive |
| Size 8 median match | 0.437055 [0.235156, 0.659657] | 100 cosine | — | Descriptive |
| Size 8 collapsed share | 0 |  fraction | — | Descriptive |
| Size 8 largest angle median | 88.0333 |  degrees | — | Descriptive |
| Size 8 active coefficient share | 0.998008 |  fraction | — | Descriptive |
| Size 10 paired fits | 100 |  splits | — | Descriptive |
| Size 10 median match | 0.314721 [0.181203, 0.490642] | 100 cosine | — | Descriptive |
| Size 10 collapsed share | 0 |  fraction | — | Descriptive |
| Size 10 largest angle median | 89.0883 |  degrees | — | Descriptive |
| Size 10 active coefficient share | 0.995969 |  fraction | — | Descriptive |
| Size 12 paired fits | 100 |  splits | — | Descriptive |
| Size 12 median match | 0.225657 [0.138252, 0.342899] | 100 cosine | — | Descriptive |
| Size 12 collapsed share | 0 |  fraction | — | Descriptive |
| Size 12 largest angle median | 89.3641 |  degrees | — | Descriptive |
| Size 12 active coefficient share | 0.993112 |  fraction | — | Descriptive |

</details>

**Verdict — description.** Common-field comparison only. These are reported ratings. Agreement without a calibrated null search does not identify a corner or the number of feelings.

**Limit.** Exposed simultaneous reports only. Activity and role are outside this common-field comparison. Similarity alone cannot establish a reproducible corner. Size is model capacity. Collapsed or indistinguishable components supply no count of human feelings.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-PARAGON-ordinal-0057.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/PARAGON-ordinal-0057.json)
