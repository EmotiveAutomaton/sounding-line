# W17-EXT-NONFUNG-selection · What changes when the analysis keeps stops?

The [preflight](../../../docs/design/stage-15/week17/LD_LE_PREFLIGHT.md) registered this descriptive comparison alongside W17-NONFUNG-2b-cal. The earlier W17-NONFUNG-2-cal selected only histories with another game. If both a loss and fatigue affect stopping, that selection can associate the current loss with an earlier observation. The comparison asks whether keeping all eligible origins brings prior calls inside the recorded limit. It cannot tell which mechanism produced the first excess.

Each of 200 constructed panels has 800 players and twelve games each. All 9,600 origins contribute to the four actions. The preceding-game check requires an observed predecessor, leaving 8,800 origins before any restriction on continuation. Match within player and rating loss, adjust for time, order and rating gap, and repeat the whole-player draws on the same generated histories. The second rule adds fatigue to stopping. Both rules share the same past.

| Stopping rule | Calls after selecting continuers | Calls retaining stops |
|---|---:|---:|
| Original | 14/200 | 10/200 |
| Direct fatigue effect added | 15/200 | 10/200 |

Retaining stops met the prior control at its limit in both versions. The shared past means the two identical counts supply one check. These numbers describe a simulation. [Released controls](../../../docs/exchange/r48/W17-NONFUNG-2b-cal.csv) · [Source limits](../../../docs/exchange/r48/W17-NONFUNG-2b.md)

The comparison ran within the original 2b bank. Charge it once there. R1 repeats the comparison on fresh panels and includes the LD and LE width grid. Preserve the original 200 panels, conclusions and two correction families. No human outcome is inferred from this comparison.
