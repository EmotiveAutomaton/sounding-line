# W9-TOP1-registered-writers · Does a held-out writer’s topic mix predict the five trait scores?

**Registered prediction.** Each trait prediction exceeds its whole-writer shuffled reference band.

**Source and sample.** Class S. PANDORA, Gjurković et al. (2021), original author-delivered archives, frozen TP72 representation. 868 previously admitted writers, 100 comments each.

**Registered quantities.** Fit 32 topics on training writers in each of five folds. Predict the held-out writers with ridge regression. The table uses whole-writer intervals and 200 score shuffles.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Extraversion / held-out correlation | 0.160503 [0.0919179, 0.225805] | 868 people | — | Predicted direction |
| Extraversion / shuffle band lower | -0.119377 | 868 people | — | Descriptive |
| Extraversion / shuffle band upper | 0.0663047 | 868 people | — | Descriptive |
| Extraversion / split-half | 0.777233 | 868 people | — | Descriptive |
| Extraversion / ceiling | 0.93523 | 868 people | — | Descriptive |
| Agreeableness / held-out correlation | 0.134566 [0.0670993, 0.198158] | 868 people | — | Predicted direction |
| Agreeableness / shuffle band lower | -0.114842 | 868 people | — | Descriptive |
| Agreeableness / shuffle band upper | 0.0572361 | 868 people | — | Descriptive |
| Agreeableness / split-half | 0.712835 | 868 people | — | Descriptive |
| Agreeableness / ceiling | 0.91233 | 868 people | — | Descriptive |
| Openness / held-out correlation | 0.10997 [0.0427629, 0.172605] | 868 people | — | Predicted direction |
| Openness / shuffle band lower | -0.087842 | 868 people | — | Descriptive |
| Openness / shuffle band upper | 0.0764738 | 868 people | — | Descriptive |
| Openness / split-half | 0.740623 | 868 people | — | Descriptive |
| Openness / ceiling | 0.922489 | 868 people | — | Descriptive |
| Conscientiousness / held-out correlation | 0.0904518 [0.0203132, 0.15579] | 868 people | — | Predicted direction |
| Conscientiousness / shuffle band lower | -0.0944672 | 868 people | — | Descriptive |
| Conscientiousness / shuffle band upper | 0.0738434 | 868 people | — | Descriptive |
| Conscientiousness / split-half | 0.746706 | 868 people | — | Descriptive |
| Conscientiousness / ceiling | 0.924655 | 868 people | — | Descriptive |
| Neuroticism / held-out correlation | 0.106156 [0.0398517, 0.168727] | 868 people | — | Predicted direction |
| Neuroticism / shuffle band lower | -0.0989991 | 868 people | — | Descriptive |
| Neuroticism / shuffle band upper | 0.0661982 | 868 people | — | Descriptive |
| Neuroticism / split-half | 0.708871 | 868 people | — | Descriptive |
| Neuroticism / ceiling | 0.910844 | 868 people | — | Descriptive |

**Verdict — 5 of 5 released traits met the registered comparison.** The installed selector released 5 cells from their common roster. extraversion met, agreeableness met, openness met, conscientiousness met, neuroticism met. Each met comparison has a positive lower confidence limit and an estimate above its own shuffled-writer upper limit.

**Limit.** Topics are regions of an unread vector space. The study covers one site and 100 sampled comments per writer.

**Withholding and release condition.** Only the approved aggregate table and its scope are reported.

[Released table](W9-TOP1-registered-writers.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK9/TOP1-registered-writers.json) · [Retained reporting terms and source credits](../../design/stage-15/R48_SOURCE_TERMS.md)
