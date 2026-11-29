# W9-ADP2-phone · Does a bad play carry further into the next opening mood?

**Registered prediction.** An unexpectedly bad play carries further than an equally good one into the next opening rating.

**Source and sample.** Class P. Rutledge phone task, verified actual repeat plays from TR1. 14,544 players supplied 37,613 consecutive play pairs. 6,454 players supplied within-player variation.

**Registered quantities.** The next play's opening rating was regressed within player on the previous play's signed positive and negative surprise totals and its opening rating. Intervals use 2,000 whole-player draws.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| bad | 0.00971899 [0.00746524, 0.0119141] | 14544 players | 37613 | Descriptive |
| bad minus good | 0.000438684 [-0.00320835, 0.00426512] | 14544 players | 37613 | Interval includes zero |
| good | 0.00928031 [0.00693623, 0.0116022] | 14544 players | 37613 | Descriptive |
| previous first | 0.00146241 [-0.0273644, 0.0293578] | 14544 players | 37613 | Control |

**Verdict — undecided.** The bad-minus-good interval includes zero. The positive-control point estimate passed the sign check, but its interval also includes zero. The data do not establish a stronger carry-over after bad plays.

**Limit.** The time between two plays is not bound, and players who came back after a bad play differ from those who did not.

**Withholding and release condition.** All numerical rows in the verified aggregate return are reported. Individual records stay at source.

[Released table](W9-ADP2-phone.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK9/ADP2-phone.json)
