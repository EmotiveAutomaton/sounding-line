# Week 9 opening operations

The first three reviewed CPU jobs ran against the Week 9 ledger while the two queue dispatchers were prepared. The two completed operator checks have seven-part reports and full constructed tables.

| Unit | Disposition | CPU-seconds | Evidence |
|---|---|---:|---|
| BND1-band-replay | All five world rows reproduced | 77.765625 | [Report](../../../docs/exchange/r48/W9-BND1-band-replay.md) |
| FAD1-tworates-replay | All thirty world, diary and statistic rows reproduced | 137.890625 | [Report](../../../docs/exchange/r48/W9-FAD1-tworates-replay.md) |
| SET1-operator-replay | Child exit 1 during the registered four-world comparison | 1512.875 | Original terminal SHA-256 720f6db17a7eacd2a0fc518a888983684454d84fea2f34ed052a6732a5fd1490 |

The comparison recorded “differs: 16 cells out of tolerance; the largest difference is 0.0377 (row 325, mean_ess)”. The local interpreter was Python 3.13.2 with NumPy 2.4.6 and SciPy 1.17.1. The original run and its cost are preserved. The setting-dependent real fits await a passing complete replay. The single next-block retry uses an isolated environment with NumPy 2.5.3 and SciPy 1.18.1. The two wheels match the official PyPI digests. The workstation interpreter remains on the 3.13.2 patch release. Immutable retry review SHA-256 5e25247ee9407a76ea1c281ba17593bb1702bba844729b7ecff568dc4a329248.

Block 1 was armed at 2026-11-29 11:18:52 Pacific Standard Time. Both Windows dispatchers registered native process identities and loaded the same plan. The target fixture uses the same gate as the real pilot. The Spark runner and gate were checked against their installed SHA-256 values at submission. The first qualifying real job ran through the existing read-only sealed route.

The watcher has one owner and one deadline, 2026-11-29 17:18:52 Pacific Standard Time. A numbered block completion or a registered safety interrupt can bring it forward. Individual terminal files remain in the watch inventory. The local runtime and watcher tests exercised result collection and the trigger distinction. The Week 8 final addendum was filed independently.

[Block state](../../../docs/design/stage-15/week9/BLOCK_STATE.json) · [Week table](../../../docs/design/stage-15/week9/WK9T.md) · [Predictions](../../../docs/design/stage-15/week9/PREDICTIONS.md)
