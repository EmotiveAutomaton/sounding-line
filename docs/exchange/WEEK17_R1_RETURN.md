# Week 17 · R1 synthetic reserve

This supplement records one completed reserve tier on 27 December 2026. The [earlier roster](WEEK17_RETURN.md) remains a snapshot. Its 61 completed records and R1 give **62 of 70 local completions (88.6%)**. R2, R3, five extension studies and the R4 review remain.

## What the repeat established

Under the original matching rules, too few simulations produced a usable comparison to meet the 85% recovery criterion at the middle dose. Conditioning on the usable cases would change the denominator. Both rules for checking behavior before a later game event produced 54 calls per 1,000 histories. The nominal reference was 50. These checks do not change the six registered decisions or the separate two-test family.

Each row below describes 1,000 fresh simulated histories. Both previous-game checks used the same histories. They retained all 9,600 game opportunities per history and the 8,800 with an earlier game, including stops.

| Condition | Calls | Estimable histories | All attempts |
|---|---:|---:|---:|
| NONFUNG-3, middle dose | 44 | 385 | 1,000 |
| NONFUNG-4, middle dose | 71 | 146 | 1,000 |
| NONFUNG-2b, preceding | 54 | 1,000 | 1,000 |
| NONFUNG-2b, fatigue | 54 | 1,000 | 1,000 |

The [report](r48/W17-R1-DEEP-1000-BANKS.md) and [aggregate table](r48/W17-R1-DEEP-1000-BANKS.csv) give pointwise exact intervals and the support, balance and recovery counts. The [method table](r48/W17-R1-DEEP-1000-BANKS-methods.csv) separates all 15 estimators. Each label starts with the reliability in percent or the original measurement repeat, followed by the bank and scenario. Each method row uses its own call count and 1,000 panels. Shared simulations cannot be pooled as independent replications.

## Scope and recovery

Nine eligible banks supplied 97 worlds. The [local precision review](../design/stage-15/week17/R1_PRECISION.md) keeps 200 initial, 800 fresh and 1,000 combined panels separate. Only the fresh panels set the descriptive 80% brackets across 368 dose curves. No interpolation or extrapolation was used. There were 388 reliability settings, 19 original-quality repeats and 192 additional conditions. Three original NONFUNG-4 histories had an empty arm. Each contributes one unsupported attempt and no call. The [receipt](../../results/phase_2_4_stage_15/WEEK17/R1-DEEP-1000-BANKS.json) binds this release to the full replay.

The table records CPU seconds separately. The interrupted workers have only a measured lower bound. The original selection runs retain their earlier charges.

| Work | CPU seconds |
|---|---:|
| Completed continuations | 109,984.453125 |
| Completed sensitivity settings | 557,764.562500 |
| Interrupted predecessors, recorded portion | 4,015.281250 |
| Failed addendum attempt | 24,446.531250 |
| Prefix inspection | 17.640625 |
| Repaired addendum including replay | 9,190.828125 |
| Terminal inventory audit | 12.718750 |

No human outcome or participant record entered the reserve. Its purpose was to check the instruments. The two original lead holds remain in place.
