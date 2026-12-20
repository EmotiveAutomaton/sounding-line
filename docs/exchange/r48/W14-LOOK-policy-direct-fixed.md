# W14-LOOK-policy-direct-fixed · Does a fitted cheap search generate one-look advantages under fixed selection?

**Registered prediction.** A fitted low-cost policy should rarely produce a one-look gain above .005 nats per action with a positive lower bound.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Regenerated searches](../../design/stage-15/week14/LOOK_POLICY.md). Twenty generated panels on exposed Experiment 5 random-price schedules. Generator direct.

**Registered quantities.** Simulate fixed choices. Refit all 25 joint intersections per view and panel. Test the .005-nat screen with positive fitted-cluster lower limits. Outer intervals resample panels. [Operator](../../../runners/drive/cards/week14_policy.py). Losses and gains are in nats per decision. Size counts simulated panels. Each uses the same 2,500 exposed task schedules. Action includes stopping. Switch is conditional on continuation.

revealed action person gain: -7.47818e-05 [-0.000146283, -4.81888e-06] (20 panels).

<details><summary>All 48 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Completed panels | 20 |  panels | — | Control |
| Source trials per panel | 2500 |  trials | — | Control |
| Missing terminal times per original panel | 0 |  trials | — | Control |
| Exchangeable states | 0 |  states | — | Control |
| Mean opportunities | 14561 |  decisions | — | Control |
| Mean stops | 2493.7 |  decisions | — | Control |
| revealed mean trials | 1535 |  trials | — | Control |
| revealed mean actions | 11524 |  actions | — | Control |
| revealed mean continued | 9882.8 |  continued | — | Control |
| revealed mean people | 183 |  people | — | Control |
| revealed mean tasks | 776 |  tasks | — | Control |
| revealed action person direct | 1.39703 | 20 panels | — | Control |
| revealed action person augmented | 1.39711 | 20 panels | — | Control |
| revealed action person gain | -7.47818e-05 [-0.000146283, -4.81888e-06] | 20 panels | — | Control |
| revealed action person screens | 0 |  panels | — | Control |
| revealed action task direct | 1.49363 | 20 panels | — | Control |
| revealed action task augmented | 1.49377 | 20 panels | — | Control |
| revealed action task gain | -0.000142847 [-0.000231715, -5.16945e-05] | 20 panels | — | Control |
| revealed action task screens | 0 |  panels | — | Control |
| revealed switch person direct | 0.248918 | 20 panels | — | Control |
| revealed switch person augmented | 0.24896 | 20 panels | — | Control |
| revealed switch person gain | -4.23737e-05 [-8.86804e-05, 3.17503e-06] | 20 panels | — | Control |
| revealed switch person screens | 0 |  panels | — | Control |
| revealed switch task direct | 0.251026 | 20 panels | — | Control |
| revealed switch task augmented | 0.251092 | 20 panels | — | Control |
| revealed switch task gain | -6.64e-05 [-0.000110078, -2.53859e-05] | 20 panels | — | Control |
| revealed switch task screens | 0 |  panels | — | Control |
| leader mean trials | 1287 |  trials | — | Control |
| leader mean actions | 1287 |  actions | — | Control |
| leader mean continued | 954.5 |  continued | — | Control |
| leader mean people | 175 |  people | — | Control |
| leader mean tasks | 701 |  tasks | — | Control |
| leader action person direct | 1.95636 | 20 panels | — | Control |
| leader action person augmented | 1.95719 | 20 panels | — | Control |
| leader action person gain | -0.000831866 [-0.00136108, -0.000300437] | 20 panels | — | Control |
| leader action person screens | 0 |  panels | — | Control |
| leader action task direct | 2.06007 | 20 panels | — | Control |
| leader action task augmented | 2.06111 | 20 panels | — | Control |
| leader action task gain | -0.00104579 [-0.00140437, -0.000689037] | 20 panels | — | Control |
| leader action task screens | 0 |  panels | — | Control |
| leader switch person direct | 0.34873 | 20 panels | — | Control |
| leader switch person augmented | 0.349004 | 20 panels | — | Control |
| leader switch person gain | -0.000274216 [-0.000444838, -0.000109782] | 20 panels | — | Control |
| leader switch person screens | 0 |  panels | — | Control |
| leader switch task direct | 0.361381 | 20 panels | — | Control |
| leader switch task augmented | 0.361644 | 20 panels | — | Control |
| leader switch task gain | -0.000262793 [-0.000424839, -0.000112827] | 20 panels | — | Control |
| leader switch task screens | 0 |  panels | — | Control |

</details>

**Verdict — description.** Generated targets on exposed task schedules. Compare the fixed and regenerated panels under the same fitted generator. No permutation claim or human reading.

**Limit.** Limited simulator assay. Conditional on fitted generator and task bank. No exchangeable permutation or human mechanism inference.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-LOOK-policy-direct-fixed.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/LOOK-policy-direct-fixed.json)
