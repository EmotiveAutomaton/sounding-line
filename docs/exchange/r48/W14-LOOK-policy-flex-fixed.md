# W14-LOOK-policy-flex-fixed · Does a fitted cheap search generate one-look advantages under fixed selection?

**Registered prediction.** A fitted low-cost policy should rarely produce a one-look gain above .005 nats per action with a positive lower bound.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Regenerated searches](../../design/stage-15/week14/LOOK_POLICY.md). Twenty generated panels on exposed Experiment 5 random-price schedules. Generator flex.

**Registered quantities.** Simulate fixed choices. Refit all 25 joint intersections per view and panel. Test the .005-nat screen with positive fitted-cluster lower limits. Outer intervals resample panels. [Operator](../../../runners/drive/cards/week14_policy.py). Losses and gains are in nats per decision. Size counts simulated panels. Each uses the same 2,500 exposed task schedules. Action includes stopping. Switch is conditional on continuation.

revealed action person gain: -0.000181789 [-0.000273427, -9.41789e-05] (20 panels).

<details><summary>All 48 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Completed panels | 20 |  panels | — | Control |
| Source trials per panel | 2500 |  trials | — | Control |
| Missing terminal times per original panel | 0 |  trials | — | Control |
| Exchangeable states | 0 |  states | — | Control |
| Mean opportunities | 14561 |  decisions | — | Control |
| Mean stops | 2502.15 |  decisions | — | Control |
| revealed mean trials | 1535 |  trials | — | Control |
| revealed mean actions | 11524 |  actions | — | Control |
| revealed mean continued | 9902.75 |  continued | — | Control |
| revealed mean people | 183 |  people | — | Control |
| revealed mean tasks | 776 |  tasks | — | Control |
| revealed action person direct | 1.38289 | 20 panels | — | Control |
| revealed action person augmented | 1.38307 | 20 panels | — | Control |
| revealed action person gain | -0.000181789 [-0.000273427, -9.41789e-05] | 20 panels | — | Control |
| revealed action person screens | 0 |  panels | — | Control |
| revealed action task direct | 1.4769 | 20 panels | — | Control |
| revealed action task augmented | 1.47707 | 20 panels | — | Control |
| revealed action task gain | -0.000174109 [-0.000288554, -6.65384e-05] | 20 panels | — | Control |
| revealed action task screens | 0 |  panels | — | Control |
| revealed switch person direct | 0.266221 | 20 panels | — | Control |
| revealed switch person augmented | 0.266275 | 20 panels | — | Control |
| revealed switch person gain | -5.39869e-05 [-9.89317e-05, -1.01696e-05] | 20 panels | — | Control |
| revealed switch person screens | 0 |  panels | — | Control |
| revealed switch task direct | 0.270897 | 20 panels | — | Control |
| revealed switch task augmented | 0.270934 | 20 panels | — | Control |
| revealed switch task gain | -3.66551e-05 [-8.2292e-05, 9.71705e-06] | 20 panels | — | Control |
| revealed switch task screens | 0 |  panels | — | Control |
| leader mean trials | 1287 |  trials | — | Control |
| leader mean actions | 1287 |  actions | — | Control |
| leader mean continued | 980.9 |  continued | — | Control |
| leader mean people | 175 |  people | — | Control |
| leader mean tasks | 701 |  tasks | — | Control |
| leader action person direct | 1.98361 | 20 panels | — | Control |
| leader action person augmented | 1.98422 | 20 panels | — | Control |
| leader action person gain | -0.00061014 [-0.00117511, -9.51831e-05] | 20 panels | — | Control |
| leader action person screens | 0 |  panels | — | Control |
| leader action task direct | 2.06503 | 20 panels | — | Control |
| leader action task augmented | 2.06528 | 20 panels | — | Control |
| leader action task gain | -0.000252977 [-0.00078291, 0.000309494] | 20 panels | — | Control |
| leader action task screens | 0 |  panels | — | Control |
| leader switch person direct | 0.439657 | 20 panels | — | Control |
| leader switch person augmented | 0.439598 | 20 panels | — | Control |
| leader switch person gain | 5.9378e-05 [-0.000151988, 0.000284101] | 20 panels | — | Control |
| leader switch person screens | 0 |  panels | — | Control |
| leader switch task direct | 0.44563 | 20 panels | — | Control |
| leader switch task augmented | 0.445508 | 20 panels | — | Control |
| leader switch task gain | 0.000122561 [-0.000125341, 0.000422435] | 20 panels | — | Control |
| leader switch task screens | 0 |  panels | — | Control |

</details>

**Verdict — description.** Generated targets on exposed task schedules. Compare the fixed and regenerated panels under the same fitted generator. No permutation claim or human reading.

**Limit.** Limited simulator assay. Conditional on fitted generator and task bank. No exchangeable permutation or human mechanism inference.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-LOOK-policy-flex-fixed.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/LOOK-policy-flex-fixed.json)
