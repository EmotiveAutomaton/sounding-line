# W15-F22-OVERLAY-precision · Does tighter fitting reconcile the short-history sign discrepancy?

**Registered prediction.** A numerical explanation requires both default estimates within 1e-10 of their originals, a smaller absolute gap and agreement in sign under tighter fits.

**Source and sample.** Class P. [Exploratory registration](../../design/stage-15/week15/FOLLOWUPS_2026-12-22.md). [Parent report](W15-R4-OVERLAY-history-short.md). The [Week 14 game source](../../design/stage-15/week14/FIELDS.md) and frozen fold selections. Public source, aggregate reporting under R48. The full panel contains 4,240 players and 359,227 decisions. Returning players with at least four plays. The opposition mask and models are fixed.

**Registered quantities.** Compare both feature paths using the five original held folds and their selected penalties. Fit at 1e-7 and 1e-11. Average opposed donor minus personal log loss within player. Draw 2,000 player samples.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Opposed contributors | 781 |  players | — | Control |
| Opposed decisions | 28084 |  decisions | — | Control |
| Default paths reproduced | 1 |  indicator | — | Control |
| Maximum feature gap | 2.22045e-16 |  input units | — | Control |
| Maximum interaction gap | 0 |  input units | — | Control |
| Maximum original held loss gap | 0 |  nats per decision | — | Control |
| Original default | -1.75423e-08 [-7.77654e-05, 8.32361e-05] | 781 nats per decision | — | Control |
| Original tight | -6.34561e-09 [-7.77091e-05, 8.32167e-05] | 781 nats per decision | — | Control |
| Replay default | 2.13598e-08 [-7.76239e-05, 8.32056e-05] | 781 nats per decision | — | Control |
| Replay tight | -4.76025e-09 [-7.77033e-05, 8.32157e-05] | 781 nats per decision | — | Control |
| Default absolute path gap | 3.89021e-08 |  nats per decision | — | Control |
| Default signs agree | 0 |  indicator | — | Control |
| Tight absolute path gap | 1.58536e-09 |  nats per decision | — | Control |
| Tight signs agree | 1 |  indicator | — | Control |
| Gap contracted | 1 |  indicator | — | Control |

**Verdict — description.** Both default estimates reproduced. Tighter fits contracted the gap and agreed in sign. Pursuit OPENED. Warrant DESCRIPTIVE ONLY.

**Limit.** A fixed-selection comparison cannot rule out selection effects. Donors share a training pool. Both original records remain on hold. This numerical diagnostic cannot establish an effect.

**Withholding and release condition.** The registration permits only aggregates. Rows, keys, text, weights and individual predictions stay local.

[Released table](W15-F22-OVERLAY-precision.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK15/F22-OVERLAY-precision.json)
