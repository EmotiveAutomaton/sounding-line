# W11-U31-belonging · At equal happiness, does company predict more meaning than solitude?

**Registered prediction.** The registered lift is positive.

**Source and sample.** Class P. BLS American Time Use Survey Activity, Who and Well-Being, 2010, 2012, 2013 and 2021. Counts refer to the listed projection. Repeated observations and people are counted separately.

**Registered quantities.** Compared meaning at equal happiness within each person, using sadness, stress, pain and tiredness as separate instruments. Absolute correlations must reach 0.10. The minimum includes the contrast holding observed happiness fixed and each qualifying instrument estimate. The maximum uses only qualifying instruments. The comparison covers time with a friend or family adult compared with time alone. [Source-sized simulation](W11-U31-cal-belonging.md).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Smallest retained lift | 0.443113 [0.408796, 0.469921] | 40846 people | 120626 | Descriptive |
| fit / c / ols | 0.290554 | 40846 people | 120626 | Descriptive |
| fit / c / pain | -0.105149 | 40846 people | 120626 | Descriptive |
| fit / c / sad | 0.293322 | 40846 people | 120626 | Descriptive |
| fit / c / stressed | 0.17812 | 40846 people | 120626 | Descriptive |
| fit / c / tired | 0.731847 | 40846 people | 120626 | Descriptive |
| fit / contrast / belonging / L / pain | 0.592814 [0.530584, 0.655614] | 40846 people | 120626 | Descriptive |
| fit / contrast / belonging / L / sad | 0.443113 [0.409213, 0.476815] | 40846 people | 120626 | Descriptive |
| fit / contrast / belonging / L / stressed | 0.486393 [0.453682, 0.519945] | 40846 people | 120626 | Descriptive |
| fit / contrast / belonging / L / tired | 0.278363 [0.221036, 0.332389] | 40846 people | 120626 | Descriptive |
| fit / contrast / belonging / L_max | 0.486393 [0.453682, 0.519945] | 40846 people | 120626 | Descriptive |
| fit / contrast / belonging / L_min | 0.443113 [0.408796, 0.469921] | 40846 people | 120626 | Descriptive |
| fit / contrast / belonging / happier | 0.37569 [0.351923, 0.39891] | 40846 people | 120626 | Descriptive |
| fit / contrast / belonging / held | 0.444153 [0.415429, 0.473384] | 40846 people | 120626 | Descriptive |
| fit / contrast / belonging / plain | 0.553311 [0.523174, 0.583272] | 40846 people | 120626 | Descriptive |
| fit / counts / instruments | 4 | 40846 people | 120626 | Descriptive |
| fit / counts / people | 40846 | 40846 people | 120626 | Descriptive |
| fit / counts / q | 2 | 40846 people | 120626 | Descriptive |
| fit / counts / rows | 120626 | 40846 people | 120626 | Descriptive |
| fit / r_h / pain | -0.0737781 | 40846 people | 120626 | Descriptive |
| fit / r_h / sad | -0.196585 | 40846 people | 120626 | Descriptive |
| fit / r_h / stressed | -0.227458 | 40846 people | 120626 | Descriptive |
| fit / r_h / tired | -0.0790992 | 40846 people | 120626 | Descriptive |
| fit / void | 0 | 40846 people | 120626 | Descriptive |
| margin | 0.038013 | 40846 people | 120626 | Descriptive |
| smallest | 0.1 | 40846 people | 120626 | Descriptive |

**Verdict — met.** The margin and recoverable size belong to the source-specific simulated table.

**Limit.** Activities are not randomized. Each person rates episodes on one day. A mood of the moment could colour every feeling answer while leaving the judgement of meaning unchanged. No rule on these six ratings can exclude it.

**Withholding and release condition.** Only aggregate evidence is released. Individual records and scores stay local.

[Released table](W11-U31-belonging.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/U31-belonging.json)
