# W14-OVERLAY-game · After a setback, does the next gamble track this player’s earlier choices?

**Registered prediction.** An interaction with the player’s earlier preference may reduce held choice loss beyond recent choices and offers.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). Rutledge returning-player projection. All plays from the fourth, excluding each opening choice. Each player weighs equally in losses.

**Registered quantities.** Five held-player folds. Training-only logistic offer surface with moment-shrunk player intercepts for the first and next two plays. Add displacement times prior adverse surprise to a direct logistic history model. Match a different player on earlier exposure and policy. Show raw products separately. Intervals resample fitted player means 2,000 times. [Operator](../../../runners/drive/cards/week14_game.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Returning players evaluated | 4240 |  players | — | Descriptive |
| Plays from fourth onward | 21131 |  plays | — | Descriptive |
| Within-play lag-one evaluations | 612799 |  choices | — | Descriptive |
| Prior informative gamble | 343498 |  choices | — | Descriptive |
| Opposed to population, random and donor | 86041 |  choices | — | Descriptive |
| Opposed after informative gamble | 48763 |  choices | — | Descriptive |
| Players in opposed gamble subset | 814 |  players | — | Descriptive |
| All own adverse minus favorable raw product | 0.00135254 |  probability squared | — | Descriptive |
| All donor adverse minus favorable raw product | 0.00180351 |  probability squared | — | Descriptive |
| Opposed own adverse minus favorable raw product | 0.000597058 |  probability squared | — | Descriptive |
| Opposed donor adverse minus favorable raw product | 0.000986497 |  probability squared | — | Descriptive |
| Players before four-play filter | 15463 |  players | — | Descriptive |
| Excluded two or three plays | 11223 |  players | — | Descriptive |
| Direct loss | 0.561032 [0.556995, 0.565078] | 4240 nats per choice | — | Descriptive |
| Own interaction loss | 0.561041 [0.556805, 0.565211] | 4240 nats per choice | — | Descriptive |
| Matched donor loss | 0.561031 [0.556472, 0.565309] | 4240 nats per choice | — | Descriptive |
| Own gain | -9.14039e-06 [-1.46755e-05, -3.78871e-06] | 4240 nats per choice | — | Descriptive |
| Own advantage over donor | -1.056e-05 [-2.29213e-05, 1.13781e-06] | 4240 nats per choice | — | Descriptive |

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** Previously inspected players. This is an initial predictive comparison. Return selection, serial dependence, stationary refits, alternate shock clocks and richer dynamic rivals remain open. No causal claim or evidence for inhibition.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-OVERLAY-game.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/OVERLAY-game.json)
