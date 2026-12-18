# W12-HARD-SL-TR1-replay · Does the independent check preserve the earlier estimate or sign?

**Registered prediction.** A check of coverage or implementation. No claim about people is tested.

**Source and sample.** Class P. Rutledge et al., phone game. Dryad doi:10.5061/dryad.prr4xgxkk, CC0. Adjacent observed plays with an estimable slope in each full play and both halves. Unsupported plays break the link.

**Registered quantities.** Fit the response to recent luck within each play. Correlate the slopes of adjacent completed plays, subtracting estimated sampling noise from both variances. Refit the lag-one error correlation on each draw.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Filed estimate | 0.727601 [0.647341, 0.914235] | 15344 players | 42847 | Descriptive |
| Independent replay | 0.727601 [0.648567, 0.933997] | 15344 players | 42847 | Descriptive |

**Verdict — reproduces.** Compare point estimates to three decimal places. The independent 95% interval resamples whole players 2,000 times.

**Limit.** The correction assumes a common residual correlation. The replay shares the original task and projection.

**Withholding and release condition.** All registered aggregate results are reported. Individual records remain private.

[Released table](W12-HARD-SL-TR1-replay.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK12/HARD-SL-TR1-replay.json)
