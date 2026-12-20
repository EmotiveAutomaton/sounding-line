# W14-PARAGON-mixture-0057 · How well does the mixture model predict a new person in a held situation in 0057?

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
| Size 1 gain | 0.00362333 [0.003051, 0.00420948] | 1429 nats per item | — | Descriptive |
| Size 1 episode gain | 0.00421112 |  nats per item | — | Descriptive |
| Size 2 scored | 37997 |  reports | — | Descriptive |
| Size 2 gain | 0.0178843 [0.0158487, 0.0200069] | 1429 nats per item | — | Descriptive |
| Size 2 episode gain | 0.0182028 |  nats per item | — | Descriptive |
| Size 3 scored | 37997 |  reports | — | Descriptive |
| Size 3 gain | 0.0258434 [0.0236256, 0.0281547] | 1429 nats per item | — | Descriptive |
| Size 3 episode gain | 0.0257979 |  nats per item | — | Descriptive |
| Size 4 scored | 37997 |  reports | — | Descriptive |
| Size 4 gain | 0.0256274 [0.0234677, 0.027892] | 1429 nats per item | — | Descriptive |
| Size 4 episode gain | 0.0261942 |  nats per item | — | Descriptive |
| Size 5 scored | 37997 |  reports | — | Descriptive |
| Size 5 gain | 0.0367288 [0.0341008, 0.0395447] | 1429 nats per item | — | Descriptive |
| Size 5 episode gain | 0.0368511 |  nats per item | — | Descriptive |
| Size 6 scored | 37997 |  reports | — | Descriptive |
| Size 6 gain | 0.0444722 [0.0417542, 0.0473416] | 1429 nats per item | — | Descriptive |
| Size 6 episode gain | 0.0453047 |  nats per item | — | Descriptive |
| Size 8 scored | 37997 |  reports | — | Descriptive |
| Size 8 gain | 0.0482579 [0.0456944, 0.0508923] | 1429 nats per item | — | Descriptive |
| Size 8 episode gain | 0.048678 |  nats per item | — | Descriptive |
| Size 10 scored | 37997 |  reports | — | Descriptive |
| Size 10 gain | 0.0476451 [0.0452382, 0.0500813] | 1429 nats per item | — | Descriptive |
| Size 10 episode gain | 0.0483056 |  nats per item | — | Descriptive |
| Size 12 scored | 37997 |  reports | — | Descriptive |
| Size 12 gain | 0.0471374 [0.0447537, 0.0495967] | 1429 nats per item | — | Descriptive |
| Size 12 episode gain | 0.0476023 |  nats per item | — | Descriptive |
| Size 1 paired fits | 100 |  splits | — | Descriptive |
| Size 1 median match | 0 [0, 0] | 100 cosine | — | Descriptive |
| Size 1 collapsed share | 1 |  fraction | — | Descriptive |
| Size 1 largest angle median | 90 |  degrees | — | Descriptive |
| Size 1 active coefficient share | 1 |  fraction | — | Descriptive |
| Size 2 paired fits | 100 |  splits | — | Descriptive |
| Size 2 median match | 0.892525 [0.743978, 0.988821] | 100 cosine | — | Descriptive |
| Size 2 collapsed share | 0 |  fraction | — | Descriptive |
| Size 2 largest angle median | 26.8077 |  degrees | — | Descriptive |
| Size 2 active coefficient share | 0.995625 |  fraction | — | Descriptive |
| Size 3 paired fits | 100 |  splits | — | Descriptive |
| Size 3 median match | 0.955842 [0.555994, 0.984627] | 100 cosine | — | Descriptive |
| Size 3 collapsed share | 0 |  fraction | — | Descriptive |
| Size 3 largest angle median | 22.3142 |  degrees | — | Descriptive |
| Size 3 active coefficient share | 0.994687 |  fraction | — | Descriptive |
| Size 4 paired fits | 100 |  splits | — | Descriptive |
| Size 4 median match | 0.699039 [0.515077, 0.977465] | 100 cosine | — | Descriptive |
| Size 4 collapsed share | 0 |  fraction | — | Descriptive |
| Size 4 largest angle median | 52.5994 |  degrees | — | Descriptive |
| Size 4 active coefficient share | 0.982539 |  fraction | — | Descriptive |
| Size 5 paired fits | 100 |  splits | — | Descriptive |
| Size 5 median match | 0.860646 [0.325885, 0.971663] | 100 cosine | — | Descriptive |
| Size 5 collapsed share | 0 |  fraction | — | Descriptive |
| Size 5 largest angle median | 60.8866 |  degrees | — | Descriptive |
| Size 5 active coefficient share | 0.981313 |  fraction | — | Descriptive |
| Size 6 paired fits | 100 |  splits | — | Descriptive |
| Size 6 median match | 0.78922 [0.550683, 0.959413] | 100 cosine | — | Descriptive |
| Size 6 collapsed share | 0 |  fraction | — | Descriptive |
| Size 6 largest angle median | 67.6707 |  degrees | — | Descriptive |
| Size 6 active coefficient share | 0.985313 |  fraction | — | Descriptive |
| Size 8 paired fits | 100 |  splits | — | Descriptive |
| Size 8 median match | 0.859346 [0.605312, 0.959902] | 100 cosine | — | Descriptive |
| Size 8 collapsed share | 0 |  fraction | — | Descriptive |
| Size 8 largest angle median | 60.0347 |  degrees | — | Descriptive |
| Size 8 active coefficient share | 0.991621 |  fraction | — | Descriptive |
| Size 10 paired fits | 100 |  splits | — | Descriptive |
| Size 10 median match | 0.884215 [0.604205, 0.969427] | 100 cosine | — | Descriptive |
| Size 10 collapsed share | 0 |  fraction | — | Descriptive |
| Size 10 largest angle median | 57.9916 |  degrees | — | Descriptive |
| Size 10 active coefficient share | 0.996375 |  fraction | — | Descriptive |
| Size 12 paired fits | 100 |  splits | — | Descriptive |
| Size 12 median match | 0.892405 [0.614784, 0.9686] | 100 cosine | — | Descriptive |
| Size 12 collapsed share | 0 |  fraction | — | Descriptive |
| Size 12 largest angle median | 54.7342 |  degrees | — | Descriptive |
| Size 12 active coefficient share | 0.997773 |  fraction | — | Descriptive |

</details>

**Verdict — description.** Common-field comparison only. These are reported ratings. Agreement without a calibrated null search does not identify a corner or the number of feelings.

**Limit.** Exposed simultaneous reports only. Activity and role are outside this common-field comparison. Similarity alone cannot establish a reproducible corner. Size is model capacity. Collapsed or indistinguishable components supply no count of human feelings.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-PARAGON-mixture-0057.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/PARAGON-mixture-0057.json)
