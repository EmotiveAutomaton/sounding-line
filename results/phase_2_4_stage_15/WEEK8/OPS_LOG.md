# Week 8 operating record

### November 29 final addendum

The 11:00 Pacific final is filed. The calendar reader exited after drain. The owner verified its native identity had ended and recovered the final tick with the existing reader. All 35 reports and all 77 settlements were checked again. [Final addendum](../../../docs/exchange/WEEK8_FINAL_ADDENDUM.md).


### November 29 drain reconciliation

At the 10:00 Pacific drain, all 77 Week 8 reservations had exactly one terminal record and a matching cost receipt. All starts preceded the freeze. Across attempts, 57 ended in completion and 20 ended in failure. Across studies, all 35 rows had a published disposition and matching report and numerical table (23 workstation, 12 Spark).

The settled campaign charge was 311,063.109375 of 2,000,000 CPU-seconds. Week 8 used 21 of its 30 sealed invocations. Both queues were empty and all eight shared slots were free. The two dispatchers and successor service had exited at freeze. The calendar reader remained live for the 11:00 Pacific final addendum.

Drain receipt SHA-256: `621d4adf60e3a1659d12eed7d4025b3a62422125178b767f95410095256dc686`.

### November 29 start freeze

New starts closed at 08:00 Pacific. The workstation and Spark dispatchers and the successor service exited on schedule. The calendar reader remained live for the 10:00 drain and 11:00 final addendum.

All 35 commissioned rows had published dispositions (23 workstation, 12 Spark). All 77 reservations predated the freeze, had terminal records and matched their cost receipts. The ledger recorded 311,063.109375 CPU-seconds and 21 of the 30 Week 8 sealed invocations. Eight shared slots were free and the ready list was empty.

The calendar receipt was written at 16:00:00.355089 UTC. Its SHA-256 is `b6e733a6fbb9cfe84f730a438dcc75773cf240a6e87615fa0b9c21be96bd1762`.

2026-11-29T03:32:52.991214+00:00 S15-W8-ATL3-DN. 265 previously verified cells were recovered byte for byte and 289 were completed on continuation. Both attempts charged 24,194.59375 CPU-seconds in total against the 60,000-second allowance.

2026-11-29T01:45:56.356342+00:00 S15-W8-LGH9-DN. Both source censuses and both independent replays were verified. All LGH9 attempts together used 12,508.2969 CPU-seconds.

2026-11-29T01:45:56.356342+00:00 OPS-S15-W8-LGH9-AMI-PROFILES. The original and independent replay each covered all 171 AMI meetings and produced identical aggregate and example data. The original used 2,981.5781 CPU-seconds and verification used 2,907.0781, for 5,888.6562 charged to this attempt.

2026-11-29T01:33:40.290585+00:00 OPS-S15-W8-LGH9-ICSI-PROFILES. The original and independent replay each covered all 75 ICSI meetings and produced identical aggregate and example data. The original used 3,291.8438 CPU-seconds and verification used 3,212.8281, for 6,504.6719 charged to this attempt.

2026-11-29T00:33:56.367274+00:00 S15-W8-LGH8-DN. Original and independent replay aggregates matched for each corpus. All 2,400 shuffle estimates were checked. Across 4 charged attempts LGH8 used 17,016.7656 CPU-seconds.

2026-11-29T00:33:56.367274+00:00 OPS-S15-W8-LGH8-AMI-EQUAL-WINDOWS. The original and replay passes each covered all 171 AMI meetings. The resulting aggregate files matched byte for byte. The original pass used 2,855.2812 CPU-seconds in the prior attempt. That attempt was charged 5,159.4062, including the interrupted replay. Import and verification in the recovery used 2,855.4062 CPU-seconds.

2026-11-28T23:16:04.479169+00:00 OPS-S15-W8-LGH8-RESOURCE-FLOOR-1. The original calculation covered all 171 AMI meetings. The independent replay stopped after 141 meetings when the shared resource floor was reached. The interrupted attempt was charged 5,159.40625 CPU-seconds. The successor retains the original row allowance, source and resource limits. The qualified continuation imports the pinned original and restarts independent verification from the source audio under a 9,840 CPU-second limit.

2026-11-28T23:16:04.484821+00:00 OPS-S15-W8-ATL3-RESOURCE-FLOOR-1. The atlas preserved 265 of 554 cells in the registered order. Each had passed both fits before the shared resource floor stopped the worker. The interrupted attempt was charged 10,913.59375 CPU-seconds. The successor retains the original row allowance, source and resource limits. The qualified continuation copies the verified prefix and starts new fits at cell 266 with the original seeds and both batch sizes, under a 49,086 CPU-second limit.

2026-11-28T21:05:19.666364+00:00 S15-W8-TMP6-DQ. Spark returned native exit 12 after 2,157.8 seconds. No table was released. With two threads, CPU use could have been at most 4,315.6 seconds, below the 20,000-second limit. Amendment DQ stops the study at part zero. The launcher charged the full 20,000 CPU-second reservation for this research invocation. The earlier shared rehearsal was accounted for separately.

2026-11-28T20:28:47.733898+00:00 S15-W8-TMP5-DQ. The first part returned native exit 12 after 8,784.8 seconds and released no table. With two threads, CPU use was at most 17,569.5 seconds, below the 20,000-second limit. Amendment DQ stops the study at this part. The research invocation was charged its full 20,000 CPU-second reservation. Actual consumption was not metered by the launcher. The earlier, shared invented-data rehearsal was charged separately.

2026-11-28T20:06:29.484298+00:00 OPS-S15-W8-LGH8-ICSI-EQUAL-WINDOWS. The original and replay passes each covered all 75 ICSI meetings. The resulting aggregate files matched byte for byte. The original pass used 3,003.4531 CPU-seconds and the replay used 2,890.5781, for 5,894.0312 CPU-seconds charged to this attempt.

2026-11-28T18:27:38.516324+00:00 OPS-S15-W8-LGH9-NUMERIC-REPAIR. ICSI recorded completion of two meetings before an undefined feature stopped the example check. The attempt used 114.96875 CPU-seconds and produced no group table or described moments. Both corpus-specific readers qualified with the original input and model pins. ICSI has a 29,000 CPU-second reservation cap and AMI has 30,000 under the shared 60,000-second LGH9 limit. The native dispatcher admits them as shared capacity becomes available.

2026-11-28T18:22:26.413729+00:00 OPS-S15-W8-LGH8-NUMERIC-REPAIR. ICSI processed all 75 meetings and stopped at the original held-out roster check. An undefined feature made the array nonnumeric. The first attempt used 3,107.921875 CPU-seconds and returned no estimated models. Both corpus-specific readers qualified with the original input and model pins. ICSI has a 10,000 CPU-second reservation cap and AMI has 15,000 under the shared 30,000-second LGH8 limit. The native dispatcher admits them as shared capacity becomes available.

2026-11-28T18:16:04.074926+00:00 S15-W8-DRV2-DN. Verified both native children, original inputs, matching result bytes and 6.8906 charged CPU-seconds.

2026-11-28T18:15:28.599468+00:00 S15-W8-NKY1-DN. Verified the pooled replay, 9 source hashes and 2.5312 charged CPU-seconds.

2026-11-28T18:13:41.959140+00:00 OPS-S15-W8-NKY1-0072-COMPONENT. The counted original pass and separate replay consumed 4.8281 CPU-seconds. The authenticated result and its control draws remain bound to the member receipt.

2026-11-28T18:13:06.079590+00:00 OPS-S15-W8-NKY1-0070-COMPONENT. The counted original pass and separate replay consumed 3.3438 CPU-seconds. The authenticated result and its control draws remain bound to the member receipt.

2026-11-28T18:10:14.280354+00:00 OPS-S15-W8-NKY1-0064-COMPONENT. The counted original pass and separate replay consumed 19.0625 CPU-seconds. The authenticated result and its control draws remain bound to the member receipt.

2026-11-28T18:06:13.519154+00:00 OPS-S15-W8-NKY1-0063-COMPONENT. The counted original pass and separate replay consumed 3.4219 CPU-seconds. The authenticated result and its control draws remain bound to the member receipt.

2026-11-28T18:09:01.430271+00:00 OPS-S15-W8-NKY1-0060-COMPONENT. The counted original pass and separate replay consumed 4.8906 CPU-seconds. The authenticated result and its control draws remain bound to the member receipt.

2026-11-28T18:06:40.008288+00:00 OPS-S15-W8-NKY1-0057-COMPONENT. The counted original pass and separate replay consumed 35.2500 CPU-seconds. The authenticated result and its control draws remain bound to the member receipt.

2026-11-28T18:02:32.500216+00:00 S15-W8-PBK2-DN. Verified the pooled replay, 4 source results, both measured processes and the 2.2812 CPU-second charge.

2026-11-28T18:02:28.573505+00:00 S15-W8-SAD1-DN. Verified the pooled replay, 9 source results, both measured processes and the 2.3750 CPU-second charge.

2026-11-28T18:02:52.277928+00:00 OPS-S15-W8-NKY1-0062-COMPONENT. The counted original pass and separate replay consumed 3.1094 CPU-seconds. The authenticated result and its control draws remain bound to the member receipt.

2026-11-28T18:02:54.151928+00:00 OPS-S15-W8-NKY1-0056-COMPONENT. The counted original pass and separate replay consumed 11.4844 CPU-seconds. The authenticated result and its control draws remain bound to the member receipt.

2026-11-28T18:02:41.241560+00:00 OPS-S15-W8-NKY1-0039-COMPONENT. The counted original pass and separate replay consumed 4.7344 CPU-seconds. The authenticated result and its control draws remain bound to the member receipt.

2026-11-28T17:52:16.031251+00:00 OPS-S15-W8-TMP5-DQ-REHEARSAL. Verified the launcher identity, target image, native exit, aggregate hashes, conservative reservation and downstream review.

2026-11-28T17:52:12.686521+00:00 OPS-S15-W8-SAD1-0070-COMPONENT. The counted original pass and separate replay consumed 2.2344 CPU-seconds. The authenticated result and its control draws remain bound to the member receipt.

2026-11-28T17:52:02.709076+00:00 OPS-S15-W8-SAD1-0064-COMPONENT. The counted original pass and separate replay consumed 2.1250 CPU-seconds. The authenticated result and its control draws remain bound to the member receipt.

2026-11-28T17:51:55.834728+00:00 OPS-S15-W8-SAD1-0062-COMPONENT. The counted original pass and separate replay consumed 4.2812 CPU-seconds. The authenticated result and its control draws remain bound to the member receipt.

2026-11-28T17:52:21.855859+00:00 OPS-S15-W8-PBK2-0072-COMPONENT. The counted original pass and separate replay consumed 3.9062 CPU-seconds. The authenticated result and its control draws remain bound to the member receipt.

2026-11-28T17:52:08.014230+00:00 OPS-S15-W8-PBK2-0070-COMPONENT. The counted original pass and separate replay consumed 2.1094 CPU-seconds. The authenticated result and its control draws remain bound to the member receipt.

2026-11-28T17:51:57.820119+00:00 OPS-S15-W8-PBK2-0057-COMPONENT. The counted original pass and separate replay consumed 2.1875 CPU-seconds. The authenticated result and its control draws remain bound to the member receipt.

2026-11-28T17:45:37.535563+00:00 S15-W8-TMP4-DN. One sealed invocation completed in 273.8 seconds elapsed. The full reservation of 20,000 CPU-seconds was charged.

2026-11-28T17:41:43.882274+00:00 OPS-S15-W8-SAD1-0072-COMPONENT. The counted original pass and separate replay consumed 12.0156 CPU-seconds. The authenticated result and its control draws remain bound to the member receipt.

2026-11-28T17:41:18.496618+00:00 OPS-S15-W8-SAD1-0063-COMPONENT. The counted original pass and separate replay consumed 2.4531 CPU-seconds. The authenticated result and its control draws remain bound to the member receipt.

2026-11-28T17:41:36.994334+00:00 OPS-S15-W8-SAD1-0060-COMPONENT. The counted original pass and separate replay consumed 2.2344 CPU-seconds. The authenticated result and its control draws remain bound to the member receipt.

2026-11-28T17:41:25.026395+00:00 OPS-S15-W8-SAD1-0057-COMPONENT. The counted original pass and separate replay consumed 13.5312 CPU-seconds. The authenticated result and its control draws remain bound to the member receipt.

2026-11-28T17:41:11.486488+00:00 OPS-S15-W8-SAD1-0056-COMPONENT. The counted original pass and separate replay consumed 3.5469 CPU-seconds. The authenticated result and its control draws remain bound to the member receipt.

2026-11-28T17:41:25.437732+00:00 OPS-S15-W8-PBK2-0056-COMPONENT. The counted original pass and separate replay consumed 1.9688 CPU-seconds. The authenticated result and its control draws remain bound to the member receipt.

2026-11-28T17:33:04.381100+00:00 OPS-S15-W8-SAD1-0039-COMPONENT. The counted original pass and separate replay consumed 4.2812 CPU-seconds. The authenticated result and its control draws remain bound to the member receipt.

2026-11-28T17:34:50.551201+00:00 S15-W8-GAT4-DN. Verified the immutable native review, output hashes, two measured child exits and 113.7812 CPU-seconds.

2026-11-28T17:32:57.188747+00:00 S15-W8-GAT3-DN. Verified the immutable native review, output hashes, two measured child exits and 10.7656 CPU-seconds.

2026-11-28T17:33:07.930513+00:00 S15-W8-ADM3-DN. Verified the immutable native review, output hashes, two measured child exits and 24.0781 CPU-seconds.

S15-W8-REC1-RECORD. [Correction of the Week 8 record](REC1_RECORD_CORRECTIONS.md). All 33 released MNG1 table rows replayed. Eight labels changed across four years. All numerical fields matched.

2026-11-28T01:41:37.061296+00:00 S15-W8-ATL2-R48. The supervisor closed the row at its registered stopping margin, charging 19,991.234375 CPU-seconds against 20,000. The campaign drain was still ahead. The job finished 436 of 992 registered cells. Sizes in the summary count replayed cells. Each cell had ten planned splits. The checkpoints do not store participant totals for individual half-sample fits.

2026-11-28T01:12:07.360082+00:00 S15-W8-TMP3-R48. The Spark research job ended with native exit 137 after 9,009 seconds elapsed. The launcher returned code 4 and the disclosure gate was skipped. The receipts do not identify the cause of termination. The research submission was charged its full 18,000 CPU-second reservation. Including the two rehearsals, TMP3 was charged 18,647.40625 of 20,000 CPU-seconds. The charge is the accounting rule and does not measure actual CPU consumption.

2026-11-27T22:41:54.936570+00:00 S15-W8-TMP2-R48. Verified both submissions against native Spark records and both constructed terminal receipts.

2026-11-27T21:52:17.420874+00:00 S15-W8-LGH6-R48. Validated the terminal receipt and projected only registered aggregate fields.

2026-11-27T20:55:58.114965+00:00 S15-W8-RML1-R48. Validated the terminal receipt and projected only registered aggregate fields.

2026-11-27T20:44:32.427226+00:00 S15-W8-LAG2-R48. Validated the terminal receipt and projected only registered aggregate fields.

2026-11-27T20:01:55.622945+00:00 OPS-S15-W8-TMP2-DN-SOURCE-REHEARSAL. Filed original binding refusal, Windows cleanup error and measured fixture completion. No real-source figure returned.

2026-11-27T20:06:29.920606+00:00 S15-W8-BMP1-R48. Validated the terminal receipt and projected only registered aggregate fields.

2026-11-27T20:04:13.889472+00:00 S15-W8-DRV1-R48. Validated the terminal receipt and projected only registered aggregate fields.

2026-11-27T20:03:45.438881+00:00 S15-W8-TWO3-R48. Validated the terminal receipt and projected only registered aggregate fields.

2026-11-27T20:03:51.865135+00:00 S15-W8-MNG1-R48. Validated the terminal receipt and projected only registered aggregate fields.

2026-11-27T20:01:14.846267+00:00 S15-W8-ADP1-R48. Validated the terminal receipt and projected only registered aggregate fields.

2026-11-27T20:01:01.744009+00:00 S15-W8-ACC1-R48. Validated the terminal receipt and projected only registered aggregate fields.

2026-11-27T20:02:03.521458+00:00 S15-W8-LKG2-R48. Validated the terminal receipt and projected only registered aggregate fields.

2026-11-27T20:01:05.125122+00:00 S15-W8-SLD8-R48. Validated the terminal receipt and projected only registered aggregate fields.

2026-11-27T20:01:18.260478+00:00 S15-W8-SLD9-R48. Validated the terminal receipt and projected only registered aggregate fields.

2026-11-27T20:02:09.810024+00:00 S15-W8-SLD7-R48. Validated the terminal receipt and projected only registered aggregate fields.

2026-11-27T18:33:52Z. Five rows have landed. The diary replay was active and had completed 412 of 649 cells. Fourteen studies were ready, including BMP1 after the body-map admission. TMP3 awaits the engine's TP72 conversation adapter and random heads. Both dispatchers and the 15-minute reader were live. Seven slots were free. A new launcher needed 15.8 GiB of available Windows memory commitment under the shared reserve. An independent catalogue check entered 17 more diaries for future atlas work. The source, dictionary and terms digests are in the [prospective register](ADM2_ATLAS_ROUTES.json).

2026-11-27T18:20:09.939891+00:00 OPS-S15-W8-ADM2-SOURCE-ADMISSIONS. All three source checks reproduced. The body-map runner qualified against the completed admission. No sealed invocation was used.

2026-11-27T18:12:16Z. Four Week 8 rows are filed. Fourteen have qualified work and the 0057 diary replay has verified 376 of 649 cells. The local and sealed dispatchers and the standing queue reader matched their Windows process identities. The longest interval between recorded queue reads was 15 minutes. A brief opening admitted LGH7 and its replay. At inspection, seven shared slots were free and the remaining Windows memory commitment was 14.83 GiB. A new Spark launcher required 15.75 GiB including the shared reserve. The dispatchers continued checking capacity. The fixed 192-entry archive census is filed. The body-map code and its constructed checks are ready for ADM2's admission receipt. The invented-conversation receiver passed, and the engine's TP72 conversation adapter is pending.

2026-11-27T18:05:17.780526+00:00 OPS-S15-W8-LGH7-MEETING-ROLES. Both annotation reads and the independent role calculation matched. The AMI figures and scientific disposition are filed under class P in the LGH7 report.

2026-11-27T17:14:37Z. Ten studies have qualified. LAG2 and a companion worker hold two of eight shared slots. The workstation reported 44.89 GiB of available RAM, 16.92 GiB of remaining memory commitment and 642.41 GiB of free disk. The live leases reserved another 7.10 GiB. With the existing handoff allowance and operating floor, the smallest sealed launch needed 21.60 GiB of headroom. The standing reader and both dispatchers were verified against their native creation identities. Five additional designs passed their constructed checks. [Room-level laughter](../../../docs/design/stage-15/week8/RML1.md) · [Wellbeing scales](../../../docs/design/stage-15/week8/SLD9.md) · [Liking and traits](../../../docs/design/stage-15/week8/LKG2.md) · [Time use](../../../docs/design/stage-15/week8/MNG1.md) · [Marriage and purpose](../../../docs/design/stage-15/week8/SLD7.md).

2026-11-27T16:32:54.076049+00:00 OPS-S15-W8-SLD8-WAVE-ONE-STRUCTURE. All linked diary people matched the original survey key and consistent observed family codes. Six daily feelings and all five released traits bind.

2026-11-27T16:32:47.337254+00:00 OPS-S15-W8-TMP2-SOURCE-TRANSFER. The SSH hash read stalled before submission. Zero invocations and zero CPU-seconds were charged.

2026-11-27T16:23:07.218691+00:00 OPS-S15-W8-SLD6-STRESSOR-DISPOSITION. Five native code-12 dispositions. Six total invocations including the header, 15,800 CPU-seconds charged.

2026-11-27T15:54:31.474403+00:00 OPS-S15-W8-SLD6-WAVE2-STRUCTURE. All five traits and required diary columns bind. Native exit 0. One invocation charged 300 CPU-seconds.

2026-11-27T15:38:45.670188+00:00 OPS-S15-W8-LKG1-SEALED-DISPOSITION. Native code 12, launcher code 4, no table, one invocation, 3,600 CPU-seconds charged.

2026-11-27T15:18:35.951733+00:00 S15-W8-SLD5-MARITAL-LOSS. All 20 gated aggregate rows reproduced in one sealed invocation.
