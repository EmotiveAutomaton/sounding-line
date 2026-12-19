# W14-OVERLAY-scaled-immediate · Does offer-scaled surprise improve personal prediction on the immediate clock?

**Registered prediction.** The immediate gain should exceed the recovery gain after scaling to the two prize outcomes.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Offer-scaled and sham clocks](../../design/stage-15/week14/SCALED_CLOCKS.md). Previously exposed Rutledge players with four or more plays. Trials 13 through 29 of every later play. All players weighted equally.

**Registered quantities.** Under the equal-probability offer reference, code a low draw +1 and a high draw -1, zero for constant support. Use shifts (1,) in trials. Average signed adverse surprises with safe exposures coded zero and separate opportunity share. Compare direct, own and matched donor interactions with five held player folds and eight training penalties selected on a rotating inner fold. Intervals use 2,000 player resamples of fitted losses. [Operator](../../../runners/drive/cards/week14_scaled.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Players | 4240 |  players | — | Descriptive |
| Decisions | 359227 |  decisions | — | Descriptive |
| With observed gamble | 199280 |  decisions | — | Descriptive |
| Selected boundary penalties | 0 |  fits | — | Descriptive |
| Direct loss | 0.533058 [0.528195, 0.537742] | 4240 nats per decision | — | Descriptive |
| Own gain | -1.06278e-06 [-1.08763e-05, 8.75729e-06] | 4240 nats per decision | — | Descriptive |
| Own advantage over donor | -1.99331e-05 [-4.49317e-05, 5.04456e-06] | 4240 nats per decision | — | Descriptive |

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** Conditional on return. Varying exposure and correlated shocks can mimic recovery. No mechanism reading before rival checks. Equal odds are a reference assumption. Assignment is unverified.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-OVERLAY-scaled-immediate.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/OVERLAY-scaled-immediate.json)
