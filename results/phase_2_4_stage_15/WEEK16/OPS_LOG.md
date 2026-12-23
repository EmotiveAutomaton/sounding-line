# Week 16 execution

CPU accounting includes failed attempts. Supervision and verification are recorded separately. There is no closing time, stop ladder or CPU ceiling.

| Attempt | CPU seconds | Terminal |
|---|---:|---|
| W16-BIND | 5.6875 | Complete |
| W16-PERSON-1-cal | 13.9531 | Complete |
| W16-PERSON-2-cal | 5448.4531 | Complete |
| W16-PERSON-bind | 2.4688 | Complete |
| W16-REPAIR-1-cal | 26.8906 | Complete |
| W16-REPAIR-bind | 4.4219 | Failed |
| W16-REPAIR-bind-pairs | 4.1406 | Complete |
| W16-REPAIR-bind-repair1 | 10.6094 | Complete |
| W16-ROOM-1-cal | 10.9844 | Complete |
| W16-ROOM-bind | 1.4844 | Complete |
| W16-SPEECH-2-cal | 589.3125 | Complete |
| W16-SPEECH-3-cal | 4529.9844 | Failed |
| W16-SPEECH-bind | 17.2188 | Complete |
| W16-SPEECH-cal | 17.0469 | Complete |
| W16-WASH-1-cal | 5.3750 | Complete |
| W16-WASH-2-cal | 3.6562 | Complete |
| W16-WASH-3-cal | 6.5000 | Complete |
| W16-WASH-bind | 4.2500 | Complete |

Execution CPU seconds total 10702.4375. Supervision and verification CPU seconds total 139.2031.

The initial REPAIR reader passed a set to a vector interface. The retry counted speakers but mistook reciprocal references for shared pair IDs. The additional counterpart check supersedes that field only.

The planning target is 360 CPU-hours. Only timed and qualified work counts toward it. Untimed builds remain a coverage deficit.

The first SPEECH-3 calibration stopped on a line-search failure after 97 complete panels. The [recovery protocol](../../../docs/design/stage-15/week16/SPEECH_3_RECOVERY.md) keeps every panel and charges the failed attempt separately. The same training fit passed both gradient checks during verification. The calibration still requires 200 complete panels per arm and an exact replay.
