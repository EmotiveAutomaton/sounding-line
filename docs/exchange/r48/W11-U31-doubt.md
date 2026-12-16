# W11-U31-doubt · Is the body contrast near zero after accounting for company and skilled activity?

**Registered prediction.** Both extreme intervals lie inside the calibrated band around zero, with no positive lift meeting the margin.

**Source and sample.** Class P. BLS American Time Use Survey Activity, Who and Well-Being, 2010, 2012, 2013 and 2021. Counts refer to the listed projection. Repeated observations and people are counted separately.

**Registered quantities.** Compared meaning at equal happiness within each person, using sadness, stress, pain and tiredness as separate instruments. Absolute correlations must reach 0.10. The minimum includes the contrast holding observed happiness fixed and each qualifying instrument estimate. The maximum uses only qualifying instruments. The comparison covers body activities after accounting for company, solitude, skilled activity and television. [Source-sized simulation](W11-U31-cal-body.md).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Smallest retained lift | 0.118049 [0.0902512, 0.142544] | 40846 people | 120626 | Descriptive |
| fit / c / ols | 0.290912 | 40846 people | 120626 | Descriptive |
| fit / c / pain | -0.063325 | 40846 people | 120626 | Descriptive |
| fit / c / sad | 0.292859 | 40846 people | 120626 | Descriptive |
| fit / c / stressed | 0.24381 | 40846 people | 120626 | Descriptive |
| fit / c / tired | 0.586832 | 40846 people | 120626 | Descriptive |
| fit / contrast / doubt / L / pain | 0.158035 [0.128249, 0.189952] | 40846 people | 120626 | Descriptive |
| fit / contrast / doubt / L / sad | 0.118049 [0.090766, 0.144021] | 40846 people | 120626 | Descriptive |
| fit / contrast / doubt / L / stressed | 0.123555 [0.0971049, 0.148739] | 40846 people | 120626 | Descriptive |
| fit / contrast / doubt / L / tired | 0.0850464 [0.0554856, 0.113402] | 40846 people | 120626 | Descriptive |
| fit / contrast / doubt / L_max | 0.123555 [0.0971049, 0.148974] | 40846 people | 120626 | Descriptive |
| fit / contrast / doubt / L_min | 0.118049 [0.0902512, 0.142544] | 40846 people | 120626 | Descriptive |
| fit / contrast / doubt / happier | 0.112263 [0.0915988, 0.131756] | 40846 people | 120626 | Descriptive |
| fit / contrast / doubt / held | 0.118267 [0.0921361, 0.143649] | 40846 people | 120626 | Descriptive |
| fit / contrast / doubt / plain | 0.150926 [0.12436, 0.176796] | 40846 people | 120626 | Descriptive |
| fit / counts / instruments | 4 | 40846 people | 120626 | Descriptive |
| fit / counts / people | 40846 | 40846 people | 120626 | Descriptive |
| fit / counts / q | 5 | 40846 people | 120626 | Descriptive |
| fit / counts / rows | 120626 | 40846 people | 120626 | Descriptive |
| fit / r_h / pain | -0.0699654 | 40846 people | 120626 | Descriptive |
| fit / r_h / sad | -0.193004 | 40846 people | 120626 | Descriptive |
| fit / r_h / stressed | -0.215576 | 40846 people | 120626 | Descriptive |
| fit / r_h / tired | -0.0765213 | 40846 people | 120626 | Descriptive |
| fit / void | 0 | 40846 people | 120626 | Descriptive |
| margin | 0.044797 | 40846 people | 120626 | Descriptive |
| smallest | 0.1 | 40846 people | 120626 | Descriptive |

**Verdict — missed.** The margin and recoverable size belong to the source-specific simulated table. A lift crossed the registered positive margin. The near-zero rule therefore fails. The comparison band extends 0.1 points either side of zero.

**Limit.** Activities are not randomized. Each person rates episodes on one day. A mood of the moment could colour every feeling answer while leaving the judgement of meaning unchanged. No rule on these six ratings can exclude it.

**Withholding and release condition.** Only aggregate evidence is released. Individual records and scores stay local.

[Released table](W11-U31-doubt.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/U31-doubt.json)
