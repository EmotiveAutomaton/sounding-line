# W17-DERIVE-emogator · Do short vocal sounds resemble their intended category across speakers?

**Registered prediction.** A held-out sound should fall closer to its own category than to competing categories.

**Source and sample.** Class P. [EmoGator contributors](https://github.com/fredbuhl/EmoGator), [original study](https://arxiv.org/abs/2301.00508). Apache 2.0. The acoustic projection stays local. The inventory covers 357 speakers and 32,090 sounds in 30 categories after removing duplicate recordings. Only the grouping layout entered the controls.

**Registered quantities.** Hold out whole speakers. Compare squared distances to the intended category and the average rival using category means learned from other speakers. Count a positive call when the lower speaker bound exceeds zero. Each control used 200 simulated panels. Admission required at most ten positive calls under the null and at least 160 with the planted signal.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Positive calls without a signal | 15 | 200 simulated panels | — | Control |
| Positive calls with a known signal | 200 | 200 simulated panels | — | Control |

**Verdict — Calibration hold.** The comparison stopped before human acoustic scoring because the null exceeded its false-call limit.

**Limit.** The controls test the measurement procedure. The human prediction remains open.

**Withholding and release condition.** No human estimate or interval was computed. A new comparison requires a separately validated calibration. The original gate stands.

[Released table](W17-DERIVE-emogator.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK17/DERIVE-emogator.json)
