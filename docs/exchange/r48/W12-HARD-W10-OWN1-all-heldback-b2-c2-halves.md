# W12-HARD-W10-OWN1-all-heldback-b2-c2-halves · Does the independent check preserve the earlier estimate or sign?

**Registered prediction.** A check of coverage or implementation. No claim about people is tested.

**Source and sample.** Class P. Awad et al. (2018), Moral Machine. [Source archive](https://osf.io/3hvt2/). Returning browser fingerprints, held back, not later. Each browser has equal weight.

**Registered quantities.** Hash each fingerprint into one half by the first SHA-256 byte. Preserve the seeded within-browser split. Refit shrinkage and crowd rates in each half, excluding the target browser. Compare own log loss against 20 other traces drawn from the same half.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| held back, not later / stranger / filed gain | 0.00691465 [0.00683605, 0.00698977] | 301689 browser fingerprints | 11580288 | Descriptive |
| held back, not later / stranger / browser half 0 | 0.00694811 | 151094 browser fingerprints | 5871230 | Descriptive |
| held back, not later / stranger / browser half 1 | 0.00688293 | 150595 browser fingerprints | 5709058 | Descriptive |

**Verdict — sign kept.** Compare only the sign of the reduction in log loss per choice against the filed sign.

**Limit.** The split is not in time. A browser’s own choices can predict other choices without showing that earlier choices predict later ones. A fingerprint can represent multiple visitors.

**Withholding and release condition.** All registered aggregate results are reported. Individual records remain private.

[Released table](W12-HARD-W10-OWN1-all-heldback-b2-c2-halves.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK12/HARD-W10-OWN1-all-heldback-b2-c2-halves.json)
