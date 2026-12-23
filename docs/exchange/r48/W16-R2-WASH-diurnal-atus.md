# W16-R2-WASH-diurnal-atus · How do ratings vary with clock time and waking, and how closely do physiological changes follow film ratings?

**Registered prediction.** The time terms may separate on common activity support. Surprise should align more closely with subsequent than preceding conductance rises.

**Source and sample.** Class P. [BLS ATUS](https://www.bls.gov/tus/), public domain. OpenNeuro [ds004892](https://openneuro.org/datasets/ds004892) and [ds004872](https://openneuro.org/datasets/ds004872), CC0. See the [study protocol](../../design/stage-15/week16/R2-WASH-diurnal-atus.md). Start from 121,644 positive-weight episodes with valid meaning and happiness ratings. Require observed early sleep and common support for all four ratings. Film observations count matched viewer and film sessions passing both clock checks.

**Registered quantities.** Use episode weights with equal years. Remove year by activity by company means. Fit 24-hour harmonics and saturating time awake. Resample linearized whole-diary scores. For each film fit standardized rises before and after surprise adjusting for anxiety and drift. Regress log pulse RMSSD on two anxiety blocks, its own preceding value and drift. Report one minus the 30-second lag coefficient. Give each viewer equal weight. Use 2,000 whole-person draws for 95% percentile intervals. For each source use 200 synthetic normal panels with up to 512 clusters. Count positive lower bounds at zero and find the first shift reaching 160 at 0, 0.1, 0.25, 0.5, 1 or 2 standard deviations.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| ATUS WUTIRED · 24 h sine | 0.107273 [0.0279331, 0.182908] | 36073 people | 88634 | Descriptive |
| ATUS WUTIRED · 24 h cosine | 0.360491 [0.287362, 0.436446] | 36073 people | 88634 | Descriptive |
| ATUS WUTIRED · wake pressure per 0.1 | 0.180408 [0.139558, 0.220506] | 36073 people | 88634 | Descriptive |
| ATUS WUSTRESS · 24 h sine | 0.0411581 [-0.0282637, 0.112943] | 36073 people | 88634 | Descriptive |
| ATUS WUSTRESS · 24 h cosine | -0.0894844 [-0.157707, -0.0224059] | 36073 people | 88634 | Descriptive |
| ATUS WUSTRESS · wake pressure per 0.1 | 0.03713 [0.00108282, 0.0729712] | 36073 people | 88634 | Descriptive |
| ATUS WUHAPPY · 24 h sine | 0.145509 [0.0745547, 0.217276] | 36073 people | 88634 | Descriptive |
| ATUS WUHAPPY · 24 h cosine | -0.177684 [-0.241933, -0.113938] | 36073 people | 88634 | Descriptive |
| ATUS WUHAPPY · wake pressure per 0.1 | 0.0598188 [0.022379, 0.096447] | 36073 people | 88634 | Descriptive |
| ATUS WUMEANING · 24 h sine | 0.248278 [0.164381, 0.323973] | 36073 people | 88634 | Descriptive |
| ATUS WUMEANING · 24 h cosine | -0.144894 [-0.223054, -0.0701656] | 36073 people | 88634 | Descriptive |
| ATUS WUMEANING · wake pressure per 0.1 | 0.120474 [0.0797759, 0.160388] | 36073 people | 88634 | Descriptive |
| recorded seconds · EDA rise after surprise | 0.00708174 [-0.0103178, 0.026039] | 29 people | 267 | Descriptive |
| recorded seconds · EDA rise before surprise | 0.0168035 [-0.00046803, 0.0349915] | 29 people | 267 | Descriptive |
| recorded seconds · EDA after minus before | -0.00972175 [-0.0188021, -0.000642923] | 29 people | 267 | Descriptive |
| recorded seconds · pulse log RMSSD on current anxiety | -0.00577836 [-0.0467922, 0.0382445] | 29 people | 267 | Descriptive |
| recorded seconds · pulse log RMSSD on preceding anxiety | -0.0421897 [-0.0829038, -0.00047395] | 29 people | 267 | Descriptive |
| recorded seconds · pulse variability 30 s loss of persistence | 1.03435 [0.970929, 1.09187] | 29 people | 267 | Descriptive |
| sampling index · EDA rise after surprise | -0.0162927 [-0.0271933, -0.00529493] | 29 people | 267 | Descriptive |
| sampling index · EDA rise before surprise | -0.016932 [-0.0291713, -0.00387206] | 29 people | 267 | Descriptive |
| sampling index · EDA after minus before | 0.000639325 [-0.00648779, 0.00754067] | 29 people | 267 | Descriptive |
| sampling index · pulse log RMSSD on current anxiety | -0.0275954 [-0.0681761, 0.0119491] | 29 people | 267 | Descriptive |
| sampling index · pulse log RMSSD on preceding anxiety | -0.0182085 [-0.0549629, 0.0159077] | 29 people | 267 | Descriptive |
| sampling index · pulse variability 30 s loss of persistence | 1.0167 [0.961165, 1.06721] | 29 people | 267 | Descriptive |
| atus · null calls | 3 | 200 panels | — | Control |
| atus · first shift with at least 160 calls (SD) | 0.25 | 200 panels | — | Control |
| films · null calls | 7 | 200 panels | — | Control |
| films · first shift with at least 160 calls (SD) | 1 | 200 panels | — | Control |

**Verdict — description.** Known coefficients, a rise delayed by two seconds, flat pulse, broken clocks and equal sample clocks tested the reader. Two film clocks check timing sensitivity. The synthetic diagnostic tests averaging alone. Pursuit OPEN. Warrant DESCRIPTIVE ONLY. Exposure covers these source tasks. Art and ToMpathy cannot infer individual intent from these aggregates.

**Limit.** A 04:00 diary boundary and reported sleep approximate time awake. Time of day and wake pressure are correlated. Film annotations describe the stimulus. Skin conductance and pulse timing are motion-sensitive proxies. Loss of pulse persistence is neither an ECG measure nor an identified rate of stress decay. The two sample clocks are sensitivity analyses.

**Withholding and release condition.** Omit unobserved wake times, thin strata, unmatched sessions and unusable pulse blocks. Keep individual responses and signals local.

[Released table](W16-R2-WASH-diurnal-atus.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK16/R2-WASH-diurnal-atus.json)
