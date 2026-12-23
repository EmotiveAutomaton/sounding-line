# W16-PERSON-0075 · How do satisfaction and frustration move together and predict the next recorded day for each need?

**Registered prediction.** Expect negative same-day correlations and negative cross-lag slopes after accounting for persistence.

**Source and sample.** Class P. Ballou and colleagues, [openESM 0075](https://doi.org/10.5281/zenodo.21495794). Modified CC0 with no reidentification or identity linkage. See the [study protocol](../../design/stage-15/week16/PERSON-0075.md). Each person provides at least six fully observed next-day pairs on the 1 to 7 scales. Use the same pairs for all three needs. Observations count links.

**Registered quantities.** Average centered within-person covariances and regress each next-day measure on both current measures. Slopes use scale points per point. The error rival allows ten percent measurement noise and a same-day error correlation of −0.10. Compare absolute co-fluctuation in squared points against 200 Gaussian panels matched on each person’s linked sample size and covariance. Use 2,000 whole-cluster draws for 95% percentile intervals. For each source or domain, 200 synthetic normal panels check averaging at the first contrast’s cluster count. Count positive lower bounds at zero and find the first shift reaching 160 at 0, 0.1, 0.25, 0.5, 1 or 2 standard deviations.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| needs_autonomy · same-day correlation | -0.328716 [-0.36613, -0.292258] | 607 people | 10761 | Descriptive |
| needs_autonomy · satisfied to next frustrated | -0.0844984 [-0.120884, -0.0468226] | 607 people | 10761 | Descriptive |
| needs_autonomy · frustrated to next satisfied | -0.035687 [-0.0614258, -0.0119699] | 607 people | 10761 | Descriptive |
| needs_autonomy · satisfied persistence | 0.111741 [0.0766432, 0.147012] | 607 people | 10761 | Descriptive |
| needs_autonomy · frustrated persistence | 0.0950716 [0.059035, 0.131624] | 607 people | 10761 | Descriptive |
| needs_autonomy · satisfied to frustrated · error rival | -0.0893407 [-0.130625, -0.0469019] | 607 people | 10761 | Descriptive |
| needs_autonomy · frustrated to satisfied · error rival | -0.0353562 [-0.0644227, -0.00862665] | 607 people | 10761 | Descriptive |
| needs_autonomy · absolute co-fluctuation excess over matched Gaussian | 0.00948939 [-0.00166051, 0.0202074] | 607 people | 10761 | Descriptive |
| needs_competence · same-day correlation | -0.333185 [-0.369583, -0.296635] | 607 people | 10761 | Descriptive |
| needs_competence · satisfied to next frustrated | -0.0604647 [-0.0926633, -0.0263202] | 607 people | 10761 | Descriptive |
| needs_competence · frustrated to next satisfied | -0.0503512 [-0.0778311, -0.0233838] | 607 people | 10761 | Descriptive |
| needs_competence · satisfied persistence | 0.0655107 [0.0333002, 0.097598] | 607 people | 10761 | Descriptive |
| needs_competence · frustrated persistence | 0.121069 [0.0833667, 0.160453] | 607 people | 10761 | Descriptive |
| needs_competence · satisfied to frustrated · error rival | -0.0611746 [-0.0974895, -0.0228127] | 607 people | 10761 | Descriptive |
| needs_competence · frustrated to satisfied · error rival | -0.0530725 [-0.0839501, -0.0227626] | 607 people | 10761 | Descriptive |
| needs_competence · absolute co-fluctuation excess over matched Gaussian | 0.00294697 [-0.00673652, 0.0121249] | 607 people | 10761 | Descriptive |
| needs_relatedness · same-day correlation | -0.291552 [-0.32881, -0.252923] | 607 people | 10761 | Descriptive |
| needs_relatedness · satisfied to next frustrated | -0.0522814 [-0.0794672, -0.0222096] | 607 people | 10761 | Descriptive |
| needs_relatedness · frustrated to next satisfied | -0.0265566 [-0.0612644, 0.00786963] | 607 people | 10761 | Descriptive |
| needs_relatedness · satisfied persistence | 0.127856 [0.0924494, 0.16228] | 607 people | 10761 | Descriptive |
| needs_relatedness · frustrated persistence | 0.12099 [0.0668419, 0.177214] | 607 people | 10761 | Descriptive |
| needs_relatedness · satisfied to frustrated · error rival | -0.0541167 [-0.0853866, -0.0203291] | 607 people | 10761 | Descriptive |
| needs_relatedness · frustrated to satisfied · error rival | -0.0248556 [-0.0634678, 0.0142176] | 607 people | 10761 | Descriptive |
| needs_relatedness · absolute co-fluctuation excess over matched Gaussian | -0.00149377 [-0.0116795, 0.0081119] | 607 people | 10761 | Descriptive |
| autonomy · null calls | 2 | 200 panels | — | Control |
| autonomy · first shift with at least 160 calls (SD) | 0.25 | 200 panels | — | Control |
| competence · null calls | 4 | 200 panels | — | Control |
| competence · first shift with at least 160 calls (SD) | 0.25 | 200 panels | — | Control |
| relatedness · null calls | 4 | 200 panels | — | Control |
| relatedness · first shift with at least 160 calls (SD) | 0.25 | 200 panels | — | Control |

**Verdict — description.** A second linear solver checks both cross-lags. Matching covariance makes the linear comparisons insufficient to separate the Gaussian rival. The synthetic diagnostic tests averaging alone. Pursuit OPEN. Warrant DESCRIPTIVE ONLY. Exposure covers these source tasks. Art and ToMpathy cannot infer individual intent from these aggregates.

**Limit.** Consecutive self-reports among frequent respondents cannot distinguish a causal effect from correlated measurement error, omitted experiences or short-panel bias.

**Withholding and release condition.** Skip missed days and incomplete links. Release no person-level trajectories.

[Released table](W16-PERSON-0075.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK16/PERSON-0075.json)
