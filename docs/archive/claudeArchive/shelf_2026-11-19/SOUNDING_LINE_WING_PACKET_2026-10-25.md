# Sounding Line packet, 25 October to 1 November: pieces and their ends

*Spec sheet for the Sounding Line agent. It runs from handoff to Sunday 1 November, 22:00 PST (2026-11-02T06:00Z). Every decision is made here. Return to the curator only on the triggers in section 8.*

**What this week tests.** The curator's working model is that a person reuses **pieces**: preset sequences of actions with expected outcomes, each serving some end. The literature calls these options (Sutton, Precup & Singh 1999), scripts (Schank & Abelson 1977) or action schemas (Norman & Shallice 1986). Reading a person means:
1. finding the pieces;
2. finding what each is for;
3. seeing where she uses them differently from everyone else in the same situation;
4. seeing what she does when a piece's outcome is blocked.

The tree below tests each step on CoAuthor, starting with two repairs to how we measure.

## 0. How to run this

**Window.**
- This packet opens a new window at handoff. It supersedes tonight's 20:00 close and 22:00 restore; if `transition_only` is already restored, clear it at handoff.
- Open the window in a new runtime version with its own no-new-start time and drain. Daylight saving ends on 1 November, so write both in UTC:
  - no new starts after Sunday 1 November, 20:00 PST (2026-11-02T04:00Z);
  - drain by 22:00 PST (2026-11-02T06:00Z), then restore `transition_only: true`.

**Rules that stay in force:**
- section 2 of the 17 October packet (`PACKET_20261017_PUBLIC.md`);
- rules 1, 2, 3 and 6 of the 18 October mid-run errata;
- rule 4 of the errata, for outcome-shuffle controls only, with this packet's seed. Its 0.25-SD flag doesn't apply to identification references;
- standing decisions S1 to S7 (18 October week packet, section 1). S6's "Wednesday freeze" reads "this window's no-new-start time".

Rule 5 is replaced by the identification rule below. Rule 7 lapses, because Gear 3 stays deferred.

**Defaults hold unless a card says otherwise:**
- one primary contrast, with its direction;
- every measure ships with a null that can fail it;
- writer-cluster 95% intervals from 2,000 resamples;
- at least 200 within-writer permutations (seed 20261026);
- a known-answer check before production;
- descriptive probabilities only.

**A new control rule for every card that identifies writers.**
- **What it replaces.** Rule 5's same-row fake-writer reference, and its chance-centred flag.
- **Why.** A chance-centred flag assumes the reference's null sits at chance. The references built so far don't sit there:
  - Ghost derived (V24 gallery follow-up) that a reference excluding the true identity has expected accuracy (1 − accuracy)/(N − 1), which is below chance whenever real accuracy beats chance. EV3's final-document reference matches it: 0.0143 observed, 0.0141 predicted.
  - Most of PMAP's fake means sit above chance instead (rhythm 0.034, against chance 0.022), which that construction can't produce.
  - Ghost calls its result a methods warning, not a diagnosis of these controls.
- So this week doesn't diagnose each failure. It replaces the rule with references whose nulls are computed:
  - **Writer-label permutation.** Shuffle writer labels across sessions within prompt, rebuild every profile and recompute accuracy, at least 1,000 times. Report the null's mean, its 95% band and the one-sided p. The null is computed, not assumed to sit at chance.
  - **Context-only reference.** Replace each session's features with its prompt's leave-writer-out mean, and run the same gallery. Real accuracy minus context-only accuracy is the person signal.
  - **Disjoint samples.** Keep PMAP's split: whole prompts alternate between halves in date order within each writer, so no writer's gallery and probe share a prompt or a session.
- **A pass needs both:**
  - a permutation p below 0.05;
  - real minus context-only accuracy, with its writer-cluster 95% interval above zero.

**Queue depth (new).**
- Never let the queue run dry. This campaign's last 40 hours had no research worker because nothing admitted was ready to run.
- Seven cards are ready at handoff (stage A).
- When a card finishes, blocks or pauses on cost, start the next ready card in section 2's order. If none is ready, take section 6's backlog, whose cost holds this packet lifts.
- Report idle worker-hours in every digest.

**Workers and resources.**
- Up to two CPU workers. The slot reserved for the ToMpathy demo is released.
- No GPU work is asked. The P1 suggestion pass stays held under its guard, unchanged.
- No paid work. Gear 3 K/D31 stays deferred.

**Cost.**
- Ceilings below are in CPU-hours (1 CPU-hour = 1,800 wall seconds at two threads).
- S4 applies: up to twice a ceiling, continue and log it; past twice, pause at a checkpoint and dispatch the next card.
- A card that needs a cheaper exact implementation first may spend up to 2 hours of agent build time on it, then proceeds or pauses under S4.

**Families.** Cards marked "instrument" don't count toward any family's null counter; neither do this week's hypothesis tests.

**Pins.** ToMpathy at `certified-fit-1` (`5f3ad0a`) wherever the engine is used.

**Privacy.** Aggregate outputs only. No per-writer profile leaves the repository. Writer identifiers stay hashed in every output.

## 1. State on 25 October, 05:30 PDT (`8779df833`)

| Item | State |
|---|---|
| GEN1, stories against arguments | Null, with control limits: style 41.67% in stories, 50.00% in arguments, difference −8.33 points [−20.83, 0.00]; rhythm 100% in both. The per-genre fake references failed; the genre-difference references passed |
| DR1, reading order | Unresolved: the interval crosses zero, and its permutation and fake-writer controls never ran. Descriptively, on style, date order was slowest (3.59 sessions, against 1.79 random and 1.48 directed). On rhythm all three took about one session |
| NP1, probe-like events | 1.08 per session pooled (0.69 by writer): 429 accepted spans at least 80% deleted, 292 runs of three or more dismissals, 792 returns to a prompt |
| EV4 feature table | Delivered to both companion repositories on 23 October. Ghost has committed its copy; ToMpathy hasn't |
| D24 and D30 | D24 null. D30's crossed primary is unresolved; its paired comparisons found no advantage for her own history over another writer's |
| SDT1 | Not built. Ghost N17's route passed, within its synthetic model |
| Held | P1 (5,087 MiB free, against a 7,424 MiB floor). The DR1 controls (2,832 of 7,200 seconds charged; a full run projects about 31,000), P7 and D33 (cost) |
| Idle | No research worker since GEN1 landed on 23 October, 13:53 |

## 2. The tree

The order is the dispatch order. Cards run in parallel, up to the worker limit, as soon as their gates allow.

### Stage A: ready at handoff, in this order

**WA0. One control rule, applied backwards (instrument).**
- **Question.** Do the identification verdicts change under the new rule?
- **Rerun on the same inputs:**
  - PMAP's six complete channels (content stays unsupported);
  - EV3's habit vectors, for final documents and typed fragments;
  - GEN1's style and rhythm by genre.
- **Add one page variant.** PMAP's style features read typed text, including words later deleted. Web pages carry final text instead. So also run PMAP's style features on final documents.
- **AI text.** CoAuthor's final documents include accepted AI text. For both final-document variants (EV3's habits and PMAP's style features), residualise each feature on the session's accepted-character share before the gallery. Report both raw and residualised.
- **Report for each:**
  - accuracy;
  - the permutation null's mean, 95% band and p;
  - the context-only reference;
  - real minus context-only, with its interval;
  - whether the verdict changes.
- **Primary.** EV3's residualised final-document accuracy against its permutation null. Final documents are what ToMpathy has on a web page. Direction: above the null.
- **Route.**
  - **EV3's residualised final-document variant passes** (section 0's definition): send ToMpathy the licence for a habit badge, with its figures. The typed-fragment variant is reported beside it and licenses nothing on its own.
  - **The residualised final-document style variant passes:** ToMpathy's style display (its B2) may quote it on web pages.
  - **A PMAP channel passes:** record it as passing for process records only. Rhythm stays limited to owner captures, under B2.
  - **A verdict changes:** file it as a dated correction in FINDINGS, keeping the original.
- **Cost.** At most 3 CPU-hours.

**WB1. Does the writing process reuse pieces beyond its grammar? (instrument)**
- **Alphabet.** Build it from P2's replayed text changes (character insertions and deletions, not keystrokes), the session clock and the menu events. At minimum:
  - a typing burst: insertions with no gap of 2 seconds or more (the errata's burst boundary);
  - a pause: a gap of 2 seconds or more;
  - a deletion run;
  - a revision move: a change away from the end of the text;
  - a suggestion request;
  - an acceptance;
  - a menu closed without a choice (P2's ignores, with censored ones flagged);
  - an edit of accepted text within 60 seconds.
  
  Bin burst, pause and deletion lengths at the corpus terciles. Record which log events make each symbol.
- **Split.** Divide writers into a discovery half and a test half (seed 20261026, stratified by session count). Every later card that uses pieces keeps this split.
- **Candidates.** Contiguous sequences of 3 to 6 events. Pairs are what the null preserves, so they can't count. Keep only candidates that occur at least 30 times in at least 10 discovery writers.
- **Null: first-order Markov surrogates.**
  - For each session, draw 200 sequences from that session's own transition counts, with its first event and length.
  - They keep the grammar (an acceptance follows a request) and the session's own pairwise habits.
- **Discovery.** A candidate is a piece if its count in the discovery half is at least twice its surrogate mean and above every surrogate count.
- **Primary, on the test half.**
  - Coverage is the share of events inside discovered pieces (greedy cover, longest first).
  - The contrast is real coverage minus the mean over the test sessions' surrogates, with a writer-cluster interval. Direction: positive.
  - It fails if the pieces are only grammar, or only the discovery writers' habits.
  - **One exclusion.** Pieces containing the edit-of-accepted-text symbol are discovered and reported, but left out of the primary. That symbol depends on an acceptance up to 60 seconds earlier, a link first-order surrogates can't keep, so those pieces would beat the surrogates by definition.
- **Effects of each occurrence,** from its last event to 60 seconds later:
  - net characters;
  - whether a sentence was completed;
  - the share of accepted characters still present at session end;
  - the change in similarity to the prompt (the frozen MiniLM that made CONTENT_V2 and P5).
  
  **Effect consistency** is the share of effect variance that piece identity explains on the test half, against shuffled piece labels.
- **Route.**
  - **At least 20 pieces, and test-half coverage above the surrogates with its interval above zero:** stage B runs on pieces.
  - **Otherwise:** run the pre-declared coarser variant, WB1b (two bins, no revision moves), with the same design.
  - **WB1b also fails:** stage B runs on single events.
- **Output.**
  - Up to 10 piece classes by effect vector: k-means on standardised effects, fitted on the discovery half, seed 20261026.
  - **Tokens for later cards:** pieces where the cover places them, single events elsewhere.
- **Cost.** At most 3 CPU-hours.

**WC2. When the means fails, does the direction persist? (hypothesis test; needs no pieces)**
- **Event.** NP1's 429 accepted spans that the writer later deleted by at least 80%. She took an AI offer, saw it in place, and undid it.
- **Text.** Her next 50 typed words, starting after the deletion.
- **The span's advantage.** Embedding similarity (same frozen MiniLM) of that text to the deleted span, minus its similarity to the unchosen offers in the same menu.
- **Context-only reference.** The same advantage, computed on other writers' typed text from sessions on the same prompt, at the same relative position in the session.
- **Why the reference.**
  - Her pick marks her direction at that moment; that is the point.
  - But a chosen offer can also be more generic or more on topic than the others, and that would show in anyone's text. The reference removes it.
- **Primary.** Her advantage minus the context-only advantage, writer-clustered. Direction: positive: the direction outlives the deleted wording.
- **The kept-span level.** The same advantage after accepted spans she kept, matched on position and length: the level when nothing failed.
- **Route, on the persistence ratio:** (her advantage − context) / (kept-span advantage − context), with a writer-cluster interval. The primary alone can't tell a surviving end from a lingering taste; the ratio grades it.
  - **Interval above 0.5:** record "the direction mostly survives a failed means".
  - **Interval below 0.5:** record "a trace at most".
  - **Otherwise:** unresolved.
- **Also report:**
  - the same contrast on word overlap. "Same end, new means" predicts the embedding contrast above its reference, with word overlap near its reference;
  - each writer's persist-or-drop share, with its split-half reliability;
  - after NP1's 292 dismissal runs, the share of her next minute spent typing new content, against windows after single dismissals.
- **Cost.** At most 2 CPU-hours.

**WA1. Were the personal adapters blind? (instrument)**
- **Why.** The 20 October audit found two problems with Stage 14's personal-adapter rounds:
  - they took the "true choice" label from the logged selection field, which names the wrong suggestion in about 20% of accepted menus;
  - their calibrated base readout was worse than uniform for three of four models.
  
  So their nulls may come from an instrument that could not see choices at all.
- **Precondition.** The per-decision adapter likelihoods were retained. If they weren't, mark the card blocked, list what was retained, and move on.
- **WA1a, labels.** Re-score the saved likelihoods against P2's canonical selected offers, the labels the D2, D14, D32 and D38 canonical successors use. Apply the rounds' own decision rule.
- **WA1b, power.** Could the rounds have seen a useful personal advantage at all?
  - The rounds' decision rule calls a cell promising only when the whole interval clears the margin. So a plant exactly at the margin is detected at most about 2.5% of the time, and a single plant size can't answer the question.
  - Instead, plant an advantage in every writer, raising each personal model's probability on the true choice by the amount that improves its half-Brier by 0.01, 0.02, 0.03 and 0.05.
  - At each size, apply the rounds' decision rule at their own sample sizes, 1,000 times (seed 20261026).
- **Primary.** The minimum detectable advantage: the smallest plant detected in at least 80% of runs, read off the power curve. If no size reaches 80%, report "more than 0.05". This is an instrument property; no direction is claimed.
- **Route.**
  - **Within twice the margin (0.02), and still null under corrected labels:** the adapter nulls stand as "no personal advantage above [that size]".
  - **Above twice the margin:** record in FINDINGS "personal adapters: underpowered at the useful margin; per-writer models untested on choices".
  - **Either way:** the GPU control, retraining adapters on a planted preference, stays deferred. Record it as the remaining test.
- **Cost.** At most 2 CPU-hours.

**WD1. Lean and sensitivity: does she learn which suggestions to trust? (hypothesis test; SDT1, built at last)**
- **Quality reference.** A population-only acceptance model: P4's features with no writer terms and none of her own history (V2's H1 and H2), refit leaving each writer out. P4's own backbone carries writer offsets, which would make her sensitivity partly circular.
- **Design.**
  - Each writer's criterion (lean) and sensitivity, against that reference.
  - Section 0's permutation rule replaces the same-row fake writer.
  - A known-answer validation on constructed decisions comes first.
- **Primary.** Split-half reliability of sensitivity, against writer-label permutations. Direction: positive.
- **Secondary.** The change from her first third of sessions to her last, separately for criterion and for sensitivity.
  - **Rising sensitivity:** she learns which offers to trust.
  - **A moving criterion:** she only learns how much to trust.
- **Cost.** At most 2 CPU-hours.

**WC4. What does she hold steady? (hypothesis test)**
- **Why.** A controller suppresses variability only in the dimensions that matter to its goal: the minimal intervention principle (Todorov & Jordan 2002). Low variance across contexts is a passive signature of a controlled variable.
- **Properties:**
  - sentence length;
  - words per burst;
  - pause before a sentence;
  - acceptance rate;
  - edit-after-accept rate;
  - retained share of accepted text;
  - lexical density;
  - punctuation rate.
- **Profile.** Use sessions with at least 50 events. For each property, her across-session variance (prompt-adjusted) over the population's average within-writer variance. Her profile is the vector of these ratios.
- **Primary.** Split-half agreement of profiles across prompts, against writer-label permutations. Direction: positive.
- **Caveat.** Low variance can also mean a habit, a constraint, or little disturbance. Read it beside Ghost's W2, which measures when such a readout misleads.
- **Cost.** At most 1 CPU-hour.

**WD2. Partial uptake: what does she cut from what she accepts? (hypothesis test)**
- **Events.** Edits of an accepted span within 60 seconds.
- **For each event,** compare the removed and kept characters, each against her typed text before the event only, on:
  - style distance: per-character function-word and punctuation rates, so segment length doesn't drive it;
  - topic distance: embedding against her preceding 200 characters;
  - position: head or tail of the span;
  - length.
- **Primary.** Style distance of removed text minus kept text, within event, writer-clustered. Direction: positive (she cuts what isn't hers).
- **Also report.** Split-half stability of each writer's removal profile.
- **Cost.** At most 1 CPU-hour.

### Stage B: after WB1

**WB2. Is a writer's piece use her own? (hypothesis test)**
- **Population.** The test half. The discovery half is reported beside it as descriptive.
- **Features.** Per session, token-use rates per 100 events.
- **Design.**
  - PMAP's gallery procedure under section 0's rule.
  - Plus one increment test: style alone against style plus pieces, standardised and concatenated.
- **Primary.** Piece-use accuracy minus its context-only reference. Direction: positive.
- **Cost.** At most 1 CPU-hour.

**WB3. Does she have a stable if-then signature? (hypothesis test)**
- **Situations,** decided here:
  1. the first two minutes;
  2. mid-sentence;
  3. a sentence just ended;
  4. after a pause in the top tercile;
  5. after a dismissal;
  6. after an acceptance;
  7. the two minutes before the 10-minute timer;
  8. after the timer.
- **Signature.** For each writer, situation and token class: her rate minus the population's rate in the same situation, the population taken from the discovery half. This is a behavioural signature in Mischel and Shoda's sense (1995): "if A then she X, but if B then she Y".
- **Primary.** On the test half: the median Spearman-Brown split-half reliability of writers' signatures across prompts (odd against even prompts), against writer-label permutations within prompt. Direction: above the permutation null.
- **Cost.** At most 2 CPU-hours.

**WC1. Inverse planning over pieces (hypothesis test).**
- **Method.** Adapt the program's verified inverse-planning implementation from movement to writing. The implementation is `runners/run_bst_gridworld.py`; it is checked against Baker, Saxe & Tenenbaum 2009 in `results/bst2009_reference/` (Experiment 1 passed; Experiments 2 and 3 are open).
- **Goals.** Each is defined by an outcome measured from a token's end to 60 seconds later:
  1. a sentence completed;
  2. text added (net characters up);
  3. text moved toward the prompt's topic;
  4. text revised without growing (edit distance above zero, net characters within ±5);
  5. alternatives looked at (offers displayed, no net change).
  
  Goals 4 and 5 sit close to the tokens' own content. The Markov comparator is the guard.
- **The model.**
  - Each token class's expected progress on each goal is its mean outcome on the discovery half.
  - The chooser is a softmax over expected progress toward the active goal, with rationality β.
  - Goals persist with probability ρ per token.
  - β and ρ are fitted on the discovery half.
- **Held out.** The test half. The library, the classes, the situation rates and the parameters all come from the discovery half.
- **Comparators** on held-out next-token log-loss, all fitted on the discovery half:
  - token frequency;
  - situation-conditioned frequency;
  - a first-order Markov chain over tokens.
- **Primary.** Held-out log-loss gain over situation-conditioned frequency. Direction: positive.
- **Also required:**
  - the gain over the Markov chain. If inverse planning beats frequency but not the chain, record that the goal layer adds nothing a sequence habit doesn't;
  - goal-set sensitivity, dropping each goal in turn;
  - the per-session goal posterior, kept for WC3;
  - the token-class by goal progress table, for ToMpathy.
- **Cost.** At most 3 CPU-hours.

**WC3. Does she have a stable goal profile? (hypothesis test; runs only if WC1 beats situation-conditioned frequency)**
- **Features.** From WC1's posteriors, each test-half writer's time share per goal, minus the population's share in the same situations.
- **Primary.** Split-half reliability across prompts, against writer-label permutations. Direction: positive.
- **Also report.** Identification from goal profiles under section 0's rule.
- **Cost.** At most 1 CPU-hour.

### Stage E: idle slots only

**WE1. Do value words recur within a writer? (hypothesis test)**
- **Precondition.** The Personal Values Dictionary (Ponizovskiy et al. 2020) can be used locally under its published terms.
  - It isn't stored locally, and network access is off by default.
  - If it can't be obtained within the operating rules, mark the card blocked and move on.
- **Design.**
  - Score each writer's typed text (P2's typed spans) on its ten value categories.
  - Compare profile similarity: same writer on different prompts, against different writers on different prompts.
  - Prompt control: different writers on the same prompt.
- **Primary.** Same writer, different prompt minus different writer, different prompt. Direction: positive.
- **Note.** The dictionary agrees with self-report only at r = .1 to .4, for seven of its ten values. So a null here is weak evidence.
- **Cost.** At most 1 CPU-hour.

## 3. What each result changes

| Result | Route |
|---|---|
| WA0 changes a published verdict | Dated correction in FINDINGS. Trigger 3 if it reverses a delivered public claim |
| WA0 passes EV3's residualised final documents | ToMpathy may show a habit badge |
| WA0 passes the final-document style variant | ToMpathy's style display may quote it on web pages |
| WA1's minimum detectable advantage is above 0.02 | The miniature-author stream is recorded as underpowered at the useful margin, not as failed |
| WB1 positive | The engine gets an event alphabet and a piece detector, on the CoAuthor path first (ToMpathy addendum) |
| WB2 or WB3 positive | Piece use joins the identity channels, with its figures |
| WC1 positive over the Markov chain | The engine gets a goal readout for process records |
| WC2 positive | A natural block carries the writer's direction past the deleted wording: the first real-data hint of an end outliving its means |
| WD1 positive | The panel shows lean and sensitivity separately, as B3 planned |
| WD2 positive | "She cuts what isn't hers" becomes a measured uptake filter |

## 4. Cross-repository

| To | What | When |
|---|---|---|
| Ghost, via `docs/exchange` | For W5: the number of piece classes, and each class's standardised mean effect on WB1's four effect measures | By Wednesday 28 October, 12:00 PDT (19:00Z) |
| ToMpathy | WA0's verdicts and figures. WB1's alphabet, piece definitions and classes. The population's token-use rates per situation (WB3). WC1's goals, fitted β and ρ, and the token-class by goal progress table. WD1's definitions | As each lands |
| From Ghost | W1's alias map and W2's readout failure rate, by Thursday 29 October, 12:00 PDT. W4's records-needed curve, by Saturday 31 October, 12:00 PDT | Read them in the final digest's discussion of WC2, WC3 and WC4. No card waits on them |

**Approval for this week's copies.** Handing over this packet is the curator's approval for this week's aggregate-only copies into Ghost's `docs/exchange` and into a ToMpathy `docs/` folder named for the card. Follow EV4's delivery procedure: copy, hash and record each file. Don't commit or push in the recipient repository.

## 5. Reporting

- **Daily digest at 20:00 local time:** idle worker-hours, cost against ceilings, and each landed card with its control status.
- **Final digest:** Sunday 1 November, 20:00 PST. Positives first, each with its control status.
- **Theory filing** at the next digest, under the theory format rules and `tools/theory_lint.py`:
  - the curator's 25 October model (Appendix A);
  - his 21 October positions (Appendix B).

## 6. Backlog, idle slots only

**Holds lifted.** This packet lifts the cumulative cost holds on these cards, for idle slots only.
- Each may run to its last recorded full projection plus 50%, logged.
- A card without a recorded projection gets a one-hour cost probe first.
- CPU only. Anything that needs the GPU stays held.

**Order:**
1. **The DR1 controls.**
   - Run its 200 within-writer permutation banks, as projected. Errata rule 4 governs them; the 1,000-permutation minimum is for identification accuracy, not for this policy contrast.
   - Section 0's context-only reference replaces its fake-writer bank.
   - Build a cheaper exact implementation first if that takes under 2 hours of agent time; otherwise run the existing one.
   - Its last full projection was about 31,000 wall seconds.
2. The D33 calibration-supported corpus run.
3. P7 refinement.
4. D37, D19, D36, D5, D7, D9, D10.
5. V4.c's 199-null Monte Carlo reference.

## 7. Pre-mortem

- **Pieces are the task, not the person.** Everyone writing to a timer with an AI menu may use the same sequences.
  - *Guard:* WB2's context-only reference and section 0's permutations.
- **Pieces are just the grammar.** An acceptance always follows a request.
  - *Guard:* the Markov surrogates, and coverage measured on held-out writers.
- **Effects are defined by the events themselves,** so consistency is trivial.
  - *Guard:* effects run from the last event onward, and include session-end retention.
- **The goal set is ours, and it may be wrong.** Ghost N16 showed that a chooser with the wrong hypothesis space can do worse than a fixed rule.
  - *Guard:* the Markov comparator and the drop-one-goal sensitivity.
- **Pieces may not be real units.** Routine action can be modelled without discrete schemas (Botvinick & Plaut 2004).
  - *Guard:* WB1b and the single-event fallback.
- **WC2's picks are generic or on topic,** so anyone's next words resemble them.
  - *Guard:* the context-only reference. Her own pick marking her direction is the measurement, not a confound.
- **A lingering taste passes for a surviving end.** The preference that made her pick the span could keep shaping her text after she dropped what it was for.
  - *Guard:* the persistence ratio against the kept-span level.
- **The quality reference in WD1 is a model.**
  - *Guard:* it is population-only, refit without her, and disclosed on every figure.
- **The queue runs dry again.**
  - *Guard:* seven cards are ready at handoff, and the backlog's holds are lifted.

## 8. Triggers (the only reasons to contact the curator)

1. A paid spend would pass $10.
2. Privacy: any writer identity or raw text would leave the repository.
3. A result that reverses a delivered public claim, including a WA0 correction to a figure shown at the 22 October talk.
4. The machine is unavailable for more than 12 hours.

## Appendix A: the curator's model, 25 October

1. Inference is probably less a pyramid than a reuse of puzzle pieces: preset series of actions with inputs, outputs and expected outcomes.
2. What matters is correctly identifying the outcomes of a given structure. The structure may be a core drive (Panksepp) or a dearly held learned structure, such as natalism or republicanism. Each is a set of parameters optimising for an external value.
3. From that, estimate the distribution of higher-order goals a person optimises for, and her divergence from the population mean. Find which needs she uses at a higher or lower rate than optimal.
4. The central target is whatever humans do to know someone well enough to decide whether to trust them, and so to update their own weights from that person.
5. A person can know someone and still decline to engage with that person's bad parts, to preserve their own weights.

## Appendix B: the curator's positions, 21 October

Condensed from his own statement. Two tangential remarks are left out, and some wording is shortened.

1. **The goal.** Define the need, the bad state, that each Panksepp system is a tool against. Establish the needs, at least roughly.
2. **The method.** Assume a need, then track how often people use each system, to get a gradient of those needs. First establish that there's any signal at all.
3. **People do the same calculation.** We have only a person's actions and tools. Add the stimulus and the situation, including habits, and their decisions show what they're trying to do. One reading of an action is a weighted sum of the motivations in view, each weighted by how likely it is to be relevant.
4. **FEAR and RAGE are amplifiers.** They turn other wants up or down. Their lesser forms work the same way: irritation fires when a want is stymied.
5. **Emotions run automatically,** with an associative pull toward the situations that call for them. Anger can run partly without awareness.
6. **PLAY** is a need to learn about the world when uncertainty is high in general. Uncertainty in a safe environment switches it on; FEAR blocks it.
7. **CARE is "the opposite" of play.**
   - It tracks responsibilities and folds others into one's own decision tree.
   - Its core is noticing an unusually good solution and wanting to share it. That feels like a want for appreciation or respect, and being copied gives confidence that the solution is better.
8. **SEEKING has to differ from RAGE,** or there would be one channel. Off the cuff, SEEKING is a scalar pointing at a want.
9. **What to learn:** what fires each channel, and especially the nuances people find confusing.
10. **LUST is its own evolutionary system,** like FEAR and RAGE, and probably deeper than the rest.
11. **PANIC/GRIEF.** Its name may mislead. Assume it isn't understood yet.
12. **LUST and PANIC/GRIEF can't simply be parts of one copying network.**
13. **Phylogeny as a clue.** When each system appeared would hint at its use. Only LUST, and perhaps PANIC/GRIEF and CARE, look datable that way.
14. **The channels are largely genetic and somewhat learned.** So read deviations in how a person uses them, given the situation.
15. **"The wanting-to-want attentional channel is the key."**

## Sources

- [Sutton, Precup & Singh 1999](https://doi.org/10.1016/S0004-3702(99)00052-1)
- [Norman & Shallice 1986](https://doi.org/10.1007/978-1-4757-0629-1_1)
- Schank & Abelson 1977, *Scripts, Plans, Goals, and Understanding*
- [Baker, Saxe & Tenenbaum 2009](https://doi.org/10.1016/j.cognition.2009.07.005)
- [Todorov & Jordan 2002](https://doi.org/10.1038/nn963)
- [Mischel & Shoda 1995](https://doi.org/10.1037/0033-295X.102.2.246)
- [Botvinick & Plaut 2004](https://doi.org/10.1037/0033-295X.111.2.395)
- [Ponizovskiy et al. 2020](https://doi.org/10.1002/per.2294)
