# W10-SEN2-BRS1-three-words · Does the pause association persist when three-word sentences qualify?

**Registered prediction.** Longer pauses precede larger shifts in topic. The registered correlation margin is 0.03.

**Source and sample.** Class P. CoAuthor event logs and the same sentence encoder as the original boundary analysis. 54 contributing writers, 732 usable sessions from the original roster of 1,399 logs.

**Registered quantities.** Lower the minimum sentence length from five words to three on both sides of the boundary. Keep the authorship rule, within-session rank correlations, whole-writer resampling and within-session pause shuffles.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Pause before a sentence and size of topic change | 0.034853 [0.00454055, 0.0581909] | 54 people | 732 | Descriptive |
| Session-shuffle reference band midpoint | 0.00041751 [-0.0167663, 0.0176013] | 54 people | — | Control |
| Shuffles meeting criterion | 0 | 200 shuffled copies | — | Control |

**Verdict — below support floor, descriptive.** The mean correlation was 0.0349. Its interval excludes zero and includes the 0.03 margin. A total of 592 sessions had too few boundaries for the correlation.

**Limit.** The sheet requires 100 contributors for a verdict. Planning the next sentence can also explain a longer pause. Only surviving, timed words enter.

**Withholding and release condition.** Only aggregate timing and topic-change measures are reported.

[Released table](W10-SEN2-BRS1-three-words.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/SEN2-BRS1-three-words.json)
