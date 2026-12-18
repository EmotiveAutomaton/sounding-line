# W12-HARD-W10-OWN1-all-heldback-b2-c1-replay · Does the independent check preserve the earlier estimate or sign?

**Registered prediction.** A check of coverage or implementation. No claim about people is tested.

**Source and sample.** Class P. Awad et al. (2018), Moral Machine. [Source archive](https://osf.io/3hvt2/). Returning browser fingerprints, held back, not later. Each browser has equal weight.

**Registered quantities.** Hold back the lowest half of seeded response hashes inside each browser. Estimate crowd rates without the target browser and choose shrinkage by leaving out one trace choice at a time. Compare log loss in nats per choice against the crowd.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| held back, not later / crowd / filed gain | 0.00369033 [0.00361209, 0.00376457] | 301689 browser fingerprints | 11580288 | Descriptive |
| held back, not later / crowd / independent gain | 0.00369033 [0.00361369, 0.0037637] | 301689 browser fingerprints | 11580288 | Descriptive |

**Verdict — reproduces.** Point estimates must match to three decimals. The independent 95% interval resamples whole fingerprints 2,000 times.

**Limit.** The split is not in time. A browser’s own choices predict other choices, without showing that earlier choices predict later ones. A fingerprint can represent multiple visitors.

**Withholding and release condition.** All registered aggregate results are reported. Individual records remain private.

[Released table](W12-HARD-W10-OWN1-all-heldback-b2-c1-replay.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK12/HARD-W10-OWN1-all-heldback-b2-c1-replay.json)
