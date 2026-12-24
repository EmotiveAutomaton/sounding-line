# Week 16 execution

CPU accounting includes failed attempts. Supervision and verification are recorded separately. There is no closing time, stop ladder or CPU ceiling.

| Attempt | CPU seconds | Terminal |
|---|---:|---|
| W16-BIND | 5.6875 | Complete |
| W16-CHECK16-holm | 1.8594 | Complete |
| W16-CHECK16-PERSON-1 | 0.9844 | Complete |
| W16-CHECK16-PERSON-2 | 3088.6250 | Complete |
| W16-CHECK16-ROOM-1 | 0.7969 | Complete |
| W16-CHECK16-SPEECH-1 | 5.8281 | Complete |
| W16-CHECK16-WASH-1 | 0.2344 | Complete |
| W16-CHECK16-WASH-2a | 0.6250 | Complete |
| W16-COOL-costello | 1.8906 | Complete |
| W16-PERSON-0075 | 7.2031 | Complete |
| W16-PERSON-0076 | 1.0625 | Complete |
| W16-PERSON-1 | 2.8906 | Complete |
| W16-PERSON-1-cal | 13.9531 | Complete |
| W16-PERSON-2 | 2.9062 | Failed |
| W16-PERSON-2-cal | 5448.4531 | Complete |
| W16-PERSON-2-repair1 | 15.8594 | Failed |
| W16-PERSON-2-repair2 | 21.7500 | Failed |
| W16-PERSON-2-repair3 | 3099.6719 | Complete |
| W16-PERSON-bind | 2.4688 | Complete |
| W16-PERSON-seamless | 31.3125 | Complete |
| W16-R1-PERSON-aspects | 8.3750 | Complete |
| W16-R2-WASH-diurnal-atus | 15.3281 | Failed |
| W16-R2-WASH-diurnal-atus-repair1 | 565.0156 | Complete |
| W16-R3-SPEECH-chunk-overwriting | 5.2031 | Failed |
| W16-R3-SPEECH-chunk-overwriting-repair1 | 16.2969 | Failed |
| W16-R3-SPEECH-chunk-overwriting-repair2 | 64.9531 | Complete |
| W16-R4-DEEP-BANKS | 18.2344 | Complete |
| W16-R4-DEEP-BANKS-part0 | 742.4062 | Failed |
| W16-R4-DEEP-BANKS-part0-repair1 | 4036.9219 | Complete |
| W16-R4-DEEP-BANKS-part1 | 835.8438 | Failed |
| W16-R4-DEEP-BANKS-part1-repair1 | 3794.1875 | Complete |
| W16-R4-DEEP-BANKS-part2 | 453.3125 | Failed |
| W16-R4-DEEP-BANKS-part2-repair1 | 4087.5938 | Complete |
| W16-R4-DEEP-BANKS-part3 | 800.5156 | Failed |
| W16-R4-DEEP-BANKS-part3-repair1 | 3774.2188 | Complete |
| W16-R4-DEEP-BANKS-part4 | 283.5156 | Failed |
| W16-R4-DEEP-BANKS-part4-repair1 | 4285.9062 | Complete |
| W16-REPAIR-1 | 14.5156 | Complete |
| W16-REPAIR-1-cal | 26.8906 | Complete |
| W16-REPAIR-bind | 4.4219 | Failed |
| W16-REPAIR-bind-pairs | 4.1406 | Complete |
| W16-REPAIR-bind-repair1 | 10.6094 | Complete |
| W16-REPAIR-cheng | 2.0625 | Complete |
| W16-ROOM-1 | 1.7812 | Complete |
| W16-ROOM-1-cal | 10.9844 | Complete |
| W16-ROOM-bind | 1.4844 | Complete |
| W16-ROOM-habermas | 3.9688 | Complete |
| W16-ROOM-meetings | 15.0156 | Complete |
| W16-SPEECH-1 | 7.7500 | Complete |
| W16-SPEECH-2 | 19.2656 | Failed |
| W16-SPEECH-2-cal | 589.3125 | Complete |
| W16-SPEECH-2-repair1 | 69.8594 | Failed |
| W16-SPEECH-2-repair2 | 843.6250 | Complete |
| W16-SPEECH-3 | 536.7656 | Complete |
| W16-SPEECH-3-cal | 4529.9844 | Failed |
| W16-SPEECH-3-cal-repair1 | 4501.1250 | Complete |
| W16-SPEECH-bind | 17.2188 | Complete |
| W16-SPEECH-cal | 17.0469 | Complete |
| W16-WASH-1 | 2.1094 | Complete |
| W16-WASH-1-cal | 5.3750 | Complete |
| W16-WASH-2-cal | 3.6562 | Complete |
| W16-WASH-2a | 2.5000 | Complete |
| W16-WASH-2b | 11.5781 | Complete |
| W16-WASH-2c | 10.2188 | Complete |
| W16-WASH-3 | 41.6562 | Complete |
| W16-WASH-3-cal | 6.5000 | Complete |
| W16-WASH-bind | 4.2500 | Complete |
| W16-WASH-habit-prune | 5.2656 | Complete |
| W16-WASH-pharmaco | 2.3281 | Complete |
| W16-WASH-urai | 1.2812 | Failed |
| W16-WASH-urai-repair1 | 1.6562 | Complete |

Execution CPU seconds total 46868.0938. Supervision and verification CPU seconds total 612.2344.

The initial REPAIR reader passed a set to a vector interface. The retry counted speakers but mistook reciprocal references for shared pair IDs. The additional counterpart check supersedes that field only.

The planning target is 360 CPU-hours. Only timed and qualified work counts toward it. Untimed builds remain a coverage deficit.

The first Urai run refused nonpositive response times before fitting. The [retry](../../../docs/design/stage-15/week16/WASH-urai.md#response-clock-qualification) kept original adjacency and required two positive times. Retain both charges.

The [six authorized studies](../../../docs/design/stage-15/week16/R46.md) completed in order while the CANDOR source request stayed open. A changed handoff stopped the initial source check before reservation. Revalidation added Costello to the roster. The [next instruction](../../../docs/design/stage-15/week16/RESERVE.md) allows Costello and R1 through R4 to proceed before CANDOR.

R2 completed the diary checkpoint and stopped on a floating-point sampling frequency in the first film slice. The retry checks for exactly 1000 Hz before converting to an integer index. A two-clock regression test passed. Both attempts remain charged.

R3 stopped before replay because 1,447 local files did not equal 1,445 registered sessions. All original hashes and registered event counts matched. The [retry](../../../docs/design/stage-15/week16/R3-SPEECH-chunk-overwriting.md) keeps the prior two exclusions and the complete writer roster.

The first R3 retry refused a non-text insertion. The second uses the existing 1,399-session timing roster across 61 writers, with original digests and event counts. No object was converted to text. Retain all attempts.

[R4](../../../docs/design/stage-15/week16/R4-DEEP-BANKS.md) partitions the six passing banks by panel ordinal across five ordinary CPU slots. Part zero also replays the history discrepancy. All charged parts and the join count as one roster unit.

The [R4 recovery](../../../docs/design/stage-15/week16/R4_RECOVERY.md) reused 4,099 verified checkpoints across 5 interrupted partitions. The retries reproduced the original optimizer refusals on the same panels and used 33 training refinements under both derivative checks. The original attempts, retries and combined replay used 23,112.6562 CPU seconds. The join checked all 4,800 additional panels, the original 1,200 and the five history folds.

The ready list emptied on 23 December 2026 at 05:18:55.489888 Pacific (13:18:55.489888 UTC). Week 16 remains open for CANDOR.

SPEECH-2 stopped before the first acted fit. The [format audit](../../../docs/design/stage-15/week16/SPEECH_2_RANK.md#acted-recording-layout-correction) confirmed that every stereo recording carries two identical copies. The retry accepts this layout only after checking every sample for equality. Each attempt retains its own charge.

The first SPEECH-2 retry reached the paired archive and stopped on the integer full-scale check. The [float audit](../../../docs/design/stage-15/week16/SPEECH_2_RANK.md#paired-recording-format-correction) checked all paired headers and every floating-point member. The second retry preserves original levels, rechecks both channels in the authenticated edition and repeats all comparisons.

The first SPEECH-3 calibration stopped on a line-search failure after 97 complete panels. The [recovery protocol](../../../docs/design/stage-15/week16/SPEECH_3_RECOVERY.md) keeps every panel and charges the failed attempt separately. The same training fit passed both gradient checks during verification. All 200 panels replayed across three arms. The failed control prevents interpreting the affected mixture.

The original PERSON-2 attempt stopped before fitting. The reader expected a scheduled prompt number that the provider omits throughout. Keep the original charge. The [clock audit](../../../docs/design/stage-15/week16/PERSON_2_CLOCK.md) limits the answered-prompt comparison to description and preserves the protected slot at one.

The first two clock retries stopped during the baseline fits, before any rotation. The second reproduced an excessive derivative after nominal convergence. Synthetic checks traced a discrepancy to the moving quadrature points. The two corrected derivatives match central differences across twelve constructed cases without changing the likelihood, threshold, folds or seeds. Preserve all three charges.

The corrected primary completed all 200 rotations. Its block and terminal receipts refer to one execution charge. A paired report requires agreement with the independent replay.

## December 23 Pacific · R4 publication

[GitHub main](https://github.com/EmotiveAutomaton/sounding-line/commit/ac5367b6a9c503dcb71f25ab1637fbfdeea96536) verified at 2026-12-24T04:13:46.036015+00:00. The 18 receipts cover seven blocks, five failed partitions, five successful retries and one combined report. The 11 attempts used 23,112.65625 CPU seconds, already charged above. The return, digest, released table, report, methods and evidence records matched the remote tree. All 49 completed units have publication receipts. SPEECH-candor still needs the attention key.
