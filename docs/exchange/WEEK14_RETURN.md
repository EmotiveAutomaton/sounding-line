8 reviewed units waiting, longest queued 0.03 h. 1 running. 52/61 built units complete locally (85.2%). 17.26 hours to Sunday handoff.

# Week 14 · Player timing return

Snapshot 2026-12-19T23:44:08.775995+00:00. [Sheet](../design/stage-15/week14/SHEET_2026-12-19.md) · [Methods and evidence](../../results/phase_2_4_stage_15/WEEK14/METHODS.md) · [Operations](../../results/phase_2_4_stage_15/WEEK14/OPS_LOG.md) · [First exchange](NS1/S/dec19c/01-bind/INDEX.md)

The opening wave accounts for 11/11 locally complete. The denominator above counts executable units once across retries. The deeper comparisons listed below remain outside it. Local completion requires a verified receipt. Publication requires a separate remote check.

## Three decisions worth checking

**A player loses a gamble.** Does the next bet resemble that player’s early habits? Across 4,240 returning players, adding the personal interaction to a direct forecast changed held loss by -0.0000091 [-0.0000147, -0.0000038] nats per choice. Its advantage over the donor was -0.0000106 [-0.0000229, 0.0000011]. The subset where an informative gamble preceded disagreement included 814 players. Their choices cannot separate a change in willingness to take risks from retrieval of a past routine. Keep the cheaper predictor. The rival panels below test how often other explanations can match the observed gain. OPENED · DESCRIPTIVE ONLY. 111.00 CPU-seconds.

**A searcher has a leader.** On 11,524 subsequent decisions, adding the value of a reveal gained 0.0023542 [0.0000505, 0.0047405] nats per decision when averaging by person and 0.0007189 [-0.0009507, 0.0023741] when averaging by task. The latter interval includes zero. The selected path to a lead and unequal task difficulty can both matter. Test the same rule on regenerated search paths before changing a search policy. OPENED · DESCRIPTIVE ONLY. 215.22 CPU-seconds.

**Two people bargain over supplies.** After four records, issue mentions helped predict the most valued item across 1,030 dialogues, including 570 roles with no mention. Calibrated counts gained 0.1880585 [0.1613044, 0.2148677] nats per role over the training prior. A cheap count already carries information. The same person might also occur in several dialogues. Require verified person separation before inferring generalization to new negotiators. PROMISING · DESCRIPTIVE ONLY. 4.98 CPU-seconds.

Positive gain means lower loss than the rival. Brackets show fitted-sample resampling intervals. None of these first estimates establishes a mechanism or licenses a change to an assistant.

## Timing after a gamble

The five clocks use the same 4,240 returning players and 359,227 decisions. Each row compares a direct model with the added personal interaction. Positive gain favors the added term. The lead uses information from the following trial and cannot be used in a real forecast. Intervals resample fitted player losses.

| Clock | Gain in nats per decision [95% interval] | Advantage over the donor [95% interval] | Successful attempt |
|---|---:|---:|---:|
| [OVERLAY-immediate](r48/W14-OVERLAY-immediate.md) | -0.0000030 [-0.0000107, 0.0000049] | -0.0000216 [-0.0000455, 0.0000020] | 752.70 CPU-seconds |
| [OVERLAY-lead](r48/W14-OVERLAY-lead.md) | -0.0000043 [-0.0000113, 0.0000027] | -0.0000015 [-0.0000173, 0.0000137] | 689.77 CPU-seconds |
| [OVERLAY-short](r48/W14-OVERLAY-short.md) | -0.0000095 [-0.0000174, -0.0000016] | -0.0000079 [-0.0000178, 0.0000020] | 604.11 CPU-seconds |
| [OVERLAY-middle](r48/W14-OVERLAY-middle.md) | -0.0000048 [-0.0000105, 0.0000014] | -0.0000135 [-0.0000322, 0.0000044] | 728.06 CPU-seconds |
| [OVERLAY-recovery](r48/W14-OVERLAY-recovery.md) | -0.0000016 [-0.0000074, 0.0000046] | -0.0000112 [-0.0000283, 0.0000050] | 691.64 CPU-seconds |

All five estimates fall below the registered .005-nat margin. Keep the direct model on this panel. The signal may depend on the specific offer history or the decision to return. This comparison cannot establish whether an earlier routine survives. The [independent checks](../design/stage-15/week14/CHECK_WINDOWS.md) test implementation agreement on the same people. STALLED · DESCRIPTIVE ONLY.

Independent reconstruction matched the denominators, signs and losses rounded to three decimals in 5 of five clocks. The two implementations use the same people. Hold any discrepancy for review. The [paired simulation controls](../design/stage-15/week14/RECOVERY_CONTROLS.md) test whether a return can be detected and whether a lapse can mimic it.

## Stable preferences as a control

In the [stationary simulation](r48/W14-OVERLAY-stationary.md), 0 of 200 panels cleared both the .005-nat threshold and the positive lower bound. In 198 of 200 panels the simulated gain reached the observed gain, which was slightly negative. These counts answer different questions. A model can match the observed result without showing a useful advantage. Keep the direct forecast and assess the other controls separately.

## Paired checks on generated choices

After a low draw, a simulated player sometimes used the earlier choice rule again. In the paired simulation a fair coin took its place. Both used the same initial schedules and random seeds. Later choices could change which gambles occurred.

| Simulation | Panels | Players per panel | Cleared the screen | Also beat the matched history | CPU-seconds |
|---|---:|---:|---:|---:|---:|
| [Earlier rule](r48/W14-OVERLAY-planted.md) | 200 | 4,240 | 200 | 200 | 33253.83 |
| [Fair coin](r48/W14-OVERLAY-lapse.md) | 200 | 4,240 | 0 | 0 | 32744.73 |

The screen required a gain above 0.005 nats per choice and a positive lower interval bound. These checks measure sensitivity to the particular signal imposed here and false alarms under random lapses. They leave open whether the test could detect a weaker signal or distinguish why a person returned to a previous choice. [Design and limits](../design/stage-15/week14/RECOVERY_CONTROLS.md).

## A forecast across diaries

Someone describes a social encounter. Do five ratings about how others treated them help predict their twelve feelings in that same report? We froze both forecasts on 1,429 people in diary 0057 before loading the second diary. We compared them on 17,969 reports from 296 people in 0056, giving each person equal weight.

Adding the social ratings reduced loss by 0.0423426 [0.0352886, 0.0502378] nats per item against the frozen frequency forecast. Adjusting the predictions with local training frequencies saved a further 0.0127673 [0.0081523, 0.0173352] nats per item. Only the first comparison uses no target information. The intervals resample people. 2.80 CPU-seconds for the successful attempt.

The ratings were simultaneous. A common response style could help both forecasts, and the two studies may share participants. This exploratory comparison cannot establish an independent replication, a causal direction or a geometry of emotion. [All estimates and exclusions](r48/W14-PARAGON-common.md) · [Common fields](../design/stage-15/week14/COMMON_FIELDS.md).

The [independent tabulation](r48/W14-CHECK14-common.md) matched 6/6 counts, 11/11 signed estimates and 10/10 interval endpoints under the registered precision rule. Computational agreement only. 1.12 CPU-seconds.

## Swapping early histories

Keep later choices and offers in place, then give each of 4,240 players a matched player’s early history. In 164 of 200 refits the gain reached the observed gain, which was slightly negative. Only 0 cleared the practical margin with a positive lower bound. These are different tests. A history can match a weak forecast without making a useful one. The matching rule cannot make the histories interchangeable by design. [Exchange report](r48/W14-OVERLAY-exchange.md).

The first attempt cost 41,992.5625 CPU-seconds. The remaining six panels cost 642.03 CPU-seconds. All 194 earlier panels were preserved.

## Independent verification of the ten clocks

We rebuilt the five offer-scaled comparisons and their five sham controls from the original plays. The independent implementation matched the three sample counts, signs and three-decimal loss comparisons in 10 of ten checks. It used 576.672 CPU-seconds across 150 model folds. A mismatch holds its own comparison for inspection. This verifies computation on the same players. It adds no new cohort. [Check design](../design/stage-15/week14/CHECK_SCALED.md).

## Admission and accounting

Started 2026-12-19 10:53:55 UTC. Gear 1 limits new work to one job. Existing workers share two logical CPUs while they finish. No GPU loan. Settled attempts used 189105.062 CPU-seconds including all unsuccessful attempts. The exchange retry preserved 194 verified panels. Its forecast covers only the six missing panels. The original charge and the per-attempt limit remain in the table. Open reservations total 4,800.0. Protect 135,000 of 900,000 for checking and respect the smaller shared allowance. The prior Sunday return remains due. Three rival banks and two paired controls each target 200 panels. The two added controls share seeds and fit predictions separately. Preserve the checkpoints even if a bank cannot finish.

| Registered unit | Status or report | Attempts in CPU-seconds | Planning seconds | Cap |
|---|---|---|---:|---:|
| BIND | [report](r48/W14-BIND.md) | complete 0.1719 | 8 | 300 |
| CLOCK | [report](r48/W14-CLOCK.md) | complete 0.1719 | 8 | 300 |
| OVERLAY-game | [report](r48/W14-OVERLAY-game.md) | complete 111.0000 | 320 | 9000 |
| PARAGON-discover | [report](r48/W14-PARAGON-discover.md) | complete 2.8750 | 110 | 3600 |
| PARAGON-acts | [report](r48/W14-PARAGON-acts.md) | failed 2.5469, complete 3.0469 | 110 | 3600 |
| REPAIR-paired0057 | [report](r48/W14-REPAIR-paired0057.md) | complete 2.8281 | 110 | 3600 |
| LOOK-postlead | [report](r48/W14-LOOK-postlead.md) | complete 5.5312 | 300 | 7200 |
| BST2009 | [report](r48/W14-BST2009.md) | complete 0.6562 | 15 | 300 |
| PARAGON-transfer | [report](r48/W14-PARAGON-transfer.md) | complete 2.1406 | 110 | 3600 |
| OVERLAY-stationary | [report](r48/W14-OVERLAY-stationary.md) | complete 33008.4844 | 32000 | 42000 |
| CHECK14-game | [report](r48/W14-CHECK14-game.md) | complete 1.1719 | 130 | 2400 |
| OVERLAY-exchange | [report](r48/W14-OVERLAY-exchange.md) | failed 41992.5625, complete 642.0312 | 32000 full / 2918 remaining | 42000 |
| OVERLAY-common | [report](r48/W14-OVERLAY-common.md) | complete 35275.1250 | 32000 | 42000 |
| PARAGON-stability | [report](r48/W14-PARAGON-stability.md) | complete 231.6719 | 1800 | 24000 |
| LOOK-switch | [report](r48/W14-LOOK-switch.md) | complete 215.2188 | 1800 | 24000 |
| SPOTLIGHT-coauthor | [report](r48/W14-SPOTLIGHT-coauthor.md) | complete 7.3906 | 1800 | 24000 |
| REPAIR-role | [report](r48/W14-REPAIR-role.md) | complete 5.8750 | 1800 | 24000 |
| DYAD-casino | [report](r48/W14-DYAD-casino.md) | complete 4.9844 | 1800 | 24000 |
| OVERLAY-immediate | [report](r48/W14-OVERLAY-immediate.md) | complete 752.7031 | 1800 | 6000 |
| OVERLAY-lead | [report](r48/W14-OVERLAY-lead.md) | complete 689.7656 | 1800 | 6000 |
| OVERLAY-short | [report](r48/W14-OVERLAY-short.md) | complete 604.1094 | 1800 | 6000 |
| OVERLAY-middle | [report](r48/W14-OVERLAY-middle.md) | complete 728.0625 | 1800 | 6000 |
| OVERLAY-recovery | [report](r48/W14-OVERLAY-recovery.md) | failed 14.6875, complete 691.6406 | 1800 | 6000 |
| CHECK14-immediate | [report](r48/W14-CHECK14-immediate.md) | complete 123.1250 | 2400 | 6000 |
| CHECK14-lead | [report](r48/W14-CHECK14-lead.md) | complete 123.5938 | 2400 | 6000 |
| CHECK14-short | [report](r48/W14-CHECK14-short.md) | complete 120.6562 | 2400 | 6000 |
| CHECK14-middle | [report](r48/W14-CHECK14-middle.md) | complete 101.8594 | 2400 | 6000 |
| CHECK14-recovery | [report](r48/W14-CHECK14-recovery.md) | complete 120.7031 | 2400 | 6000 |
| OVERLAY-planted | [report](r48/W14-OVERLAY-planted.md) | complete 33253.8281 | 43000 | 51000 |
| OVERLAY-lapse | [report](r48/W14-OVERLAY-lapse.md) | complete 32744.7344 | 43000 | 51000 |
| OVERLAY-scaled-immediate | [report](r48/W14-OVERLAY-scaled-immediate.md) | complete 791.3594 | 1000 | 2400 |
| OVERLAY-sham-immediate | [report](r48/W14-OVERLAY-sham-immediate.md) | complete 742.5938 | 1000 | 2400 |
| OVERLAY-scaled-lead | [report](r48/W14-OVERLAY-scaled-lead.md) | complete 720.8594 | 1000 | 2400 |
| OVERLAY-sham-lead | [report](r48/W14-OVERLAY-sham-lead.md) | complete 717.9219 | 1000 | 2400 |
| OVERLAY-scaled-recovery | [report](r48/W14-OVERLAY-scaled-recovery.md) | complete 629.2188 | 1000 | 2400 |
| OVERLAY-sham-recovery | [report](r48/W14-OVERLAY-sham-recovery.md) | complete 640.3125 | 1000 | 2400 |
| OVERLAY-scaled-short | [report](r48/W14-OVERLAY-scaled-short.md) | complete 684.2812 | 1000 | 2400 |
| OVERLAY-sham-short | [report](r48/W14-OVERLAY-sham-short.md) | complete 673.0156 | 1000 | 2400 |
| OVERLAY-scaled-middle | [report](r48/W14-OVERLAY-scaled-middle.md) | complete 638.0625 | 1000 | 2400 |
| OVERLAY-sham-middle | [report](r48/W14-OVERLAY-sham-middle.md) | complete 697.7500 | 1000 | 2400 |
| PARAGON-common | [report](r48/W14-PARAGON-common.md) | failed 4.1406, complete 2.7969 | 120 | 900 |
| CHECK14-common | [report](r48/W14-CHECK14-common.md) | complete 1.1250 | 120 | 900 |
| CHECK14-scaled-immediate | [report](r48/W14-CHECK14-scaled-immediate.md) | complete 61.7969 | 180 | 900 |
| CHECK14-sham-immediate | [report](r48/W14-CHECK14-sham-immediate.md) | complete 60.9531 | 180 | 900 |
| CHECK14-scaled-lead | [report](r48/W14-CHECK14-scaled-lead.md) | complete 56.7656 | 180 | 900 |
| CHECK14-sham-lead | [report](r48/W14-CHECK14-sham-lead.md) | complete 56.7188 | 180 | 900 |
| CHECK14-scaled-recovery | [report](r48/W14-CHECK14-scaled-recovery.md) | complete 54.9531 | 180 | 900 |
| CHECK14-sham-recovery | [report](r48/W14-CHECK14-sham-recovery.md) | complete 54.3594 | 180 | 900 |
| CHECK14-scaled-short | [report](r48/W14-CHECK14-scaled-short.md) | complete 56.7656 | 180 | 900 |
| CHECK14-sham-short | [report](r48/W14-CHECK14-sham-short.md) | complete 56.2969 | 180 | 900 |
| CHECK14-scaled-middle | [report](r48/W14-CHECK14-scaled-middle.md) | complete 63.5156 | 180 | 900 |
| CHECK14-sham-middle | [report](r48/W14-CHECK14-sham-middle.md) | complete 54.5469 | 180 | 900 |
| LOOK-flex-revealed-joint | running | reserved 4800 | 1200 | 4800 |
| LOOK-flex-revealed-person | ready | — | 480 | 1920 |
| LOOK-flex-revealed-task | ready | — | 480 | 1920 |
| LOOK-flex-resolved-joint | ready | — | 1200 | 4800 |
| LOOK-flex-resolved-person | ready | — | 480 | 1920 |
| LOOK-flex-resolved-task | ready | — | 480 | 1920 |
| LOOK-flex-leader-joint | ready | — | 1200 | 4800 |
| LOOK-flex-leader-person | ready | — | 480 | 1920 |
| LOOK-flex-leader-task | ready | — | 480 | 1920 |

## Coverage and reopening conditions

The table links each completed unit to the prediction, population, paired results, limitations, withholding rule, operator and numerical table. All human comparisons here use exposed sources. Full verification and new evidence have separate roles. The second eligibility count checks the roster only.

- OVERLAY. Keep the three rivals separate. Check the timing reconstruction before extending full play dynamics, donor opposition and within-player return after checking timing and offer paths. CoAuthor needs resolved histories. Stack and Schola need qualified histories and permitted event clocks.
- PARAGON. The first second-diary estimate is a separate refit. The transport reference freezes five social ratings and twelve outputs. Situation holdouts, response contrasts, ordinal competitors and time-use comparisons remain distinct. No promotion from simultaneous ratings.
- REPAIR. The first timing and role counts leave onset and identity uncertain. Verify the 0039 and 0072 response clocks before directional tests. Require a defensible reference clock before interpreting reactivation or certainty.
- LOOK and SPOTLIGHT. The [next LOOK block](../design/stage-15/week14/LOOK_FLEX.md) compares direct nonlinear features with the extra reveal value. Hold out people, problems or both. Compare regenerated policies with fixed prefixes separately. Separate menu availability from resolution and later retention. Verify a lawful attention measure before the monotropy branch.
- DYAD and MEANING. Check feasible allocations against the observed deal and carry disagreement forward. Require a verified opportunity to return before persistence or editing analyses. A dialogue role cannot identify repeat negotiators.
- HARD14 and CHECK14. BST lacks the original paths. Independent fitting, source reconstructions and disclosure checks remain separate from the roster count. Protect them before extending secondary grids.

At the original five-slot capacity the requested threefold buffer would require up to 360 worker-hours. It is not met. Do not count missing sources, proposed comparisons or unused ceilings as ready hours. The [five temporal contrasts](../design/stage-15/week14/WINDOWS.md) have completed. All five original timing checks have finished. The [ten independent scaled and sham checks](../design/stage-15/week14/CHECK_SCALED.md) are complete. The nine LOOK comparisons have a combined planning estimate of 6,480 CPU-seconds. They cannot fill the remaining window at the observed rate. The [paired simulation controls](../design/stage-15/week14/RECOVERY_CONTROLS.md) share schedules and have separate limits. The ten original [offer-scaled and sham checks](../design/stage-15/week14/SCALED_CLOCKS.md) are complete. The [common diary comparison](../design/stage-15/week14/COMMON_FIELDS.md) and its independent check are complete. The comparison fits the source before loading the second diary and reports local calibration separately. See the [Saturday operating check](../../results/phase_2_4_stage_15/WEEK14/OPS_LOG.md#saturday-throughput-and-reserve) for the measured rates and the shortfall. Additional sources still require qualification. Sunday starts close at 14:00 UTC, drain at 15:30, seal at 16:15 and handoff at 17:00. Tuesday remains a reserve horizon only.
