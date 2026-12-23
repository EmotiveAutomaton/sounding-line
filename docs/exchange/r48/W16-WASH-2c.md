# W16-WASH-2c · Do energy and anxiety change together on coffee days, and do overnight changes in the hormone ratio track changes in beat intervals?

**Registered prediction.** The row predicted higher positive_energy and state_anxiety with coffee. The private case prediction concerned slowing during a taper. The paired diary question lacks support.

**Source and sample.** Class P. [Jang (2024)](https://doi.org/10.1038/s41597-024-04147-6), openESM 0017 under CC BY 4.0. Rossi et al., [MMASH 1.0.0](https://doi.org/10.13026/cerq-fc86), PhysioNet under ODbL 1.0. The [single-case study](https://osf.io/j4fg8/) under CC BY 4.0 remains local. The diary contains 43 people with dated responses. Use in-range state_anxiety scores only, without carrying answers forward. The MMASH comparisons require both assay samples, sleep, state anxiety and two eligible beat windows for the same person. Size counts distinct people. Observations count paired days in the diary and two sample occasions per person in MMASH.

**Registered quantities.** The [analysis plan](../../design/stage-15/week16/WASH_2C.md) specifies person-centered standardized slopes, personal correlations and an adjusted coffee check. Coffee compares code 1 with 0. hr_acrophase drift uses consecutive days and assumes hours. MMASH uses wake minus bedtime log cortisol over melatonin and last minus first sleep hour log RMSSD, a measure of beat variation. The change regression allows random slopes and a common waking shift. Intervals use 2,000 whole-person draws. Controls show central ranges over 200 Gaussian or correlated-error panels.

0017 · positive_energy · coffee · mean personal r: 0.269547 [0.14121, 0.412041] (20 people).

<details><summary>All 55 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| 0017 · positive_energy · coffee · mean personal r | 0.269547 [0.14121, 0.412041] | 20 people | 2514 | Descriptive |
| 0017 · positive_energy · coffee · random slope | 0.248444 [0.127314, 0.387812] | 20 people | 2514 | Descriptive |
| 0017 · positive_energy · coffee · mean personal r with three or more dates | 0.269547 [0.146029, 0.405222] | 20 people | 2514 | Descriptive |
| 0017 · positive_energy · sleep_duration · mean personal r | -0.0772809 [-0.148031, -0.0154399] | 31 people | 3249 | Descriptive |
| 0017 · positive_energy · sleep_duration · random slope | -0.0341978 [-0.0602566, -0.0077686] | 31 people | 3249 | Descriptive |
| 0017 · positive_energy · sleep_duration · mean personal r with three or more dates | -0.0772809 [-0.145812, -0.0150611] | 31 people | 3249 | Descriptive |
| 0017 · positive_energy · hr_acrophase drift · mean personal r | -0.0136843 [-0.0503138, 0.0234074] | 30 people | 2909 | Descriptive |
| 0017 · positive_energy · hr_acrophase drift · random slope | 0.011423 [-0.0148455, 0.0360508] | 30 people | 2909 | Descriptive |
| 0017 · positive_energy · hr_acrophase drift · mean personal r with three or more dates | -0.0136843 [-0.048659, 0.0207546] | 30 people | 2909 | Descriptive |
| 0017 · positive_energy · coffee adjusted · mean personal r | 0.327154 [0.188201, 0.47797] | 17 people | 1860 | Descriptive |
| 0017 · positive_energy · coffee adjusted · random slope | 0.276735 [0.143987, 0.430934] | 17 people | 1860 | Descriptive |
| 0017 · positive_energy · coffee adjusted · mean personal r with three or more dates | 0.327154 [0.183777, 0.481144] | 17 people | 1860 | Descriptive |
| 0017 · state_anxiety · sleep_duration · mean personal r | 0.0136256 [-0.288519, 0.321094] | 21 people | 82 | Descriptive |
| 0017 · state_anxiety · sleep_duration · random slope | -0.0400014 [-0.261388, 0.207116] | 21 people | 82 | Descriptive |
| 0017 · state_anxiety · hr_acrophase drift · mean personal r | -0.442676 [-0.72417, -0.11475] | 19 people | 67 | Descriptive |
| 0017 · state_anxiety · hr_acrophase drift · random slope | -0.273516 [-0.550506, -0.0448903] | 19 people | 67 | Descriptive |
| MMASH · log ratio change | 1.26172 [0.770448, 1.67349] | 13 people | 26 | Descriptive |
| MMASH · STAI1 · correlation with log ratio change | 0.148556 [-0.478135, 0.616336] | 13 people | 26 | Descriptive |
| MMASH · Total Sleep Time (TST) · correlation with log ratio change | -0.259779 [-0.555709, 0.222949] | 13 people | 26 | Descriptive |
| MMASH · log RMSSD change · correlation with log ratio change | 0.135038 [-0.294076, 0.747548] | 13 people | 26 | Descriptive |
| MMASH · log RMSSD random slope | 0.0288051 [-0.389081, 0.30315] | 13 people | 26 | Descriptive |
| 0017 · positive_energy · coffee · mean personal r · Gaussian | 0.177016 [0.128887, 0.225494] | 20 people | 2514 | Control |
| 0017 · positive_energy · coffee · mean personal r · correlated noise | 0.23994 [0.221885, 0.260562] | 20 people | 2514 | Control |
| 0017 · positive_energy · coffee · random slope · Gaussian | 0.178906 [0.14421, 0.213849] | 20 people | 2514 | Control |
| 0017 · positive_energy · coffee · random slope · correlated noise | 0.217279 [0.199898, 0.236548] | 20 people | 2514 | Control |
| 0017 · positive_energy · sleep_duration · mean personal r · Gaussian | -0.0362813 [-0.0992312, 0.0287926] | 31 people | 3249 | Control |
| 0017 · positive_energy · sleep_duration · mean personal r · correlated noise | -0.079045 [-0.100547, -0.054027] | 31 people | 3249 | Control |
| 0017 · positive_energy · sleep_duration · random slope · Gaussian | -0.033695 [-0.069065, 0.000218061] | 31 people | 3249 | Control |
| 0017 · positive_energy · sleep_duration · random slope · correlated noise | -0.0399601 [-0.0537006, -0.0277149] | 31 people | 3249 | Control |
| 0017 · positive_energy · hr_acrophase drift · mean personal r · Gaussian | 0.00962162 [-0.0624914, 0.0674649] | 30 people | 2909 | Control |
| 0017 · positive_energy · hr_acrophase drift · mean personal r · correlated noise | -0.0199954 [-0.0451403, 0.00561735] | 30 people | 2909 | Control |
| 0017 · positive_energy · hr_acrophase drift · random slope · Gaussian | 0.0114401 [-0.0297105, 0.0425944] | 30 people | 2909 | Control |
| 0017 · positive_energy · hr_acrophase drift · random slope · correlated noise | 0.00240051 [-0.0130031, 0.0166024] | 30 people | 2909 | Control |
| 0017 · positive_energy · coffee adjusted · mean personal r · Gaussian | 0.180649 [0.10825, 0.25111] | 17 people | 1860 | Control |
| 0017 · positive_energy · coffee adjusted · mean personal r · correlated noise | 0.29432 [0.269352, 0.315763] | 17 people | 1860 | Control |
| 0017 · positive_energy · coffee adjusted · random slope · Gaussian | 0.177323 [0.136257, 0.222636] | 17 people | 1860 | Control |
| 0017 · positive_energy · coffee adjusted · random slope · correlated noise | 0.241057 [0.218534, 0.260049] | 17 people | 1860 | Control |
| 0017 · state_anxiety · sleep_duration · mean personal r · Gaussian | -0.0191359 [-0.294044, 0.250584] | 21 people | 82 | Control |
| 0017 · state_anxiety · sleep_duration · mean personal r · correlated noise | 0.0113754 [-0.0502854, 0.0767616] | 21 people | 82 | Control |
| 0017 · state_anxiety · sleep_duration · random slope · Gaussian | -0.0221353 [-0.243934, 0.179868] | 21 people | 82 | Control |
| 0017 · state_anxiety · sleep_duration · random slope · correlated noise | -0.0390184 [-0.109871, 0.0504533] | 21 people | 82 | Control |
| 0017 · state_anxiety · hr_acrophase drift · mean personal r · Gaussian | -0.208431 [-0.5599, 0.161289] | 19 people | 67 | Control |
| 0017 · state_anxiety · hr_acrophase drift · mean personal r · correlated noise | -0.438968 [-0.500101, -0.375481] | 19 people | 67 | Control |
| 0017 · state_anxiety · hr_acrophase drift · random slope · Gaussian | -0.228699 [-0.496596, 0.0888238] | 19 people | 67 | Control |
| 0017 · state_anxiety · hr_acrophase drift · random slope · correlated noise | -0.267901 [-0.375288, -0.170075] | 19 people | 67 | Control |
| MMASH · log ratio change · Gaussian | 1.26061 [0.79246, 1.80091] | 13 people | 26 | Control |
| MMASH · log ratio change · correlated noise | 1.25931 [1.06785, 1.48881] | 13 people | 26 | Control |
| MMASH · STAI1 · correlation with log ratio change · Gaussian | 0.141542 [-0.512978, 0.668079] | 13 people | 26 | Control |
| MMASH · STAI1 · correlation with log ratio change · correlated noise | 0.134547 [-0.0454971, 0.350847] | 13 people | 26 | Control |
| MMASH · Total Sleep Time (TST) · correlation with log ratio change · Gaussian | -0.272588 [-0.711845, 0.319436] | 13 people | 26 | Control |
| MMASH · Total Sleep Time (TST) · correlation with log ratio change · correlated noise | -0.253281 [-0.461436, -0.0460002] | 13 people | 26 | Control |
| MMASH · log RMSSD change · correlation with log ratio change · Gaussian | 0.115895 [-0.499239, 0.65859] | 13 people | 26 | Control |
| MMASH · log RMSSD change · correlation with log ratio change · correlated noise | 0.117709 [-0.0943482, 0.319519] | 13 people | 26 | Control |
| MMASH · log RMSSD random slope · Gaussian | 0.0806045 [-0.316141, 0.456554] | 13 people | 26 | Control |
| MMASH · log RMSSD random slope · correlated noise | 0.0576548 [-0.0894932, 0.218988] | 13 people | 26 | Control |

</details>

**Verdict — description.** The [shared calibration](W16-WASH-2-cal.md) failed the two session checks. The stationary lag screen passed. The diary cannot resolve the paired prediction. Pursuit STALLED. Warrant DESCRIPTIVE ONLY. Art and ToMpathy cannot infer a causal Stress effect.

**Limit.** The coffee wording and rating anchors are unclear. The timing convention and standardized associations cannot establish changes caused by caffeine or a hormonal mechanism.

**Withholding and release condition.** Insufficient within-person support for 0017 menstruation with positive_energy, 0017 coffee with state_anxiety, 0017 menstruation with state_anxiety, 0017 coffee adjusted with state_anxiety. The case was checked on the workstation with 20-prompt mean blocks. No individual measurement, case estimate or phase summary is released. The provider’s study design is the only public case information.

[Released table](W16-WASH-2c.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK16/WASH-2c.json)
