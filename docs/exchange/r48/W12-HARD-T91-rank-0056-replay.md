# W12-HARD-T91-rank-0056-replay · Does the independent check preserve the earlier estimate or sign?

**Registered prediction.** A check of coverage or implementation. No claim about people is tested.

**Source and sample.** Class P. OpenESM 0057 and 0056, provider Wave 1 codebooks and item releases. Complete interactions in diary 0056, at least six per person.

**Registered quantities.** Dichotomize each feeling at the closest balanced cut. Fit ridge logistic models within ten disjoint person folds with person means as controls. Estimate the share beyond two patterns on each held-out fold using directions learned in the other nine.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Filed estimate | 0.153686 [0.114273, 0.1931] | 296 diarists | 17969 | Descriptive |
| Independent replay | 0.153686 [0.114273, 0.1931] | 296 diarists | 17969 | Descriptive |

**Verdict — reproduces.** Random folds allow 0.005 absolute error. The 95% interval uses the leave-one-fold-out jackknife.

**Limit.** The same people rated the interaction and their feelings at one prompt. The replay checks the computation on that source.

**Withholding and release condition.** All registered aggregate results are reported. Individual records remain private.

[Released table](W12-HARD-T91-rank-0056-replay.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK12/HARD-T91-rank-0056-replay.json)
