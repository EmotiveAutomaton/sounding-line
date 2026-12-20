# W14-OVERLAY-displacement-middle · Does the adverse-minus-reference displacement change when the recent estimate is split on the middle clock?

**Registered prediction.** A common noisy estimate can inflate apparent movement. Splitting the estimate should reduce that source of agreement.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Comparison and exclusions](../../design/stage-15/week14/DISPLACEMENT.md). Game returners with at least four plays. Trials 13 through 29 starting with play four. Each contrast requires both types of decisions within a player.

**Registered quantities.** Freeze early and recent response surfaces by held player. Separate plays two and three for the split products. Use both orders and the matched donor. Adjust products on training players for current and previous offers, practice and policies. Average within-player differences with 2,000 player resamples. [Operator](../../../runners/drive/cards/week14_displacement.py).

Zero adjusted split: 0.00224783 [0.000628845, 0.00379616] (3931 probability product).

<details><summary>All 32 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| People | 4240 |  players | — | Descriptive |
| Decisions | 359227 |  decisions | — | Descriptive |
| Adverse | 129225 |  decisions | — | Descriptive |
| Zero | 88311 |  decisions | — | Descriptive |
| Favourable | 141691 |  decisions | — | Descriptive |
| Zero without a gamble | 24624 |  decisions | — | Descriptive |
| Zero comparison | 3931 |  players | — | Descriptive |
| Zero adverse decision count | 127294 |  decisions | — | Descriptive |
| Zero reference decision count | 87262 |  decisions | — | Descriptive |
| Zero raw shared | 0.00187933 [0.000583739, 0.0032262] | 3931 probability product | — | Descriptive |
| Zero raw split | 0.00222317 [0.000575143, 0.00380992] | 3931 probability product | — | Descriptive |
| Zero raw swapped | 0.00126323 [-0.000101157, 0.00265051] | 3931 probability product | — | Descriptive |
| Zero raw own minus donor | 7.24768e-05 [-0.00141261, 0.00152] | 3931 probability product | — | Descriptive |
| Zero raw split own minus donor | 7.46187e-05 [-0.0013618, 0.00148984] | 3931 probability product | — | Descriptive |
| Zero adjusted shared | 0.00189786 [0.000622074, 0.00318327] | 3931 probability product | — | Descriptive |
| Zero adjusted split | 0.00224783 [0.000628845, 0.00379616] | 3931 probability product | — | Descriptive |
| Zero adjusted swapped | 0.00127629 [-8.65391e-05, 0.00268208] | 3931 probability product | — | Descriptive |
| Zero adjusted own minus donor | 5.55435e-05 [-0.00137343, 0.00151511] | 3931 probability product | — | Descriptive |
| Zero adjusted split own minus donor | 5.58618e-05 [-0.00145953, 0.00153155] | 3931 probability product | — | Descriptive |
| Favourable comparison | 4035 |  players | — | Descriptive |
| Favourable adverse decision count | 128491 |  decisions | — | Descriptive |
| Favourable reference decision count | 140156 |  decisions | — | Descriptive |
| Favourable raw shared | 0.000193103 [-0.000833671, 0.00122243] | 4035 probability product | — | Descriptive |
| Favourable raw split | 0.000395788 [-0.000742972, 0.00157317] | 4035 probability product | — | Descriptive |
| Favourable raw swapped | -0.000151454 [-0.00130479, 0.000932599] | 4035 probability product | — | Descriptive |
| Favourable raw own minus donor | -4.11947e-05 [-0.00113104, 0.00103061] | 4035 probability product | — | Descriptive |
| Favourable raw split own minus donor | -4.22913e-05 [-0.00120265, 0.00105927] | 4035 probability product | — | Descriptive |
| Favourable adjusted shared | 0.000194598 [-0.000825775, 0.00122151] | 4035 probability product | — | Descriptive |
| Favourable adjusted split | 0.000396504 [-0.000828435, 0.00162339] | 4035 probability product | — | Descriptive |
| Favourable adjusted swapped | -0.000148559 [-0.00119172, 0.000987208] | 4035 probability product | — | Descriptive |
| Favourable adjusted own minus donor | -5.05181e-05 [-0.00121593, 0.00109084] | 4035 probability product | — | Descriptive |
| Favourable adjusted split own minus donor | -5.14937e-05 [-0.00113599, 0.00103974] | 4035 probability product | — | Descriptive |

</details>

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** Zero includes safe choices and cancellation. Adverse and favourable opportunities differ. Shared shrinkage, dependence and selection survive splitting. The product is descriptive. No assigned shock, causal or mechanism claim.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-OVERLAY-displacement-middle.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/OVERLAY-displacement-middle.json)
