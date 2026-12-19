# W14-OVERLAY-lapse · Can a fair-coin lapse mimic personal return?

**Registered prediction.** An impersonal lapse should rarely cross the private-return screen.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Paired simulation design](../../design/stage-15/week14/RECOVERY_CONTROLS.md). Generated choices using the returning Rutledge player schedules. All later plays included.

**Registered quantities.** Generate early offsets of plus or minus 1.5 log odds. A low gamble from play four allows an 80 percent mixture with a fair coin. Refit the full lag-one comparison on 200 paired schedules. Count gains above .005 nats with positive fitted-player lower bounds. [Operator](../../../runners/drive/cards/week14_recovery_controls.py). Each panel uses the same returning-player schedules. Rebuild the choices, refit the models and compare the gain with a matched player’s history. Resample fitted losses by player 2,000 times per panel.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Positive screens | 0 | 200 panels | — | Control |
| Also beats donor | 0 |  panels | — | Control |
| Complete refits | 200 |  panels | — | Control |
| Generated players per panel | 4240 |  players | — | Control |

**Verdict — description.** A fair coin replaces the early policy in the lapse component. This counts false positives in generated choices. Detection of a real signal requires a separate test.

**Limit.** Generated sensitivity only. At least 21 lapse passes invalidates a private-direction reading. No inference about inhibition or optimality.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-OVERLAY-lapse.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/OVERLAY-lapse.json)
