# W14-REPAIR-adjacent-disregard-0056 · Does the time since a report of disregard improve the forecast of the next sadness rating in 0056?

**Registered prediction.** A smooth lag interaction could predict the next report beyond prior ratings and the time gap. Check it against free time bands.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Comparison and exclusions](../../design/stage-15/week14/ADJACENT.md). Adjacent same-day interactions in diary 0056 with complete criticism, disregard, anger and sadness ratings. Earlier submission strictly precedes later creation.

**Registered quantities.** Hold out people. Compare a prior-rating and elapsed-time forecast with smooth and binned time interactions. Choose among eight penalties in training. Separately measure next-minus-prior change after a high cue, subtracting the other feeling at zero, 80, 100 and 120 percent of a low-cue training loading. Shift whole lag bins one step each way, clipping at the edges. Bootstrap 2,000 paired person means. [Operator](../../../runners/drive/cards/week14_adjacent.py).

Smooth gain: 0.00284504 [-0.00478408, 0.010327] (303 nats per item).

<details><summary>All 65 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Adjacent pairs | 11755 |  pairs | — | Descriptive |
| Ordered within one day | 11755 |  pairs | — | Descriptive |
| Complete pairs | 11755 |  pairs | — | Descriptive |
| Contributors | 303 |  people | — | Descriptive |
| Direct loss | 0.694765 [0.623463, 0.769627] | 303 nats per item | — | Descriptive |
| Smooth gain | 0.00284504 [-0.00478408, 0.010327] | 303 nats per item | — | Descriptive |
| Binned gain | 0.000435677 [-0.00720505, 0.00836164] | 303 nats per item | — | Descriptive |
| Smooth over binned | 0.00240937 [-0.00111677, 0.00576244] | 303 nats per item | — | Descriptive |
| Earlier high cue | 339 |  pairs | — | Descriptive |
| Shift -1 band 1 people | 102 |  people | — | Descriptive |
| Shift -1 band 1 pairs | 285 |  pairs | — | Descriptive |
| Shift -1 band 1 loading 0.0 | -0.251068 [-0.478102, 0.000465898] | 102 rating steps | — | Descriptive |
| Shift -1 band 1 loading 0.8 | -0.0395295 [-0.25166, 0.179956] | 102 rating steps | — | Descriptive |
| Shift -1 band 1 loading 1.0 | 0.0133552 [-0.208155, 0.244342] | 102 rating steps | — | Descriptive |
| Shift -1 band 1 loading 1.2 | 0.0662398 [-0.148816, 0.302934] | 102 rating steps | — | Descriptive |
| Shift -1 band 2 people | 46 |  people | — | Descriptive |
| Shift -1 band 2 pairs | 54 |  pairs | — | Descriptive |
| Shift -1 band 2 loading 0.0 | -0.539855 [-0.967482, -0.101359] | 46 rating steps | — | Descriptive |
| Shift -1 band 2 loading 0.8 | -0.38114 [-0.7039, -0.027423] | 46 rating steps | — | Descriptive |
| Shift -1 band 2 loading 1.0 | -0.341462 [-0.648441, -0.0120961] | 46 rating steps | — | Descriptive |
| Shift -1 band 2 loading 1.2 | -0.301783 [-0.623731, 0.00794094] | 46 rating steps | — | Descriptive |
| Shift -1 band 3 people | 0 |  people | — | Descriptive |
| Shift -1 band 3 pairs | 0 |  pairs | — | Descriptive |
| Shift -1 band 4 people | 0 |  people | — | Descriptive |
| Shift -1 band 4 pairs | 0 |  pairs | — | Descriptive |
| Shift 0 band 1 people | 46 |  people | — | Descriptive |
| Shift 0 band 1 pairs | 68 |  pairs | — | Descriptive |
| Shift 0 band 1 loading 0.0 | -0.134783 [-0.402174, 0.147826] | 46 rating steps | — | Descriptive |
| Shift 0 band 1 loading 0.8 | 0.049238 [-0.190247, 0.288646] | 46 rating steps | — | Descriptive |
| Shift 0 band 1 loading 1.0 | 0.0952431 [-0.148414, 0.353325] | 46 rating steps | — | Descriptive |
| Shift 0 band 1 loading 1.2 | 0.141248 [-0.106026, 0.393067] | 46 rating steps | — | Descriptive |
| Shift 0 band 2 people | 86 |  people | — | Descriptive |
| Shift 0 band 2 pairs | 217 |  pairs | — | Descriptive |
| Shift 0 band 2 loading 0.0 | -0.30143 [-0.571377, -0.0400258] | 86 rating steps | — | Descriptive |
| Shift 0 band 2 loading 0.8 | -0.0937645 [-0.350726, 0.160924] | 86 rating steps | — | Descriptive |
| Shift 0 band 2 loading 1.0 | -0.0418483 [-0.285025, 0.208631] | 86 rating steps | — | Descriptive |
| Shift 0 band 2 loading 1.2 | 0.010068 [-0.253945, 0.264366] | 86 rating steps | — | Descriptive |
| Shift 0 band 3 people | 46 |  people | — | Descriptive |
| Shift 0 band 3 pairs | 54 |  pairs | — | Descriptive |
| Shift 0 band 3 loading 0.0 | -0.539855 [-0.963859, -0.0868659] | 46 rating steps | — | Descriptive |
| Shift 0 band 3 loading 0.8 | -0.38114 [-0.713891, -0.0349853] | 46 rating steps | — | Descriptive |
| Shift 0 band 3 loading 1.0 | -0.341462 [-0.649511, 0.00407863] | 46 rating steps | — | Descriptive |
| Shift 0 band 3 loading 1.2 | -0.301783 [-0.586587, 0.00722601] | 46 rating steps | — | Descriptive |
| Shift 0 band 4 people | 0 |  people | — | Descriptive |
| Shift 0 band 4 pairs | 0 |  pairs | — | Descriptive |
| Shift 1 band 1 people | 0 |  people | — | Descriptive |
| Shift 1 band 1 pairs | 0 |  pairs | — | Descriptive |
| Shift 1 band 2 people | 46 |  people | — | Descriptive |
| Shift 1 band 2 pairs | 68 |  pairs | — | Descriptive |
| Shift 1 band 2 loading 0.0 | -0.134783 [-0.42837, 0.126141] | 46 rating steps | — | Descriptive |
| Shift 1 band 2 loading 0.8 | 0.049238 [-0.198541, 0.289314] | 46 rating steps | — | Descriptive |
| Shift 1 band 2 loading 1.0 | 0.0952431 [-0.155835, 0.349215] | 46 rating steps | — | Descriptive |
| Shift 1 band 2 loading 1.2 | 0.141248 [-0.0995346, 0.391606] | 46 rating steps | — | Descriptive |
| Shift 1 band 3 people | 86 |  people | — | Descriptive |
| Shift 1 band 3 pairs | 217 |  pairs | — | Descriptive |
| Shift 1 band 3 loading 0.0 | -0.30143 [-0.566957, -0.0171432] | 86 rating steps | — | Descriptive |
| Shift 1 band 3 loading 0.8 | -0.0937645 [-0.329211, 0.16967] | 86 rating steps | — | Descriptive |
| Shift 1 band 3 loading 1.0 | -0.0418483 [-0.2956, 0.224876] | 86 rating steps | — | Descriptive |
| Shift 1 band 3 loading 1.2 | 0.010068 [-0.238825, 0.265051] | 86 rating steps | — | Descriptive |
| Shift 1 band 4 people | 46 |  people | — | Descriptive |
| Shift 1 band 4 pairs | 54 |  pairs | — | Descriptive |
| Shift 1 band 4 loading 0.0 | -0.539855 [-0.981975, -0.0942029] | 46 rating steps | — | Descriptive |
| Shift 1 band 4 loading 0.8 | -0.38114 [-0.717191, -0.0405733] | 46 rating steps | — | Descriptive |
| Shift 1 band 4 loading 1.0 | -0.341462 [-0.652851, -0.0186779] | 46 rating steps | — | Descriptive |
| Shift 1 band 4 loading 1.2 | -0.301783 [-0.634082, 0.0319001] | 46 rating steps | — | Descriptive |

</details>

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** The forecast conditions on the observed gap at prompt creation. Bins in minutes are [0,90), [90,240), [240,720), [720,1440]. The companion rating may also respond. Report time cannot date the event. No unaffected reference, causal effect or half-life is identified.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-REPAIR-adjacent-disregard-0056.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/REPAIR-adjacent-disregard-0056.json)
