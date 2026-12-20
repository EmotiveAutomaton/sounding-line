# W14-REPAIR-adjacent-criticism-0057 · Does the time since a report of criticism improve the forecast of the next anger rating in 0057?

**Registered prediction.** A smooth lag interaction could predict the next report beyond prior ratings and the time gap. Check it against free time bands.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Comparison and exclusions](../../design/stage-15/week14/ADJACENT.md). Adjacent same-day interactions in diary 0057 with complete criticism, disregard, anger and sadness ratings. Earlier submission strictly precedes later creation.

**Registered quantities.** Hold out people. Compare a prior-rating and elapsed-time forecast with smooth and binned time interactions. Choose among eight penalties in training. Separately measure next-minus-prior change after a high cue, subtracting the other feeling at zero, 80, 100 and 120 percent of a low-cue training loading. Shift whole lag bins one step each way, clipping at the edges. Bootstrap 2,000 paired person means. [Operator](../../../runners/drive/cards/week14_adjacent.py).

Smooth gain: -0.00494326 [-0.0112241, -0.000379866] (1678 nats per item).

<details><summary>All 65 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Adjacent pairs | 20905 |  pairs | — | Descriptive |
| Ordered within one day | 20905 |  pairs | — | Descriptive |
| Complete pairs | 20905 |  pairs | — | Descriptive |
| Contributors | 1678 |  people | — | Descriptive |
| Direct loss | 0.845548 [0.810094, 0.884464] | 1678 nats per item | — | Descriptive |
| Smooth gain | -0.00494326 [-0.0112241, -0.000379866] | 1678 nats per item | — | Descriptive |
| Binned gain | -0.00752968 [-0.0168952, -0.00141331] | 1678 nats per item | — | Descriptive |
| Smooth over binned | 0.00258642 [-0.00608681, 0.0130093] | 1678 nats per item | — | Descriptive |
| Earlier high cue | 1225 |  pairs | — | Descriptive |
| Shift -1 band 1 people | 438 |  people | — | Descriptive |
| Shift -1 band 1 pairs | 846 |  pairs | — | Descriptive |
| Shift -1 band 1 loading 0.0 | -1.53731 [-1.6878, -1.37911] | 438 rating steps | — | Descriptive |
| Shift -1 band 1 loading 0.8 | -1.39835 [-1.54664, -1.2558] | 438 rating steps | — | Descriptive |
| Shift -1 band 1 loading 1.0 | -1.36361 [-1.51632, -1.21661] | 438 rating steps | — | Descriptive |
| Shift -1 band 1 loading 1.2 | -1.32887 [-1.4699, -1.1862] | 438 rating steps | — | Descriptive |
| Shift -1 band 2 people | 266 |  people | — | Descriptive |
| Shift -1 band 2 pairs | 378 |  pairs | — | Descriptive |
| Shift -1 band 2 loading 0.0 | -1.48446 [-1.71394, -1.25579] | 266 rating steps | — | Descriptive |
| Shift -1 band 2 loading 0.8 | -1.35125 [-1.56616, -1.137] | 266 rating steps | — | Descriptive |
| Shift -1 band 2 loading 1.0 | -1.31795 [-1.52327, -1.10343] | 266 rating steps | — | Descriptive |
| Shift -1 band 2 loading 1.2 | -1.28465 [-1.49435, -1.06627] | 266 rating steps | — | Descriptive |
| Shift -1 band 3 people | 1 |  people | — | Descriptive |
| Shift -1 band 3 pairs | 1 |  pairs | — | Descriptive |
| Shift -1 band 4 people | 0 |  people | — | Descriptive |
| Shift -1 band 4 pairs | 0 |  pairs | — | Descriptive |
| Shift 0 band 1 people | 123 |  people | — | Descriptive |
| Shift 0 band 1 pairs | 164 |  pairs | — | Descriptive |
| Shift 0 band 1 loading 0.0 | -1.41762 [-1.73202, -1.09767] | 123 rating steps | — | Descriptive |
| Shift 0 band 1 loading 0.8 | -1.30638 [-1.61973, -0.995922] | 123 rating steps | — | Descriptive |
| Shift 0 band 1 loading 1.0 | -1.27857 [-1.5747, -0.977624] | 123 rating steps | — | Descriptive |
| Shift 0 band 1 loading 1.2 | -1.25076 [-1.56508, -0.921257] | 123 rating steps | — | Descriptive |
| Shift 0 band 2 people | 395 |  people | — | Descriptive |
| Shift 0 band 2 pairs | 682 |  pairs | — | Descriptive |
| Shift 0 band 2 loading 0.0 | -1.51903 [-1.69313, -1.34033] | 395 rating steps | — | Descriptive |
| Shift 0 band 2 loading 0.8 | -1.37475 [-1.53904, -1.19874] | 395 rating steps | — | Descriptive |
| Shift 0 band 2 loading 1.0 | -1.33868 [-1.50836, -1.17338] | 395 rating steps | — | Descriptive |
| Shift 0 band 2 loading 1.2 | -1.30261 [-1.46922, -1.14329] | 395 rating steps | — | Descriptive |
| Shift 0 band 3 people | 266 |  people | — | Descriptive |
| Shift 0 band 3 pairs | 378 |  pairs | — | Descriptive |
| Shift 0 band 3 loading 0.0 | -1.48446 [-1.71823, -1.24613] | 266 rating steps | — | Descriptive |
| Shift 0 band 3 loading 0.8 | -1.35125 [-1.56176, -1.13327] | 266 rating steps | — | Descriptive |
| Shift 0 band 3 loading 1.0 | -1.31795 [-1.53603, -1.10066] | 266 rating steps | — | Descriptive |
| Shift 0 band 3 loading 1.2 | -1.28465 [-1.49512, -1.07639] | 266 rating steps | — | Descriptive |
| Shift 0 band 4 people | 1 |  people | — | Descriptive |
| Shift 0 band 4 pairs | 1 |  pairs | — | Descriptive |
| Shift 1 band 1 people | 0 |  people | — | Descriptive |
| Shift 1 band 1 pairs | 0 |  pairs | — | Descriptive |
| Shift 1 band 2 people | 123 |  people | — | Descriptive |
| Shift 1 band 2 pairs | 164 |  pairs | — | Descriptive |
| Shift 1 band 2 loading 0.0 | -1.41762 [-1.73092, -1.09476] | 123 rating steps | — | Descriptive |
| Shift 1 band 2 loading 0.8 | -1.30638 [-1.6095, -1.0055] | 123 rating steps | — | Descriptive |
| Shift 1 band 2 loading 1.0 | -1.27857 [-1.56293, -0.980393] | 123 rating steps | — | Descriptive |
| Shift 1 band 2 loading 1.2 | -1.25076 [-1.54827, -0.934854] | 123 rating steps | — | Descriptive |
| Shift 1 band 3 people | 395 |  people | — | Descriptive |
| Shift 1 band 3 pairs | 682 |  pairs | — | Descriptive |
| Shift 1 band 3 loading 0.0 | -1.51903 [-1.68263, -1.35168] | 395 rating steps | — | Descriptive |
| Shift 1 band 3 loading 0.8 | -1.37475 [-1.54305, -1.213] | 395 rating steps | — | Descriptive |
| Shift 1 band 3 loading 1.0 | -1.33868 [-1.5029, -1.1717] | 395 rating steps | — | Descriptive |
| Shift 1 band 3 loading 1.2 | -1.30261 [-1.47302, -1.14631] | 395 rating steps | — | Descriptive |
| Shift 1 band 4 people | 267 |  people | — | Descriptive |
| Shift 1 band 4 pairs | 379 |  pairs | — | Descriptive |
| Shift 1 band 4 loading 0.0 | -1.4789 [-1.7177, -1.25667] | 267 rating steps | — | Descriptive |
| Shift 1 band 4 loading 0.8 | -1.34619 [-1.56616, -1.13888] | 267 rating steps | — | Descriptive |
| Shift 1 band 4 loading 1.0 | -1.31302 [-1.5164, -1.10063] | 267 rating steps | — | Descriptive |
| Shift 1 band 4 loading 1.2 | -1.27984 [-1.48009, -1.06517] | 267 rating steps | — | Descriptive |

</details>

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** The forecast conditions on the observed gap at prompt creation. Bins in minutes are [0,90), [90,240), [240,720), [720,1440]. The companion rating may also respond. Report time cannot date the event. No unaffected reference, causal effect or half-life is identified.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-REPAIR-adjacent-criticism-0057.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/REPAIR-adjacent-criticism-0057.json)
