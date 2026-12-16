# W11-U31-replay · Does two-stage least squares reproduce the four company contrasts?

**Registered prediction.** The estimates agree to three decimal places for each instrument.

**Source and sample.** Class P. BLS American Time Use Survey Activity, Who and Well-Being, 2010, 2012, 2013 and 2021. Counts refer to the listed projection. Repeated observations and people are counted separately.

**Registered quantities.** Centred all columns within person. Regressed meaning on company, solitude and happiness by two-stage least squares. Each fit used both flags as their own instruments and one other rating for happiness. Subtracted the solitude coefficient from the company coefficient and compared it with [the registered fit](W11-U31-belonging.md).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| cells / pain / agrees | 1 | 40846 people | — | Descriptive |
| cells / pain / difference | 7.21645e-15 | 40846 people | — | Descriptive |
| cells / pain / independent | 0.592814 | 40846 people | — | Descriptive |
| cells / pain / registered | 0.592814 | 40846 people | — | Descriptive |
| cells / sad / agrees | 1 | 40846 people | — | Descriptive |
| cells / sad / difference | -9.32587e-15 | 40846 people | — | Descriptive |
| cells / sad / independent | 0.443113 | 40846 people | — | Descriptive |
| cells / sad / registered | 0.443113 | 40846 people | — | Descriptive |
| cells / stressed / agrees | 1 | 40846 people | — | Descriptive |
| cells / stressed / difference | -8.43769e-15 | 40846 people | — | Descriptive |
| cells / stressed / independent | 0.486393 | 40846 people | — | Descriptive |
| cells / stressed / registered | 0.486393 | 40846 people | — | Descriptive |
| cells / tired / agrees | 1 | 40846 people | — | Descriptive |
| cells / tired / difference | 1.24345e-14 | 40846 people | — | Descriptive |
| cells / tired / independent | 0.278363 | 40846 people | — | Descriptive |
| cells / tired / registered | 0.278363 | 40846 people | — | Descriptive |
| episodes | 120626 | 40846 people | — | Descriptive |
| people | 40846 | 40846 people | — | Descriptive |

**Verdict — reproduced.** 4 of four point estimates agree to three decimal places.

**Limit.** The replay checks the four point estimates. It cannot establish instrument validity. A mood of the moment could colour every feeling answer while leaving the judgement of meaning unchanged. No rule on these six ratings can exclude it.

**Withholding and release condition.** Only aggregate evidence is released. Individual records and scores stay local.

[Released table](W11-U31-replay.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/U31-replay.json)
