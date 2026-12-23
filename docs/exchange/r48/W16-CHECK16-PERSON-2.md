# W16-CHECK16-PERSON-2 · Does trait moderation improve prediction beyond baseline and room choice?

**Registered prediction.** For the scheduled lag, moderation must add at least 0.005 nats per held-out person beyond baseline levels and exposure. The lower 95% bound must exceed zero. The gain must beat at least 190 of 200 rotations and their 95th percentile. Calibration and the six-test Holm adjustment must both pass.

**Source and sample.** Class P. Ryvkina et al., [EMOTIONS Study 2](https://osf.io/6kzx3/), openESM diary 0057 under CC BY 4.0. [Registered comparison](../../design/stage-15/week16/WAVE2.md). Consecutive recorded answers within day for the lag only. No scheduled pairs are verifiable.

**Registered quantities.** Independent implementation. Compare integrated censored scores on held people, with exposure and trait-level effects shared. Rotate the added directions 200 times. Keep waves and day boundaries intact. [Null and recovery counts](W16-PERSON-2-cal.md). Intervals, where present, use 2,000 paired draws. [Answered-prompt timing and exclusions](../../design/stage-15/week16/PERSON_2_CLOCK.md).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Paired gain in nats per person | -0.021824 [-0.0551143, 0.00936327] | 1645 people | — | Interval includes zero |
| Unadjusted paired tail share | 0.911544 | 1645 people | — | Control |
| Situation selection gain | 0.329818 | 1645 people | — | Descriptive |
| Baseline level gain | 0.143263 | 1645 people | — | Descriptive |
| Moderation alone minus levels | -0.149464 | 1645 people | — | Descriptive |
| Gain without rotation | -0.0208166 | 1645 people | — | Descriptive |
| Gain at 45 degrees | -0.0196991 | 1645 people | — | Descriptive |
| Rotation gain at percentile 95 | 0.00107786 | 1645 people | — | Descriptive |
| Rotations strictly below the observed gain | 93 | 1645 people | — | Descriptive |

**Verdict — could not say.** The scheduled lag has no usable prompt numbers. The answered-prompt contrast is descriptive only and cannot earn a confirmatory decision. Matched independent replay. Holm-adjusted tail share 1. Pursuit STALLED. Warrant DESCRIPTIVE ONLY. Exposure follows the registration. A lead concerns prediction only. Art and ToMpathy cannot infer a cause.

**Limit.** The replay covers adjacent answers only because scheduled numbers are unavailable.

**Withholding and release condition.** No private record, fitted vector, identifier or small subgroup is released.

[Released table](W16-CHECK16-PERSON-2.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK16/CHECK16-PERSON-2.json)
