# W14-REPAIR-adjacent-disregard-0057 · Does the time since a report of disregard improve the forecast of the next sadness rating in 0057?

**Registered prediction.** A smooth lag interaction could predict the next report beyond prior ratings and the time gap. Check it against free time bands.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Comparison and exclusions](../../design/stage-15/week14/ADJACENT.md). Adjacent same-day interactions in diary 0057 with complete criticism, disregard, anger and sadness ratings. Earlier submission strictly precedes later creation.

**Registered quantities.** Hold out people. Compare a prior-rating and elapsed-time forecast with smooth and binned time interactions. Choose among eight penalties in training. Separately measure next-minus-prior change after a high cue, subtracting the other feeling at zero, 80, 100 and 120 percent of a low-cue training loading. Shift whole lag bins one step each way, clipping at the edges. Bootstrap 2,000 paired person means. [Operator](../../../runners/drive/cards/week14_adjacent.py).

Smooth gain: 0.0064528 [0.000570179, 0.012975] (1678 nats per item).

<details><summary>All 65 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Adjacent pairs | 20905 |  pairs | — | Descriptive |
| Ordered within one day | 20905 |  pairs | — | Descriptive |
| Complete pairs | 20905 |  pairs | — | Descriptive |
| Contributors | 1678 |  people | — | Descriptive |
| Direct loss | 0.85416 [0.816107, 0.892517] | 1678 nats per item | — | Descriptive |
| Smooth gain | 0.0064528 [0.000570179, 0.012975] | 1678 nats per item | — | Descriptive |
| Binned gain | 0.000625594 [-0.00540967, 0.00726127] | 1678 nats per item | — | Descriptive |
| Smooth over binned | 0.0058272 [0.00240728, 0.00980351] | 1678 nats per item | — | Descriptive |
| Earlier high cue | 861 |  pairs | — | Descriptive |
| Shift -1 band 1 people | 313 |  people | — | Descriptive |
| Shift -1 band 1 pairs | 601 |  pairs | — | Descriptive |
| Shift -1 band 1 loading 0.0 | -0.635923 [-0.769328, -0.49945] | 313 rating steps | — | Descriptive |
| Shift -1 band 1 loading 0.8 | -0.424637 [-0.545273, -0.301851] | 313 rating steps | — | Descriptive |
| Shift -1 band 1 loading 1.0 | -0.371816 [-0.495982, -0.254136] | 313 rating steps | — | Descriptive |
| Shift -1 band 1 loading 1.2 | -0.318995 [-0.447006, -0.196634] | 313 rating steps | — | Descriptive |
| Shift -1 band 2 people | 173 |  people | — | Descriptive |
| Shift -1 band 2 pairs | 259 |  pairs | — | Descriptive |
| Shift -1 band 2 loading 0.0 | -0.426108 [-0.686467, -0.172912] | 173 rating steps | — | Descriptive |
| Shift -1 band 2 loading 0.8 | -0.159816 [-0.371353, 0.0438816] | 173 rating steps | — | Descriptive |
| Shift -1 band 2 loading 1.0 | -0.0932433 [-0.30246, 0.122151] | 173 rating steps | — | Descriptive |
| Shift -1 band 2 loading 1.2 | -0.0266704 [-0.231519, 0.189248] | 173 rating steps | — | Descriptive |
| Shift -1 band 3 people | 1 |  people | — | Descriptive |
| Shift -1 band 3 pairs | 1 |  pairs | — | Descriptive |
| Shift -1 band 4 people | 0 |  people | — | Descriptive |
| Shift -1 band 4 pairs | 0 |  pairs | — | Descriptive |
| Shift 0 band 1 people | 91 |  people | — | Descriptive |
| Shift 0 band 1 pairs | 117 |  pairs | — | Descriptive |
| Shift 0 band 1 loading 0.0 | -0.361722 [-0.67033, -0.0613324] | 91 rating steps | — | Descriptive |
| Shift 0 band 1 loading 0.8 | -0.187987 [-0.474114, 0.0885961] | 91 rating steps | — | Descriptive |
| Shift 0 band 1 loading 1.0 | -0.144553 [-0.404749, 0.135419] | 91 rating steps | — | Descriptive |
| Shift 0 band 1 loading 1.2 | -0.101119 [-0.384339, 0.164286] | 91 rating steps | — | Descriptive |
| Shift 0 band 2 people | 278 |  people | — | Descriptive |
| Shift 0 band 2 pairs | 484 |  pairs | — | Descriptive |
| Shift 0 band 2 loading 0.0 | -0.656638 [-0.798463, -0.516136] | 278 rating steps | — | Descriptive |
| Shift 0 band 2 loading 0.8 | -0.433657 [-0.567249, -0.306191] | 278 rating steps | — | Descriptive |
| Shift 0 band 2 loading 1.0 | -0.377912 [-0.504844, -0.257507] | 278 rating steps | — | Descriptive |
| Shift 0 band 2 loading 1.2 | -0.322167 [-0.449766, -0.193771] | 278 rating steps | — | Descriptive |
| Shift 0 band 3 people | 173 |  people | — | Descriptive |
| Shift 0 band 3 pairs | 259 |  pairs | — | Descriptive |
| Shift 0 band 3 loading 0.0 | -0.426108 [-0.683333, -0.170898] | 173 rating steps | — | Descriptive |
| Shift 0 band 3 loading 0.8 | -0.159816 [-0.377714, 0.0533865] | 173 rating steps | — | Descriptive |
| Shift 0 band 3 loading 1.0 | -0.0932433 [-0.29699, 0.115512] | 173 rating steps | — | Descriptive |
| Shift 0 band 3 loading 1.2 | -0.0266704 [-0.238847, 0.17214] | 173 rating steps | — | Descriptive |
| Shift 0 band 4 people | 1 |  people | — | Descriptive |
| Shift 0 band 4 pairs | 1 |  pairs | — | Descriptive |
| Shift 1 band 1 people | 0 |  people | — | Descriptive |
| Shift 1 band 1 pairs | 0 |  pairs | — | Descriptive |
| Shift 1 band 2 people | 91 |  people | — | Descriptive |
| Shift 1 band 2 pairs | 117 |  pairs | — | Descriptive |
| Shift 1 band 2 loading 0.0 | -0.361722 [-0.655769, -0.0631181] | 91 rating steps | — | Descriptive |
| Shift 1 band 2 loading 0.8 | -0.187987 [-0.463905, 0.0958908] | 91 rating steps | — | Descriptive |
| Shift 1 band 2 loading 1.0 | -0.144553 [-0.428609, 0.133645] | 91 rating steps | — | Descriptive |
| Shift 1 band 2 loading 1.2 | -0.101119 [-0.383841, 0.188249] | 91 rating steps | — | Descriptive |
| Shift 1 band 3 people | 278 |  people | — | Descriptive |
| Shift 1 band 3 pairs | 484 |  pairs | — | Descriptive |
| Shift 1 band 3 loading 0.0 | -0.656638 [-0.793383, -0.518074] | 278 rating steps | — | Descriptive |
| Shift 1 band 3 loading 0.8 | -0.433657 [-0.557705, -0.314924] | 278 rating steps | — | Descriptive |
| Shift 1 band 3 loading 1.0 | -0.377912 [-0.506259, -0.253247] | 278 rating steps | — | Descriptive |
| Shift 1 band 3 loading 1.2 | -0.322167 [-0.457145, -0.206399] | 278 rating steps | — | Descriptive |
| Shift 1 band 4 people | 173 |  people | — | Descriptive |
| Shift 1 band 4 pairs | 260 |  pairs | — | Descriptive |
| Shift 1 band 4 loading 0.0 | -0.42553 [-0.69125, -0.174265] | 173 rating steps | — | Descriptive |
| Shift 1 band 4 loading 0.8 | -0.159962 [-0.373918, 0.0566378] | 173 rating steps | — | Descriptive |
| Shift 1 band 4 loading 1.0 | -0.0935697 [-0.303863, 0.110016] | 173 rating steps | — | Descriptive |
| Shift 1 band 4 loading 1.2 | -0.0271776 [-0.233756, 0.173986] | 173 rating steps | — | Descriptive |

</details>

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** The forecast conditions on the observed gap at prompt creation. Bins in minutes are [0,90), [90,240), [240,720), [720,1440]. The companion rating may also respond. Report time cannot date the event. No unaffected reference, causal effect or half-life is identified.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-REPAIR-adjacent-disregard-0057.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/REPAIR-adjacent-disregard-0057.json)
