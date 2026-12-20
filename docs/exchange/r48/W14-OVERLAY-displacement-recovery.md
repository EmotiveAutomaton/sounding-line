# W14-OVERLAY-displacement-recovery · Does the adverse-minus-reference displacement change when the recent estimate is split on the recovery clock?

**Registered prediction.** A common noisy estimate can inflate apparent movement. Splitting the estimate should reduce that source of agreement.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Comparison and exclusions](../../design/stage-15/week14/DISPLACEMENT.md). Game returners with at least four plays. Trials 13 through 29 starting with play four. Each contrast requires both types of decisions within a player.

**Registered quantities.** Freeze early and recent response surfaces by held player. Separate plays two and three for the split products. Use both orders and the matched donor. Adjust products on training players for current and previous offers, practice and policies. Average within-player differences with 2,000 player resamples. [Operator](../../../runners/drive/cards/week14_displacement.py).

Zero adjusted split: 0.00168787 [0.000298916, 0.00310258] (4104 probability product).

<details><summary>All 32 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| People | 4240 |  players | — | Descriptive |
| Decisions | 359227 |  decisions | — | Descriptive |
| Adverse | 117807 |  decisions | — | Descriptive |
| Zero | 108962 |  decisions | — | Descriptive |
| Favourable | 132458 |  decisions | — | Descriptive |
| Zero without a gamble | 33005 |  decisions | — | Descriptive |
| Zero comparison | 4104 |  players | — | Descriptive |
| Zero adverse decision count | 117740 |  decisions | — | Descriptive |
| Zero reference decision count | 107900 |  decisions | — | Descriptive |
| Zero raw shared | 0.00151711 [0.000367283, 0.00265871] | 4104 probability product | — | Descriptive |
| Zero raw split | 0.00161831 [0.000221925, 0.00293003] | 4104 probability product | — | Descriptive |
| Zero raw swapped | 0.00111693 [-2.02544e-05, 0.0023082] | 4104 probability product | — | Descriptive |
| Zero raw own minus donor | -0.000199497 [-0.00145723, 0.00104496] | 4104 probability product | — | Descriptive |
| Zero raw split own minus donor | -0.000183872 [-0.00146274, 0.00109791] | 4104 probability product | — | Descriptive |
| Zero adjusted shared | 0.00155974 [0.000371675, 0.00272071] | 4104 probability product | — | Descriptive |
| Zero adjusted split | 0.00168787 [0.000298916, 0.00310258] | 4104 probability product | — | Descriptive |
| Zero adjusted swapped | 0.00115789 [7.32519e-06, 0.00233207] | 4104 probability product | — | Descriptive |
| Zero adjusted own minus donor | -0.000217477 [-0.00150445, 0.00101688] | 4104 probability product | — | Descriptive |
| Zero adjusted split own minus donor | -0.000201728 [-0.00146036, 0.00101691] | 4104 probability product | — | Descriptive |
| Favourable comparison | 4055 |  players | — | Descriptive |
| Favourable adverse decision count | 117187 |  decisions | — | Descriptive |
| Favourable reference decision count | 131293 |  decisions | — | Descriptive |
| Favourable raw shared | 0.000619967 [-0.0004259, 0.00162037] | 4055 probability product | — | Descriptive |
| Favourable raw split | 3.05285e-05 [-0.00115992, 0.00122261] | 4055 probability product | — | Descriptive |
| Favourable raw swapped | 0.000731288 [-0.000310252, 0.00180975] | 4055 probability product | — | Descriptive |
| Favourable raw own minus donor | 0.000280752 [-0.000878723, 0.00145201] | 4055 probability product | — | Descriptive |
| Favourable raw split own minus donor | 0.00027463 [-0.000847999, 0.00139936] | 4055 probability product | — | Descriptive |
| Favourable adjusted shared | 0.000652071 [-0.000354318, 0.00163342] | 4055 probability product | — | Descriptive |
| Favourable adjusted split | 0.000103465 [-0.00115322, 0.00124446] | 4055 probability product | — | Descriptive |
| Favourable adjusted swapped | 0.000770713 [-0.000279715, 0.00180133] | 4055 probability product | — | Descriptive |
| Favourable adjusted own minus donor | 0.00028205 [-0.000850752, 0.00138007] | 4055 probability product | — | Descriptive |
| Favourable adjusted split own minus donor | 0.000276792 [-0.000859603, 0.00141507] | 4055 probability product | — | Descriptive |

</details>

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** Zero includes safe choices and cancellation. Adverse and favourable opportunities differ. Shared shrinkage, dependence and selection survive splitting. The product is descriptive. No assigned shock, causal or mechanism claim.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-OVERLAY-displacement-recovery.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/OVERLAY-displacement-recovery.json)
