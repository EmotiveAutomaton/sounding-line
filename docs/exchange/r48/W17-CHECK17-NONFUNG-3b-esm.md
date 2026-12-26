# W17-CHECK17-NONFUNG-3b-esm · Did a separate implementation reproduce the diary differences and controls?

**Registered prediction.** Every pair and control count should match. Require absolute errors at most 1e-8.

**Source and sample.** Class P. OpenESM [0057](https://zenodo.org/records/17361658) and [0056](https://zenodo.org/records/17386601), CC BY 4.0. The size counts people and observations count one-use pairs. Synthetic rows count panels. Match within people and communication mode on separate satisfaction and activation deciles. Use the original full-range encounter pairs for the negative contrast. For the positive contrasts require both ratings at or above their diary medians. 0057 omits positive matches in historical groups that would create a cell below eleven people.

**Registered quantities.** Rebuild strata by ordered lists, recompute item scores, resample whole people by indexing and interpolate sorted percentile bounds. The implementations share source validation, disclosure checks, seed schedule, synthetic stimuli and decision rules.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| 0057 Contest minus Exclusion · largest absolute estimate or interval discrepancy | 2.22045e-16 | 300 people | 538 | Control |
| 0057 Contest minus Exclusion · pair identity agreed | 1 | 300 people | 538 | Control |
| 0057 Contest minus Exclusion · calibration counts agreed | 5 | 300 people | 538 | Control |
| 0056 Contest minus Exclusion · largest absolute estimate or interval discrepancy | 3.88578e-16 | 161 people | 524 | Control |
| 0056 Contest minus Exclusion · pair identity agreed | 1 | 161 people | 524 | Control |
| 0056 Contest minus Exclusion · calibration counts agreed | 5 | 161 people | 524 | Control |
| 0057 respect minus social comfort · largest absolute estimate or interval discrepancy | 1.38778e-16 | 392 people | 904 | Control |
| 0057 respect minus social comfort · pair identity agreed | 1 | 392 people | 904 | Control |
| 0057 respect minus social comfort · calibration counts agreed | 5 | 392 people | 904 | Control |
| 0056 elevated minus ordinary respect (proxy) · largest absolute estimate or interval discrepancy | 4.16334e-17 | 91 people | 319 | Control |
| 0056 elevated minus ordinary respect (proxy) · pair identity agreed | 1 | 91 people | 319 | Control |
| 0056 elevated minus ordinary respect (proxy) · calibration counts agreed | 5 | 91 people | 319 | Control |

**Verdict — reproduced.** All ten estimates and twenty interval bounds agreed. The bank decisions matched.

**Limit.** Same-interaction self-reports cannot establish causality. Social comfort approximates belonging. 0056 lacks the literal mirror. Low hostility cannot establish affection or giving. Numerical replication does not supply a second human sample.

**Withholding and release condition.** Only aggregate cells with at least eleven contributors and safe historical differences. No rows, pair keys or individual values are released.

[Released table](W17-CHECK17-NONFUNG-3b-esm.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK17/CHECK17-NONFUNG-3b-esm.json)
