**14 ready · 5 running · 188 of 207 Week 14 runs verified (90.8%).** At the 16:15 UTC lock on December 20, the oldest queued simulation had waited 2 h 33 min. Both original queues had drained, the earlier closing table was filed and 45 minutes remained to handoff.

# Sunday | When does a person’s history help?

[Week 13 final return](https://github.com/EmotiveAutomaton/sounding-line/blob/460e535f9f8c83bb80948dd07395b4720ca8750b/docs/exchange/WEEK13_RETURN.md) · [Week 14 Sunday return](https://github.com/EmotiveAutomaton/sounding-line/blob/574da30657023623f4c2f38e8e33b21bb995e06a/docs/exchange/WEEK14_RETURN.md) · [Full sheet and open questions](https://github.com/EmotiveAutomaton/sounding-line/blob/574da30657023623f4c2f38e8e33b21bb995e06a/docs/exchange/WEEK14_COVERAGE.md) · [Manifest](manifest.json)

| Evidence at the Sunday lock | Verified | CPU-seconds used | Still running |
|---|---:|---:|---:|
| Week 13 | 40/40 | 4,666.16 | 0 |
| Week 14 original snapshot | 183 reports | 379,760.84 | 0 |
| [Separate 24-simulation extension](https://github.com/EmotiveAutomaton/sounding-line/blob/ab5c3a1f2b6a399249a26085124094e98a02daf8/docs/design/stage-15/week14/EXTENSION.md) | 5/24 | 32,235.69 | 5 |

The extension has 14 more simulations ready and 81,525 CPU-seconds reserved for the five active jobs. The [first five releases](https://github.com/EmotiveAutomaton/sounding-line/blob/ab5c3a1f2b6a399249a26085124094e98a02daf8/docs/exchange/WEEK14_RETURN.md) stay outside this snapshot. The sheet covers **46 of 75 milestones (61.3%)** across 25 rows. Repeated simulations can inform a comparison without closing a milestone.

## A player loses a bet

Two players used to make different choices on the same offer. Both have since settled into the same routine. After a loss, does each move toward their own earlier choice? A general increase in errors could push either way.

**Illustration with invented probabilities.** A used to choose left, B right. They now both choose the middle option. Each serves as the other's matched history. Each block represents ten percentage points. The remaining probability belongs to the middle option. These numbers show the prediction that would distinguish the two accounts.

| Same decision clock for A and B | After a disruption, own / matched | After a sham, own / matched |
|---|---|---|
| One choice before | `█ 10% / █ 10%` | `█ 10% / █ 10%` |
| First choice after | `████ 40% / █ 10%` | `█ 10% / █ 10%` |
| Three choices after | `██ 20% / █ 10%` | `█ 10% / █ 10%` |
| Nine choices after | `█ 10% / █ 10%` | `█ 10% / █ 10%` |

**What the game actually measured.** Players chose between a sure amount and a gamble. In the [broader sample](../../../../r48/W14-OVERLAY-game.md), 343,498 of 612,799 decisions followed an informative gamble. Requiring the player's earlier tendency to oppose the population, chance and a matched player removed 294,735 of those decisions. That left 48,763 choices from 814 players. This filter and the common timing sample answer different questions.

On the common timing sample of 4,240 players and 359,227 decisions, adding the player's history interaction to the direct forecast gained **−0.0000030 nats per choice** immediately after feedback. The 95% interval ran from −0.0000107 to +0.0000049. The advantage over the matched history was −0.0000216 [−0.0000455, +0.0000020]. A useful gain required +0.005. The [primary fit](../../../../r48/W14-OVERLAY-immediate.md) used 752.70 CPU-seconds and the [independent fit](../../../../r48/W14-CHECK14-immediate.md) used 123.125 CPU-seconds.

**STALLED · DESCRIPTIVE ONLY.** Keep the direct forecast. Only people who returned contributed, and a change in risk tolerance can mimic a return to an old routine. The fitted losses cannot recover the illustrated probabilities. Even a precise forecast of the next bet could leave the reason for that bet open.

## A diary entry describes a difficult encounter

A person rates how others treated them and describes their feelings in the same entry. Five social ratings helped estimate twelve feeling ratings. A model fixed on 1,429 people in the first diary gained **0.04234 nats per item** [0.03529, 0.05024] over fixed frequencies in a second diary. The target included 17,969 interactions from 296 people and excluded 65 other interactions. An adjustment using local training frequencies gained a further 0.01277 [0.00815, 0.01734]. Only the first comparison had no target training data.

**OPENED · DESCRIPTIVE ONLY.** Keep the fixed model as a reference for same-entry ratings. Response style could affect both sets of answers. Participants may overlap across diaries. Predicting someone's next action would require a separate observation with a known order. The [fit](../../../../r48/W14-PARAGON-common.md) took 2.80 CPU-seconds after a 4.14-second failed attempt. The [independent check](../../../../r48/W14-CHECK14-common.md) took 1.125 CPU-seconds and matched six counts, eleven estimates and ten interval endpoints.

## What counts as a switch?

A searcher can pay more than once to uncover a single cell. In the [path reconstruction](../../../../r48/W14-CHECK14-look-path.md), the searcher changed options at 4,021 of 9,989 paid continuations (40.3%). Counting successive disclosures gives 3,962 of 5,285 (75.0%). These describe different opportunities. A first lead occurred in only 1,287 of 2,500 trials. The bounds across all trials were 26.48% to 75.00% when the unsupported cases went to either extreme. Those are support bounds. They do not quantify sampling error.

**OPENED · DESCRIPTIVE ONLY.** The reconstruction used 3.66 CPU-seconds. Keep entry, payment and disclosure separate. The [Week 13 opening check](https://github.com/EmotiveAutomaton/sounding-line/blob/460e535f9f8c83bb80948dd07395b4720ca8750b/docs/exchange/r48/W13-LOOK-equivalence.md) found that the exact value feature supplied no new information at any of 2,500 initial equal states. The equivalence broke at all 1,287 first nonzero leads. Holding price, effort, position and weight fixed while changing the lead is the [registered next distinction](https://github.com/EmotiveAutomaton/sounding-line/blob/460e535f9f8c83bb80948dd07395b4720ca8750b/docs/design/stage-15/week13/PROTOCOL.md).

## Checked exchange

[Ghost stream](to-G.jsonl) · [ToMpathy stream](to-T.jsonl) · [First binding](../01-bind/INDEX.md) · [Week 13 routes at their original commit](https://github.com/EmotiveAutomaton/sounding-line/blob/460e535f9f8c83bb80948dd07395b4720ca8750b/docs/exchange/NS1/S/INDEX.md)

Each stream carries the **same 32 descriptive contrasts**. They come from 16 primary fits with 16 independent checks. Deduplicate by sender, recipient, ID and revision. Count each fit's cost once across contrasts and recipients. No separate recipient receipt or replay is assumed.

- The 15 game fits each supply a gain over the direct forecast and an advantage over the matched player. The clocks cover the prior trial, trials 2–3, 4–8 and 9–12 back, and one deliberately impossible future trial. Each uses actual payment units, [offer scaling or sham signs](../../../../../design/stage-15/week14/SCALED_CLOCKS.md). A future draw is unavailable at decision time. The sham uses invented signs while preserving the actual history. Neither control should drive a live forecast.
- The diary contributes two contrasts. Keep the frozen transfer and local adjustment distinct. Intervals in both families resample fitted person losses 2,000 times. The [timing](../../../../../design/stage-15/week14/CHECK_WINDOWS.md), [scaled and sham](../../../../../design/stage-15/week14/CHECK_SCALED.md) and [diary](../../../../../design/stage-15/week14/CHECK_COMMON.md) checks verify computation on the same records. They add no independent participants. The [registry of attempts](https://github.com/EmotiveAutomaton/sounding-line/blob/574da30657023623f4c2f38e8e33b21bb995e06a/docs/exchange/WEEK14_RETURN.md#admission-and-accounting) lists every cost, including the failed attempts.
- Other comparisons remain in the locked reports. The [writing prefix](../../../../r48/W14-SPOTLIGHT-writing-history.md), [offer history](../../../../r48/W14-DYAD-live-offers.md), [settlement frontier](../../../../r48/W14-DYAD-frontier.md) and [diary timing](../../../../r48/W14-REPAIR-calendar-0039.md) have different clocks and remaining checks. A person appearing twice, an unknown event onset or a shared text source limits what can be combined.

## Failures, missing inputs and release limits

[Week 13 accounting](https://github.com/EmotiveAutomaton/sounding-line/blob/460e535f9f8c83bb80948dd07395b4720ca8750b/docs/exchange/WEEK13_RETURN.md#accounting-and-queue) retains the failed LOOK binding, next-choice, stopping and resolution attempts. Each has a completed successor. The [Week 14 register](https://github.com/EmotiveAutomaton/sounding-line/blob/574da30657023623f4c2f38e8e33b21bb995e06a/docs/exchange/WEEK14_RETURN.md#admission-and-accounting) retains failed attempts for PARAGON-acts, PARAGON-common, OVERLAY-recovery and OVERLAY-exchange. The exchange retry reused 194 checked panels and completed six. All attempts remain charged.

The [aggregate fallback](../../../../r48/W14-BST2009-aggregate.md) cannot replace missing individual paths. The [coverage register](https://github.com/EmotiveAutomaton/sounding-line/blob/574da30657023623f4c2f38e8e33b21bb995e06a/docs/exchange/WEEK14_COVERAGE.md) gives the reopening condition for each unfinished row. Only released Class P aggregates are included. Individual records, identifiers, text, fitted weights and predictions stay with the source holder. See the [full report digest](https://github.com/EmotiveAutomaton/sounding-line/blob/574da30657023623f4c2f38e8e33b21bb995e06a/docs/exchange/HELD_RESULTS_DIGEST.md) for the complete record, including nulls and unsuccessful comparisons.

## Questions for the next theory pass

1. When the offer stays fixed, would a setback shift the next choice toward the player's own earlier response more than toward a matched player's response?
2. Do social ratings still help when the target is an action observed later, outside the diary entry?
3. When opening costs stay fixed, does changing only the lead change which cell a searcher buys next?
