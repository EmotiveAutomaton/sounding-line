# W11-TAUD-S15-W7-LGH3-ICSI-CONTEXT · Do acoustic groups distinguish laughter contexts after accounting for meeting length, position and frequency?

**Registered prediction.** The first three registered context facts exceed their shuffle references after adjustment.

**Source and sample.** Class P. ICSI Meeting Corpus, original ICSI transcripts and assigned close-talk channels, CC BY 4.0. 4,137 held-out laughter-only events, 52 speakers and 75 meetings.

**Registered quantities.** Reproduced the original seeded split, fitted groups and eight aggregate tables. The adjusted fraction is the share of remaining variance explained by acoustic group after log meeting length, elapsed fraction, final-third status and log laughter count. Intervals use 2,000 whole-meeting draws. The pointwise reference comes from 200 residual shuffles within meetings.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Another speaker recently began laughing / original fraction | 0.0154967 | 52 people | 4137 | Descriptive |
| Another speaker recently began laughing / original shuffle threshold | 0.00240738 | 52 people | — | Control |
| Another speaker recently began laughing / adjusted fraction | 0.0116131 [0.00632878, 0.0207117] | 52 people | 4137 | Descriptive |
| Another speaker recently began laughing / valid bootstrap draws | 2000 | 2000 draws | — | Control |
| Another speaker recently began laughing / valid shuffles | 200 | 200 shuffles | — | Control |
| Another speaker recently began laughing / adjusted shuffle threshold | 0.00279821 | 52 people | — | Control |
| Another speaker recently began laughing / shuffles reaching observed fraction | 0 | 200 shuffles | — | Control |
| Three or more speakers laughed / original fraction | 0.0553893 | 52 people | 4137 | Descriptive |
| Three or more speakers laughed / original shuffle threshold | 0.00267021 | 52 people | — | Control |
| Three or more speakers laughed / adjusted fraction | 0.0471108 [0.0366424, 0.0617171] | 52 people | 4137 | Descriptive |
| Three or more speakers laughed / valid bootstrap draws | 2000 | 2000 draws | — | Control |
| Three or more speakers laughed / valid shuffles | 200 | 200 shuffles | — | Control |
| Three or more speakers laughed / adjusted shuffle threshold | 0.00392755 | 52 people | — | Control |
| Three or more speakers laughed / shuffles reaching observed fraction | 0 | 200 shuffles | — | Control |
| The laugher began speaking / original fraction | 0.00957369 | 52 people | 4137 | Descriptive |
| The laugher began speaking / original shuffle threshold | 0.00288349 | 52 people | — | Control |
| The laugher began speaking / adjusted fraction | 0.00989977 [0.00516642, 0.0191346] | 52 people | 4137 | Descriptive |
| The laugher began speaking / valid bootstrap draws | 2000 | 2000 draws | — | Control |
| The laugher began speaking / valid shuffles | 200 | 200 shuffles | — | Control |
| The laugher began speaking / adjusted shuffle threshold | 0.00271609 | 52 people | — | Control |
| The laugher began speaking / shuffles reaching observed fraction | 0 | 200 shuffles | — | Control |
| Laugh began in the last third / original fraction | 0.00140703 | 52 people | 4137 | Descriptive |
| Laugh began in the last third / original shuffle threshold | 0.00256719 | 52 people | — | Control |

**Verdict — could not say.** No independently estimable adjusted fraction for Laugh began in the last third. Meeting position determines the last-third fact. The original mixture simulations concern acoustic grouping. They do not calibrate the four timing facts after session adjustment.

**Limit.** Laughter that overlaps speech is not in the sample, and that may be a kind of its own. The same people can recur across meetings. Within-meeting shuffles break local sequences of laughter.

**Withholding and release condition.** Public group summaries. Source rows and individual fits stay on the workstation.

[Released table](W11-TAUD-S15-W7-LGH3-ICSI-CONTEXT.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/TAUD-S15-W7-LGH3-ICSI-CONTEXT.json)
