# W13-GAME-event · Does surprising prior feedback predict a later gamble?

**Registered prediction.** An earlier rating might improve the next decision forecast after controlling for choices and outcomes.

**Source and sample.** Class P. [Source and design](../../design/stage-15/week13/DESIGN.md). Returning panel, final play only. Separate four-play subset. Safe trials do not define feedback events.

**Registered quantities.** Signed residual from the offered gamble mean at lags 1, 2, 4 and 8. Within exact next-offer and trial strata compare wins with losses. Repeat in the reverse direction and reassign whole event paths as a placebo. Resample players 2,000 times. [Operator](../../../runners/drive/cards/week13_game.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| all lag 1 | -0.0175463 [-0.0212381, -0.0141473] | 15314 gamble probability difference | — | Descriptive |
| all lead 1 | -0.00631944 [-0.00966676, -0.0029855] | 15308 gamble probability difference | — | Descriptive |
| all placebo 1 | -0.00326992 [-0.00658808, 0.000451163] | 15314 gamble probability difference | — | Descriptive |
| all lag 2 | -0.014264 [-0.0177957, -0.0106764] | 15313 gamble probability difference | — | Descriptive |
| all lead 2 | -0.00479296 [-0.00824049, -0.00140117] | 15300 gamble probability difference | — | Descriptive |
| all placebo 2 | -4.87423e-05 [-0.00354444, 0.00339373] | 15313 gamble probability difference | — | Descriptive |
| all lag 4 | -0.01205 [-0.0157205, -0.00859748] | 15306 gamble probability difference | — | Descriptive |
| all lead 4 | -0.00641337 [-0.00991573, -0.00298389] | 15289 gamble probability difference | — | Descriptive |
| all placebo 4 | 0.00208386 [-0.00156977, 0.00560901] | 15306 gamble probability difference | — | Descriptive |
| all lag 8 | -0.00823937 [-0.0124432, -0.00409744] | 15299 gamble probability difference | — | Descriptive |
| all lead 8 | -0.0065276 [-0.0105584, -0.00244595] | 15261 gamble probability difference | — | Descriptive |
| all placebo 8 | -0.00388571 [-0.00798766, -2.4602e-05] | 15299 gamble probability difference | — | Descriptive |
| four or more lag 1 | -0.0248869 [-0.0315959, -0.0184204] | 4175 gamble probability difference | — | Descriptive |
| four or more lead 1 | -0.0122038 [-0.0188694, -0.00597017] | 4173 gamble probability difference | — | Descriptive |
| four or more placebo 1 | -0.00254 [-0.00952849, 0.00386118] | 4196 gamble probability difference | — | Descriptive |
| four or more lag 2 | -0.0231293 [-0.0299924, -0.0160871] | 4174 gamble probability difference | — | Descriptive |
| four or more lead 2 | -0.0021473 [-0.0085146, 0.00437191] | 4169 gamble probability difference | — | Descriptive |
| four or more placebo 2 | -0.00278908 [-0.00970082, 0.00410738] | 4197 gamble probability difference | — | Descriptive |
| four or more lag 4 | -0.0206634 [-0.0277598, -0.0140969] | 4171 gamble probability difference | — | Descriptive |
| four or more lead 4 | -0.015794 [-0.022674, -0.00910369] | 4166 gamble probability difference | — | Descriptive |
| four or more placebo 4 | -7.20062e-05 [-0.00701543, 0.0064015] | 4189 gamble probability difference | — | Descriptive |
| four or more lag 8 | -0.0175843 [-0.0252719, -0.0097981] | 4169 gamble probability difference | — | Descriptive |
| four or more lead 8 | -0.0021221 [-0.00964523, 0.00531378] | 4156 gamble probability difference | — | Descriptive |
| four or more placebo 8 | -0.000342373 [-0.00775189, 0.00726903] | 4194 gamble probability difference | — | Descriptive |

**Verdict — description.** The source was already inspected. This comparison carries no fresh confirmation.

**Limit.** Selection into gambling can create lead effects. This is a signed association, without causal or psychological attribution.

**Withholding and release condition.** Source records, private keys and individual predictions stay local. Only aggregates and invented examples are released.

[Released table](W13-GAME-event.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK13/GAME-event.json)
