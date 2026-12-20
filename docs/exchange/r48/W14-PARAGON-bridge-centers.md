# W14-PARAGON-bridge-centers · Does the centers response map transfer from diary 0057 to diary 0056 beyond a direct forecast?

**Registered prediction.** A source-selected component map could improve target item log loss beyond the direct forecast, even after excluding matching situations.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Comparison and exclusions](../../design/stage-15/week14/DIARY_TRANSFER.md). The five common interaction ratings and twelve simultaneous items. Restrict each diary to complete forms from people with at least six forms.

**Registered quantities.** Choose size and initialization on separate 0057 people. Lock all maps first. Test on 0056 with all source contexts, then exclude matching context groups throughout fitting. Compare a separate adjustment using other target people. Resample target people 2,000 times. Half-fit quantiles vary the source halves while holding target reports fixed. [Operator](../../../runners/drive/cards/week14_bridge.py).

Frozen gain over Direct: 0.000779836 [0.00010077, 0.00162105] (296 nats per item).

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
| Whole selected size | 10 |  components | — | Descriptive |
| Exclusion 1 selected size | 12 |  components | — | Descriptive |
| Exclusion 2 selected size | 8 |  components | — | Descriptive |
| Exclusion 3 selected size | 12 |  components | — | Descriptive |
| Exclusion 4 selected size | 10 |  components | — | Descriptive |
| Exclusion 5 selected size | 12 |  components | — | Descriptive |
| Frozen Marginal loss | 1.06058 |  nats per item | — | Descriptive |
| Frozen gain over Marginal | 0.0255057 [0.0219033, 0.0289053] | 296 nats per item | — | Descriptive |
| Frozen Direct loss | 1.03586 |  nats per item | — | Descriptive |
| Frozen gain over Direct | 0.000779836 [0.00010077, 0.00162105] | 296 nats per item | — | Descriptive |
| Frozen Quadratic 1 loss | 1.04218 |  nats per item | — | Descriptive |
| Frozen gain over Quadratic 1 | 0.00710091 [0.0053366, 0.00914808] | 296 nats per item | — | Descriptive |
| Frozen Quadratic 2 loss | 1.03662 |  nats per item | — | Descriptive |
| Frozen gain over Quadratic 2 | 0.00154494 [0.000674997, 0.00260046] | 296 nats per item | — | Descriptive |
| Frozen Selected loss | 1.03508 |  nats per item | — | Descriptive |
| Unseen situation Marginal loss | 1.12774 |  nats per item | — | Descriptive |
| Unseen situation gain over Marginal | 0.0539398 [0.0478961, 0.0600071] | 296 nats per item | — | Descriptive |
| Unseen situation Direct loss | 1.09909 |  nats per item | — | Descriptive |
| Unseen situation gain over Direct | 0.025292 [0.0159064, 0.0358594] | 296 nats per item | — | Descriptive |
| Unseen situation Quadratic 1 loss | 1.16133 |  nats per item | — | Descriptive |
| Unseen situation gain over Quadratic 1 | 0.0875317 [0.0756245, 0.0996448] | 296 nats per item | — | Descriptive |
| Unseen situation Quadratic 2 loss | 1.11891 |  nats per item | — | Descriptive |
| Unseen situation gain over Quadratic 2 | 0.0451096 [0.0346711, 0.056344] | 296 nats per item | — | Descriptive |
| Unseen situation Selected loss | 1.0738 |  nats per item | — | Descriptive |
| Local calibration Marginal loss | 1.04773 |  nats per item | — | Descriptive |
| Local calibration gain over Marginal | 0.0215533 [0.0181139, 0.0251421] | 296 nats per item | — | Descriptive |
| Local calibration Direct loss | 1.02696 |  nats per item | — | Descriptive |
| Local calibration gain over Direct | 0.00078147 [6.08839e-05, 0.00161365] | 296 nats per item | — | Descriptive |
| Local calibration Quadratic 1 loss | 1.03309 |  nats per item | — | Descriptive |
| Local calibration gain over Quadratic 1 | 0.00691481 [0.00516681, 0.00903069] | 296 nats per item | — | Descriptive |
| Local calibration Quadratic 2 loss | 1.02752 |  nats per item | — | Descriptive |
| Local calibration gain over Quadratic 2 | 0.00134723 [0.000432226, 0.00247902] | 296 nats per item | — | Descriptive |
| Local calibration Selected loss | 1.02617 |  nats per item | — | Descriptive |
| Frozen half-fit low | -0.000460115 |  nats per item | — | Descriptive |
| Frozen half-fit median | 0.000497245 |  nats per item | — | Descriptive |
| Frozen half-fit high | 0.00160143 |  nats per item | — | Descriptive |
| Unseen situation half-fit low | -0.0583572 |  nats per item | — | Descriptive |
| Unseen situation half-fit median | -0.0188374 |  nats per item | — | Descriptive |
| Unseen situation half-fit high | 0.0341053 |  nats per item | — | Descriptive |
| Paired halves selecting same full size | 34 |  partitions | — | Descriptive |

</details>

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** Previously examined diaries with possible participant overlap. Only the local adjustment uses target outcomes in fitting. Split ranges describe sensitivity and are not independent replications. No inference of a unique number of emotional dimensions.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-PARAGON-bridge-centers.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/PARAGON-bridge-centers.json)
