# W14-OVERLAY-displacement-short · Does the adverse-minus-reference displacement change when the recent estimate is split on the short clock?

**Registered prediction.** A common noisy estimate can inflate apparent movement. Splitting the estimate should reduce that source of agreement.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Comparison and exclusions](../../design/stage-15/week14/DISPLACEMENT.md). Game returners with at least four plays. Trials 13 through 29 starting with play four. Each contrast requires both types of decisions within a player.

**Registered quantities.** Freeze early and recent response surfaces by held player. Separate plays two and three for the split products. Use both orders and the matched donor. Adjust products on training players for current and previous offers, practice and policies. Average within-player differences with 2,000 player resamples. [Operator](../../../runners/drive/cards/week14_displacement.py).

Zero adjusted split: 0.00125724 [-9.25178e-05, 0.00255578] (4164 probability product).

<details><summary>All 32 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| People | 4240 |  players | — | Descriptive |
| Decisions | 359227 |  decisions | — | Descriptive |
| Adverse | 99599 |  decisions | — | Descriptive |
| Zero | 153296 |  decisions | — | Descriptive |
| Favourable | 106332 |  decisions | — | Descriptive |
| Zero without a gamble | 88748 |  decisions | — | Descriptive |
| Zero comparison | 4164 |  players | — | Descriptive |
| Zero adverse decision count | 99593 |  decisions | — | Descriptive |
| Zero reference decision count | 152313 |  decisions | — | Descriptive |
| Zero raw shared | 0.00109217 [-1.59213e-05, 0.00218049] | 4164 probability product | — | Descriptive |
| Zero raw split | 0.0012411 [-0.000141958, 0.0025377] | 4164 probability product | — | Descriptive |
| Zero raw swapped | 0.000835971 [-0.000295887, 0.00198247] | 4164 probability product | — | Descriptive |
| Zero raw own minus donor | -0.000123292 [-0.00129614, 0.00105952] | 4164 probability product | — | Descriptive |
| Zero raw split own minus donor | -8.67268e-05 [-0.00128056, 0.00109499] | 4164 probability product | — | Descriptive |
| Zero adjusted shared | 0.00109423 [7.05683e-05, 0.00219838] | 4164 probability product | — | Descriptive |
| Zero adjusted split | 0.00125724 [-9.25178e-05, 0.00255578] | 4164 probability product | — | Descriptive |
| Zero adjusted swapped | 0.00084299 [-0.000286908, 0.00199085] | 4164 probability product | — | Descriptive |
| Zero adjusted own minus donor | -0.00012566 [-0.00135044, 0.0010905] | 4164 probability product | — | Descriptive |
| Zero adjusted split own minus donor | -8.85569e-05 [-0.00127504, 0.00110189] | 4164 probability product | — | Descriptive |
| Favourable comparison | 4132 |  players | — | Descriptive |
| Favourable adverse decision count | 99404 |  decisions | — | Descriptive |
| Favourable reference decision count | 106040 |  decisions | — | Descriptive |
| Favourable raw shared | 0.000118273 [-0.000929855, 0.00120636] | 4132 probability product | — | Descriptive |
| Favourable raw split | 0.000113096 [-0.00125608, 0.00147627] | 4132 probability product | — | Descriptive |
| Favourable raw swapped | -0.000212802 [-0.00128632, 0.000926878] | 4132 probability product | — | Descriptive |
| Favourable raw own minus donor | 0.000103913 [-0.00107056, 0.0013638] | 4132 probability product | — | Descriptive |
| Favourable raw split own minus donor | 0.000121011 [-0.00109584, 0.00130929] | 4132 probability product | — | Descriptive |
| Favourable adjusted shared | 0.000108661 [-0.000965024, 0.00122004] | 4132 probability product | — | Descriptive |
| Favourable adjusted split | 0.000102277 [-0.00124318, 0.00139366] | 4132 probability product | — | Descriptive |
| Favourable adjusted swapped | -0.000221442 [-0.0014037, 0.0009022] | 4132 probability product | — | Descriptive |
| Favourable adjusted own minus donor | 0.000108832 [-0.00109207, 0.00133102] | 4132 probability product | — | Descriptive |
| Favourable adjusted split own minus donor | 0.000126774 [-0.00102596, 0.00133786] | 4132 probability product | — | Descriptive |

</details>

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** Zero includes safe choices and cancellation. Adverse and favourable opportunities differ. Shared shrinkage, dependence and selection survive splitting. The product is descriptive. No assigned shock, causal or mechanism claim.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-OVERLAY-displacement-short.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/OVERLAY-displacement-short.json)
