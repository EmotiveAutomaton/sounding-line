# W14-OVERLAY-displacement-lead · Does the adverse-minus-reference displacement change when the recent estimate is split on the lead clock?

**Registered prediction.** A common noisy estimate can inflate apparent movement. Splitting the estimate should reduce that source of agreement.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Comparison and exclusions](../../design/stage-15/week14/DISPLACEMENT.md). Game returners with at least four plays. Trials 13 through 29 starting with play four. Each contrast requires both types of decisions within a player.

**Registered quantities.** Freeze early and recent response surfaces by held player. Separate plays two and three for the split products. Use both orders and the matched donor. Adjust products on training players for current and previous offers, practice and policies. Average within-player differences with 2,000 player resamples. [Operator](../../../runners/drive/cards/week14_displacement.py).

Zero adjusted split: 0.00264334 [0.00104386, 0.00420181] (4034 probability product).

<details><summary>All 32 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| People | 4240 |  players | — | Descriptive |
| Decisions | 359227 |  decisions | — | Descriptive |
| Adverse | 97787 |  decisions | — | Descriptive |
| Zero | 160217 |  decisions | — | Descriptive |
| Favourable | 101223 |  decisions | — | Descriptive |
| Zero without a gamble | 160217 |  decisions | — | Descriptive |
| Zero comparison | 4034 |  players | — | Descriptive |
| Zero adverse decision count | 96089 |  decisions | — | Descriptive |
| Zero reference decision count | 159188 |  decisions | — | Descriptive |
| Zero raw shared | 0.00260948 [0.00127426, 0.00393181] | 4034 probability product | — | Descriptive |
| Zero raw split | 0.00248249 [0.000901254, 0.00400337] | 4034 probability product | — | Descriptive |
| Zero raw swapped | 0.00251759 [0.000987206, 0.00381091] | 4034 probability product | — | Descriptive |
| Zero raw own minus donor | -0.000220831 [-0.00165079, 0.00126694] | 4034 probability product | — | Descriptive |
| Zero raw split own minus donor | -0.000232845 [-0.0016474, 0.00122147] | 4034 probability product | — | Descriptive |
| Zero adjusted shared | 0.00267737 [0.00135275, 0.0039486] | 4034 probability product | — | Descriptive |
| Zero adjusted split | 0.00264334 [0.00104386, 0.00420181] | 4034 probability product | — | Descriptive |
| Zero adjusted swapped | 0.0026024 [0.00113556, 0.00397764] | 4034 probability product | — | Descriptive |
| Zero adjusted own minus donor | -0.000329798 [-0.00174747, 0.00111956] | 4034 probability product | — | Descriptive |
| Zero adjusted split own minus donor | -0.00034426 [-0.00178208, 0.00111305] | 4034 probability product | — | Descriptive |
| Favourable comparison | 4147 |  players | — | Descriptive |
| Favourable adverse decision count | 97719 |  decisions | — | Descriptive |
| Favourable reference decision count | 101096 |  decisions | — | Descriptive |
| Favourable raw shared | -1.02644e-05 [-0.00116083, 0.00113442] | 4147 probability product | — | Descriptive |
| Favourable raw split | 0.000332438 [-0.000911971, 0.00166186] | 4147 probability product | — | Descriptive |
| Favourable raw swapped | -0.000203254 [-0.00134304, 0.00090712] | 4147 probability product | — | Descriptive |
| Favourable raw own minus donor | -0.000140807 [-0.00124253, 0.000982393] | 4147 probability product | — | Descriptive |
| Favourable raw split own minus donor | -0.000137616 [-0.00129331, 0.000918654] | 4147 probability product | — | Descriptive |
| Favourable adjusted shared | -3.84142e-05 [-0.0011291, 0.00111029] | 4147 probability product | — | Descriptive |
| Favourable adjusted split | 0.000302542 [-0.00100282, 0.00158211] | 4147 probability product | — | Descriptive |
| Favourable adjusted swapped | -0.000222206 [-0.00135831, 0.000901312] | 4147 probability product | — | Descriptive |
| Favourable adjusted own minus donor | -0.000143532 [-0.00127518, 0.00101296] | 4147 probability product | — | Descriptive |
| Favourable adjusted split own minus donor | -0.000139415 [-0.00129837, 0.00103363] | 4147 probability product | — | Descriptive |

</details>

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** Lead uses unavailable future information. Zero includes safe choices and cancellation. Adverse and favourable opportunities differ. Shared shrinkage, dependence and selection survive splitting. The product is descriptive. No assigned shock, causal or mechanism claim.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-OVERLAY-displacement-lead.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/OVERLAY-displacement-lead.json)
