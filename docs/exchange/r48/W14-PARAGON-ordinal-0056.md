# W14-PARAGON-ordinal-0056 · How well does the ordinal model predict a new person in a held situation in 0056?

**Registered prediction.** A training-only map may improve held log probability by more than .005 nats per item over the marginal on new people in new situations.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Reserve comparisons](../../design/stage-15/week14/RESERVE.md). OpenESM 0057 and 0056, provider Wave 1 codebooks and item releases. Diary 0056, five shared predictors and twelve simultaneous ordinal items on complete forms from people with six or more interactions.

**Registered quantities.** Hold out each of five groups of people crossed with each of five groups of binary midpoint contexts. Compare frozen probabilities with the training marginal. Average over items, forms and then contributors. Gain intervals resample people 2,000 times. Match all-low-centered grid contributions across 100 independent person splits. Cosine ranges cover the middle 95% of splits. [Operator](../../../runners/drive/cards/week14_geometry.py). Size indexes the number of components. The ordinal arm uses a reduced-rank map. The other arms use hard centers, convex archetypes, sparse nonnegative factors or soft centers as named in the title.

Contributors: 296 ( people).

<details><summary>All 85 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Contributors | 296 |  people | — | Descriptive |
| Complete forms | 17969 |  reports | — | Descriptive |
| Excluded forms | 65 |  reports | — | Descriptive |
| Empty intersections | 0 |  folds | — | Descriptive |
| Direct scored | 17969 |  reports | — | Descriptive |
| Direct gain | 0.0380081 [0.0336525, 0.0421015] | 296 nats per item | — | Descriptive |
| Direct episode gain | 0.0383933 |  nats per item | — | Descriptive |
| Quadratic 1 scored | 17969 |  reports | — | Descriptive |
| Quadratic 1 gain | -0.00755724 [-0.00993045, -0.00549595] | 296 nats per item | — | Descriptive |
| Quadratic 1 episode gain | -0.00836659 |  nats per item | — | Descriptive |
| Quadratic 2 scored | 17969 |  reports | — | Descriptive |
| Quadratic 2 gain | -0.0376394 [-0.0500913, -0.0252212] | 296 nats per item | — | Descriptive |
| Quadratic 2 episode gain | -0.0376361 |  nats per item | — | Descriptive |
| Size 1 scored | 17969 |  reports | — | Descriptive |
| Size 1 gain | 0.00232029 [0.00116113, 0.00350536] | 296 nats per item | — | Descriptive |
| Size 1 episode gain | 0.00254895 |  nats per item | — | Descriptive |
| Size 2 scored | 17969 |  reports | — | Descriptive |
| Size 2 gain | 0.0360618 [0.0325753, 0.0396009] | 296 nats per item | — | Descriptive |
| Size 2 episode gain | 0.0365841 |  nats per item | — | Descriptive |
| Size 3 scored | 17969 |  reports | — | Descriptive |
| Size 3 gain | 0.0392909 [0.0355672, 0.0427263] | 296 nats per item | — | Descriptive |
| Size 3 episode gain | 0.0396588 |  nats per item | — | Descriptive |
| Size 4 scored | 17969 |  reports | — | Descriptive |
| Size 4 gain | 0.0388986 [0.035173, 0.0428601] | 296 nats per item | — | Descriptive |
| Size 4 episode gain | 0.0395186 |  nats per item | — | Descriptive |
| Size 5 scored | 17969 |  reports | — | Descriptive |
| Size 5 gain | 0.0373197 [0.032981, 0.0416374] | 296 nats per item | — | Descriptive |
| Size 5 episode gain | 0.037589 |  nats per item | — | Descriptive |
| Size 6 scored | 17969 |  reports | — | Descriptive |
| Size 6 gain | 0.035756 [0.0312899, 0.0400321] | 296 nats per item | — | Descriptive |
| Size 6 episode gain | 0.0361894 |  nats per item | — | Descriptive |
| Size 8 scored | 17969 |  reports | — | Descriptive |
| Size 8 gain | 0.0365142 [0.031782, 0.0406897] | 296 nats per item | — | Descriptive |
| Size 8 episode gain | 0.0365888 |  nats per item | — | Descriptive |
| Size 10 scored | 17969 |  reports | — | Descriptive |
| Size 10 gain | 0.0379486 [0.0335157, 0.0424611] | 296 nats per item | — | Descriptive |
| Size 10 episode gain | 0.038129 |  nats per item | — | Descriptive |
| Size 12 scored | 17969 |  reports | — | Descriptive |
| Size 12 gain | 0.0379576 [0.0336029, 0.0420534] | 296 nats per item | — | Descriptive |
| Size 12 episode gain | 0.0380107 |  nats per item | — | Descriptive |
| Size 1 paired fits | 100 |  splits | — | Descriptive |
| Size 1 median match | 0.939625 [0.781092, 0.972523] | 100 cosine | — | Descriptive |
| Size 1 collapsed share | 0 |  fraction | — | Descriptive |
| Size 1 largest angle median | 20.0111 |  degrees | — | Descriptive |
| Size 1 active coefficient share | 0.999531 |  fraction | — | Descriptive |
| Size 2 paired fits | 100 |  splits | — | Descriptive |
| Size 2 median match | 0.927018 [0.787041, 0.957328] | 100 cosine | — | Descriptive |
| Size 2 collapsed share | 0 |  fraction | — | Descriptive |
| Size 2 largest angle median | 24.3843 |  degrees | — | Descriptive |
| Size 2 active coefficient share | 0.999375 |  fraction | — | Descriptive |
| Size 3 paired fits | 100 |  splits | — | Descriptive |
| Size 3 median match | 0.907993 [0.768107, 0.951393] | 100 cosine | — | Descriptive |
| Size 3 collapsed share | 0 |  fraction | — | Descriptive |
| Size 3 largest angle median | 65.5728 |  degrees | — | Descriptive |
| Size 3 active coefficient share | 0.998229 |  fraction | — | Descriptive |
| Size 4 paired fits | 100 |  splits | — | Descriptive |
| Size 4 median match | 0.674967 [0.501746, 0.802561] | 100 cosine | — | Descriptive |
| Size 4 collapsed share | 0 |  fraction | — | Descriptive |
| Size 4 largest angle median | 87.2837 |  degrees | — | Descriptive |
| Size 4 active coefficient share | 0.997344 |  fraction | — | Descriptive |
| Size 5 paired fits | 100 |  splits | — | Descriptive |
| Size 5 median match | 0.454889 [0.25527, 0.668403] | 100 cosine | — | Descriptive |
| Size 5 collapsed share | 0 |  fraction | — | Descriptive |
| Size 5 largest angle median | 82.8628 |  degrees | — | Descriptive |
| Size 5 active coefficient share | 0.996719 |  fraction | — | Descriptive |
| Size 6 paired fits | 100 |  splits | — | Descriptive |
| Size 6 median match | 0.410086 [0.212061, 0.617931] | 100 cosine | — | Descriptive |
| Size 6 collapsed share | 0 |  fraction | — | Descriptive |
| Size 6 largest angle median | 86.7091 |  degrees | — | Descriptive |
| Size 6 active coefficient share | 0.994479 |  fraction | — | Descriptive |
| Size 8 paired fits | 100 |  splits | — | Descriptive |
| Size 8 median match | 0.29056 [0.172048, 0.473914] | 100 cosine | — | Descriptive |
| Size 8 collapsed share | 0 |  fraction | — | Descriptive |
| Size 8 largest angle median | 88.8237 |  degrees | — | Descriptive |
| Size 8 active coefficient share | 0.983789 |  fraction | — | Descriptive |
| Size 10 paired fits | 100 |  splits | — | Descriptive |
| Size 10 median match | 0.1922 [0.122881, 0.331992] | 100 cosine | — | Descriptive |
| Size 10 collapsed share | 0 |  fraction | — | Descriptive |
| Size 10 largest angle median | 89.3629 |  degrees | — | Descriptive |
| Size 10 active coefficient share | 0.967141 |  fraction | — | Descriptive |
| Size 12 paired fits | 100 |  splits | — | Descriptive |
| Size 12 median match | 0.150249 [0.0951201, 0.264298] | 100 cosine | — | Descriptive |
| Size 12 collapsed share | 0 |  fraction | — | Descriptive |
| Size 12 largest angle median | 89.4696 |  degrees | — | Descriptive |
| Size 12 active coefficient share | 0.944388 |  fraction | — | Descriptive |

</details>

**Verdict — description.** Common-field comparison only. These are reported ratings. Agreement without a calibrated null search does not identify a corner or the number of feelings.

**Limit.** Exposed simultaneous reports only. Activity and role are outside this common-field comparison. Similarity alone cannot establish a reproducible corner. Size is model capacity. Collapsed or indistinguishable components supply no count of human feelings.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-PARAGON-ordinal-0056.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/PARAGON-ordinal-0056.json)
