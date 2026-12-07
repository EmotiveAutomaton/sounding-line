# W10-THM1-sides · Does thermal sensation change slope separately on warm and cool sides?

**Registered prediction.** The registered steepening or dulling decision requires the slope ratio interval to clear one. The flat equivalence range is 1/1.2 to 1.2.

**Source and sample.** Class P. Földváry Ličina et al. (2018), ASHRAE Global Thermal Comfort Database II, version 2.1.0, CC BY 4.0. [Source and split rules](../../design/stage-15/week10/THM1_SIDES_BINDING.md). 38,982 initial votes in 213 buildings. The shared size and vote checks retained 153 buildings. The warm fit used 12,252 votes in 37 buildings. The cool side retained 22 buildings, below its floor of 30. The projection cannot count distinct respondents.

**Registered quantities.** Estimate each building’s neutral from its full vote series. On each side fit the registered ordered hinge at 2.5 °C and pool the far slope relative to the near slope. Re-estimate neutral within each vote shuffle and resample whole buildings for the interval.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Cool / buildings near or far under 10 | 30 | 153 buildings | — | Support |
| Cool / buildings near slope below floor | 5 | 153 buildings | — | Support |
| Cool / buildings neutral outside range | 26 | 153 buildings | — | Support |
| Cool / buildings nonpositive slope | 6 | 153 buildings | — | Support |
| Cool / buildings under 50 votes | 63 | 153 buildings | — | Support |
| Cool / buildings unidentified | 1 | 153 buildings | — | Support |
| Cool / buildings used | 22 | 153 buildings | — | Support |
| Cool / steeper_far shuffled passes | 0 | 200 shuffled copies | — | Control |
| Cool / duller_far shuffled passes | 0 | 200 shuffled copies | — | Control |
| Cool / unsupported shuffled fits | 200 | 200 shuffled copies | — | Control |
| Warm / buildings near or far under 10 | 39 | 153 buildings | — | Support |
| Warm / buildings near slope below floor | 9 | 153 buildings | — | Support |
| Warm / buildings neutral outside range | 26 | 153 buildings | — | Support |
| Warm / buildings nonpositive slope | 6 | 153 buildings | — | Support |
| Warm / buildings under 50 votes | 35 | 153 buildings | — | Support |
| Warm / buildings unidentified | 1 | 153 buildings | — | Support |
| Warm / buildings used | 37 | 153 buildings | — | Support |
| Warm / fractional slope change | -0.368228 [-0.548541, -0.105733] | 37 buildings | 12252 | Descriptive |
| Warm / far-to-near slope ratio | 0.631772 [0.451459, 0.894267] | 37 buildings | 12252 | Descriptive |
| Warm / steeper_far shuffled passes | 0 | 200 shuffled copies | — | Control |
| Warm / duller_far shuffled passes | 0 | 200 shuffled copies | — | Control |
| Warm / unsupported shuffled fits | 200 | 200 shuffled copies | — | Control |

**Verdict — warm-side dulling met, cool side void.** In the eligible warm-side buildings the slope was shallower above the hinge. The cool-side sample could not estimate a pooled ratio. All 200 shuffled copies on each side fell below the building floor.

**Limit.** These are between-person temperature contrasts within buildings. Different buildings can enter the two sides. All shuffled copies were unsupported. The source-shaped calibration is available for the pooled study. Parkinson (2016) measured thermal pleasure, whereas this outcome is sensation.

**Withholding and release condition.** No distinct-person identifier is present for a participant-half check. Only aggregate building support and effects are released.

[Released table](W10-THM1-sides.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/THM1-sides.json)
