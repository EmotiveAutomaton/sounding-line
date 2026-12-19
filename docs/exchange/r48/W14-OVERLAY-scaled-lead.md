# W14-OVERLAY-scaled-lead · Does offer-scaled surprise improve personal prediction on the lead clock?

**Registered prediction.** The lead is a falsification check only.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Offer-scaled and sham clocks](../../design/stage-15/week14/SCALED_CLOCKS.md). Previously exposed Rutledge players with four or more plays. Trials 13 through 29 of every later play. All players weighted equally.

**Registered quantities.** Under the equal-probability offer reference, code a low draw +1 and a high draw -1, zero for constant support. Use shifts (-1,) in trials. Average signed adverse surprises with safe exposures coded zero and separate opportunity share. Compare direct, own and matched donor interactions with five held player folds and eight training penalties selected on a rotating inner fold. Intervals use 2,000 player resamples of fitted losses. [Operator](../../../runners/drive/cards/week14_scaled.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Players | 4240 |  players | — | Descriptive |
| Decisions | 359227 |  decisions | — | Descriptive |
| With observed gamble | 199010 |  decisions | — | Descriptive |
| Selected boundary penalties | 0 |  fits | — | Descriptive |
| Direct loss | 0.526445 [0.521466, 0.531687] | 4240 nats per decision | — | Descriptive |
| Own gain | -4.31768e-06 [-1.13498e-05, 3.21626e-06] | 4240 nats per decision | — | Descriptive |
| Own advantage over donor | -4.39998e-06 [-2.35649e-05, 1.46347e-05] | 4240 nats per decision | — | Descriptive |

**Verdict — description.** This diagnostic uses the next trial, unavailable at the time of choice. Keep the paired sham and all five windows together before interpretation.

**Limit.** Deliberately unavailable future feedback. Falsification only. Equal odds are a reference assumption. Assignment is unverified.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-OVERLAY-scaled-lead.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/OVERLAY-scaled-lead.json)
