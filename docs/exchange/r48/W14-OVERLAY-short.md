# W14-OVERLAY-short · Does the personal interaction improve loss on the short clock?

**Registered prediction.** Private gain should be larger immediately after feedback than during recovery.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). Previously exposed Rutledge players with four or more plays. Trials 13 through 29 of every later play. All players weighted equally.

**Registered quantities.** Use shifts (2, 3) in trials. Average signed adverse surprises with safe exposures coded zero and separate opportunity share. Compare direct, own and matched donor interactions with five held player folds and eight training penalties selected on a rotating inner fold. Intervals use 2,000 player resamples of fitted losses. [Operator](../../../runners/drive/cards/week14_windows.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Players | 4240 |  players | — | Descriptive |
| Decisions | 359227 |  decisions | — | Descriptive |
| With observed gamble | 270479 |  decisions | — | Descriptive |
| Selected boundary penalties | 0 |  fits | — | Descriptive |
| Direct loss | 0.53302 [0.528306, 0.537858] | 4240 nats per decision | — | Descriptive |
| Own gain | -9.50338e-06 [-1.73996e-05, -1.64258e-06] | 4240 nats per decision | — | Descriptive |
| Own advantage over donor | -7.88041e-06 [-1.77976e-05, 2.03678e-06] | 4240 nats per decision | — | Descriptive |

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** Conditional on return. Varying exposure and correlated shocks can mimic recovery. No mechanism reading before rival checks.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-OVERLAY-short.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/OVERLAY-short.json)
