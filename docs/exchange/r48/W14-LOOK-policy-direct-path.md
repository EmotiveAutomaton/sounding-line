# W14-LOOK-policy-direct-path · Does a fitted cheap search generate one-look advantages under path selection?

**Registered prediction.** A fitted low-cost policy should rarely produce a one-look gain above .005 nats per action with a positive lower bound.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Regenerated searches](../../design/stage-15/week14/LOOK_POLICY.md). Twenty generated panels on exposed Experiment 5 random-price schedules. Generator direct.

**Registered quantities.** Simulate path choices. Refit all 25 joint intersections per view and panel. Test the .005-nat screen with positive fitted-cluster lower limits. Outer intervals resample panels. [Operator](../../../runners/drive/cards/week14_policy.py). Losses and gains are in nats per decision. Size counts simulated panels. Each uses the same 2,500 exposed task schedules. Action includes stopping. Switch is conditional on continuation.

revealed action person gain: 1.17457e-05 [-5.46625e-05, 8.34313e-05] (20 panels).

<details><summary>All 48 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Completed panels | 20 |  panels | — | Control |
| Source trials per panel | 2500 |  trials | — | Control |
| Missing terminal times per original panel | 0 |  trials | — | Control |
| Exchangeable states | 0 |  states | — | Control |
| Mean opportunities | 15027.9 |  decisions | — | Control |
| Mean stops | 2500 |  decisions | — | Control |
| revealed mean trials | 1711.25 |  trials | — | Control |
| revealed mean actions | 11831.4 |  actions | — | Control |
| revealed mean continued | 10120.1 |  continued | — | Control |
| revealed mean people | 239.75 |  people | — | Control |
| revealed mean tasks | 818.35 |  tasks | — | Control |
| revealed action person direct | 1.14713 | 20 panels | — | Control |
| revealed action person augmented | 1.14711 | 20 panels | — | Control |
| revealed action person gain | 1.17457e-05 [-5.46625e-05, 8.34313e-05] | 20 panels | — | Control |
| revealed action person screens | 0 |  panels | — | Control |
| revealed action task direct | 1.31491 | 20 panels | — | Control |
| revealed action task augmented | 1.3149 | 20 panels | — | Control |
| revealed action task gain | 4.07518e-06 [-5.50853e-05, 6.99682e-05] | 20 panels | — | Control |
| revealed action task screens | 0 |  panels | — | Control |
| revealed switch person direct | 0.22993 | 20 panels | — | Control |
| revealed switch person augmented | 0.229901 | 20 panels | — | Control |
| revealed switch person gain | 2.85533e-05 [-7.67257e-07, 5.80347e-05] | 20 panels | — | Control |
| revealed switch person screens | 0 |  panels | — | Control |
| revealed switch task direct | 0.238238 | 20 panels | — | Control |
| revealed switch task augmented | 0.238254 | 20 panels | — | Control |
| revealed switch task gain | -1.51971e-05 [-5.50253e-05, 1.85043e-05] | 20 panels | — | Control |
| revealed switch task screens | 0 |  panels | — | Control |
| leader mean trials | 1332 |  trials | — | Control |
| leader mean actions | 1332 |  actions | — | Control |
| leader mean continued | 962.35 |  continued | — | Control |
| leader mean people | 222.65 |  people | — | Control |
| leader mean tasks | 729.7 |  tasks | — | Control |
| leader action person direct | 1.75466 | 20 panels | — | Control |
| leader action person augmented | 1.75511 | 20 panels | — | Control |
| leader action person gain | -0.000449198 [-0.000987768, 0.00012202] | 20 panels | — | Control |
| leader action person screens | 0 |  panels | — | Control |
| leader action task direct | 1.95745 | 20 panels | — | Control |
| leader action task augmented | 1.95789 | 20 panels | — | Control |
| leader action task gain | -0.000437531 [-0.000983594, 0.000228366] | 20 panels | — | Control |
| leader action task screens | 0 |  panels | — | Control |
| leader switch person direct | 0.33503 | 20 panels | — | Control |
| leader switch person augmented | 0.335095 | 20 panels | — | Control |
| leader switch person gain | -6.46121e-05 [-0.00040463, 0.000273379] | 20 panels | — | Control |
| leader switch person screens | 0 |  panels | — | Control |
| leader switch task direct | 0.342291 | 20 panels | — | Control |
| leader switch task augmented | 0.3424 | 20 panels | — | Control |
| leader switch task gain | -0.000108643 [-0.000376634, 0.000120606] | 20 panels | — | Control |
| leader switch task screens | 0 |  panels | — | Control |

</details>

**Verdict — description.** Generated targets on exposed task schedules. Compare the fixed and regenerated panels under the same fitted generator. No permutation claim or human reading.

**Limit.** Limited simulator assay. Conditional on fitted generator and task bank. No exchangeable permutation or human mechanism inference.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-LOOK-policy-direct-path.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/LOOK-policy-direct-path.json)
