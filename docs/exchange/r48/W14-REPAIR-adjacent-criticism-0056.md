# W14-REPAIR-adjacent-criticism-0056 · Does the time since a report of criticism improve the forecast of the next anger rating in 0056?

**Registered prediction.** A smooth lag interaction could predict the next report beyond prior ratings and the time gap. Check it against free time bands.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Comparison and exclusions](../../design/stage-15/week14/ADJACENT.md). Adjacent same-day interactions in diary 0056 with complete criticism, disregard, anger and sadness ratings. Earlier submission strictly precedes later creation.

**Registered quantities.** Hold out people. Compare a prior-rating and elapsed-time forecast with smooth and binned time interactions. Choose among eight penalties in training. Separately measure next-minus-prior change after a high cue, subtracting the other feeling at zero, 80, 100 and 120 percent of a low-cue training loading. Shift whole lag bins one step each way, clipping at the edges. Bootstrap 2,000 paired person means. [Operator](../../../runners/drive/cards/week14_adjacent.py).

Smooth gain: -0.000410063 [-0.00345069, 0.00246503] (303 nats per item).

<details><summary>All 65 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Adjacent pairs | 11755 |  pairs | — | Descriptive |
| Ordered within one day | 11755 |  pairs | — | Descriptive |
| Complete pairs | 11755 |  pairs | — | Descriptive |
| Contributors | 303 |  people | — | Descriptive |
| Direct loss | 0.744695 [0.688451, 0.804862] | 303 nats per item | — | Descriptive |
| Smooth gain | -0.000410063 [-0.00345069, 0.00246503] | 303 nats per item | — | Descriptive |
| Binned gain | -0.00557651 [-0.0105351, -0.00126829] | 303 nats per item | — | Descriptive |
| Smooth over binned | 0.00516645 [0.00110414, 0.0100495] | 303 nats per item | — | Descriptive |
| Earlier high cue | 736 |  pairs | — | Descriptive |
| Shift -1 band 1 people | 166 |  people | — | Descriptive |
| Shift -1 band 1 pairs | 587 |  pairs | — | Descriptive |
| Shift -1 band 1 loading 0.0 | -1.1077 [-1.32983, -0.894435] | 166 rating steps | — | Descriptive |
| Shift -1 band 1 loading 0.8 | -1.00525 [-1.22163, -0.800368] | 166 rating steps | — | Descriptive |
| Shift -1 band 1 loading 1.0 | -0.979644 [-1.19907, -0.779766] | 166 rating steps | — | Descriptive |
| Shift -1 band 1 loading 1.2 | -0.954034 [-1.15626, -0.74388] | 166 rating steps | — | Descriptive |
| Shift -1 band 2 people | 94 |  people | — | Descriptive |
| Shift -1 band 2 pairs | 149 |  pairs | — | Descriptive |
| Shift -1 band 2 loading 0.0 | -0.909102 [-1.2754, -0.560978] | 94 rating steps | — | Descriptive |
| Shift -1 band 2 loading 0.8 | -0.818781 [-1.12847, -0.516711] | 94 rating steps | — | Descriptive |
| Shift -1 band 2 loading 1.0 | -0.796201 [-1.11031, -0.478246] | 94 rating steps | — | Descriptive |
| Shift -1 band 2 loading 1.2 | -0.773621 [-1.08389, -0.454625] | 94 rating steps | — | Descriptive |
| Shift -1 band 3 people | 0 |  people | — | Descriptive |
| Shift -1 band 3 pairs | 0 |  pairs | — | Descriptive |
| Shift -1 band 4 people | 0 |  people | — | Descriptive |
| Shift -1 band 4 pairs | 0 |  pairs | — | Descriptive |
| Shift 0 band 1 people | 70 |  people | — | Descriptive |
| Shift 0 band 1 pairs | 120 |  pairs | — | Descriptive |
| Shift 0 band 1 loading 0.0 | -1.15635 [-1.51429, -0.835694] | 70 rating steps | — | Descriptive |
| Shift 0 band 1 loading 0.8 | -1.06243 [-1.38973, -0.731823] | 70 rating steps | — | Descriptive |
| Shift 0 band 1 loading 1.0 | -1.03895 [-1.36024, -0.736987] | 70 rating steps | — | Descriptive |
| Shift 0 band 1 loading 1.2 | -1.01547 [-1.33189, -0.708548] | 70 rating steps | — | Descriptive |
| Shift 0 band 2 people | 149 |  people | — | Descriptive |
| Shift 0 band 2 pairs | 467 |  pairs | — | Descriptive |
| Shift 0 band 2 loading 0.0 | -1.06727 [-1.31562, -0.839363] | 149 rating steps | — | Descriptive |
| Shift 0 band 2 loading 0.8 | -0.969705 [-1.21514, -0.728185] | 149 rating steps | — | Descriptive |
| Shift 0 band 2 loading 1.0 | -0.945315 [-1.17368, -0.720744] | 149 rating steps | — | Descriptive |
| Shift 0 band 2 loading 1.2 | -0.920925 [-1.14553, -0.693109] | 149 rating steps | — | Descriptive |
| Shift 0 band 3 people | 94 |  people | — | Descriptive |
| Shift 0 band 3 pairs | 149 |  pairs | — | Descriptive |
| Shift 0 band 3 loading 0.0 | -0.909102 [-1.25907, -0.581537] | 94 rating steps | — | Descriptive |
| Shift 0 band 3 loading 0.8 | -0.818781 [-1.14739, -0.493625] | 94 rating steps | — | Descriptive |
| Shift 0 band 3 loading 1.0 | -0.796201 [-1.11341, -0.47407] | 94 rating steps | — | Descriptive |
| Shift 0 band 3 loading 1.2 | -0.773621 [-1.09353, -0.457715] | 94 rating steps | — | Descriptive |
| Shift 0 band 4 people | 0 |  people | — | Descriptive |
| Shift 0 band 4 pairs | 0 |  pairs | — | Descriptive |
| Shift 1 band 1 people | 0 |  people | — | Descriptive |
| Shift 1 band 1 pairs | 0 |  pairs | — | Descriptive |
| Shift 1 band 2 people | 70 |  people | — | Descriptive |
| Shift 1 band 2 pairs | 120 |  pairs | — | Descriptive |
| Shift 1 band 2 loading 0.0 | -1.15635 [-1.48891, -0.837262] | 70 rating steps | — | Descriptive |
| Shift 1 band 2 loading 0.8 | -1.06243 [-1.40037, -0.758234] | 70 rating steps | — | Descriptive |
| Shift 1 band 2 loading 1.0 | -1.03895 [-1.37675, -0.71457] | 70 rating steps | — | Descriptive |
| Shift 1 band 2 loading 1.2 | -1.01547 [-1.35504, -0.692288] | 70 rating steps | — | Descriptive |
| Shift 1 band 3 people | 149 |  people | — | Descriptive |
| Shift 1 band 3 pairs | 467 |  pairs | — | Descriptive |
| Shift 1 band 3 loading 0.0 | -1.06727 [-1.30916, -0.839158] | 149 rating steps | — | Descriptive |
| Shift 1 band 3 loading 0.8 | -0.969705 [-1.20022, -0.740334] | 149 rating steps | — | Descriptive |
| Shift 1 band 3 loading 1.0 | -0.945315 [-1.16379, -0.706865] | 149 rating steps | — | Descriptive |
| Shift 1 band 3 loading 1.2 | -0.920925 [-1.14407, -0.686065] | 149 rating steps | — | Descriptive |
| Shift 1 band 4 people | 94 |  people | — | Descriptive |
| Shift 1 band 4 pairs | 149 |  pairs | — | Descriptive |
| Shift 1 band 4 loading 0.0 | -0.909102 [-1.25013, -0.568777] | 94 rating steps | — | Descriptive |
| Shift 1 band 4 loading 0.8 | -0.818781 [-1.13699, -0.501994] | 94 rating steps | — | Descriptive |
| Shift 1 band 4 loading 1.0 | -0.796201 [-1.11749, -0.480936] | 94 rating steps | — | Descriptive |
| Shift 1 band 4 loading 1.2 | -0.773621 [-1.09989, -0.488209] | 94 rating steps | — | Descriptive |

</details>

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** The forecast conditions on the observed gap at prompt creation. Bins in minutes are [0,90), [90,240), [240,720), [720,1440]. The companion rating may also respond. Report time cannot date the event. No unaffected reference, causal effect or half-life is identified.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-REPAIR-adjacent-criticism-0056.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/REPAIR-adjacent-criticism-0056.json)
