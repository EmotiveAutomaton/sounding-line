# W9-SET10-clock-reviewed-0039 · Does a change in a need rating improve prediction of a feeling?

**Registered prediction.** For bad feelings, a change adds information beyond the level, and the change of that change adds nothing. This is a descriptive comparison.

**Source and sample.** Class P. openESM member 0039, class P, using the published field codes in the reviewed ADM3 inventory. 515 people and 28,027 source occasions. The median was 64 occasions per person. The ordering rule retained 508 people and 27,638 occasions before pair-specific exclusions.

**Registered quantities.** Three models used the need level, then added its change, then its second change. Slopes came from other people. Each person's intercept came from her training days. Odd and even days traded roles. The three models used the same eligible observations. Skill is one minus the held-out squared error divided by the within-person held-out sum of squares. Gains subtract the simpler model from the model with more terms. Intervals use 2,000 whole-person draws.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| depressed / loneliness / level | 0.197221 [0.175365, 0.219651] | 482 people | 26212 | Descriptive |
| depressed / loneliness / level_change | 0.201203 [0.179438, 0.223511] | 482 people | 26212 | Descriptive |
| depressed / loneliness / level_change_acceleration | 0.201351 [0.179628, 0.223823] | 482 people | 26212 | Descriptive |
| depressed / loneliness / gain from change | 0.00398207 [0.00231035, 0.0056841] | 482 people | 26212 | Descriptive |
| depressed / loneliness / gain from second change | 0.00014784 [-0.0005181, 0.000812214] | 482 people | 26212 | Descriptive |
| depressed / loneliness / gain from both changes | 0.00412991 [0.00221032, 0.00608099] | 482 people | 26212 | Descriptive |

**Verdict — descriptive.** 1 of 1 registered pairs returned all three model skills. The table retains every pair and its available sample counts.

**Limit.** Need and feeling are rated at the same prompt, and a change is noisier than a level. A term can matter and still not show at a week of days.

**Withholding and release condition.** People and their individual ratings remain at source. An unavailable estimate is blank. Field-specific missing counts appear in the linked record.

[Released table](W9-SET10-clock-reviewed-0039.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK9/SET10-clock-reviewed-0039.json)
