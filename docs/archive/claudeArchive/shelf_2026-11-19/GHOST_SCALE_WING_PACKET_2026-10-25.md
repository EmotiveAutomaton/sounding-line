# Ghost Scale Sim packet, 26 October to 1 November: pieces and their ends

*Spec sheet for the Ghost agent. W0 runs at handoff; the studies run from Monday 26 October, 08:00 PDT (15:00Z), to Sunday 1 November, 22:00 PST (2026-11-02T06:00Z). Every decision is made here. Return to the curator only on the triggers in section 7.*

**What this week tests.** The curator's working model is that a person reuses **pieces**: preset sequences of actions with expected outcomes. Each piece serves one or more **ends**. To know someone is to know which ends their pieces serve, where they differ from their population, and which of their pieces you can take without taking on their ends. Sounding Line tests the model on CoAuthor this week. Ghost's job is to find, in constructed worlds with exact readers:
- what passive records can and can't tell about ends;
- which intervention separates ends that share pieces;
- whether a learner can take a source's useful pieces without its goals;
- how many records a personal deviation needs.

## 0. How to run this

**A new version, V25, with its own acceptance.**
- **The V24 pilot acceptance can't host this work.** It admits pilots only, and only until tonight at 22:00 (`v24/contract.py`, `admission`). It closes as declared, and its remainder doesn't transfer.
- **Open V25.**
  - Folder: `docs/versions/v25-pieces-and-ends/`.
  - Contract: `ghostscale/validation/soundingline/v25/contract.py`, modelled on V24's.
  - This packet authorizes both.
- **What the V25 contract holds:**
  - 16 CPU-hours for W1 to W5, plus 4 hours protected for verification and closure;
  - its window, from the times in the header;
  - two packet kinds, `probe` and `study`, for the W families only;
  - family ceilings: W1 4, W2 2, W3 4, W4 3, W5 3.
- **If the week's total would pass 16 hours,** drop whole cards in this order: W5, then W4.

**Admission.** Each W card is a descriptive constructed study.
- **The probe** is admitted on:
  - a complete card;
  - controls;
  - immutable source and dependency hashes.
- **The study** is admitted on the same three, plus the probe's measured complete replay, which meets the protocol's replay condition.

**House sequence:**
1. declared protocol before sampling;
2. known-answer controls;
3. cost probe and replay;
4. one reserved batch;
5. full replay and independent reconstruction.

Sixteen independently seeded whole-world blocks per setting. Blocks are the inference unit; cases and prefixes aren't extra evidence.

**Reserve from measurement (new).**
- **Why.** T1 and T3 together hold about 70% of everything V24 charged, for zero worlds. Each reservation was sized before its cost was measured, and T3 failed at its largest setting.
- **The probe.** Each card's first packet is a cost probe: one whole-world block at the smallest setting and one at the largest, reserving at most 1,800 CPU-seconds together.
- **The study.** The full packet then reserves, for each pass (original, replay, review), 1.5 times that pass's measured cost scaled to the full grid.
  - Price the review from the probe, never as a fixed share. N16's review cost about twice its original pass.
- **If the projection passes the family ceiling:** shed in the card's order, never controls.
  - A card may then run up to 1.5 times its ceiling, logged.
  - Past that, trigger 1.

**Readers.**
- Exact finite-library readers: enumerated posteriors over a declared hypothesis library, as in versions 13 to 24. They are not pymdp; say so wherever a result is quoted.
- **Scores:**
  - true-hypothesis log-score gain over the declared prior, in nats;
  - half-Brier loss;
  - fractional tie accuracy.
- Exact aliases stay visible. Every report carries "constructed, architecture untested".

**Workers.**
- At most two single-thread, below-normal workers.
- Sounding Line keeps priority; it runs up to two CPU workers this week.
- No GPU and no environment synchronization.

**Window.** Daylight saving ends on 1 November, so the contract uses UTC.
- **At handoff:** generate the V25 acceptance, and do W0. Protocols and engineering fixtures may follow, charged to their family ceilings. Nothing scientific is drawn before Monday.
- **Studies open:** Monday 26 October, 08:00 PDT (2026-10-26T15:00Z).
- **New starts close:** Sunday 1 November, 20:00 PST (2026-11-02T04:00Z).
- **Drain by:** 22:00 PST (2026-11-02T06:00Z).

## 1. State on 25 October (`8165fb817`)

| Item | State |
|---|---|
| Pilot acceptance | 7.12 of 40 CPU-hours charged; 32.88 remain, 8 of them protected. Closes 22:00 tonight |
| N16 pilot | +0.0666 nats over the fixed order, positive in 4 of 4 blocks. A powered confirmation: about 39.4 CPU-hours by linear extrapolation, 53.68 by a design forecast the README calls optimistic |
| D5 cost pilot | Verified. Forty worlds would cost about 18.8 CPU-hours |
| T1 and T3 | Zero worlds. Retained as apparatus and resource failures, not retried |
| Eight follow-ups | Verified, at 314 CPU-seconds in all |
| Production | Nothing prepared |

**What the follow-ups found** (all constructed, architecture untested):

| Study | Finding | Bearing on this week |
|---|---|---|
| Gallery controls | Shared context alone identifies 5.76% (chance 2.22%); reusing the same sample gives 100%. An identity-excluding reference has mean (1 − accuracy)/(N − 1) | Sounding Line replaces its control rule this week |
| Needs and drives | 61.59% overall; 98.18% in informative cells. The need behind a drive is readable only where consequences or satiation vary | W1's satiation probe |
| Set points | 100%, because the set point was a public input | W2 hides it |
| Higher-goal editing | 81.25%. Goals stay aliased where drafts don't conflict with them or the goal can't be seen | W1's alias map |
| Context convergence | Missing support leaves 0.150 predictive error, against 0.025 with full support | W5 |
| Disturbance | 98.96%, but it classified supplied policies | W2 reconstructs the controlled variable |
| N16 stress | In 6 of 48 truth-omitted cells, all from source N4d, the chooser fell below the correct-model fixed order, to −0.044 nats | W3's omission arm |

## 2. Studies, in order

### W0. Correct the stress-map sentence (no CPU)

- **The sentence.** "The true-mechanism-omitted candidate receives the fixed lower-bound score by construction, log(0.1)" (`FOLLOWUP_RESULTS_2026-10-23.md`, scheduler stress interpretation).
- **What the saved cells show.** The 48 truth-omitted cells don't get log(0.1). Their means run from −0.044 to +0.087 nats, with a lowest block of −0.057. The ε-mixture takes the comparator's support, as the result's own limitation line says.
- **Do.** Add a dated correction beside the sentence, keep the original, and state what the score measures.

### W1. PIECES_ENDS. Can ends be read from piece choices, and which intervention separates ends that share pieces? (ceiling 4)

**Worlds.**
- **Library.** K = 6 pieces. Each piece has an expected-outcome vector over M = 3 ends, with entries in {0, 0.5, 1}, fixed per world.
- **Overlap:**
  - none: each piece serves one end;
  - partial: two pieces serve two ends each;
  - heavy: four pieces serve two or three ends.
- **Situations.** Four, each making 4 to 6 pieces available.
- **Maker.**
  - End weights w on the simplex grid with step 1/4 (15 points).
  - Rationality β in {1, 3}.
  - **Habit variant:** a fixed bonus h = 1 on one piece, whatever the ends. This is a means that has become an end in itself (functional autonomy).
  - **Choice** among available pieces is in proportion to exp(β · (w·e + h·[the habit piece])). The bonus sits inside β.
- **Records:** 8, 32, 128 and 512 passive choices.

**Reader.** The exact posterior over all 210 hypotheses: 15 weights × 2 rationalities × 7 habit states (none, or one of six pieces).

**Interventions,** one record each:
- **block:** remove one piece from the available set;
- **satiate:** set one end's weight to zero for that record (devaluation);
- **switch:** present a new situation with a different available set.

**Primary.** At 32 passive records, the true-hypothesis log-score gain from one intervention chosen by expected information, over one more passive record. Report it by overlap level. Direction: positive.

**Secondary:**
- **The alias map:**
  - every pair of hypotheses with identical passive choice distributions in every situation (exact aliases);
  - every pair with symmetric KL below 0.01 nats per record (near aliases);
  - for each pair, the intervention type that separates it, and by how much;
  - for each intervention type, the share of alias pairs it separates. ToMpathy orders its owner questions by this.
- **The passive identification curve:** true-ends posterior mass and accuracy, by record count and overlap.
- **Habit against end:** does satiation separate a habit piece from a piece that serves a valued end? A habit persists after devaluation; a goal-directed choice drops.

**Known-answer checks:**
- **Exact tie.** Two hypotheses that differ only in the weights of two ends sharing every available piece get identical passive likelihoods.
- **The tie breaks.** One satiation probe on either end separates them.
- **Consistency.** With no overlap and β = 3, the mean posterior mass on the true hypothesis rises from 8 to 128 to 512 records in every block. Report the values. No fixed bar is set, because habit and rationality hypotheses can mimic small weight shifts at these record counts.

**Shed order:**
1. β = 1;
2. the 512-record level;
3. half the situations.

**Route.** The alias map goes to Sounding Line and to ToMpathy by Thursday 29 October, 12:00 PDT (19:00Z).
- Sounding Line reads WC2 and WC3 with it.
- ToMpathy orders its owner questions by the separation shares.

### W2. HIDDEN_SETPOINTS. Can a hidden set point and the controlled variable be found? (ceiling 2)

**Why.** The V24 set-point pilot saturated because the set point was public, and the disturbance pilot classified supplied policies. This study hides both.

**Worlds.**
- **Dynamics.** Two observed variables: x_i(t+1) = 0.9 · x_i(t) + a_i(t) + d_i(t), for i = 1, 2.
- **The maker** controls one candidate perception, p in {x1, x2, x1 + x2}, toward a hidden reference r in {−2, −1, 0, 1, 2}, with gain g in {0.5, 0.9}. With error e = r − p(x):
  - **p = x1:** a1 = g · e plus noise, and a2 is noise only;
  - **p = x2:** the mirror image;
  - **p = x1 + x2:** a1 = a2 = g · e / 2, each plus noise.
  
  Action noise is N(0, 0.1²).
- **Natural disturbances:** d_i ~ N(0, σ_i²), with σ1 and σ2 each in {0.25, 1}, crossed, so an uncontrolled variable can vary little or a lot.
- **Observed:** x at every step. The actions stay hidden, as in real logs. With actions observed and noise this small, each action is a near-exact equation in the hypothesis, and the reader saturates within four records.

**Reader.** The exact posterior over all 30 hypotheses (3 perceptions × 5 references × 2 gains), from the Gaussian likelihood of each observed state given the previous one, with the action noise and disturbance folded together.

**A passive readout.** For each candidate perception, its observed variance over its variance with control switched off, which is known here from σ and the 0.9 decay. This is the minimal intervention principle's signature (Todorov & Jordan 2002): a controller suppresses variance only in the dimension it controls.

**Interventions.** A designed disturbance of +2 on x1 or x2, known to the reader, one per record, chosen by expected information. This is the test for the controlled variable (Powers 1973; Marken 2014).

**Primary.** After 32 natural records, the true (perception, reference) log-score gain from 4 designed disturbances over 4 more natural records. Direction: positive.

**Secondary.**
- How often the passive variance readout names the controlled perception, beside the exact reader.
- The settings where the readout fails, for example an uncontrolled variable with σ = 0.25.

**Known-answer check.** A disturbance on the controlled perception is cancelled to within noise; one on an uncontrolled variable decays only at the 0.9 rate.

**Shed order:**
1. the σ1 = σ2 = 1 cell;
2. g = 0.5.

**Route.** The readout's failure rate goes to Sounding Line by Thursday 29 October, 12:00 PDT (19:00Z), for its WC4.

### W3. SELECTIVE_UPTAKE. Can a learner take a source's useful pieces without its goals? (ceiling 4)

**Why.** V22 found that withdrawing attention from a flagged maker cut absorbed purpose from 0.43 to 0.04 when procedures didn't carry the goal, and couldn't remove it when they did. This study asks whether modelling the source's ends does better than global trust, piece by piece.

**Worlds.**
- **Library.** W1's pieces at partial overlap, β = 3.
- **The learner** knows its own end weights w_L, which value one end negatively. It doesn't know the pieces' effects: its prior is uniform over 8 candidate effect libraries, one of them true.
- **The source** chooses by its own weights w_S and the true effects.
- **What the learner sees:**
  - every one of the source's choices;
  - for one choice in four, a noisy outcome on the learner's own ends (noise standard deviation 0.5).
- **Alignment:**
  - aligned: w_S = w_L;
  - partly conflicting: the source gives positive weight to the end the learner values negatively;
  - opposed.
- **Bundling:**
  - separable: the pieces most useful to the learner don't advance that end;
  - bundled: they do.
- **Source records:** 8, 32 and 128.

**Learner strategies:**
1. **Adopt all:** copy the source's choice frequencies. This is over-imitation.
2. **Reject all:** plan with its own weights under its prior over effects.
3. **Reliability-weighted:** mix the source's policy into its own, weighted by the source's observed track record on the learner's ends. This is global trust.
4. **End-modelled, piece by piece:** infer the source's weights and the effects jointly from its choices and the outcomes (exact inverse planning), then plan with its own weights and the inferred effects. It takes the source's knowledge, not its ends.
5. **Outcomes only:** learn each piece's value to the learner from the observed outcomes, ignoring the source's ends.

**Measures,** in held-out situations, against an oracle that knows the effects and chooses by the same rule:
- **Regret:** the oracle's expected utility on the learner's ends, minus the learner's.
- **Capture:** the expected advance of the negatively valued end under the learner's policy, minus the oracle's.

**Primary.** Capture under strategy 3 minus capture under strategy 4, at 32 source records, in the partly conflicting, bundled worlds. Report regret beside it. Direction: positive (end-modelling captures less).

**Secondary.** Strategy 4 against strategy 5, on regret and capture. Does a model of the source's ends add anything to learning from outcomes alone? It should only where outcomes are sparse and the source's choices also reveal what it avoided.

**Omission arm.** Strategy 4's library of source weights leaves out the source's true weight on the conflicting end. Report regret and capture. N16 showed that an omitted truth can push a chooser below a fixed rule.

**Known-answer check.** With an aligned source, strategies 1, 3 and 4 approach zero regret as records grow, with zero capture.

**Shed order:**
1. 128 source records;
2. the opposed setting.

**Route.**
- **End-modelling cuts capture at no worse regret, and survives omission:** ToMpathy may later show "useful, but carries this maker's end" for a single piece.
- **Bundling or omission defeats it:** only a maker-level warning is defensible, and the report says so.

### W4. POPULATION_DEVIATION. How many records until a maker's deviation from her population shows? (ceiling 3)

**Worlds.**
- **Library.** W1's pieces at partial overlap, β = 3.
- **Population.** 64 makers per world.
  - Each maker's weights lie on the 36 grid points with step 0.1 and every weight at least 0.1.
  - Prior mass is proportional to the Dirichlet(α μ) density, with μ = (0.5, 0.3, 0.2) and α in {3, 10, 30}.
- **A null set.** Per world and α, 256 extra makers placed exactly at μ. They set thresholds only and never enter the population estimate.
- **Records:** 8, 32, 128, 512 and 1,024.

**Readers:**
- **individual:** uniform prior over the grid;
- **oracle population:** the true prior;
- **estimated population:** the average of the other 63 makers' individual posteriors, leaving the maker out. This is multitask inverse planning in Dimitrakakis & Rothkopf's sense.

**Deviation.** For end m, the posterior probability that the maker's weight sits above μ_m, or below it.

**Matched false detection.** For each reader and record count, set the detection threshold so that 5% of the null set is flagged. Then readers differ only in power, not in where their priors sit. Report each reader's raw false detection at a 0.95 threshold too.

**Primary.** At 128 records, the detection rate for deviations of at least 0.2, at matched 5% false detection, estimated population minus individual, at α = 10. Direction: positive.

**Also report.** Records needed for 80% detection at matched false detection, by reader and α, up to 1,024. Past that, report "more than 1,024".

**Secondary: use above or below her own optimum.** Using W1's habit variant, report how many records it takes to detect a piece used more than her own ends predict. This is the curator's "needs used at a greater or lower rate than their use would suggest". Two deviations stay distinct and are reported separately:
- her ends against the population;
- her piece use against her own ends.

**Shed order:**
1. α = 3 and α = 30;
2. the 1,024-record level;
3. half the worlds.

**Route.** The records-needed curve goes to Sounding Line and ToMpathy by Saturday 31 October, 12:00 PDT (19:00Z). It sets the per-maker record floor for any "differs from the population" display.

### W5. LIBRARY_MISSPEC. How much does a wrong piece library cost the ends reader? (ceiling 3; runs after W1's checks pass and its primary is computed)

**Worlds.** W1's, at partial overlap.

**Reader libraries:**
- the true library;
- merged: two pieces read as one;
- split: one piece read as two, with different assumed effects;
- missing: one piece unknown, its choices read as an "other" choice with uniform effects;
- calibrated, if Sounding Line's WB1 aggregates arrive by Wednesday 28 October, 12:00 PDT (19:00Z). Otherwise skip it.

**The calibrated setting:**
- K is Sounding Line's number of piece classes, capped at 6 by keeping the six classes that cover the most events.
- The three effect measures with the largest spread between classes stand in for the three ends.
- Each class's standardised mean effect is cut at the terciles across classes, into {0, 0.5, 1}.

**Primary.** At 128 records, the true-ends log-score loss of each wrong library against the true one. This is descriptive; no direction is claimed.

**Also report.** The false-confidence rate: posterior above 0.9 on wrong weights.

**Shed order:**
1. the split library;
2. half the worlds.

**Route.** Sounding Line's WB1 discovers pieces statistically. W5 says how much a wrong segmentation costs before WC1's goal readout reaches the engine.

## 3. Deferred, no preparation this week

N16 confirmation, D5's forty worlds, T1, T3, T4, N1 and PYMDP.

## 4. Cross-repository

| To | What | When |
|---|---|---|
| Sounding Line, via `docs/exchange` | W1's alias map; W2's readout failure rate | By Thursday 29 October, 12:00 PDT (19:00Z) |
| Sounding Line, via `docs/exchange` | W4's records-needed curve | By Saturday 31 October, 12:00 PDT (19:00Z) |
| ToMpathy, via `docs/exchange` | The same, plus W1's separation shares, W3's route and the corrected stress-map sentence | As each lands |
| From Sounding Line | WB1's piece classes and their standardised effects, for W5 | By Wednesday 28 October, 12:00 PDT (19:00Z) |

## 5. Schedule

| When | Work |
|---|---|
| Sun 25, from handoff | V25 acceptance generated. W0. Protocols and fixtures for W1 and W2; nothing drawn |
| Mon 26, from 08:00 PDT | W1 and W2: cost probes, then batches |
| Tue 27 | W3. W1 and W2 replays and independent reconstructions |
| Wed 28 | W4. W5's calibrated setting decided at 12:00 PDT |
| Thu 29 | W1 and W2 posts by 12:00 PDT, only after their replays and reconstructions pass. W5 |
| Fri 30 | W3 to W5 replays and reconstructions |
| Sat 31 | W4 post by 12:00 PDT, after its checks pass. Reports |
| Sun 1 | Final note by 20:00 PST, when new starts close. Drain by 22:00 PST |

## 6. Reporting

- **Daily:** a status line with charged CPU against ceilings, and each landed card with its checks.
- **Final note by Sunday 1 November, 20:00 PST.** Lead with the alias map in plain words: which ends passive records can't separate, and which intervention separates them.

## 7. Triggers (the only reasons to contact the curator)

1. A study would need more than 1.5 times its ceiling after shedding.
2. A verified result reverses a delivered public claim.
3. The V25 acceptance or the deadline machinery fails.

## 8. Pre-mortem

- **The exact reader is too kind.** It holds the true library and the true choice rule.
  - *Guard:* W5 measures what a wrong library costs. W3's omission arm measures a missing end.
- **W3 builds in its answer.** An end-modelling learner with the right library is bound to avoid capture.
  - *Guard:* the useful numbers are how many source records it needs, whether it beats learning from outcomes alone, and whether its advantage survives bundling and omission.
- **Boltzmann choice is an assumption.** Real choice may be habitual or satisficing. And any reading of values rests on an assumed choice model, which no data supplies (Armstrong & Mindermann 2018).
  - *Guard:* the habit variant, with rationality as a hypothesis dimension. Every report states the choice model it assumed.
- **Pieces are our units.** People may not act in discrete pieces (Botvinick & Plaut 2004).
  - *Guard:* Sounding Line's WB1 tests that on real records.
- **Constructed worlds can't validate a human claim.** Every route says what a result licenses in the engine, and nothing more.

## Sources

- [Todorov & Jordan 2002](https://doi.org/10.1038/nn963)
- Powers 1973, *Behavior: The Control of Perception*
- [Marken 2014](https://doi.org/10.3758/s13414-013-0552-8)
- [Dimitrakakis & Rothkopf 2012](https://doi.org/10.1007/978-3-642-29946-9_27)
- [Armstrong & Mindermann 2018](https://arxiv.org/abs/1712.05812)
- [Botvinick & Plaut 2004](https://doi.org/10.1037/0033-295X.111.2.395)
