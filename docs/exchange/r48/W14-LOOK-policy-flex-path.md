# W14-LOOK-policy-flex-path · Does a fitted cheap search generate one-look advantages under path selection?

**Registered prediction.** A fitted low-cost policy should rarely produce a one-look gain above .005 nats per action with a positive lower bound.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Regenerated searches](../../design/stage-15/week14/LOOK_POLICY.md). Twenty generated panels on exposed Experiment 5 random-price schedules. Generator flex.

**Registered quantities.** Simulate path choices. Refit all 25 joint intersections per view and panel. Test the .005-nat screen with positive fitted-cluster lower limits. Outer intervals resample panels. [Operator](../../../runners/drive/cards/week14_policy.py). Losses and gains are in nats per decision. Size counts simulated panels. Each uses the same 2,500 exposed task schedules. Action includes stopping. Switch is conditional on continuation.

revealed action person gain: -3.76421e-05 [-9.71493e-05, 1.94074e-05] (20 panels).

<details><summary>All 48 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Completed panels | 20 |  panels | — | Control |
| Source trials per panel | 2500 |  trials | — | Control |
| Missing terminal times per original panel | 0 |  trials | — | Control |
| Exchangeable states | 0 |  states | — | Control |
| Mean opportunities | 14971.1 |  decisions | — | Control |
| Mean stops | 2500 |  decisions | — | Control |
| revealed mean trials | 1674.55 |  trials | — | Control |
| revealed mean actions | 11854.6 |  actions | — | Control |
| revealed mean continued | 10180.1 |  continued | — | Control |
| revealed mean people | 237.5 |  people | — | Control |
| revealed mean tasks | 814.1 |  tasks | — | Control |
| revealed action person direct | 1.13343 | 20 panels | — | Control |
| revealed action person augmented | 1.13347 | 20 panels | — | Control |
| revealed action person gain | -3.76421e-05 [-9.71493e-05, 1.94074e-05] | 20 panels | — | Control |
| revealed action person screens | 0 |  panels | — | Control |
| revealed action task direct | 1.292 | 20 panels | — | Control |
| revealed action task augmented | 1.29207 | 20 panels | — | Control |
| revealed action task gain | -6.92982e-05 [-0.000169431, 3.84793e-05] | 20 panels | — | Control |
| revealed action task screens | 0 |  panels | — | Control |
| revealed switch person direct | 0.244057 | 20 panels | — | Control |
| revealed switch person augmented | 0.244063 | 20 panels | — | Control |
| revealed switch person gain | -6.22947e-06 [-4.82451e-05, 3.47482e-05] | 20 panels | — | Control |
| revealed switch person screens | 0 |  panels | — | Control |
| revealed switch task direct | 0.252315 | 20 panels | — | Control |
| revealed switch task augmented | 0.252339 | 20 panels | — | Control |
| revealed switch task gain | -2.46518e-05 [-5.94511e-05, 1.0964e-05] | 20 panels | — | Control |
| revealed switch task screens | 0 |  panels | — | Control |
| leader mean trials | 1300.7 |  trials | — | Control |
| leader mean actions | 1300.7 |  actions | — | Control |
| leader mean continued | 969.15 |  continued | — | Control |
| leader mean people | 222.3 |  people | — | Control |
| leader mean tasks | 719.65 |  tasks | — | Control |
| leader action person direct | 1.77639 | 20 panels | — | Control |
| leader action person augmented | 1.77753 | 20 panels | — | Control |
| leader action person gain | -0.00113689 [-0.00189994, -0.000515263] | 20 panels | — | Control |
| leader action person screens | 0 |  panels | — | Control |
| leader action task direct | 1.94728 | 20 panels | — | Control |
| leader action task augmented | 1.94881 | 20 panels | — | Control |
| leader action task gain | -0.00152935 [-0.00245028, -0.000813679] | 20 panels | — | Control |
| leader action task screens | 0 |  panels | — | Control |
| leader switch person direct | 0.415071 | 20 panels | — | Control |
| leader switch person augmented | 0.415335 | 20 panels | — | Control |
| leader switch person gain | -0.000263809 [-0.000433784, -8.29766e-05] | 20 panels | — | Control |
| leader switch person screens | 0 |  panels | — | Control |
| leader switch task direct | 0.416297 | 20 panels | — | Control |
| leader switch task augmented | 0.416637 | 20 panels | — | Control |
| leader switch task gain | -0.000340276 [-0.000645723, -9.53131e-05] | 20 panels | — | Control |
| leader switch task screens | 0 |  panels | — | Control |

</details>

**Verdict — description.** Generated targets on exposed task schedules. Compare the fixed and regenerated panels under the same fitted generator. No permutation claim or human reading.

**Limit.** Limited simulator assay. Conditional on fitted generator and task bank. No exchangeable permutation or human mechanism inference.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-LOOK-policy-flex-path.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/LOOK-policy-flex-path.json)
