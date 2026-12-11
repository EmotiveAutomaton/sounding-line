# W11-PSL1-pws-pairs · Does knowing a player’s earlier cleaning rate improve prediction of mood in another session?

**Registered prediction.** Compare two additions to each base model. The first is the mean of preceding progress rates. The second is the absolute distance of the current rate from that mean.

**Source and sample.** Class P. PowerWash Simulator Research Edition, Vuorre and colleagues, CC0 1.0. 327 distinct players contributed 3,748 scheduled mood ratings in 925 eligible sessions. The initial five-rating screen included 1,024 players.

**Registered quantities.** Use the scheduled mood item, the previous interval rates from the same session, and two bases: level, slope and bend, and four free lags with a tail, slope and bend. Hold out sessions within player, resample players 2,000 times and shuffle the added term within session 200 times. The shuffle counts use the phone-game reference gain of 0.002.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Players contributing to both halves | 327 | 1024 people | — | Support |
| Sessions contributing to prediction | 925 | 1622 sessions | — | Support |
| Mood ratings used for prediction | 3748 | 327 people | — | Support |
| peak / fsb_peak versus fsb / held-out gain | -0.00658742 [-0.0242501, 0.00555189] | 327 people | 3748 | Descriptive |
| peak / fsb_peak versus fsb / shuffled passes at 0.002 | 0 | 200 shuffles | — | Control |
| peak / fsb_peak versus fsb / added weight / all | 78.061 [-1558.26, 1568.65] | 327 people | 3748 | Descriptive |
| peak / fsb_peak versus fsb / added weight / half0 | 362.146 [-1261.85, 2140.23] | 327 people | 2022 | Descriptive |
| peak / fsb_peak versus fsb / added weight / half1 | -464.728 [-3597.07, 2360.06] | 327 people | 1726 | Descriptive |
| peak / lsb_peak versus lsb / held-out gain | -0.00690295 [-0.0240649, 0.00508004] | 327 people | 3748 | Descriptive |
| peak / lsb_peak versus lsb / shuffled passes at 0.002 | 0 | 200 shuffles | — | Control |
| peak / lsb_peak versus lsb / added weight / all | 10.0498 [-1554.42, 1590.15] | 327 people | 3748 | Descriptive |
| peak / lsb_peak versus lsb / added weight / half0 | 516.966 [-1175.83, 2314.12] | 327 people | 2022 | Descriptive |
| peak / lsb_peak versus lsb / added weight / half1 | -734.684 [-3769.39, 2054.01] | 327 people | 1726 | Descriptive |
| run / fsb_run versus fsb / held-out gain | -0.0196209 [-0.0313341, -0.0102041] | 327 people | 3748 | Descriptive |
| run / fsb_run versus fsb / shuffled passes at 0.002 | 0 | 200 shuffles | — | Control |
| run / fsb_run versus fsb / added weight / all | 2489.04 [-3969.8, 9111.95] | 327 people | 3748 | Descriptive |
| run / fsb_run versus fsb / added weight / half0 | 5670.28 [-2942.65, 14495.8] | 327 people | 2022 | Descriptive |
| run / fsb_run versus fsb / added weight / half1 | -3013.29 [-12449.5, 8302.19] | 327 people | 1726 | Descriptive |
| run / lsb_run versus lsb / held-out gain | -0.0202969 [-0.0307431, -0.0109095] | 327 people | 3748 | Descriptive |
| run / lsb_run versus lsb / shuffled passes at 0.002 | 0 | 200 shuffles | — | Control |
| run / lsb_run versus lsb / added weight / all | 750.647 [-4042.8, 5750.68] | 327 people | 3748 | Descriptive |
| run / lsb_run versus lsb / added weight / half0 | 2652.13 [-4073.5, 9348.44] | 327 people | 2022 | Descriptive |
| run / lsb_run versus lsb / added weight / half1 | -2529.07 [-9122.22, 7213.67] | 327 people | 1726 | Descriptive |

**Verdict — Descriptive held-out comparison.** Across both base models, adding the average of earlier cleaning rates reduced prediction skill on held-out sessions. For distance from that average, both intervals included zero. None of the 200 within-session shuffles met the phone-game reference gain for any of the four comparisons. The cleaning-game calibration established a margin for lag weights only. The added weights do not establish a preferred rate.

**Limit.** Session conditions and the timing of scheduled prompts can change both progress and mood. The available calibration measures lag weights and supplies no margin for these gains.

**Withholding and release condition.** The released table contains group summaries. The dated record preserves the operator output, including unavailable estimates.

[Released table](W11-PSL1-pws-pairs.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/PSL1-pws-pairs.json)
