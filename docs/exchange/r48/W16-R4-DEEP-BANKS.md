# W16-R4-DEEP-BANKS · Do the six passing controls still qualify at 1,000 panels each, and can we reproduce the earlier game comparison?

**Registered prediction.** The same controls should pass at the larger size. Both numerical paths should reproduce the precision audit.

**Source and sample.** Class P. [R4 protocol](../../design/stage-15/week16/R4-DEEP-BANKS.md), the [original simulations](../../design/stage-15/week16/CALIBRATION.md) and [archived game comparison](W15-F22-OVERLAY-precision.md). Public game source, aggregate reporting under R48. Six sets of 1,000 simulated panels each. The timing probes and the four initially failed sets are excluded. The history comparison retains 781 players with opposed decisions.

**Registered quantities.** Reuse each initial 200 and add 800 new seeds. Retain the original null proportions and dose rules. Where required, the target dose must reach 800 detections with nondecreasing counts. Repeat two game fits at tolerances of 1e-7 and 1e-11. Average the difference in log loss between donor and personal histories within each player. Resample whole players 2,000 times. Flag changes of sign or absolute differences above 1e-10 in estimates or interval endpoints versus F22.

Calibration banks still passing: 6 (6 banks).

<details><summary>All 89 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Calibration banks still passing | 6 | 6 banks | — | Control |
| WASH-1-cal · passes at 1000 | 1 | 1000 panels | — | Control |
| WASH-1-cal · shared wash · calls | 39 | 1000 panels | — | Control |
| WASH-1-cal · shared wash · mean | 0.00102713 | 1000 panels | — | Control |
| WASH-1-cal · shared wash · limit | 50 | 1000 panels | — | Control |
| WASH-1-cal · correlated errors · calls | 35 | 1000 panels | — | Control |
| WASH-1-cal · correlated errors · mean | 0.000615699 | 1000 panels | — | Control |
| WASH-1-cal · correlated errors · limit | 50 | 1000 panels | — | Control |
| WASH-1-cal · smooth covariance · calls | 36 | 1000 panels | — | Control |
| WASH-1-cal · smooth covariance · mean | 0.000431283 | 1000 panels | — | Control |
| WASH-1-cal · smooth covariance · limit | 50 | 1000 panels | — | Control |
| WASH-1-cal · plant .15 · calls | 914 | 1000 panels | — | Control |
| WASH-1-cal · plant .15 · mean | 0.142512 | 1000 panels | — | Control |
| WASH-1-cal · plant .30 · calls | 1000 | 1000 panels | — | Control |
| WASH-1-cal · plant .30 · mean | 0.278534 | 1000 panels | — | Control |
| WASH-1-cal · plant .50 · calls | 1000 | 1000 panels | — | Control |
| WASH-1-cal · plant .50 · mean | 0.449379 | 1000 panels | — | Control |
| WASH-3-cal · passes at 1000 | 1 | 1000 panels | — | Control |
| WASH-3-cal · spatial · calls | 43 | 1000 panels | — | Control |
| WASH-3-cal · spatial · mean | 0.506151 | 1000 panels | — | Control |
| WASH-3-cal · spatial · limit | 60 | 1000 panels | — | Control |
| PERSON-1-cal · passes at 1000 | 1 | 1000 panels | — | Control |
| PERSON-1-cal · bounded additive · calls | 8 | 1000 panels | — | Control |
| PERSON-1-cal · bounded additive · mean | -0.020458 | 1000 panels | — | Control |
| PERSON-1-cal · bounded additive · limit | 50 | 1000 panels | — | Control |
| PERSON-1-cal · smooth covariance · calls | 8 | 1000 panels | — | Control |
| PERSON-1-cal · smooth covariance · mean | -0.020171 | 1000 panels | — | Control |
| PERSON-1-cal · smooth covariance · limit | 50 | 1000 panels | — | Control |
| PERSON-1-cal · correlated errors · calls | 8 | 1000 panels | — | Control |
| PERSON-1-cal · correlated errors · mean | -0.0204387 | 1000 panels | — | Control |
| PERSON-1-cal · correlated errors · limit | 50 | 1000 panels | — | Control |
| PERSON-1-cal · plant .10 · calls | 527 | 1000 panels | — | Control |
| PERSON-1-cal · plant .10 · mean | 0.029506 | 1000 panels | — | Control |
| PERSON-1-cal · plant .20 · calls | 1000 | 1000 panels | — | Control |
| PERSON-1-cal · plant .20 · mean | 0.175932 | 1000 panels | — | Control |
| PERSON-1-cal · plant .35 · calls | 1000 | 1000 panels | — | Control |
| PERSON-1-cal · plant .35 · mean | 0.552074 | 1000 panels | — | Control |
| ROOM-1-cal · passes at 1000 | 1 | 1000 panels | — | Control |
| ROOM-1-cal · dyads only · calls | 0 | 1000 panels | — | Control |
| ROOM-1-cal · dyads only · mean | -0.000648198 | 1000 panels | — | Control |
| ROOM-1-cal · dyads only · limit | 50 | 1000 panels | — | Control |
| ROOM-1-cal · plant .15 · calls | 83 | 1000 panels | — | Control |
| ROOM-1-cal · plant .15 · mean | 0.00226196 | 1000 panels | — | Control |
| ROOM-1-cal · plant .30 · calls | 958 | 1000 panels | — | Control |
| ROOM-1-cal · plant .30 · mean | 0.0108567 | 1000 panels | — | Control |
| ROOM-1-cal · plant .50 · calls | 1000 | 1000 panels | — | Control |
| ROOM-1-cal · plant .50 · mean | 0.0296168 | 1000 panels | — | Control |
| REPAIR-1-cal · passes at 1000 | 1 | 1000 panels | — | Control |
| REPAIR-1-cal · paired discussions · calls | 0 | 1000 panels | — | Control |
| REPAIR-1-cal · paired discussions · mean | -0.000862304 | 1000 panels | — | Control |
| REPAIR-1-cal · paired discussions · limit | 50 | 1000 panels | — | Control |
| REPAIR-1-cal · original posts · calls | 0 | 1000 panels | — | Control |
| REPAIR-1-cal · original posts · mean | -0.000595519 | 1000 panels | — | Control |
| REPAIR-1-cal · original posts · limit | 50 | 1000 panels | — | Control |
| REPAIR-1-cal · donation dialogues · calls | 0 | 1000 panels | — | Control |
| REPAIR-1-cal · donation dialogues · mean | -0.00189379 | 1000 panels | — | Control |
| REPAIR-1-cal · donation dialogues · limit | 50 | 1000 panels | — | Control |
| PERSON-2-cal · passes at 1000 | 1 | 1000 panels | — | Control |
| PERSON-2-cal · level · calls | 0 | 1000 panels | — | Control |
| PERSON-2-cal · level · mean | -0.000711184 | 1000 panels | — | Control |
| PERSON-2-cal · level · limit | 100 | 1000 panels | — | Control |
| PERSON-2-cal · level and exposure · calls | 0 | 1000 panels | — | Control |
| PERSON-2-cal · level and exposure · mean | -0.000741865 | 1000 panels | — | Control |
| PERSON-2-cal · level and exposure · limit | 100 | 1000 panels | — | Control |
| PERSON-2-cal · correlated errors · calls | 0 | 1000 panels | — | Control |
| PERSON-2-cal · correlated errors · mean | -0.000705515 | 1000 panels | — | Control |
| PERSON-2-cal · correlated errors · limit | 100 | 1000 panels | — | Control |
| PERSON-2-cal · slope 10 percent · calls | 18 | 1000 panels | — | Control |
| PERSON-2-cal · slope 10 percent · mean | 0.00104827 | 1000 panels | — | Control |
| PERSON-2-cal · slope 25 percent · calls | 862 | 1000 panels | — | Control |
| PERSON-2-cal · slope 25 percent · mean | 0.00998124 | 1000 panels | — | Control |
| PERSON-2-cal · slope 50 percent · calls | 1000 | 1000 panels | — | Control |
| PERSON-2-cal · slope 50 percent · mean | 0.0410106 | 1000 panels | — | Control |
| History · Opposed contributors | 781 |  players | — | Control |
| History · Opposed decisions | 28084 |  decisions | — | Control |
| History · Default paths reproduced | 1 |  indicator | — | Control |
| History · Maximum feature gap | 2.22045e-16 |  input units | — | Control |
| History · Maximum interaction gap | 0 |  input units | — | Control |
| History · Maximum original held loss gap | 0 |  nats per decision | — | Control |
| History · Original default | -1.75423e-08 [-7.77654e-05, 8.32361e-05] | 781 nats per decision | — | Control |
| History · Original tight | -6.34561e-09 [-7.77091e-05, 8.32167e-05] | 781 nats per decision | — | Control |
| History · Replay default | 2.13598e-08 [-7.76239e-05, 8.32056e-05] | 781 nats per decision | — | Control |
| History · Replay tight | -4.76025e-09 [-7.77033e-05, 8.32157e-05] | 781 nats per decision | — | Control |
| History · Default absolute path gap | 3.89021e-08 |  nats per decision | — | Control |
| History · Default signs agree | 0 |  indicator | — | Control |
| History · Tight absolute path gap | 1.58536e-09 |  nats per decision | — | Control |
| History · Tight signs agree | 1 |  indicator | — | Control |
| History · Gap contracted | 1 |  indicator | — | Control |
| History · mismatches with F22 | 0 | 15 quantities | — | Control |

</details>

**Verdict — description.** 6 of 6 controls still qualify. All 15 quantities match the earlier precision audit. The two implementations disagree in sign at the default tolerance and agree at the tighter tolerance. Keep both original history comparisons on hold. Pursuit OPEN. Warrant DESCRIPTIVE ONLY. Exposure covers these calibration tasks. This diagnostic cannot establish an individual mechanism in Art or ToMpathy.

**Limit.** Calibration is a property of a particular simulation. The enlarged bank cannot replace a failed initial control or change a registered position. The game rerun holds the original selected models fixed. Both earlier history comparisons remain quarantined.

**Withholding and release condition.** Only aggregates are released. Keep player predictions, individual records and all panel files local.

[Released table](W16-R4-DEEP-BANKS.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK16/R4-DEEP-BANKS.json)
