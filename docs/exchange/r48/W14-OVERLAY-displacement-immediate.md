# W14-OVERLAY-displacement-immediate · Does the adverse-minus-reference displacement change when the recent estimate is split on the immediate clock?

**Registered prediction.** A common noisy estimate can inflate apparent movement. Splitting the estimate should reduce that source of agreement.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Comparison and exclusions](../../design/stage-15/week14/DISPLACEMENT.md). Game returners with at least four plays. Trials 13 through 29 starting with play four. Each contrast requires both types of decisions within a player.

**Registered quantities.** Freeze early and recent response surfaces by held player. Separate plays two and three for the split products. Use both orders and the matched donor. Adjust products on training players for current and previous offers, practice and policies. Average within-player differences with 2,000 player resamples. [Operator](../../../runners/drive/cards/week14_displacement.py).

Zero adjusted split: 0.00284585 [0.00123087, 0.00439727] (4040 probability product).

<details><summary>All 32 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| People | 4240 |  players | — | Descriptive |
| Decisions | 359227 |  decisions | — | Descriptive |
| Adverse | 97812 |  decisions | — | Descriptive |
| Zero | 159947 |  decisions | — | Descriptive |
| Favourable | 101468 |  decisions | — | Descriptive |
| Zero without a gamble | 159947 |  decisions | — | Descriptive |
| Zero comparison | 4040 |  players | — | Descriptive |
| Zero adverse decision count | 96176 |  decisions | — | Descriptive |
| Zero reference decision count | 158952 |  decisions | — | Descriptive |
| Zero raw shared | 0.00255017 [0.00120886, 0.00388738] | 4040 probability product | — | Descriptive |
| Zero raw split | 0.00248329 [0.000880857, 0.00413689] | 4040 probability product | — | Descriptive |
| Zero raw swapped | 0.0025008 [0.00111463, 0.00386012] | 4040 probability product | — | Descriptive |
| Zero raw own minus donor | 1.40097e-06 [-0.00149537, 0.00147594] | 4040 probability product | — | Descriptive |
| Zero raw split own minus donor | -1.25946e-05 [-0.00152643, 0.00150378] | 4040 probability product | — | Descriptive |
| Zero adjusted shared | 0.00284346 [0.00148036, 0.00427671] | 4040 probability product | — | Descriptive |
| Zero adjusted split | 0.00284585 [0.00123087, 0.00439727] | 4040 probability product | — | Descriptive |
| Zero adjusted swapped | 0.00283376 [0.00147824, 0.00418829] | 4040 probability product | — | Descriptive |
| Zero adjusted own minus donor | 0.000224264 [-0.00133098, 0.00159507] | 4040 probability product | — | Descriptive |
| Zero adjusted split own minus donor | 0.000201658 [-0.00135462, 0.00174891] | 4040 probability product | — | Descriptive |
| Favourable comparison | 4157 |  players | — | Descriptive |
| Favourable adverse decision count | 97746 |  decisions | — | Descriptive |
| Favourable reference decision count | 101375 |  decisions | — | Descriptive |
| Favourable raw shared | 0.00074391 [-0.000364972, 0.00185412] | 4157 probability product | — | Descriptive |
| Favourable raw split | 0.000578817 [-0.000842215, 0.00189233] | 4157 probability product | — | Descriptive |
| Favourable raw swapped | 0.000493314 [-0.000663607, 0.00166293] | 4157 probability product | — | Descriptive |
| Favourable raw own minus donor | -0.00023202 [-0.00143611, 0.000924861] | 4157 probability product | — | Descriptive |
| Favourable raw split own minus donor | -0.000252909 [-0.00148671, 0.00095916] | 4157 probability product | — | Descriptive |
| Favourable adjusted shared | 0.000762978 [-0.000380243, 0.00192554] | 4157 probability product | — | Descriptive |
| Favourable adjusted split | 0.000619927 [-0.00070745, 0.00191209] | 4157 probability product | — | Descriptive |
| Favourable adjusted swapped | 0.000514601 [-0.000630265, 0.00171749] | 4157 probability product | — | Descriptive |
| Favourable adjusted own minus donor | -0.000243302 [-0.00143998, 0.000989603] | 4157 probability product | — | Descriptive |
| Favourable adjusted split own minus donor | -0.000263276 [-0.00146822, 0.000934797] | 4157 probability product | — | Descriptive |

</details>

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** Zero includes safe choices and cancellation. Adverse and favourable opportunities differ. Shared shrinkage, dependence and selection survive splitting. The product is descriptive. No assigned shock, causal or mechanism claim.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-OVERLAY-displacement-immediate.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/OVERLAY-displacement-immediate.json)
