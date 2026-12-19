# W14-OVERLAY-planted · Can the lag-one screen detect a planted return?

**Registered prediction.** The screen should detect an imposed personal return beyond a matched donor.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Paired simulation design](../../design/stage-15/week14/RECOVERY_CONTROLS.md). Generated choices using the returning Rutledge player schedules. All later plays included.

**Registered quantities.** Generate early offsets of plus or minus 1.5 log odds. A low gamble from play four allows an 80 percent mixture with the early policy. Refit the full lag-one comparison on 200 paired schedules. Count gains above .005 nats with positive fitted-player lower bounds. [Operator](../../../runners/drive/cards/week14_recovery_controls.py). Each panel uses the same returning-player schedules. Rebuild the choices, refit the models and compare the gain with a matched player’s history. Resample fitted losses by player 2,000 times per panel.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Positive screens | 200 | 200 panels | — | Control |
| Also beats donor | 200 |  panels | — | Control |
| Complete refits | 200 |  panels | — | Control |
| Generated players per panel | 4240 |  players | — | Control |

**Verdict — description.** This is a sensitivity check with a known signal in generated choices. Report the recovery count and donor comparison without a new threshold. Neither count tests human behavior.

**Limit.** Generated sensitivity only. At least 21 lapse passes invalidates a private-direction reading. No inference about inhibition or optimality.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-OVERLAY-planted.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/OVERLAY-planted.json)
