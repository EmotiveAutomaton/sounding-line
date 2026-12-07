# W10-SZ1-relative · Does intelligence relative to the room predict a yes better than the raw consensus rating?

**Registered prediction.** A positive held-out gain for room-centred intelligence over the uncentred rating.

**Source and sample.** Class P. Original keyed Columbia Speed Dating Experiment, v1. The release codebook binds wave to a dated session and pid to the partner. 8,368 decisions by 551 raters in 21 sessions, including 3,515 yes decisions.

**Registered quantities.** Exclude the focal rater's own ratings from each partner's consensus. Run the registered relative-standing operator with its default linear link, 2,000 session resamples and 200 shuffles.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Held-out skill gain from intelligence relative to room | -0.00412196 [-0.00744409, -0.000922862] | 551 people | 8368 | Descriptive |
| Held-out skill gain from within-room rank | -0.0035301 [-0.00802302, 0.00166486] | 551 people | 8368 | Descriptive |
| skill_centred | 0.00123268 | 551 people | 8368 | Descriptive |
| skill_raw | 0.00535464 | 551 people | 8368 | Descriptive |
| skill_rank01 | 0.00182453 | 551 people | 8368 | Descriptive |
| rank_beats_raw in shuffled copies | 0 | 200 shuffled copies | — | Control |
| relative_beats_raw in shuffled copies | 4 | 200 shuffled copies | — | Control |

**Verdict — descriptive.** The gain was -0.00412. The native reading was missed. The sheet treats a miss without a source-calibrated margin as descriptive.

**Limit.** A session of strangers for one evening is a room. It gives only a limited comparison with a community. Raters appear in multiple decisions.

**Withholding and release condition.** The table releases aggregate skills, intervals and control counts.

[Released table](W10-SZ1-relative.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/SZ1-relative.json)
