# GAT4 · Did choices bend when a partner’s consensus rating exceeded the rater’s own level?

**Registered prediction.** After allowing a flexible curve for the rating, neither consensus edge meets the two-interval rule. The rival predicts a negative edge that clears zero.

**Source and sample.** Class P. The keyed Columbia Speed Dating Experiment. A choice was the rater’s decision to meet the partner again. Each partner’s consensus rating excluded the deciding rater. Ambition used 8,263 dates, 542 raters and 551 partners. Intelligence used 8,263 dates, 542 raters and 551 partners.

**Registered quantities.** Separate within-rater linear probability models for ambition and intelligence use a four-degree-of-freedom natural spline and the positive gap above the self-rating. Both cluster intervals must exclude zero. The own-rating and logistic fits are descriptive. The latter coefficients use log odds. The table records valid draws out of 2,000, and the control file records 200 decision shuffles per model.

consensus_amb edge, partner draws: -0.0439978 [-0.0861177, 0.0018103] (551 partners).

<details><summary>All 115 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| consensus_amb linear, partner draws | 0.146461 [-0.0276588, 0.389416] | 551 partners | 8263 | Descriptive |
| consensus_amb linear, partner draws valid draws | 2000 | 551 partners | 8263 | Support |
| consensus_amb linear, rater draws | 0.146461 [0.0281087, 0.283686] | 542 raters | 8263 | Descriptive |
| consensus_amb linear, rater draws valid draws | 2000 | 542 raters | 8263 | Support |
| consensus_amb linear, valid shuffle fits | 200 | 542 raters | 8263 | Support |
| consensus_amb spline1, partner draws | 0.0022436 [-0.0546107, 0.0451357] | 551 partners | 8263 | Descriptive |
| consensus_amb spline1, partner draws valid draws | 2000 | 551 partners | 8263 | Support |
| consensus_amb spline1, rater draws | 0.0022436 [-0.0294811, 0.0294712] | 542 raters | 8263 | Descriptive |
| consensus_amb spline1, rater draws valid draws | 2000 | 542 raters | 8263 | Support |
| consensus_amb spline1, valid shuffle fits | 200 | 542 raters | 8263 | Support |
| consensus_amb spline2, partner draws | 0.118171 [-0.465453, 0.798005] | 551 partners | 8263 | Descriptive |
| consensus_amb spline2, partner draws valid draws | 2000 | 551 partners | 8263 | Support |
| consensus_amb spline2, rater draws | 0.118171 [-0.19776, 0.467785] | 542 raters | 8263 | Descriptive |
| consensus_amb spline2, rater draws valid draws | 2000 | 542 raters | 8263 | Support |
| consensus_amb spline2, valid shuffle fits | 200 | 542 raters | 8263 | Support |
| consensus_amb spline3, partner draws | -0.320382 [-1.39253, 0.604353] | 551 partners | 8263 | Descriptive |
| consensus_amb spline3, partner draws valid draws | 2000 | 551 partners | 8263 | Support |
| consensus_amb spline3, rater draws | -0.320382 [-0.84916, 0.188674] | 542 raters | 8263 | Descriptive |
| consensus_amb spline3, rater draws valid draws | 2000 | 542 raters | 8263 | Support |
| consensus_amb spline3, valid shuffle fits | 200 | 542 raters | 8263 | Support |
| consensus_amb edge, partner draws | -0.0439978 [-0.0861177, 0.0018103] | 551 partners | 8263 | Interval includes zero |
| consensus_amb edge, partner draws valid draws | 2000 | 551 partners | 8263 | Support |
| consensus_amb edge, rater draws | -0.0439978 [-0.0843968, -0.00213754] | 542 raters | 8263 | Predicted direction |
| consensus_amb edge, rater draws valid draws | 2000 | 542 raters | 8263 | Support |
| consensus_amb edge, valid shuffle fits | 200 | 542 raters | 8263 | Support |
| consensus_intel linear, partner draws | 0.219615 [-0.014065, 0.491921] | 551 partners | 8263 | Descriptive |
| consensus_intel linear, partner draws valid draws | 2000 | 551 partners | 8263 | Support |
| consensus_intel linear, rater draws | 0.219615 [0.102844, 0.334727] | 542 raters | 8263 | Descriptive |
| consensus_intel linear, rater draws valid draws | 2000 | 542 raters | 8263 | Support |
| consensus_intel linear, valid shuffle fits | 200 | 542 raters | 8263 | Support |
| consensus_intel spline1, partner draws | -0.0367621 [-0.162525, 0.0671272] | 551 partners | 8263 | Descriptive |
| consensus_intel spline1, partner draws valid draws | 2000 | 551 partners | 8263 | Support |
| consensus_intel spline1, rater draws | -0.0367621 [-0.0913973, 0.0158899] | 542 raters | 8263 | Descriptive |
| consensus_intel spline1, rater draws valid draws | 2000 | 542 raters | 8263 | Support |
| consensus_intel spline1, valid shuffle fits | 200 | 542 raters | 8263 | Support |
| consensus_intel spline2, partner draws | 0.23671 [-0.503948, 1.14086] | 551 partners | 8263 | Descriptive |
| consensus_intel spline2, partner draws valid draws | 2000 | 551 partners | 8263 | Support |
| consensus_intel spline2, rater draws | 0.23671 [-0.159616, 0.6452] | 542 raters | 8263 | Descriptive |
| consensus_intel spline2, rater draws valid draws | 2000 | 542 raters | 8263 | Support |
| consensus_intel spline2, valid shuffle fits | 200 | 542 raters | 8263 | Support |
| consensus_intel spline3, partner draws | -0.429252 [-2.07787, 0.772164] | 551 partners | 8263 | Descriptive |
| consensus_intel spline3, partner draws valid draws | 2000 | 551 partners | 8263 | Support |
| consensus_intel spline3, rater draws | -0.429252 [-1.13911, 0.273947] | 542 raters | 8263 | Descriptive |
| consensus_intel spline3, rater draws valid draws | 2000 | 542 raters | 8263 | Support |
| consensus_intel spline3, valid shuffle fits | 200 | 542 raters | 8263 | Support |
| consensus_intel edge, partner draws | -0.00534056 [-0.0728024, 0.0672741] | 551 partners | 8263 | Interval includes zero |
| consensus_intel edge, partner draws valid draws | 2000 | 551 partners | 8263 | Support |
| consensus_intel edge, rater draws | -0.00534056 [-0.0659034, 0.0575551] | 542 raters | 8263 | Interval includes zero |
| consensus_intel edge, rater draws valid draws | 2000 | 542 raters | 8263 | Support |
| consensus_intel edge, valid shuffle fits | 200 | 542 raters | 8263 | Support |
| logit_ambition edge, partner draws | -0.335803 [-0.475677, -0.199079] | 551 partners | 7457 | Descriptive |
| logit_ambition edge, partner draws valid draws | 2000 | 551 partners | 7457 | Support |
| logit_ambition edge, rater draws | -0.335803 [-0.499253, -0.168901] | 527 raters | 7457 | Descriptive |
| logit_ambition edge, rater draws valid draws | 2000 | 527 raters | 7457 | Support |
| logit_ambition edge, valid shuffle fits | 200 | 527 raters | 7457 | Support |
| logit_intelligence edge, partner draws | -0.239627 [-0.390722, -0.088088] | 551 partners | 7457 | Descriptive |
| logit_intelligence edge, partner draws valid draws | 2000 | 551 partners | 7457 | Support |
| logit_intelligence edge, rater draws | -0.239627 [-0.441987, -0.0414682] | 527 raters | 7457 | Descriptive |
| logit_intelligence edge, rater draws valid draws | 2000 | 527 raters | 7457 | Support |
| logit_intelligence edge, valid shuffle fits | 200 | 527 raters | 7457 | Support |
| logit_mean edge, partner draws | -0.353852 | 551 partners | 7457 | Descriptive |
| logit_mean edge, partner draws valid draws | 1999 | 551 partners | 7457 | Support |
| logit_mean edge, rater draws | -0.353852 | 527 raters | 7457 | Descriptive |
| logit_mean edge, rater draws valid draws | 1999 | 527 raters | 7457 | Support |
| logit_mean edge, valid shuffle fits | 200 | 527 raters | 7457 | Support |
| own_amb linear, partner draws | 0.0395103 [0.00971617, 0.0669205] | 551 partners | 7553 | Descriptive |
| own_amb linear, partner draws valid draws | 2000 | 551 partners | 7553 | Support |
| own_amb linear, rater draws | 0.0395103 [0.0107237, 0.0677518] | 539 raters | 7553 | Descriptive |
| own_amb linear, rater draws valid draws | 2000 | 539 raters | 7553 | Support |
| own_amb linear, valid shuffle fits | 200 | 539 raters | 7553 | Support |
| own_amb spline1, partner draws | 0.00995175 [0.00424928, 0.0158169] | 551 partners | 7553 | Descriptive |
| own_amb spline1, partner draws valid draws | 2000 | 551 partners | 7553 | Support |
| own_amb spline1, rater draws | 0.00995175 [0.00413062, 0.0157263] | 539 raters | 7553 | Descriptive |
| own_amb spline1, rater draws valid draws | 2000 | 539 raters | 7553 | Support |
| own_amb spline1, valid shuffle fits | 200 | 539 raters | 7553 | Support |
| own_amb spline2, partner draws | -0.0772833 [-0.137227, -0.015824] | 551 partners | 7553 | Descriptive |
| own_amb spline2, partner draws valid draws | 2000 | 551 partners | 7553 | Support |
| own_amb spline2, rater draws | -0.0772833 [-0.141854, -0.0149064] | 539 raters | 7553 | Descriptive |
| own_amb spline2, rater draws valid draws | 2000 | 539 raters | 7553 | Support |
| own_amb spline2, valid shuffle fits | 200 | 539 raters | 7553 | Support |
| own_amb spline3, partner draws | 0.0855669 [-0.0201872, 0.186953] | 551 partners | 7553 | Descriptive |
| own_amb spline3, partner draws valid draws | 2000 | 551 partners | 7553 | Support |
| own_amb spline3, rater draws | 0.0855669 [-0.0162918, 0.194974] | 539 raters | 7553 | Descriptive |
| own_amb spline3, rater draws valid draws | 2000 | 539 raters | 7553 | Support |
| own_amb spline3, valid shuffle fits | 200 | 539 raters | 7553 | Support |
| own_amb edge, partner draws | -0.0444101 [-0.0656232, -0.0228133] | 551 partners | 7553 | Descriptive |
| own_amb edge, partner draws valid draws | 2000 | 551 partners | 7553 | Support |
| own_amb edge, rater draws | -0.0444101 [-0.0681999, -0.0212453] | 539 raters | 7553 | Descriptive |
| own_amb edge, rater draws valid draws | 2000 | 539 raters | 7553 | Support |
| own_amb edge, valid shuffle fits | 200 | 539 raters | 7553 | Support |
| own_intel linear, partner draws | 0.000204617 [-0.0389619, 0.0382611] | 551 partners | 7971 | Descriptive |
| own_intel linear, partner draws valid draws | 2000 | 551 partners | 7971 | Support |
| own_intel linear, rater draws | 0.000204617 [-0.0412122, 0.0388718] | 541 raters | 7971 | Descriptive |
| own_intel linear, rater draws valid draws | 2000 | 541 raters | 7971 | Support |
| own_intel linear, valid shuffle fits | 200 | 541 raters | 7971 | Support |
| own_intel spline1, partner draws | 0.0150066 [0.0086675, 0.0212809] | 551 partners | 7971 | Descriptive |
| own_intel spline1, partner draws valid draws | 2000 | 551 partners | 7971 | Support |
| own_intel spline1, rater draws | 0.0150066 [0.0078446, 0.0219691] | 541 raters | 7971 | Descriptive |
| own_intel spline1, rater draws valid draws | 2000 | 541 raters | 7971 | Support |
| own_intel spline1, valid shuffle fits | 200 | 541 raters | 7971 | Support |
| own_intel spline2, partner draws | -0.060043 [-0.114443, -0.000718169] | 551 partners | 7971 | Descriptive |
| own_intel spline2, partner draws valid draws | 2000 | 551 partners | 7971 | Support |
| own_intel spline2, rater draws | -0.060043 [-0.122952, -0.000879424] | 541 raters | 7971 | Descriptive |
| own_intel spline2, rater draws valid draws | 2000 | 541 raters | 7971 | Support |
| own_intel spline2, valid shuffle fits | 200 | 541 raters | 7971 | Support |
| own_intel spline3, partner draws | 0.021909 [-0.0719022, 0.110831] | 551 partners | 7971 | Descriptive |
| own_intel spline3, partner draws valid draws | 2000 | 551 partners | 7971 | Support |
| own_intel spline3, rater draws | 0.021909 [-0.0734864, 0.12747] | 541 raters | 7971 | Descriptive |
| own_intel spline3, rater draws valid draws | 2000 | 541 raters | 7971 | Support |
| own_intel spline3, valid shuffle fits | 200 | 541 raters | 7971 | Support |
| own_intel edge, partner draws | 0.00226197 [-0.0292826, 0.0330342] | 551 partners | 7971 | Descriptive |
| own_intel edge, partner draws valid draws | 2000 | 551 partners | 7971 | Support |
| own_intel edge, rater draws | 0.00226197 [-0.0339544, 0.0360071] | 541 raters | 7971 | Descriptive |
| own_intel edge, rater draws valid draws | 2000 | 541 raters | 7971 | Support |
| own_intel edge, valid shuffle fits | 200 | 541 raters | 7971 | Support |

</details>

**Verdict — neither consensus edge met the registered bar.** The ambition edge was -0.0440. Its rater interval excluded zero and its partner interval included zero. Both intervals for the intelligence edge included zero. Neither consensus edge met the registered rule.

**Limit.** Partners’ consensus ratings and raters’ self-ratings can use the scale differently. An undetected edge does not establish equivalence.

**Withholding and release condition.** The combined logistic description had 1,999 valid draws under each clustering scheme. Its intervals are unavailable. The point estimate and valid counts are retained.

[Released table](GAT4.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK8/GAT4_ADDENDUM_RETURN.md)
