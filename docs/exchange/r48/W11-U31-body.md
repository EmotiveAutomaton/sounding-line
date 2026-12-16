# W11-U31-body · At equal happiness, do body activities predict more meaning?

**Registered prediction.** The registered lift is positive.

**Source and sample.** Class P. BLS American Time Use Survey Activity, Who and Well-Being, 2010, 2012, 2013 and 2021. Counts refer to the listed projection. Repeated observations and people are counted separately.

**Registered quantities.** Compared meaning at equal happiness within each person, using sadness, stress, pain and tiredness as separate instruments. Absolute correlations must reach 0.10. The minimum includes the contrast holding observed happiness fixed and each qualifying instrument estimate. The maximum uses only qualifying instruments. The comparison covers eating, exercise and personal health care compared with other activities. [Source-sized simulation](W11-U31-cal-body.md).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Smallest retained lift | 0.208115 [0.181612, 0.230155] | 40871 people | 120887 | Descriptive |
| fit / c / ols | 0.303173 | 40871 people | 120887 | Descriptive |
| fit / c / pain | -0.0473602 | 40871 people | 120887 | Descriptive |
| fit / c / sad | 0.300307 | 40871 people | 120887 | Descriptive |
| fit / c / stressed | 0.154156 | 40871 people | 120887 | Descriptive |
| fit / c / tired | 0.755477 | 40871 people | 120887 | Descriptive |
| fit / contrast / body / L / pain | 0.282988 [0.245719, 0.318832] | 40871 people | 120887 | Descriptive |
| fit / contrast / body / L / sad | 0.208727 [0.183489, 0.233509] | 40871 people | 120887 | Descriptive |
| fit / contrast / body / L / stressed | 0.239945 [0.214523, 0.264381] | 40871 people | 120887 | Descriptive |
| fit / contrast / body / L / tired | 0.111505 [0.0715054, 0.148256] | 40871 people | 120887 | Descriptive |
| fit / contrast / body / L_max | 0.239945 [0.214523, 0.264381] | 40871 people | 120887 | Descriptive |
| fit / contrast / body / L_min | 0.208115 [0.181612, 0.230155] | 40871 people | 120887 | Descriptive |
| fit / contrast / body / happier | 0.213597 [0.193707, 0.23218] | 40871 people | 120887 | Descriptive |
| fit / contrast / body / held | 0.208115 [0.184675, 0.231267] | 40871 people | 120887 | Descriptive |
| fit / contrast / body / plain | 0.272872 [0.248287, 0.297242] | 40871 people | 120887 | Descriptive |
| fit / counts / instruments | 4 | 40871 people | 120887 | Descriptive |
| fit / counts / people | 40871 | 40871 people | 120887 | Descriptive |
| fit / counts / q | 1 | 40871 people | 120887 | Descriptive |
| fit / counts / rows | 120887 | 40871 people | 120887 | Descriptive |
| fit / r_h / pain | -0.0765578 | 40871 people | 120887 | Descriptive |
| fit / r_h / sad | -0.197116 | 40871 people | 120887 | Descriptive |
| fit / r_h / stressed | -0.226657 | 40871 people | 120887 | Descriptive |
| fit / r_h / tired | -0.0780129 | 40871 people | 120887 | Descriptive |
| fit / void | 0 | 40871 people | 120887 | Descriptive |
| margin | 0.044797 | 40871 people | 120887 | Descriptive |
| smallest | 0.1 | 40871 people | 120887 | Descriptive |

**Verdict — met.** The margin and recoverable size belong to the source-specific simulated table.

**Limit.** Activities are not randomized. Each person rates episodes on one day. A mood of the moment could colour every feeling answer while leaving the judgement of meaning unchanged. No rule on these six ratings can exclude it.

**Withholding and release condition.** Only aggregate evidence is released. Individual records and scores stay local.

[Released table](W11-U31-body.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/U31-body.json)
