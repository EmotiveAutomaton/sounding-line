The ready list has been nonempty since 18 December at 15:41:07 UTC. 24 of 123 units landed (19.5%) as of 18 December 15:43 UTC.

# Week 12 · Round 45

The Week 11 closing table takes priority at 04:00 UTC on December 19. The earlier reports remain [on file](WEEK11_RETURN.md). All earlier inventoried studies have reports.

The five starters entered Block 152 together. The workstation uses Gear 2 on the existing shared CPU budget. Spark has no assigned job on this sheet. No sealed or paid call was made. [Decisions before the first draw](../design/stage-15/week12/DESIGN.md).

The [HARD inventory](WEEK12_HARD.md) expands 32 reports into 42 separate estimates. It schedules 42 replays, 42 splits by people and 19 time splits. MD1 and both ADP1 estimates use first plays only. Their initial time flags were corrected before replay. The two pooled tables count as units.

**Dispatch fault accounting.** 2.3353 slot-hours is the conservative upper bound on ready work waiting beside a free slot. It includes every second from review to reservation, including dispatcher polling and waits for the shared memory floor. The floor still applies with a nominally free slot. Settled Week 12 use totals 4,259.25 CPU-seconds. Open reservations are separate.

Each row is one report. A pending independent implementation belongs to Sounding Line. The order follows section 5.

| Unit | State | Evidence or next action |
|---|---|---|
| W12-X23-time | landed | [Report and figures](r48/W12-X23-time.md) |
| W12-EXPO-bind | landed | [Report and figures](r48/W12-EXPO-bind.md) |
| W12-HARD-list | landed | [Report and figures](r48/W12-HARD-list.md) |
| W12-X21-bind | landed | [Report and figures](r48/W12-X21-bind.md) |
| W12-CW-bind | landed | [Report and figures](r48/W12-CW-bind.md) |
| W12-X23-anchor | landed | [Report and figures](r48/W12-X23-anchor.md) |
| W12-X23-grid-14 | landed | [Report and figures](r48/W12-X23-grid-14.md) |
| W12-X23-grid-30 | landed | [Report and figures](r48/W12-X23-grid-30.md) |
| W12-X23-grid-56 | running | Workstation in Gear 2. |
| W12-X23-grid-120 | running | Workstation in Gear 2. |
| W12-X23-grid-365 | running | Workstation in Gear 2. |
| W12-EXPO-cal | landed | [Report and figures](r48/W12-EXPO-cal.md) |
| W12-EXPO-one | landed | [Report and figures](r48/W12-EXPO-one.md) |
| W12-EXPO-any | landed | [Report and figures](r48/W12-EXPO-any.md) |
| W12-EXPO-table | landed | [Report and figures](r48/W12-EXPO-table.md) |
| W12-EXPO-0056 | landed | [Report and figures](r48/W12-EXPO-0056.md) |
| W12-X21-table | landed | [Report and figures](r48/W12-X21-table.md) |
| W12-X21-0056 | landed | [Report and figures](r48/W12-X21-0056.md) |
| W12-HARD-CRV1-pitch-c1-replay | runnable | Reviewed and queued. The workstation admission check is waiting on memory. |
| W12-HARD-CRV1-pitch-c2-replay | blocked | Sounding Line is serializing the archive check behind HARD-CRV1-pitch-c1-replay. |
| W12-HARD-CRV1-timing-c1-replay | landed | [Report and figures](r48/W12-HARD-CRV1-timing-c1-replay.md) |
| W12-HARD-CRV1-timing-c2-replay | landed | [Report and figures](r48/W12-HARD-CRV1-timing-c2-replay.md) |
| W12-HARD-S15-W6-LB4-0076-20261120-replay | blocked | Sounding Line is building the independent replay from the original inputs. |
| W12-HARD-S15-W6-LD1-0056-20261120-replay | blocked | Sounding Line is building the independent replay from the original inputs. |
| W12-HARD-S15-W6-PRD1-20261121-c1-replay | blocked | Sounding Line is building the independent replay from the original inputs. |
| W12-HARD-S15-W6-PRD1-20261121-c2-replay | blocked | Sounding Line is building the independent replay from the original inputs. |
| W12-HARD-S15-W6-PRD1-20261121-c3-replay | blocked | Sounding Line is building the independent replay from the original inputs. |
| W12-HARD-S15-W6-WLG1-20261121-replay | landed | [Report and figures](r48/W12-HARD-S15-W6-WLG1-20261121-replay.md) |
| W12-HARD-S15-W7-ATL-DIARIES-replay | blocked | Sounding Line is building the independent replay from the original inputs. |
| W12-HARD-S15-W8-ADP1-R48-c1-replay | blocked | Sounding Line is building the independent replay from the original inputs. |
| W12-HARD-S15-W8-ADP1-R48-c2-replay | blocked | Sounding Line is building the independent replay from the original inputs. |
| W12-HARD-SL-CA5r-replay | blocked | Sounding Line is building the independent replay from the original inputs. |
| W12-HARD-SL-D12-accept-replay | landed | [Report and figures](r48/W12-HARD-SL-D12-accept-replay.md) |
| W12-HARD-SL-D17-replay | landed | [Report and figures](r48/W12-HARD-SL-D17-replay.md) |
| W12-HARD-SL-D33-replay | blocked | Sounding Line is building the independent replay from the original inputs. |
| W12-HARD-SL-DR1-context-replay | blocked | Sounding Line is building the independent replay from the original inputs. |
| W12-HARD-SL-ES1a-0056-replay | runnable | Reviewed and queued. The workstation admission check is waiting on memory. |
| W12-HARD-SL-ES1a-0057-replay | runnable | Reviewed and queued. The workstation admission check is waiting on memory. |
| W12-HARD-SL-ES1c-0056-replay | runnable | Reviewed and queued. The workstation admission check is waiting on memory. |
| W12-HARD-SL-ES1c-0057-replay | runnable | Reviewed and queued. The workstation admission check is waiting on memory. |
| W12-HARD-SL-ES1e-0057-replay | runnable | Reviewed and queued. The workstation admission check is waiting on memory. |
| W12-HARD-SL-EV1-replay | blocked | Sounding Line is building the independent replay from the original inputs. |
| W12-HARD-SL-IN1-replay | blocked | Sounding Line is building the independent replay from the original inputs. |
| W12-HARD-SL-MD1-replay | blocked | Sounding Line is building the independent replay from the original inputs. |
| W12-HARD-SL-PMAP-rhythm-replay | blocked | Sounding Line is building the independent replay from the original inputs. |
| W12-HARD-SL-S4b-rel-replay | landed | [Report and figures](r48/W12-HARD-SL-S4b-rel-replay.md) |
| W12-HARD-SL-S6-replay | blocked | Sounding Line is building the independent replay from the original inputs. |
| W12-HARD-SL-TR1-carry-replay | blocked | Sounding Line is building the independent replay from the original inputs. |
| W12-HARD-SL-TR1-replay | blocked | Sounding Line is building the independent replay from the original inputs. |
| W12-HARD-W10-OWN1-all-heldback-b2-c1-replay | blocked | Sounding Line is building the independent replay from the original inputs. |
| W12-HARD-W10-OWN1-all-heldback-b2-c2-replay | blocked | Sounding Line is building the independent replay from the original inputs. |
| W12-HARD-W9-SPD1-keyed-c1-replay | landed | [Report and figures](r48/W12-HARD-W9-SPD1-keyed-c1-replay.md) |
| W12-HARD-W9-SPD1-keyed-c2-replay | landed | [Report and figures](r48/W12-HARD-W9-SPD1-keyed-c2-replay.md) |
| W12-HARD-W9-SPD1-keyed-c3-replay | landed | [Report and figures](r48/W12-HARD-W9-SPD1-keyed-c3-replay.md) |
| W12-HARD-T21-0057-c1-replay | blocked | Sounding Line is building the independent replay from the original inputs. |
| W12-HARD-T21-0057-c2-replay | blocked | Sounding Line is building the independent replay from the original inputs. |
| W12-HARD-T91-rank-0057-replay | blocked | Sounding Line is building the independent replay from the original inputs. |
| W12-HARD-T21-0056-c1-replay | blocked | Sounding Line is building the independent replay from the original inputs. |
| W12-HARD-T21-0056-c2-replay | blocked | Sounding Line is building the independent replay from the original inputs. |
| W12-HARD-T91-rank-0056-replay | blocked | Sounding Line is building the independent replay from the original inputs. |
| W12-HARD-CRV1-pitch-c1-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-CRV1-pitch-c2-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-CRV1-timing-c1-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-CRV1-timing-c2-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-S15-W6-LB4-0076-20261120-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-S15-W6-LD1-0056-20261120-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-S15-W6-PRD1-20261121-c1-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-S15-W6-PRD1-20261121-c2-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-S15-W6-PRD1-20261121-c3-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-S15-W6-WLG1-20261121-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-S15-W7-ATL-DIARIES-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-S15-W8-ADP1-R48-c1-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-S15-W8-ADP1-R48-c2-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-SL-CA5r-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-SL-D12-accept-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-SL-D17-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-SL-D33-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-SL-DR1-context-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-SL-ES1a-0056-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-SL-ES1a-0057-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-SL-ES1c-0056-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-SL-ES1c-0057-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-SL-ES1e-0057-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-SL-EV1-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-SL-IN1-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-SL-MD1-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-SL-PMAP-rhythm-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-SL-S4b-rel-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-SL-S6-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-SL-TR1-carry-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-SL-TR1-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-W10-OWN1-all-heldback-b2-c1-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-W10-OWN1-all-heldback-b2-c2-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-W9-SPD1-keyed-c1-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-W9-SPD1-keyed-c2-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-W9-SPD1-keyed-c3-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-T21-0057-c1-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-T21-0057-c2-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-T91-rank-0057-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-T21-0056-c1-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-T21-0056-c2-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-T91-rank-0056-halves | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-S15-W6-LB4-0076-20261120-early | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-S15-W6-LD1-0056-20261120-early | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-S15-W6-PRD1-20261121-c1-early | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-S15-W6-PRD1-20261121-c2-early | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-S15-W6-PRD1-20261121-c3-early | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-S15-W7-ATL-DIARIES-early | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-SL-ES1a-0056-early | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-SL-ES1a-0057-early | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-SL-ES1c-0056-early | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-SL-ES1c-0057-early | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-SL-ES1e-0057-early | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-SL-TR1-carry-early | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-SL-TR1-early | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-T21-0057-c1-early | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-T21-0057-c2-early | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-T91-rank-0057-early | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-T21-0056-c1-early | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-T21-0056-c2-early | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-T91-rank-0056-early | blocked | Sounding Line will run this after the replay queue. |
| W12-HARD-table | blocked | Sounding Line awaits the replay and split dispositions. |
| W12-X23-map | blocked | Sounding Line awaits the five complete lengths. |

## Earlier gaps in the ready list

A gap begins when the last waiting job takes its reservation. Running jobs continue. It ends at the next completed admission review.

| Empty from (UTC) | Ready again (UTC) |
|---|---|
| 2026-12-18 14:44:03 | 2026-12-18 14:44:52 |
| 2026-12-18 14:45:08 | 2026-12-18 14:46:27 |
| 2026-12-18 14:46:32 | 2026-12-18 14:47:04 |
| 2026-12-18 15:18:32 | 2026-12-18 15:21:15 |
| 2026-12-18 15:39:45 | 2026-12-18 15:41:07 |

The original same-person repair test still needs partner identities from the data collection thread. The co-writing rerun needs a separate curator decision. Earlier source requests and the unregistered first-meeting comparison do not count as open Week 12 units.
