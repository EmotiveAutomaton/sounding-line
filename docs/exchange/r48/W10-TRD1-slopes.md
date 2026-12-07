# W10-TRD1-slopes · Do baseline traits track repeatable personal responses to need shortfalls?

**Registered prediction.** Read a trait association only if the lower bound for corrected between-half slope repeatability reaches 0.70.

**Source and sample.** Class P. Ryvkina et al., EMOTIONS Study 2 and openESM 0057. [Scoring and slope binding](../../design/stage-15/week10/TRD1_SLOPES_BINDING.md). 1,515 participants supplied 29,359 eligible interaction prompts. All-data personal slopes were identifiable for 690 people and both halves for 324.

**Registered quantities.** Fit mean momentary sadness, anger and shame jointly on four shortfall ratings using the supplied person-slope operator. Split whole study days chronologically. Use 2,000 whole-person resamples and shuffle intact trait profiles across people 200 times.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Competence / raw half-to-half correlation | 0.172146 [0.0477678, 0.284851] | 324 people | — | Descriptive |
| Competence / corrected repeatability | 0.293727 [0.0911802, 0.443399] | 324 people | — | Descriptive |
| Respect / raw half-to-half correlation | 0.11737 [0.00284794, 0.230014] | 324 people | — | Descriptive |
| Respect / corrected repeatability | 0.210083 [0.0056797, 0.374002] | 324 people | — | Descriptive |
| Belonging / raw half-to-half correlation | 0.232748 [0.121335, 0.336493] | 324 people | — | Descriptive |
| Belonging / corrected repeatability | 0.377608 [0.216411, 0.503547] | 324 people | — | Descriptive |
| Stress / raw half-to-half correlation | 0.0857432 [-0.026008, 0.197177] | 324 people | — | Descriptive |
| Stress / corrected repeatability | 0.157944 [-0.053405, 0.329403] | 324 people | — | Descriptive |
| Identifiable all-data slopes | 690 | 1515 people | 29359 | Support |
| Identifiable slopes in both halves | 324 | 1515 people | — | Support |
| Trait associations eligible for interpretation | 0 | 20 trait and slope pairs | — | Support |

**Verdict — no slope met the repeatability floor.** All four corrected repeatability intervals ended below 0.70. None of the 20 trait-by-slope cells was eligible for a reading. Permuting trait profiles leaves slope repeatability fixed.

**Limit.** Short and uneven personal series constrain reliability. Missing evidence about weights cannot establish equal weights across people. Dörendahl et al. (2021) studied associations of questionnaire motives with traits.

**Withholding and release condition.** No trait-by-slope estimate passed the prespecified measurement gate. All four reliability intervals are filed.

[Released table](W10-TRD1-slopes.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/TRD1-slopes.json)
