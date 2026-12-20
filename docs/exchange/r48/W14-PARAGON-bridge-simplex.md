# W14-PARAGON-bridge-simplex · Does the simplex response map transfer from diary 0057 to diary 0056 beyond a direct forecast?

**Registered prediction.** A source-selected component map could improve target item log loss beyond the direct forecast, even after excluding matching situations.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Comparison and exclusions](../../design/stage-15/week14/DIARY_TRANSFER.md). The five common interaction ratings and twelve simultaneous items. Restrict each diary to complete forms from people with at least six forms.

**Registered quantities.** Choose size and initialization on separate 0057 people. Lock all maps first. Test on 0056 with all source contexts, then exclude matching context groups throughout fitting. Compare a separate adjustment using other target people. Resample target people 2,000 times. Half-fit quantiles vary the source halves while holding target reports fixed. [Operator](../../../runners/drive/cards/week14_bridge.py).

Frozen gain over Direct: -0.0252306 [-0.028703, -0.0216545] (296 nats per item).

<details><summary>All 48 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Source people | 1429 |  people | — | Descriptive |
| Source reports | 37997 |  reports | — | Descriptive |
| Excluded source reports | 1876 |  reports | — | Descriptive |
| Target people | 296 |  people | — | Descriptive |
| Target reports | 17969 |  reports | — | Descriptive |
| Excluded target reports | 65 |  reports | — | Descriptive |
| Source half pairs | 100 |  partitions | — | Descriptive |
| Smallest source context count | 25 |  contexts | — | Descriptive |
| Whole selected size | 4 |  components | — | Descriptive |
| Exclusion 1 selected size | 5 |  components | — | Descriptive |
| Exclusion 2 selected size | 4 |  components | — | Descriptive |
| Exclusion 3 selected size | 5 |  components | — | Descriptive |
| Exclusion 4 selected size | 8 |  components | — | Descriptive |
| Exclusion 5 selected size | 12 |  components | — | Descriptive |
| Frozen Marginal loss | 1.06058 |  nats per item | — | Descriptive |
| Frozen gain over Marginal | -0.000504726 [-0.00298039, 0.00197788] | 296 nats per item | — | Descriptive |
| Frozen Direct loss | 1.03586 |  nats per item | — | Descriptive |
| Frozen gain over Direct | -0.0252306 [-0.028703, -0.0216545] | 296 nats per item | — | Descriptive |
| Frozen Quadratic 1 loss | 1.04218 |  nats per item | — | Descriptive |
| Frozen gain over Quadratic 1 | -0.0189095 [-0.0226264, -0.0152661] | 296 nats per item | — | Descriptive |
| Frozen Quadratic 2 loss | 1.03662 |  nats per item | — | Descriptive |
| Frozen gain over Quadratic 2 | -0.0244655 [-0.027873, -0.0209651] | 296 nats per item | — | Descriptive |
| Frozen Selected loss | 1.06109 |  nats per item | — | Descriptive |
| Unseen situation Marginal loss | 1.12774 |  nats per item | — | Descriptive |
| Unseen situation gain over Marginal | 0.0134109 [0.011176, 0.0158352] | 296 nats per item | — | Descriptive |
| Unseen situation Direct loss | 1.09909 |  nats per item | — | Descriptive |
| Unseen situation gain over Direct | -0.0152369 [-0.0286065, -0.00176674] | 296 nats per item | — | Descriptive |
| Unseen situation Quadratic 1 loss | 1.16133 |  nats per item | — | Descriptive |
| Unseen situation gain over Quadratic 1 | 0.0470028 [0.0362658, 0.0578346] | 296 nats per item | — | Descriptive |
| Unseen situation Quadratic 2 loss | 1.11891 |  nats per item | — | Descriptive |
| Unseen situation gain over Quadratic 2 | 0.00458065 [-0.0105382, 0.0203659] | 296 nats per item | — | Descriptive |
| Unseen situation Selected loss | 1.11433 |  nats per item | — | Descriptive |
| Local calibration Marginal loss | 1.04773 |  nats per item | — | Descriptive |
| Local calibration gain over Marginal | -0.0031411 [-0.00578921, -0.000449069] | 296 nats per item | — | Descriptive |
| Local calibration Direct loss | 1.02696 |  nats per item | — | Descriptive |
| Local calibration gain over Direct | -0.0239129 [-0.0277043, -0.0202109] | 296 nats per item | — | Descriptive |
| Local calibration Quadratic 1 loss | 1.03309 |  nats per item | — | Descriptive |
| Local calibration gain over Quadratic 1 | -0.0177796 [-0.021563, -0.0141569] | 296 nats per item | — | Descriptive |
| Local calibration Quadratic 2 loss | 1.02752 |  nats per item | — | Descriptive |
| Local calibration gain over Quadratic 2 | -0.0233472 [-0.0272015, -0.0198384] | 296 nats per item | — | Descriptive |
| Local calibration Selected loss | 1.05087 |  nats per item | — | Descriptive |
| Frozen half-fit low | -0.0313008 |  nats per item | — | Descriptive |
| Frozen half-fit median | -0.0232221 |  nats per item | — | Descriptive |
| Frozen half-fit high | -0.0140954 |  nats per item | — | Descriptive |
| Unseen situation half-fit low | -0.0720823 |  nats per item | — | Descriptive |
| Unseen situation half-fit median | -0.0326265 |  nats per item | — | Descriptive |
| Unseen situation half-fit high | 0.0230046 |  nats per item | — | Descriptive |
| Paired halves selecting same full size | 9 |  partitions | — | Descriptive |

</details>

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** Previously examined diaries with possible participant overlap. Only the local adjustment uses target outcomes in fitting. Split ranges describe sensitivity and are not independent replications. No inference of a unique number of emotional dimensions.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-PARAGON-bridge-simplex.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/PARAGON-bridge-simplex.json)
