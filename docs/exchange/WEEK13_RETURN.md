The ready list has been empty since 2026-12-19T08:06:18 UTC. The last job finished at 2026-12-19T08:06:21 UTC. Oldest eligible wait at most 0.000 hours. 32.83 hours to the Sunday return. Week 11 closing table [filed and verified](WEEK11_CLOSING_TABLE.md).

# Week 13 · What is worth finding out?

**Correction.** The original LOOK binder refused clicks on already revealed cells. The task logs those clicks before testing whether to charge. The repaired reader preserves those attempts, verifies paid clicks against the recorded price and matches the ordered reveals and final earnings. Both charges remain in the ledger.

**Control correction.** The first GAME-fit permutation moved the interaction with the donor’s offer. Its control count is diagnostic only. [S15-W13-CHECK-game](r48/W13-CHECK-game.md) kept the recipient’s offer and posting schedule fixed. The independently fitted choice, timing and joint gains matched at three decimals. None of 200 exchanges cleared the rule for any of the three. The old likelihoods and charges are preserved.

**Execution corrections.** Two LOOK fits reached the initial iteration limit. A longer optimization of the same penalized objective converged on the same folds. Two waiting plans closed with work marked ready, and a third lost the single slot. The dispatcher had tested unit names instead of states. All four affected jobs finished under a new review. The gap from the last competing finish to the next admission was 173 seconds (0.0481 slot-hours), charged here as an upper bound on the dispatch fault. Waiting plans contributed no study or CPU charge.

23 of 23 initial units have checked local reports (100.0%). The [separate checks](../design/stage-15/week13/CHECKS.md) and [resolution studies](../design/stage-15/week13/RESOLUTION.md) have 17 of 17 reports. Overall 40/40 (100.0%). Publication is verified separately. Records as of 2026-12-19T08:10:22.038922+00:00.

The initial units are the small versions. Additional resolution and qualification remain separate. A complete initial roster does not imply that every measurement earned a reading. The experimental panels were already exposed. The learning windows use a generic simulator and the conditional time model uses recorded time units. A separate causal claim would require independently verified assignment.

**Conditional audit.** One numerical fit failed to converge. The first attempt used 536.21875 CPU-seconds. The [recovery log](../../results/phase_2_4_stage_15/WEEK13/OPS_LOG.md) verifies 415 completed sets carried forward once. A separate review added a fallback for failed fits with the same objective and gradient tolerance.

## What the comparisons can tell us

At the opening of a trial, all five options tie. The exact value of one look is 0.687609 times the displayed weight minus the remaining price. The direct model already contains both terms. The extra column could change a penalty, but it gave the model no new information in any of 2,500 random-price openings. The identity broke at all 1,287 first nonzero leads. [S15-W13-LOOK-equivalence](r48/W13-LOOK-equivalence.md)

The strongest inexpensive opening comparison estimated entry separately from the cell to buy. Its loss was 1.36363 nats per decision, against 1.36948 for the exact-value model. The interval for the difference includes zero. Among the 1,535 trials with a reveal, cheapest then highest weight earned 42.59% tie-split credit. That number excludes the 965 trials without a reveal. [S15-W13-LOOK-start](r48/W13-LOOK-start.md) · [S15-W13-LOOK-replay](r48/W13-LOOK-replay.md)

The next informative trial holds price, effort, position and weight fixed and changes only the lead. Compare buying, switching and stopping at the first unequal state. In the phone game most of the small joint gain came from timing. No forecast on this exposed panel establishes what a player inspected. [Measurement protocol](../design/stage-15/week13/PROTOCOL.md)

Positive gain favors the added term. The table gives nats per held decision and person-cluster 95% intervals. The useful gain is .005. These comparisons are descriptive.

| Report | Comparison | Gain | Interval |
|---|---|---:|---:|
| [S15-W13-LOOK-start](r48/W13-LOOK-start.md) | First action vs direct history | -0.0000029 | [-0.0000214, 0.0000160] |
| [S15-W13-LOOK-start](r48/W13-LOOK-start.md) | First action vs separate entry model | -0.0058517 | [-0.0126601, 0.0008575] |
| [S15-W13-LOOK-next](r48/W13-LOOK-next.md) | All paid states vs direct history | 0.0006656 | [-0.0001328, 0.0015269] |
| [S15-W13-LOOK-stop](r48/W13-LOOK-stop.md) | Termination vs direct history | 0.0002220 | [-0.0000133, 0.0004595] |
| [S15-W13-LOOK-horizons](r48/W13-LOOK-horizons.md) | Two reveals vs one at entry | 0.0014634 | [-0.0034921, 0.0064580] |
| [S15-W13-GAME-fit](r48/W13-GAME-fit.md) | Earlier ratings for choice | 0.0000343 | [-0.0000004, 0.0000682] |
| [S15-W13-GAME-joint](r48/W13-GAME-joint.md) | Earlier ratings for time | 0.0005401 | [0.0002667, 0.0008022] |
| [S15-W13-GAME-joint](r48/W13-GAME-joint.md) | Earlier ratings for choice and time | 0.0005744 | [0.0002961, 0.0008457] |

The [independent purchase replay](r48/W13-CHECK-look.md) matched all three leading estimates at three decimals. Only matched trajectories entered the exchange. The [event-width](r48/W13-LEARN-width.md) and [calendar](r48/W13-LEARN-lengths.md) simulations found no layout clearing every distinct rival at the required recovery. In the [editor simulation](r48/W13-RELEASE-transfer.md), distinguishing destinations reduced loss from 0.59222 to 0.58143 versus check counts alone. Identical editors required abstention. The [writer comparison](r48/W13-CW-probe.md) used one local ranker on every history, with a separate pilot. The frontier model was never called.

## How small a gain can the comparison pick up?

A positive estimate and evidence that a gain is large enough answer different questions. At the useful size, the lower bound exceeded zero every time. The point estimate also had to exceed .005 nats. It did so in 123 of 200 simulations, short of the required 160. A miss at this size cannot rule out a useful advantage. [S15-W13-LOOK-resolution](r48/W13-LOOK-resolution.md)

Each row uses 200 fresh sets of simulated decisions at the same 14,561 opportunities. The last column gives an exact 95% binomial interval for the percentage clearing both tests.

| Generating rule or planted gain | Lower bound above zero | Both tests passed | Joint rate and interval |
|---|---:|---:|---:|
| Direct history | 0 | 0 | 0.0% (0.0–1.8%) |
| Linear motor cost | 0 | 0 | 0.0% (0.0–1.8%) |
| Nonlinear motor cost | 0 | 0 | 0.0% (0.0–1.8%) |
| .0025 nats | 195 | 0 | 0.0% (0.0–1.8%) |
| .005 nats | 200 | 123 | 61.5% (54.4–68.3%) |
| .010 nats | 200 | 200 | 100.0% (98.2–100.0%) |

The experiment fixes the observed opportunities and generates choices. It cannot tell us why a person bought information.

The [separate sensitivity check](r48/W13-LOOK-bracket.md) used 1,400 fresh sets after 140 excluded pilots. Each of three control groups had zero false calls in 200. At all four gains every lower bound exceeded zero. The point estimate also had to exceed .005 nats. The intervals below describe simulation uncertainty.

| Added gain in nats per decision | Both tests passed | Rate and exact 95% interval |
|---:|---:|---:|
| 0.00525 | 146/200 | 73.0% (66.3–79.0%) |
| 0.00550 | 164/200 | 82.0% (76.0–87.1%) |
| 0.00600 | 183/200 | 91.5% (86.7–95.0%) |
| 0.00750 | 200/200 | 100.0% (98.2–100.0%) |

The first tested level with at least 160 recoveries there and at every larger level was .00550. For 180 it was .00600. These are tested points. The earlier miss at .005 stands.

## What changes under the remaining checks?

Ignoring copying changes 5 of 24 first choices and costs 0.003775 payoff per decision on average. At independence the loss is zero. These are model payoffs under the stated mixture. [S15-W13-SOURCE-stress](r48/W13-SOURCE-stress.md)

At both sample sizes, a permanent change one or two days away from the event exceeded the false-call limit in every tested direction. The gradual ramp did too. Even one day of misalignment matters. The larger sample recovered 182 of 200 useful transients, yet failed the rival checks. These generated diaries cannot distinguish learning from a nearby jump. [S15-W13-LEARN-shifts](r48/W13-LEARN-shifts.md)

The transfer check withheld each price layout along with the participant and problem folds. The direct comparison includes squared travel distance. A positive number means that adding bounded value reduced loss. The exposed trials permit a description only. [S15-W13-LOOK-transfer](r48/W13-LOOK-transfer.md)

| Held layout | Gain in nats per decision and 95% interval | Exchanged decisions | Control passes in 200 | Status |
|---|---:|---:|---:|---|
| extreme | -0.000302 [-0.000577, -0.000027] | 7837 of 14156 | 0 | Description |
| greedy | -0.000714 [-0.001529, 0.000096] | 7184 of 13040 | 0 | Description |
| random | -0.000973 [-0.001474, -0.000480] | 7868 of 14561 | 200 | Void |

The random-price comparison is void. All 200 control exchanges cleared the test, above the permitted 20. The [independent calculation](r48/W13-CHECK-transfer.md) reproduced the original scores and control counts for all three layouts. It verifies the arithmetic and leaves the result void.

## Can a second measure distinguish a brief response from a lasting change?

Three exploratory simulations followed the first 37 units. Each required at least 160 detections in 200 useful cases and at most 20 false calls in 200 for each rival. The stricter recovery requirement was 180.

[LEARN-tail](r48/W13-LEARN-tail.md) At 1,678 people the original detected 182 of 200 useful responses but failed five rival checks. Allowing for jumps up to two days away kept every rival under the limit and detected 78 of 200. Neither sample size reached the required 160 with this adjustment.

[LEARN-clock](r48/W13-LEARN-clock.md) Across the three onset times, the best worst-case recovery was 131 of 200. Two-day and four-day adjustments protected against jumps within their respective ranges. Every layout confused a temporary plateau with a decay. None met all requirements.

[LEARN-pair](r48/W13-LEARN-pair.md) At 300 people the matched comparison detected 198 of 200 useful responses. The largest false counts per 200 for matched, weakened and delayed comparisons were 11, 74, 199 respectively. At 1678 people the matched comparison detected 200 of 200 useful responses. The largest false counts per 200 for matched, weakened and delayed comparisons were 11, 198, 200 respectively.

A comparison can help only if it tracks the disruption closely and misses the response of interest. A reporting effect confined to the first measure remains indistinguishable. These generated cases leave the original human question open.

## Accounting and queue

CPU used 4,666.1562 seconds including failures. Reserved 0 seconds. Ceiling 1,296,000 seconds within the shared balance, with 194,400 protected for checks and return. No GPU time used or reserved. Workstation worker limit 1. No device loan is required. The finite list falls short of three times remaining capacity. No unqualified new population, GPU loan or unapproved job counts as ready work.

Sounding Line owns all builds and release checks. Forecasts are seconds for whole units. Blocked work contributes no ready hours. The [bracket](../design/stage-15/week13/LOOK_BRACKET.md), [three further comparisons](../design/stage-15/week13/RANK5.md) and [verification](../design/stage-15/week13/TRANSFER_CHECK.md) have separate receipts. No allowance increased.

The registered queue is exhausted. The Sunday return remains open. A fresh human comparison needs an unexposed panel from the study owner. Timing the learning response requires an independently recorded event and a test that rejects nearby permanent changes. An additional pass through the same trials cannot meet either requirement.

| Unit | State or release | Attempts and CPU seconds | Forecast | Cap |
|---|---|---|---:|---:|
| CW-contract | [report](r48/W13-CW-contract.md) | complete 0.3125 | 5 | 300 |
| GAME-clock | [report](r48/W13-GAME-clock.md) | complete 2.4375 | 35 | 900 |
| LOOK-bind | [report](r48/W13-LOOK-bind.md) | failed 0.2500, complete 1.0156 | 15 | 600 |
| LOOK-replay | [report](r48/W13-LOOK-replay.md) | complete 1.1406 | 15 | 600 |
| GAP-grid | [report](r48/W13-GAP-grid.md) | complete 0.2188 | 12 | 600 |
| SOURCE | [report](r48/W13-SOURCE.md) | complete 0.3125 | 12 | 600 |
| LEARN-anchor | [report](r48/W13-LEARN-anchor.md) | complete 6.7344 | 180 | 4800 |
| RELEASE-identify | [report](r48/W13-RELEASE-identify.md) | complete 0.8750 | 15 | 600 |
| LOOK-made | [report](r48/W13-LOOK-made.md) | complete 0.2188 | 12 | 600 |
| LOOK-start | [report](r48/W13-LOOK-start.md) | complete 20.1250 | 300 | 7200 |
| GAME-fit | [report](r48/W13-GAME-fit.md) | complete 42.0781 | 1600 | 18000 |
| LEARN-event | [report](r48/W13-LEARN-event.md) | complete 0.9375 | 450 | 7200 |
| RELEASE-stop | [report](r48/W13-RELEASE-stop.md) | complete 1.2031 | 90 | 4800 |
| CW-probe | [report](r48/W13-CW-probe.md) | complete 10.5156 | 120 | 4800 |
| LOOK-worth | [report](r48/W13-LOOK-worth.md) | complete 5.9375 | 450 | 7200 |
| LOOK-next | [report](r48/W13-LOOK-next.md) | failed 9.2344, complete 244.7656 | 900 | 12000 |
| LOOK-stop | [report](r48/W13-LOOK-stop.md) | failed 10.3750, complete 279.0000 | 400 | 7200 |
| GAME-joint | [report](r48/W13-GAME-joint.md) | complete 15.0625 | 1800 | 24000 |
| GAME-event | [report](r48/W13-GAME-event.md) | complete 15.0625 | 350 | 7200 |
| LEARN-map | [report](r48/W13-LEARN-map.md) | complete 1.5156 | 3800 | 56000 |
| RELEASE-transfer | [report](r48/W13-RELEASE-transfer.md) | complete 1.8438 | 480 | 7200 |
| RELEASE-power | [report](r48/W13-RELEASE-power.md) | complete 2.1250 | 300 | 7200 |
| CHECK | [report](r48/W13-CHECK.md) | complete 1.0000 | 1800 | 28000 |
| CHECK-game | [report](r48/W13-CHECK-game.md) | complete 23.1875 | 150 | 16000 |
| CHECK-look | [report](r48/W13-CHECK-look.md) | complete 17.0625 | 300 | 12000 |
| LEARN-width | [report](r48/W13-LEARN-width.md) | complete 2.1719 | 480 | 24000 |
| LOOK-horizons | [report](r48/W13-LOOK-horizons.md) | complete 169.0625 | 1300 | 40000 |
| GAME-paths | [report](r48/W13-GAME-paths.md) | complete 12.6250 | 650 | 24000 |
| LEARN-lengths | [report](r48/W13-LEARN-lengths.md) | complete 1.7812 | 700 | 32000 |
| RELEASE-conflict | [report](r48/W13-RELEASE-conflict.md) | complete 2.5469 | 720 | 24000 |
| LOOK-equivalence | [report](r48/W13-LOOK-equivalence.md) | complete 3.2031 | 60 | 1800 |
| LOOK-resolution | [report](r48/W13-LOOK-resolution.md) | failed 536.2188, complete 1408.0781 | 22000 | 72000 |
| LOOK-bracket | [report](r48/W13-LOOK-bracket.md) | complete 1680.6094 | 2600 | 18000 |
| SOURCE-stress | [report](r48/W13-SOURCE-stress.md) | complete 0.7656 | 5 | 300 |
| LEARN-shifts | [report](r48/W13-LEARN-shifts.md) | complete 0.8750 | 10 | 600 |
| LOOK-transfer | [report](r48/W13-LOOK-transfer.md) | complete 112.0781 | 1500 | 12000 |
| CHECK-transfer | [report](r48/W13-CHECK-transfer.md) | complete 18.6719 | 120 | 1800 |
| LEARN-tail | [report](r48/W13-LEARN-tail.md) | complete 0.9375 | 15 | 600 |
| LEARN-clock | [report](r48/W13-LEARN-clock.md) | complete 1.0469 | 30 | 600 |
| LEARN-pair | [report](r48/W13-LEARN-pair.md) | complete 0.9375 | 15 | 600 |

## Comparisons and limits

**[CW-contract](r48/W13-CW-contract.md)** · H3 changed 103 of 234 prompts. Fixtures use invented text. There was no inference or new observed sample.

**[GAME-clock](r48/W13-GAME-clock.md)** · players 15463 people. Reconstructed accumulated increments need not equal the displayed balance. Device effects are not inferred. No time exclusions at binding.

**[LOOK-bind](r48/W13-LOOK-bind.md)** · random no reveal 965 trials. Previously inspected. Payment can require three clicks. Trial duration in milliseconds cannot date a particular click.

**[LOOK-replay](r48/W13-LOOK-replay.md)** · random price then weight 0.425939 share of 1535 first reveals. Previously inspected. Payment can require three clicks. Trial duration in milliseconds cannot date a particular click.

**[GAP-grid](r48/W13-GAP-grid.md)** · two cues jointly valuable 18 menus. These are trial designs. The full factorial and its disagreement subset are not prevalence estimates.

**[SOURCE](r48/W13-SOURCE.md)** · value of disclosure 0.0077 payoff. One further reading and a safe fallback. A repeated payment does not supply new evidence.

**[LEARN-anchor](r48/W13-LEARN-anchor.md)** · exposure false calls 200 of 200 generated sets. A false call here disqualifies that detector for distinguishing cause. Replaying an old cell adds no independent evidence.

**[RELEASE-identify](r48/W13-RELEASE-identify.md)** · costly repairs after credible release 9885 generated actions. Only the generated rules are identified. Neither a check nor its duration establishes human motivation.

**[LOOK-made](r48/W13-LOOK-made.md)** · conditional A 1.96437 nats. Known inversion only. This is not a calibrated test of a participant mechanism.

**[LOOK-start](r48/W13-LOOK-start.md)** · random paid gain over history -2.8553e-06 nats per decision. Exposed data. Value is computed from the same visible inputs, so a gain identifies a representation advantage only. The first-action shuffle is an implementation check. No fresh human verdict or claim about unobserved thought.

**[GAME-fit](r48/W13-GAME-fit.md)** · choice gain 3.43043e-05 nats per decision. Exposed sample. A timing association cannot identify attention or a latent process. The full simulation gate is required before any new reading.

**[LEARN-event](r48/W13-LEARN-event.md)** · all-rival cells 0 of 1 layouts. A signed endogenous response can look exactly like adaptation. The reduced Gaussian windows use generic spacing and omit a full diary state process. Detection of change does not identify learning.

**[RELEASE-stop](r48/W13-RELEASE-stop.md)** · style resolved / stop 0.351114 12842 decisions. Only the generated rules are identified. Neither a check nor its duration establishes human motivation.

**[CW-probe](r48/W13-CW-probe.md)** · H2 gain over archive 0.000481497 nats per decision. This is a CPU retrieval comparator. No frontier or substitute language model ran. Reusing inspected targets cannot confirm a mechanism.

**[LOOK-worth](r48/W13-LOOK-worth.md)** · random states 14561 decision opportunities. Modelled points exclude motor time. Targeted price can itself signal value. Agreement on disagreement trials is conditional.

**[LOOK-next](r48/W13-LOOK-next.md)** · random paid gain over history 0.000665638 nats per decision. Exposed data. Value is computed from the same visible inputs, so a gain identifies a representation advantage only. The first-action shuffle is an implementation check. No fresh human verdict or claim about unobserved thought.

**[LOOK-stop](r48/W13-LOOK-stop.md)** · random paid gain over history 0.000222038 nats per decision. Exposed data. Value is computed from the same visible inputs, so a gain identifies a representation advantage only. The first-action shuffle is an implementation check. No fresh human verdict or claim about unobserved thought.

**[GAME-joint](r48/W13-GAME-joint.md)** · lognormal joint gain 0.000574424 nats per decision. Exposed sample. A timing association cannot identify attention or a latent process. The full simulation gate is required before any new reading.

**[GAME-event](r48/W13-GAME-event.md)** · all lag 1 -0.0175463 gamble probability difference. Selection into gambling can create lead effects. This is a signed association, without causal or psychological attribution.

**[LEARN-map](r48/W13-LEARN-map.md)** · all-rival cells 0 of 16 layouts. A signed endogenous response can look exactly like adaptation. The reduced Gaussian windows use generic spacing and omit a full diary state process. Detection of change does not identify learning.

**[RELEASE-transfer](r48/W13-RELEASE-transfer.md)** · overt stakes 0.661893 nats per eligible decision. Prediction under specified rules. Both twin types share the same law and the reader abstains. No ownership classification is validated.

**[RELEASE-power](r48/W13-RELEASE-power.md)** · 50 per arm / 4 decisions / loss 0 / plant 0.0 4 detections in 200 sets. A power surface under random loss. Selective attrition or a different within-editor correlation can change it.

**[CHECK](r48/W13-CHECK.md)** · discrepancies 0 checked quantities. Verifies the anchors only. A play-count fingerprint is weaker than a keyed membership check. Fitted coefficients and downstream model intervals require separate replication.

**[CHECK-game](r48/W13-CHECK-game.md)** · choice gain 3.43043e-05 nats per decision. Use these control counts in place of the original diagnostic interaction swap. No assignment of attention. Unmatched strata stay fixed. A discrepancy holds the affected estimate.

**[CHECK-look](r48/W13-CHECK-look.md)** · LOOK-next independent gain 0.000665318 nats per decision. Matching on duration makes the exchange an implementation check only. Unmatched paths stay in place. The exposed sample cannot establish a mechanism.

**[LEARN-width](r48/W13-LEARN-width.md)** · change clears all distinct rivals 0 layouts. An alert can detect a transient without identifying its cause. A clean result on distinct generators cannot distinguish identical causes. Reporting is simulated and the full calendar only sets background precision.

**[LOOK-horizons](r48/W13-LOOK-horizons.md)** · random first 4 incremental gain 0.000928337 nats per decision. The 240 fold cells reuse the same people. Horizons count paid decisions or termination. Two-reveal planning treats a completed reveal as a single purchase at its full price. The chronological arm reuses participants. No model sees hidden prize realizations.

**[GAME-paths](r48/W13-GAME-paths.md)** · 2-3 plays / gain / past 1 0.00118567 gamble probability difference. These selected contrasts may reflect gambling propensity or dependence across trials. Unidentified cells give support only. Intervals hold the nuisance adjustment fixed. Future and unrelated paths test confounding, without identifying causation.

**[LEARN-lengths](r48/W13-LEARN-lengths.md)** · change clears all distinct rivals 0 layouts. An alert can detect a transient without identifying its cause. A clean result on distinct generators cannot distinguish identical causes. Reporting is simulated and the full calendar only sets background precision.

**[RELEASE-conflict](r48/W13-RELEASE-conflict.md)** · 1111 gain 0.0569972 nats per decision. The mechanism is programmed. A poor preview is weak evidence and an incomplete release leaves enforcement active. The twin rule abstains by construction. Selective-loss estimates describe observed cases only.

**[LOOK-equivalence](r48/W13-LOOK-equivalence.md)** · start additional rank 0 independent columns. An equivalent opening regressor can still change a penalized fit. An extra independent column later only makes a test possible. It does not prove that people use that calculation.

**[LOOK-resolution](r48/W13-LOOK-resolution.md)** · useful audit clears 123 of 200 sets. Full conditional audit. The planted reading and an identical behavioral law share labels and cannot identify a cause. This measures conditional resolution only. No new verdict on the exposed panel.

**[LOOK-bracket](r48/W13-LOOK-bracket.md)** · gain-0.00525 audit clears 146 of 200 sets. Read only the tested levels with a stable suffix. This exploratory map cannot upgrade the original .005 result, identify a cause or establish a human effect. No interpolation between levels.

**[SOURCE-stress](r48/W13-SOURCE-stress.md)** · average payoff loss 0.003775 payoff per decision. The mixture weights, fallback and payoffs are stipulated. The exact grid carries no sampling uncertainty or human estimate.

**[LEARN-shifts](r48/W13-LEARN-shifts.md)** · 300 false conditions above limit 5 of 7 rivals. The timing perturbation tests one model of event alignment. Identical observed responses cannot identify their cause. The earlier qualification stays fixed.

**[LOOK-transfer](r48/W13-LOOK-transfer.md)** · random value gain -0.000973491 nats per decision. The primary layout is random prices. A layout with no exchange or at least 21 control passes is void. Matching on duration makes this an implementation check. Exposure prevents fresh confirmation or a claim about mental computation.

**[CHECK-transfer](r48/W13-CHECK-transfer.md)** · layouts reproduced 3 of 3 layouts. A match verifies the calculation only. A failed control still voids the original comparison. The control range is the minimum and maximum of exactly the same exchanges.

**[LEARN-tail](r48/W13-LEARN-tail.md)** · Guarded layouts meeting all tested requirements 0 layouts. Exploratory simulation only. A matching reporting effect is indistinguishable. A symmetric range describes only tested jumps. No human inference or revision of the parent.

**[LEARN-clock](r48/W13-LEARN-clock.md)** · Guarded layouts meeting all tested requirements 0 layouts. Exploratory simulation only. A matching reporting effect is indistinguishable. A symmetric range describes only tested jumps. No human inference or revision of the parent.

**[LEARN-pair](r48/W13-LEARN-pair.md)** · Matched layouts meeting all requirements 2 layouts. An equally timed comparison free of the focal signal is assumed. A reporting artifact unique to the first measure can look identical to a response. This synthetic check does not establish a human mechanism.

[Design](../design/stage-15/week13/DESIGN.md) · [Exchange](NS1/S/INDEX.md) · [All reports](HELD_RESULTS_DIGEST.md)

Run the synthetic fixtures with `python -m runners.drive.cards.week13 --fixture all` and the clock and recovery checks with `python -m tools.week13_block --plan --check-clock --check-resume`. The dispatcher takes the reviewed unit names after `--arm-reviewed`. After the genuine closing event file Week 11 with `python tools/week11_closing.py --file`. Once its publication is verified, `python -m tools.week13_closing --clear-closing` checks the event and published bytes before enabling up to five workstation workers. Rebuild the release with `python -m tools.week13_return`.
