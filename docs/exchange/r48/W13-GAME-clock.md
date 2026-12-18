# W13-GAME-clock · Does the returning-player clock permit a forecast before each choice?

**Registered prediction.** An earlier rating might improve the next decision forecast after controlling for choices and outcomes.

**Source and sample.** Class P. [Source and design](../../design/stage-15/week13/DESIGN.md). Rutledge phone game, eligible returning players only. The first-play panel is not added.

**Registered quantities.** Order by verified play counter then trial. Baseline is visible at entry. Every later rating and outcome enters only after its trial. Perturb outcome, response, rating and latency at trial eleven. [Operator](../../../runners/drive/cards/week13_heads.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| players | 15463 |  people | — | Descriptive |
| plays | 59291 |  plays | — | Descriptive |
| trials | 1.77873e+06 |  trials | — | Descriptive |
| previous_row_has_rating | 652201 |  trials | — | Descriptive |
| first_row_baselines | 59291 |  plays | — | Descriptive |
| previous_row_has_post_trial_rating | 592910 |  trials | — | Descriptive |
| gain | 652201 |  trials | — | Descriptive |
| loss | 652201 |  trials | — | Descriptive |
| mixed | 474328 |  trials | — | Descriptive |
| other_signs | 0 |  trials | — | Descriptive |
| choice_rt | 1.77873e+06 |  trials | — | Descriptive |
| finite_outcomes | 1.77873e+06 |  trials | — | Descriptive |
| recorded_starts_match_pretrial | 64232 |  trials | — | Descriptive |
| missing time | 0 |  trials | — | Descriptive |
| nonpositive time | 1 |  trials | — | Descriptive |
| baseline only | 177873 |  decisions | — | Descriptive |
| at least four plays | 4240 |  people | — | Descriptive |
| development RT quantile 0.01 | 0.906 |  source clock units | — | Descriptive |
| development RT quantile 0.5 | 2.701 |  source clock units | — | Descriptive |
| development RT quantile 0.99 | 14.051 |  source clock units | — | Descriptive |

**Verdict — description.** The source was already inspected. This comparison carries no fresh confirmation.

**Limit.** Reconstructed accumulated increments need not equal the displayed balance. Device effects are not inferred. No time exclusions at binding.

**Withholding and release condition.** Source records, private keys and individual predictions stay local. Only aggregates and invented examples are released.

[Released table](W13-GAME-clock.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK13/GAME-clock.json)
