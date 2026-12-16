# W11-U31-competence · At equal happiness, do skilled activities predict more meaning than television?

**Registered prediction.** The registered lift is positive.

**Source and sample.** Class P. BLS American Time Use Survey Activity, Who and Well-Being, 2010, 2012, 2013 and 2021. Counts refer to the listed projection. Repeated observations and people are counted separately.

**Registered quantities.** Compared meaning at equal happiness within each person, using sadness, stress, pain and tiredness as separate instruments. Absolute correlations must reach 0.10. The minimum includes the contrast holding observed happiness fixed and each qualifying instrument estimate. The maximum uses only qualifying instruments. The comparison covers work, study or skilled household tasks compared with television. [Source-sized simulation](W11-U31-cal-competence.md).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Smallest retained lift | 0.853853 [0.804774, 0.902361] | 40871 people | 120887 | Descriptive |
| fit / c / ols | 0.312154 | 40871 people | 120887 | Descriptive |
| fit / c / pain | 0.00196731 | 40871 people | 120887 | Descriptive |
| fit / c / sad | 0.319836 | 40871 people | 120887 | Descriptive |
| fit / c / stressed | 0.270004 | 40871 people | 120887 | Descriptive |
| fit / c / tired | 0.617628 | 40871 people | 120887 | Descriptive |
| fit / contrast / competence / L / pain | 0.781222 [0.719692, 0.839953] | 40871 people | 120887 | Descriptive |
| fit / contrast / competence / L / sad | 0.867356 [0.8184, 0.915829] | 40871 people | 120887 | Descriptive |
| fit / contrast / competence / L / stressed | 0.853853 [0.804774, 0.903096] | 40871 people | 120887 | Descriptive |
| fit / contrast / competence / L / tired | 0.948049 [0.889767, 1.00665] | 40871 people | 120887 | Descriptive |
| fit / contrast / competence / L_max | 0.867356 [0.8184, 0.915974] | 40871 people | 120887 | Descriptive |
| fit / contrast / competence / L_min | 0.853853 [0.804774, 0.902361] | 40871 people | 120887 | Descriptive |
| fit / contrast / competence / happier | -0.270973 [-0.310584, -0.232362] | 40871 people | 120887 | Descriptive |
| fit / contrast / competence / held | 0.865274 [0.817678, 0.912498] | 40871 people | 120887 | Descriptive |
| fit / contrast / competence / plain | 0.780689 [0.733019, 0.82983] | 40871 people | 120887 | Descriptive |
| fit / counts / instruments | 4 | 40871 people | 120887 | Descriptive |
| fit / counts / people | 40871 | 40871 people | 120887 | Descriptive |
| fit / counts / q | 2 | 40871 people | 120887 | Descriptive |
| fit / counts / rows | 120887 | 40871 people | 120887 | Descriptive |
| fit / r_h / pain | -0.0718047 | 40871 people | 120887 | Descriptive |
| fit / r_h / sad | -0.195547 | 40871 people | 120887 | Descriptive |
| fit / r_h / stressed | -0.21872 | 40871 people | 120887 | Descriptive |
| fit / r_h / tired | -0.0779865 | 40871 people | 120887 | Descriptive |
| fit / void | 0 | 40871 people | 120887 | Descriptive |
| margin | 0.049239 | 40871 people | 120887 | Descriptive |
| smallest | 0.1 | 40871 people | 120887 | Descriptive |

**Verdict — met.** The margin and recoverable size belong to the source-specific simulated table.

**Limit.** Activities are not randomized. Each person rates episodes on one day. A mood of the moment could colour every feeling answer while leaving the judgement of meaning unchanged. No rule on these six ratings can exclude it.

**Withholding and release condition.** Only aggregate evidence is released. Individual records and scores stay local.

[Released table](W11-U31-competence.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/U31-competence.json)
