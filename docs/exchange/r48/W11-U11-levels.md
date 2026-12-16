# W11-U11-levels · How much do personal response patterns add to trait forecasts from average ratings?

**Registered prediction.** Measure the change in held-out variance explained for each trait.

**Source and sample.** Class P. OpenESM Wave 1, diary 0057. Participants with a saved T21 fit and the relevant trait score. Counts refer to the listed projection. Repeated observations and people are counted separately.

**Registered quantities.** Compared ten-fold ridge forecasts for the same people using 15 outcome means and six feature means, then adding the average dial and six split components over both halves. Used training-fold standardization, a unit penalty and an unpenalized intercept. Refit both models in 200 whole-person draws with each person assigned to a fixed fold. Seed zero.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| cells / Agreeableness / gain | -0.0129322 [-0.0376498, 0.00286498] | 906 people | — | Descriptive |
| cells / Agreeableness / means | 0.0724443 [-0.00454721, 0.093857] | 906 people | — | Descriptive |
| cells / Agreeableness / people | 906 | 906 people | — | Descriptive |
| cells / Agreeableness / with weights | 0.0595122 [-0.0417794, 0.0798382] | 906 people | — | Descriptive |
| cells / Conscientiousness / gain | 0.000361114 [-0.0245513, 0.0163312] | 906 people | — | Descriptive |
| cells / Conscientiousness / means | -0.00990691 [-0.0850535, 0.000547858] | 906 people | — | Descriptive |
| cells / Conscientiousness / people | 906 | 906 people | — | Descriptive |
| cells / Conscientiousness / with weights | -0.0095458 [-0.0944314, -0.0027023] | 906 people | — | Descriptive |
| cells / Extraversion / gain | -0.0134107 [-0.0385804, -0.00392064] | 906 people | — | Descriptive |
| cells / Extraversion / means | 0.0643129 [-0.0150785, 0.0882985] | 906 people | — | Descriptive |
| cells / Extraversion / people | 906 | 906 people | — | Descriptive |
| cells / Extraversion / with weights | 0.0509021 [-0.0396099, 0.067686] | 906 people | — | Descriptive |
| cells / Neuroticism / gain | -0.0033645 [-0.0224177, 0.00838222] | 906 people | — | Descriptive |
| cells / Neuroticism / means | 0.233138 [0.142904, 0.271408] | 906 people | — | Descriptive |
| cells / Neuroticism / people | 906 | 906 people | — | Descriptive |
| cells / Neuroticism / with weights | 0.229773 [0.132558, 0.267278] | 906 people | — | Descriptive |
| cells / Openness / gain | -0.00748957 [-0.035, 0.00892762] | 906 people | — | Descriptive |
| cells / Openness / means | 0.0272942 [-0.0461278, 0.0480942] | 906 people | — | Descriptive |
| cells / Openness / people | 906 | 906 people | — | Descriptive |
| cells / Openness / with weights | 0.0198046 [-0.0683191, 0.0438778] | 906 people | — | Descriptive |

**Verdict — descriptive.** Gain is the second held-out share of variance explained less the first.

**Limit.** This describes people with a saved fit and a completed trait scale. Diary means and personal weights can both reflect which situations they encountered. The saved weight estimates share a common reference fit.

**Withholding and release condition.** Only aggregate evidence is released. Individual records and scores stay local.

[Released table](W11-U11-levels.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/U11-levels.json)
