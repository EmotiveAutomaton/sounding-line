# W13-LOOK-equivalence · Does the single-look calculation provide a new predictor before any reveal?

**Registered prediction.** A value calculation might outperform cheapest then most important. Silence and incomplete attempts count.

**Source and sample.** Class P. [Source and design](../../design/stage-15/week13/DESIGN.md). [Additional checks](../../design/stage-15/week13/CHECKS.md). [Resolution design](../../design/stage-15/week13/RESOLUTION.md). [Experiment 5](https://github.com/fredcallaway/optimal-nudging/tree/f8d1719725b23851078dc137dff242a0a97b8af0). All 2,500 random-price openings and the subsequent paid decision opportunities. Each unseen cell has the same eleven-point prize distribution.

**Registered quantities.** At a tie, expected improvement is the displayed weight times the mean positive deviation from five, less remaining price. Check this identity on legal actions, including zero for stopping. Regress the exact column on all direct columns and compare numerical rank. Repeat after revealed information. [Operator](../../../runners/drive/cards/week13_resolution.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| tied multiplier | 0.687609 |  points per unit weight | — | Descriptive |
| start states | 2500 |  decision opportunities | — | Descriptive |
| start maximum error | 1.77636e-15 |  points | — | Descriptive |
| start differs from entry formula | 0 |  states | — | Descriptive |
| start residual rms | 1.9914e-13 |  points | — | Descriptive |
| start additional rank | 0 |  independent columns | — | Descriptive |
| first nonzero lead states | 1287 |  decision opportunities | — | Descriptive |
| first nonzero lead maximum error | 15.6985 |  points | — | Descriptive |
| first nonzero lead differs from entry formula | 1287 |  states | — | Descriptive |
| first nonzero lead residual rms | 0.963445 |  points | — | Descriptive |
| first nonzero lead additional rank | 1 |  independent columns | — | Descriptive |
| before reveal states | 3037 |  decision opportunities | — | Descriptive |
| before reveal maximum error | 1.77636e-15 |  points | — | Descriptive |
| before reveal differs from entry formula | 0 |  states | — | Descriptive |
| before reveal residual rms | 2.45301e-13 |  points | — | Descriptive |
| before reveal additional rank | 0 |  independent columns | — | Descriptive |
| post reveal states | 11524 |  decision opportunities | — | Descriptive |
| post reveal maximum error | 15.6985 |  points | — | Descriptive |
| post reveal differs from entry formula | 10870 |  states | — | Descriptive |
| post reveal residual rms | 1.31292 |  points | — | Descriptive |
| post reveal additional rank | 1 |  independent columns | — | Descriptive |
| all states | 14561 |  decision opportunities | — | Descriptive |
| all maximum error | 15.6985 |  points | — | Descriptive |
| all differs from entry formula | 10870 |  states | — | Descriptive |
| all residual rms | 1.21923 |  points | — | Descriptive |
| all additional rank | 1 |  independent columns | — | Descriptive |

**Verdict — description.** The source was already inspected. This comparison carries no fresh confirmation.

**Limit.** An equivalent opening regressor can still change a penalized fit. An extra independent column later only makes a test possible. It does not prove that people use that calculation.

**Withholding and release condition.** Source records, private keys and individual predictions stay local. Only aggregates and invented examples are released.

[Released table](W13-LOOK-equivalence.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK13/LOOK-equivalence.json)
