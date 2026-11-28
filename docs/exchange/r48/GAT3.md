# GAT3 · Did other raters’ judgments of ambition and intelligence predict a yes?

**Registered prediction.** The rank reading predicts a positive ambition coefficient. Intelligence alone and neither coefficient clearing zero are the two registered alternatives.

**Source and sample.** Class P. The keyed Columbia Speed Dating Experiment. A choice was the rater’s decision to meet the partner again. Each partner’s consensus rating excluded the deciding rater. 8,368 dates, 551 raters and 551 partners in the registered fit. The liking-adjusted description covered 8,120 dates.

**Registered quantities.** The linear probability model compares choices within rater, holding the other consensus ratings fixed. Each predictor uses the original rating points. The registered model B holds ambition, intelligence and attractiveness together. Model L also holds the rater’s own liking. Both the whole-rater and whole-partner 95% intervals must exclude zero. Each uses 2,000 draws. The linked control table gives every within-rater decision shuffle.

B amb, partner draws: 0.0260426 [0.00207787, 0.0502167] (551 partners).

<details><summary>All 35 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| B amb, partner draws | 0.0260426 [0.00207787, 0.0502167] | 551 partners | 8368 | Predicted direction |
| B amb, partner draws valid draws | 2000 | 551 partners | 8368 | Support |
| B amb, rater draws | 0.0260426 [0.00754599, 0.0447796] | 551 raters | 8368 | Predicted direction |
| B amb, rater draws valid draws | 2000 | 551 raters | 8368 | Support |
| B amb, valid shuffle fits | 200 | 551 raters | 8368 | Support |
| B intel, partner draws | 0.0347191 [0.0100359, 0.058754] | 551 partners | 8368 | Predicted direction |
| B intel, partner draws valid draws | 2000 | 551 partners | 8368 | Support |
| B intel, rater draws | 0.0347191 [0.0135275, 0.0561469] | 551 raters | 8368 | Predicted direction |
| B intel, rater draws valid draws | 2000 | 551 raters | 8368 | Support |
| B intel, valid shuffle fits | 200 | 551 raters | 8368 | Support |
| B attr, partner draws | 0.142029 [0.131329, 0.153345] | 551 partners | 8368 | Descriptive |
| B attr, partner draws valid draws | 2000 | 551 partners | 8368 | Support |
| B attr, rater draws | 0.142029 [0.131305, 0.152664] | 551 raters | 8368 | Descriptive |
| B attr, rater draws valid draws | 2000 | 551 raters | 8368 | Support |
| B attr, valid shuffle fits | 200 | 551 raters | 8368 | Support |
| L amb, partner draws | 0.012367 [-0.00847926, 0.0335196] | 551 partners | 8120 | Descriptive |
| L amb, partner draws valid draws | 2000 | 551 partners | 8120 | Support |
| L amb, rater draws | 0.012367 [-0.00490079, 0.029509] | 551 raters | 8120 | Descriptive |
| L amb, rater draws valid draws | 2000 | 551 raters | 8120 | Support |
| L amb, valid shuffle fits | 200 | 551 raters | 8120 | Support |
| L intel, partner draws | 0.00533154 [-0.0182833, 0.0289993] | 551 partners | 8120 | Descriptive |
| L intel, partner draws valid draws | 2000 | 551 partners | 8120 | Support |
| L intel, rater draws | 0.00533154 [-0.0141343, 0.0252285] | 551 raters | 8120 | Descriptive |
| L intel, rater draws valid draws | 2000 | 551 raters | 8120 | Support |
| L intel, valid shuffle fits | 200 | 551 raters | 8120 | Support |
| L attr, partner draws | 0.079378 [0.0698575, 0.0893383] | 551 partners | 8120 | Descriptive |
| L attr, partner draws valid draws | 2000 | 551 partners | 8120 | Support |
| L attr, rater draws | 0.079378 [0.0692296, 0.0899784] | 551 raters | 8120 | Descriptive |
| L attr, rater draws valid draws | 2000 | 551 raters | 8120 | Support |
| L attr, valid shuffle fits | 200 | 551 raters | 8120 | Support |
| L liking, partner draws | 0.139176 [0.132271, 0.146404] | 551 partners | 8120 | Descriptive |
| L liking, partner draws valid draws | 2000 | 551 partners | 8120 | Support |
| L liking, rater draws | 0.139176 [0.130844, 0.147856] | 551 raters | 8120 | Descriptive |
| L liking, rater draws valid draws | 2000 | 551 raters | 8120 | Support |
| L liking, valid shuffle fits | 200 | 551 raters | 8120 | Support |

</details>

**Verdict — registered ambition prediction met.** Each additional point of consensus ambition corresponded to 2.60 percentage points more yes decisions, and intelligence to 3.47. Both cleared zero under both resampling schemes. With own liking held, both intervals for each included zero.

**Limit.** Ambition as shown on a four-minute date is a proxy for rank. Consensus omits pair-specific chemistry. Liking can lie on the path to the decision.

**Withholding and release condition.** Every supported aggregate is in the linked table.

[Released table](GAT3.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK8/GAT3_ADDENDUM_RETURN.md)
