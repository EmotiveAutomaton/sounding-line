# W11-U10-qualify · Do the reference tables reproduce?

**Registered prediction.** Check support and reproducibility before any dependent comparison.

**Source and sample.** Class P. Supplied Round 44 preflight and examples. Counts refer to the listed projection. Repeated observations and people are counted separately.

**Registered quantities.** Four selftests, four byte comparisons and the example calls.

~~~text
replay on python 3.13.2, numpy 2.4.6, scipy 1.17.1
op_equal.py: selftest ok
op_held.py: selftest ok
op_pairs.py: selftest ok
op_weights.py: selftest ok
~~~

~~~text
replay on python 3.13.2, numpy 2.4.6, scipy 1.17.1
pf_arrow.txt: identical (171 s)
pf_equal.txt: identical (157 s)
pf_items.txt: identical (56 s)
pf_moderate.txt: identical (75 s)
replay of 4 made worlds: 4 tables identical, 0 within one run, 0 differ, 0 scripts failed
~~~

~~~text
U11 call               met
U11-N-bad stacked      missed
U11-table call         six ratio contrasts returned
U21 call               missed
U27 call               missed
U28 call               three slopes returned, both forms
U31-belonging call     met
U31-doubt call         met
U31-body call          missed
U31-table call         the mirror (op_held) returned ['counts', 'held', 'plain', 'x_names']
U12 build call         op_weights with keep_people returned keys ['people']
calls ok
~~~

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Identical replay tables | 4 | 4 tables | — | Descriptive |
| Selftests passed | 4 | 4 operators | — | Descriptive |
| Example suite passed | 1 | 1 suites | — | Descriptive |

**Verdict — reproduced.** The reference tables reproduced exactly.

**Limit.** Constructed checks establish reproducibility only.

**Withholding and release condition.** Only aggregate evidence is released. Individual records and scores stay local.

[Released table](W11-U10-qualify.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/U10-qualify.json)
