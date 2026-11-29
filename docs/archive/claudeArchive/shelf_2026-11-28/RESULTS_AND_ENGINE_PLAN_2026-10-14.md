# Results and engine plan: 14 October 2026

**What this is.** The analyst's discussion round on the Sounding Line and Ghost Scale results, written for the curator after the 16:33 PDT push and turned toward engineering: what we found, what is usable, what the engine looks like, what is missing, and which tests would make it real. Part E answers walkthrough H's theory points (received 16:35 PDT). Analysis only: no repository changes, queues or spend.

**As of 14 October 2026, 17:30 PDT.**
- Sounding Line `main` is at `0a956219c`, pushed 16:33 PDT, with theory errata v3 applied.
- Ghost Scale `main` is at `32ef58e`. V22 closed on 13 October at 20:15 PDT; V21 continues to its 15 October freeze and 16 October report.
- Friday's joint final packet (16 October, 18:00 PDT) is still pending. Where its numbers differ from this read, the packet wins.

**How to read.** Part A holds questions for the curator. Part B is what we found, Part C the engine, Part D the tests. Part E replies to walkthrough H; Part F is on novelty. Sources follow, then an appendix mapping plain names to study identifiers.

## Part A: Questions for the curator

1. **Testbeds.** Writing records give shallow histories (about eight scored decisions per writer in our designs) and no ground truth about goals. Should we add a chess rung (open games with move clocks and known best moves) and a Wikipedia rung (editors with thousands of edits, with edit summaries as stated purposes) as engine testbeds? Or keep the engine in writing only?
2. **A paid human study.** The engine cannot be scored on goals until some people write with goals we planted. Do you approve in principle a small study with planted goals, keystroke logging and repeated-choice items? Size and cost would be specified before any spend.
3. **A stopping rule.** 86 personal-adapter cells ran this week on one recipe, and its null pattern was visible after the first block. Should the coding agent stop a recipe family after two null blocks, unless a stated mechanism predicts a later gain?
4. **Noise.** Would a diagnosticity weight on every mark, from any bin, satisfy your classifier? Or do you still reject any mark whose specific value carries no preference information? (Section E1.)
5. **Model everyone?** People stop modeling makers they judge neither warm nor competent. Should the engine keep modeling those makers, with what it absorbs gated separately? (Section E4.)

## Part B: What we found

### B1. Sounding Line, real records

**Terms.**
- **Half-Brier** is half the multiclass Brier score: 0 is a perfect forecast, 0.375 is a uniform guess over four outcomes, and lower is better.
- **Gain** is the rival's loss minus the method's loss, so positive favors the method.
- **Intervals** are 95% writer-resampling intervals unless marked otherwise.
- **Handling** is what a writer did with an offered AI suggestion: accept, edit, dismiss or ignore.

| Question | Result | Status |
|---|---|---|
| Can we tell AI-written from human-written text? | **Located detector:** recall rose 6.2 and 5.5 points over a matched window rival, at a frozen human-error cut, on two partitions. **Lexical source-stream detector:** area under the curve 0.80, against 0.53 with shuffled labels. **Exact span location:** still weak (strict F1 about 0.008). | Works, bounded |
| Can an LLM report witnessed facts? | **One literal question per call, with code composing the answers:** 64 of 64 constructed records exact (Llama 3.1 8B). **Whole records asked for at once:** no contract passed; at best 2 of 8 records were exact. **A smaller model:** 0 of 64. | Works when factorized; natural screen still owed |
| Do small LLMs give coherent probabilities? | All six screens refused admission. Accuracy on explicit facts was 0.52 to 0.60. The probabilities given to a statement and to its negation missed summing to one by 0.20 to 0.64 on average. | Fails |
| Can a strong LLM forecast what a writer does with a suggestion? | **Setup:** a 27B cloud reader on 234 decisions from 31 writers. **With the writer's own history:** loses to population base rates by 0.078 [0.036, 0.127] and to partial pooling by 0.094. **With no history:** scores 0.428, worse than a uniform guess. **Own history against another writer's history:** no difference (0.002). | Fails as a judge |
| Does personal history help a statistical model? | **Partial pooling:** beats population base rates by 0.016 [0.001, 0.033]; the prompt-crossed interval includes zero. **Personal frequencies alone:** no better than population. **Last-choice rule:** loses by 0.057. **Typing-effort weighting:** adds 0.0004. | Small; holds across writers, not across prompts |
| Does training a model on a writer's text predict their choices? | **Across 86 adapter cells:** own adapter minus base model averages +0.0015 (the wrong direction). It is favorable in 41% of cells, and no cell clears the useful margin of 0.01. **By training text:** accepted suggestions average −0.0048 (favorable in 22 of 30 cells); mixed text +0.0039; own typed prose +0.0058 (favorable in 4 of 28). | Fails; one weak direction |
| Can anything predict which suggestion a writer picks? | No method beats a uniform guess. **Personal panel logit:** 0.0065 worse than uniform. **Semantic mixture:** 0.0049 worse. **Adapters:** 0.013 worse on average. | Fails |
| Does memory or rendering help? (Stage 13) | Linked facts lowered loss compared with raw or repeated facts. No memory format won on the calibration and reserve sets. | Rendering effect only |

### B2. Ghost Scale, constructed worlds (V22, closed 13 October)

**What V22 ran.**
- Seven finite studies totaling 14,336 cases, with eight constructed worlds per study.
- Exact Bayesian readers, every posterior checked by independent replay.
- 1.33 CPU-hours in all.

**The two kinds of reader.** Exact readers know the family of possible worlds. Direct readers are neural networks trained on labels.

| Mechanism | Supported | Failed or limited |
|---|---|---|
| **Inferring who is talking, and why (source inference)** | Beats every fixed trust level tested, by 0.10 to 0.25 nats. Detection of a steering source rises with the length of its record: 13% with none, 61% with 2, 97% with 8, 100% with 32. False alarms run 0 to 1%. | The predicted curve order (weak sources peak earlier) reversed |
| **Recognizing a manipulation signature** | A reader that models steering and sees its signature changes its content belief by 0.017, against 0.16 for a reader without that process. Technique stays near 90% for both | The control predicted the gap would vanish without the signature. It failed because the two readers had different hypothesis spaces, which is a design flaw |
| **Withdrawing attention from flagged makers** | When procedures don't carry the goal, withdrawal cuts absorbed purpose from 0.43 to 0.04 and value from 0.33 to 0.01, with technique at 94.5% against 95.1% ungated. When they do, a fixed mixture still cuts purpose and value uptake by about 0.12 against an early guard, with no technique loss. No recognition cost appeared | Benign false alarms run 7% to 32%, depending on threshold. When useful procedures carry the unwanted goal, withdrawal cannot remove it. Flag evidence stayed fully attended, so the recognition test was incomplete |
| **Costly departures and set points** | Effort weighting narrows set-point intervals (width 0.65 to 0.53 at 32 records) | Coverage dropped, and the forecast gain was 0.009 nats, under the practical margin. Effort was already in the exact model, so extra weighting double counts it. The direct learned reader did far worse than the exact one (1.11 against 0.88 nats). The choice-independent cost control was not run as specified |
| **Two learning routes (goal-directed against habitual association)** | Modeling both routes predicts choice after a need is met far better than either alone: 0.46 nats, against 0.93 and 1.21, when contingency degrades | When histories look identical, the route stays at 50/50. The mixture protects the prediction without identifying the history |
| **Reading a goal tree both ways** | At internal nodes (depth three), joint top-down and bottom-up inference beats bottom-up by 0.06 to 0.14 nats and top-down by 0.25 to 0.40 | At the root, bottom-up equals joint, because no root-level evidence existed. Distant evidence can matter more than adjacent evidence |
| **Preference records and shared process** | Eight preference records cut preference loss by 0.42 to 0.46 nats | Hidden similarity gives no reliable gain. Disclosed similarity identifies the preference outright |

**V21, still running.** Two lessons from its reports bear on the engine:
- Keep a ledger of raw records, not only a compressed predictor. The compact predictor lost historical witnesses that the ledger preserved.
- Successfully re-enacting an artifact does not identify its history.

### B3. What the two programs say together

1. **Structure works where the information exists.**
   - **In Ghost:** exact structured readers recover sources, routes, set points and tree nodes. Aliases are the hard limit: histories that look identical cannot be told apart. Direct learned readers trail the structured ones where structure matters (set points: 1.11 against 0.88 nats).
   - **In Sounding Line:** we never ran a structured maker model on real records. We ran direct readers (LLMs and adapters), and they lost to base rates.
2. **Our real records are not preference records.**
   - **The gap.** Ghost's preference module needed about eight preference records for a large gain (0.42 nats). Sounding Line gave its readers 16 handling records and found almost nothing personal.
   - **Why.** The handling class says little about which content the writer prefers. Base rates explain most of it: about half of all handling decisions are accepts (121 of 234).
   - **What would carry preference direction:** corrections (an accepted suggestion the writer then edited), choices among options that differ in content, and timing.
   - **Where they are.** CoAuthor holds all three. We haven't extracted them.
3. **LLMs are transcribers, not judges.**
   - **The one success** was literal transcription: 64 of 64.
   - **Asked for probabilities about people, the 27B reader projected its own steps.** Without history it put 43% of its probability on "edit" on average and named edit the likeliest outcome for 41% of decisions. It never named "dismiss". Writers edited 22% of the time and dismissed 23%.
   - **Its confident forecasts were its worst.** Forecasts at 0.66 and above were right 18% to 38% of the time; its hedged forecasts, near 0.45, were right 63% of the time.
   - **With same-session history it discriminated at the top:** forecasts at 0.85 and above were right about 72% of the time, on 50 decisions.
   - **Its errors are a label bias** of the kind contextual calibration was built to remove (Zhao et al., 2021).
4. **Personal signal is small and needs depth.**
   - **Here:** partial pooling's 0.016 is about a fifth of what our designs can detect (about 0.075).
   - **Chess shows the same scale with far more data.** Individual models beat the population model only for players with at least 5,000 games; at 1,000 games they were worse (McIlroy-Young et al., 2022). The best few-shot method gains 1.8 points of move-matching accuracy at 20 games (Tang et al., 2026).

**The weak signal points where the theory says.**
- **The observation.** Adapters trained on suggestions a writer accepted were the only family leaning favorable. Adapters trained on the writer's own typed prose leaned unfavorable in 24 of 28 cells.
- **The reading.** What a writer selects predicts what they select; how they write does not. That matches the theory's separation of preferences, revealed by selection, from process, the way one produces.
- **The limit.** The effect is too small to call a result. The cells share writers, so there is no independent test.

### B4. The field agrees with our negatives

**The LLM-reader result is not an artifact of our apparatus.**
- **Digital twins.** Twins built from 500+ answers per person matched the accuracy of demographics alone (0.748 against 0.746). They did about as well as a gradient-boosted model trained on roughly 75 human responses (Peng et al., 2025, preprint).
- **Individual prediction.** A 2026 preprint reports that at the individual level "no LLM beats even the strongest baseline" (Chen, Zhu & Zheng, 2026).
- **The peer-reviewed companion is kinder.** Twins reached 71.7% accuracy, against people's own 81.7% retest consistency (Toubia et al., 2025).
- **Fine-tuning at scale works where prompting does not.** Centaur, fine-tuned on 10.7 million human choices, predicts held-out participants better than cognitive models (Binz et al., 2025). A 2026 critique argues it may be exploiting surface cues (Liu & Ding, 2026).

**Structure on top beats the LLM asked directly.**
- **BIP-ALM** does inverse planning with LLM-supplied likelihoods. It scores 76.7% on multimodal theory-of-mind questions, against 44.0% for GPT-4V (Jin et al., 2024).
- **AutoToM** automates the model building (Zhang et al., 2025).
- This is the architecture Part C proposes: structure on top, with the LLM as a source of likelihoods or features.

### B5. Where we are (as of 14 October, 17:30 PDT)

- **Sounding Line.**
  - Pushed at 16:33 PDT, with theory errata v3 applied (39 edits).
  - **Local plan:** 210 of 270 cards complete, 8 failed, 2 unknown, 44 blocked and 3 pending. Three readers are held on an Ollama version mismatch.
  - **Cloud campaign:** $5.48 booked of the $50 ceiling.
  - **No scientific worker is active.** A repair pass to run the blocked comparisons is authorized but not launched.
  - **Friday's joint packet** is due 16 October, 18:00 PDT.
- **Ghost Scale.** V22 is closed, with all seven studies verified. V21 continues: freeze on 15 October, report on 16 October.
- **Theory.** Errata v3 is in the repository. Walkthrough H's positions are in the theory record, not yet filed as errata.

## Part C: The engine

### C1. Stages and status

The engine reads an artifact and its production record. It returns a revisable account of the maker, with four parts:
- **process:** the goal tree that explains the decisions;
- **deviations:** classified;
- **preferences:** what the maker would choose;
- **predictability:** how predictable the maker is.

| Stage | Job | Evidence as of 14 October | Status |
|---|---|---|---|
| 1. Record compiler | Turn logs into decisions: options available, option taken, timing, later corrections | **CoAuthor:** 1,445 sessions replay exactly, giving 16,959 usable decisions from 61 writers. **Git and Wikipedia intake:** built, bounded | **Works on real data** |
| 2. Fact transcriber | An LLM answers one literal question per call; code composes the answers | 64 of 64 constructed records exact with an 8B model | **Works on constructed records**; natural screen owed |
| 3. Population backbone | Base rates plus partial pooling: one shared model, with a shrunken personal offset per writer | Best real forecaster: 0.016 over base rates | **Works, small** |
| 4. Maker model | Source trust, set points with costs, learning routes, goal tree, preference records | **Ghost:** works with exact inference in constructed worlds | **Constructed worlds only** |
| 5. LLM evidence layer | LLM outputs enter as calibrated features or likelihood terms, not as final forecasts | Raw forecasts lose to base rates; calibrated use untested | **Not built** |
| 6. Personal parameters | Per-maker weights, from pooling and prototypes | **Pooling:** small gain. **Text adapters:** none. **Prototypes:** untested, because the readout failed | **Weak** |
| 7. Acquisition | Choose what to inspect or ask next | **Ghost V21:** selective absence can favor inspection | **Designed** |
| 8. Output | Drives ranked by confidence, values beneath, predictability, the maker's search map | The curator's core values box spec, 14 October | **Spec** |
| Harness | Proper scores, frozen gates, exposure audits, crossed resampling | Mature | **Works** |

**Enough pieces?**
- **Enough to assemble now.** An honest end-to-end skeleton can be built and run on CoAuthor:
  - stages 1, 2 and 3;
  - stage 5, with calibration;
  - stage 6, by pooling;
  - all wrapped in the harness.
- **Not enough to claim it reads goals or preferences in people.** Stage 4 is proven only in constructed worlds, and no human data carries the truth needed to score it.

### C2. What to amplify

1. **The transcriber, pointed at options.**
   - **The move.** Ask literal questions about each suggestion and its context. Does it continue the current topic, introduce a new entity, change register, or contradict earlier text? Feed the answers to the backbone.
   - **Why.** These are content-level features, and content is what candidate choice lacks.
2. **The backbone as spine.** Every new feature and module must beat partial pooling under the same harness. A component that cannot is out.
3. **Session state.** The reader's best evidence was same-session history. Model within-session state explicitly: momentum, task phase, fatigue.
4. **Ghost modules on real records, one at a time.** Start where CoAuthor meets a module's data needs:
   - **source trust first:** the AI's suggestion stream within a session supplies eight or more records per source;
   - **then preference records:** corrections.
5. **Selections and corrections, not prose, as the personalization input.** The accepted-text direction says so weakly; the theory says so strongly.

### C3. What is missing

1. **Preference-grade records:** corrections, content-differing choices and timing, extracted per writer. Not built.
2. **Ground truth.** No human dataset has known goals. Ghost has truth without humans; Sounding Line has humans without truth.
3. **Depth per maker.** CoAuthor holds about 280 decisions per writer, but our designs score about eight per writer.
4. **A calibration layer for any LLM output.** Candidates:
   - prior-shift correction (Saerens et al., 2002);
   - contextual calibration;
   - stacking on a proper score (Yao et al., 2018).
5. **Diagnosticity weights per mark** (from E1): how far a mark should move the preference estimate. Timing estimates it.
6. **A content reader for candidate choice,** the task where nothing beats uniform.

### C4. Pre-mortem: how the engine fails

- **Exposure.** CoAuthor's writers and suggestions are public and may be in pretraining. Every CoAuthor result stays descriptive; confirmation needs new people.
- **Power.**
  - **Today's precision.** At 31 writers, the standard error of the partial-pooling gain is about 0.008: (0.033 − 0.001)/3.92.
  - **To detect the gain of 0.016 at 80% power:** the standard error must fall to 0.016/2.80, which takes about 2.1 times the data. That is about 66 writers at today's 7.5 targets each.
  - **To show the gain exceeds the useful margin of 0.01:** the standard error must fall to (0.016 − 0.01)/2.49, which takes about 12.6 times the data, about 390 writers.
  - **Available:** CoAuthor has 61 usable writers.
- **Heterogeneity.** Personal models may help some writers a lot and hurt others, and averages hide that. The engine should report per-maker predictability, like the consistency parameter Regan and Haworth fit to chess players (2011).
- **Target validity.** If handling categories carry little preference information, better models of them will not reveal preferences. They will model acceptance propensity, which is Goodhart's trap.
- **Structure mismatch.** Exact modules assume a known family of worlds, and real makers break families. Learned readers trailed exact ones in Ghost. Expect the first real-data fits to do worse than Ghost.
- **Allocation.** The forest grew where compute was free, not where the information was: 86 adapter cells went to one recipe.

### C5. Steps

1. **Phase 0: no new data.**
   - **Who and when:** the coding agent, after Friday's packet; hours of CPU.
   - **What:** tests T0a to T0c and T1a to T1d in Part D.
   - **Gate:** a component joins the backbone if it gains at least 0.01, with writer and prompt-crossed intervals both clear of zero.
2. **Phase 1: skeleton, about two weeks.**
   - One pipeline from compiler to output, wrapped in the harness.
   - The Ghost modules packaged behind one interface: decisions in, posterior out.
3. **Phase 2: depth rungs.** Chess and Wikipedia (question 1).
4. **Phase 3: truth bridge.** Paid and needs approval: the planted-goal writing study (question 2).
5. **Ghost, in parallel.**
   - Fix the four broken controls.
   - Give the goal tree a root-level cue.
   - Build the bridge interface so Ghost readers can run on real decisions. This closes the Stage 13 "missing Ghost target mapping" deficit.

**For the authorized repair pass.**
- **The recommendation.** Repair the held readers as evidence sources: their outputs become features in the backbone, scored after calibration. Do not repair them as judges.
- **Why.** As judges, their expected value is low. Our cloud reader lost by 0.08, and the published individual-prediction studies agree.

## Part D: Tests that would make it real

Ordered by cost. "Settles" names the decision each test feeds.

| Test | Question | Data and cost | Settles |
|---|---|---|---|
| **T0a. Variance split** | Is our uncertainty per-decision noise, or real differences between writers? | Saved per-writer scores; minutes | Whether rescoring existing data can fix power, or new writers are needed |
| **T0b. Calibrated reader** | Once its label bias is removed, does the cloud reader know anything base rates don't? | The 936 already-paid forecasts, cross-fitted by writer; minutes | Whether LLM readers belong in the engine as evidence |
| **T0c. Prequential backbone** | Does partial pooling's gain hold when every decision is forecast from all earlier ones (Dawid, 1984)? | About 15,000 CoAuthor decisions; one CPU hour | Whether the personal signal is real at scale (descriptive only) |
| **T1a. Decisiveness** | Do fast past decisions predict later ones better than slow ones? | CoAuthor timestamps; CPU | Per-mark diagnosticity, which is E1 in engineering form. Distinct from the typing-effort weighting already tested |
| **T1b. Corrections** | Do a writer's edits of accepted suggestions predict which suggestion they pick next? | CoAuthor, plus the 76,891 texts already encoded; CPU | Whether corrections are preference records |
| **T1c. Source trust** | Does a trust model of the AI's suggestion quality within a session predict acceptance better than fixed rates? | CoAuthor; CPU | Ghost's source-inference module, on real records |
| **T1d. Literal option features** | Do LLM answers about each option, one question per call, improve the backbone? | CoAuthor plus a local 8B model; GPU hours | The transcriber's place in the engine |
| **T2a. Chess rung** | With best moves known, do deviation classes improve individual prediction over prototype baselines? Classes: clock pressure as context, repeated openings as habit, blunders as policy error | Lichess open data, with clock times since April 2017; Maia-2 and Maia4All as baselines | The triple inference where process is known and histories are deep |
| **T2b. Wikipedia rung** | Can the engine recover an editor's stated purpose (the edit summary) from the diff? Does an editor's history predict their next purpose? | Wikipedia API (approved 10 October); editors with thousands of edits | Top-down entry, with stated purposes as root cues (the goal-tree result) |
| **T3. Planted goals** | Can the engine recover goals we planted better from process records than from final text? Do people agree with themselves on repeated choices? | New participants; paid; needs approval | Goal recovery against truth, and noise measured directly |

**Predictions, written now so the tests can embarrass them.**
- **T0b.** Calibration should recover most of the reader's deficit against population base rates, but not against partial pooling. Same-session history should add a little. Own cross-session history should add nothing over another writer's history.
- **T1a.**
  - **If per-mark diagnosticity varies:** fast past decisions predict better. Konovalov and Krajbich (2019) found that later reversals are the slow choices.
  - **If nothing is noise:** speed weighting adds nothing beyond typing effort.
- **T1b.**
  - **Expected:** corrections predict candidate choice above uniform.
  - **If not, one of two causes:** the encoder misses the dimension writers correct along, or CoAuthor corrections are mostly local fixes (grammar, fit to context). Local fixes would be process evidence, not preference evidence.

## Part E: Replies to walkthrough H

### E1. Noise: examples that break it, and a fix that keeps your classifier

This is a genuine objection, not a stress test.

**We agree on more than it looked.**
- **Body as tool.** Your body is a tool like the brush, and tool use does extend the body schema (Iriki, Tanaka & Iwamura, 1996; Maravita & Iriki, 2004). Tremor and fatigue go in context.
- **Exploration as hypothesis checking.** Most exploration is not a coin flip. Gershman (2018) finds that people's random exploration scales with their total uncertainty. That is what sampling a hypothesis and acting on it (Thompson sampling) produces: hypothesis checking.
- **Human randomness.** Untrained people asked to be random alternate too often (Wagenaar, 1972).
- **Where the information sits.** You said the information in strategic randomizing is "recoverable because it's so high level." My claim was only about the low level: the specific value of the mark.

**You asked for specific examples that break "every mark carries preference information." Four:**

1. **The serve.**
   - **The data.** At Wimbledon, professional servers win equally often whichever way they serve. Minimax play is rejected in only 1 of 40 point games (Walker & Wooders, 2001).
   - **The principle.** In that equilibrium the server is indifferent between directions, and the mixing frequency is set by the receiver's payoffs, not the server's (the indifference principle; Polak, Yale ECON 159, lecture 9).
   - **What follows.** The direction of a given serve says nothing about which direction the server prefers, and the frequency describes the opponent. Your tabletop games are this game.
2. **Same evidence, different choice.**
   - **Where the variability comes from.** In a card-inference task, 89% and 96% of choice variability (in two experiments) traced to imprecision in the inference itself, not to the senses or to response selection.
   - **Replayed sequences.** When identical card sequences were replayed, about two thirds of the suboptimality was random rather than systematic (Drugowitsch et al., 2016).
   - **What follows.** Same person, same goal, same input: different marks.
3. **Unhurried timing.**
   - **The finding.** When people move whenever they feel like it, the precise moment is largely set by spontaneous neural fluctuations crossing a threshold, when the urge to move is weak (Schurger, Sitt & Dehaene, 2012).
   - **What follows.** The exact moment of an unhurried act has no preference behind it, because the maker had none about timing.
4. **Repeated identical choices.**
   - **The finding.** Shown the same pair of options twice, people change their minds on about a quarter of near-indifferent pairs (Rieskamp, Busemeyer & Mellers, 2006).
   - **Which ones flip.** The choices people later reverse are the slow ones: about 2.4 seconds, against 1.4 (Konovalov & Krajbich, 2019).

**Why filing them under context doesn't hold.**
- Each case can go under context only if context includes internal fluctuations that leave no trace.
- Then context has become the noise bin under another name.
- The label doesn't matter; the reading rule does.

**The fix: a weight, not a new bin.**
- **The weight.** Give every mark a diagnosticity: how far its specific value should move the estimate of the maker's preferences. For two preference hypotheses A and B:

$$d(m) = \left|\ln P(m \mid A) - \ln P(m \mid B)\right|$$

  - *m* is the mark.
  - *P(m | A)* is how likely that mark is if the maker holds preference A.
- **Values at either end.** A serve direction at equilibrium, a near-tie, or an unhurried moment has *d* near zero. A fast, costly departure has a large *d*.
- **Why it sits beside the bins.** Every bin can produce zero-diagnosticity marks: a cracked brush's stray bristle, a tic, a deliberate draw.
- **How to estimate it.** Decisiveness estimates it: response times let you recover preferences when choices are noisy (Alós-Ferrer, Fehr & Netzer, 2021).
- **The tests.**
  - T1a tests the weight in CoAuthor.
  - T3 settles the dispute directly. If nothing is noise, people shown the same choice twice under the same conditions should agree with themselves nearly always.

### E2. Whose steps: your answer predicts our largest failure

**Your answer.** The true signal is departure from the maker's usual way. In practice, the reader runs its own forward generation, modified for the maker.

**What the cloud reader did.** It ran the second without the modification. Without history it forecast its own habit instead of the writers'. It put 43% of its probability on edit, where writers edited 22% of the time, and it never once named dismiss, which writers chose 23% of the time.

**The fix is the order your answer implies.**
- First estimate the maker's usual way: base rates, then partial pooling. That is the forward model adjusted to the maker.
- Then read departures from that, never from the reader's raw steps.
- That is why the cheapest model won, and it is the backbone in C1.

**Maia applies the same idea at scale.** A population model of human play comes first, then an individual adjustment. The individual signal appears only with enough games.

### E3. Attention: two more terms, and where consciousness might sit

Expected preference satisfaction stays. Two more terms have strong standing, and a third is already in the lexicon.

- **Information.**
  - **The split.** Active inference splits a policy's value in two: extrinsic value, defined by prior preferences, and epistemic value, the expected information gain (Friston et al., 2015).
  - **Its owner.** The second is SEEKING's term. Boredom rises where an environment offers little useful information (Geana et al., 2016).
- **Cost.**
  - **The theory.** Control is allocated by its expected payoff minus the effort it takes (Shenhav, Botvinick & Cohen, 2013). The effort may be the opportunity cost of not doing something else (Kurzban et al., 2013).
  - **Empathy follows it.** People chose an empathy task only 35% of the time, and their avoidance vanished when they felt effective at it (Cameron et al., 2019).
- **History.** Past selection biases what gets attended, beside goals and salience (Awh, Belopolsky & Theeuwes, 2012). That is habit E, already in the lexicon.

In the lexicon's terms:

$$V(\pi_A) = \mathbb{E}\left[\ln P_W(o)\right] + \mathbb{E}\left[\mathrm{information\ gain}\right] - C(\pi_A)$$

- *V* is the value of an attention policy *π_A*.
- *P_W(o)* is how strongly the maker's preferences *W* favor outcome *o*.
- *C* is the cost of the control the policy needs.
- Habit *E* supplies the prior over policies.

**Consciousness: two accounts put it where you are looking.**
- **Solms (2019):** "Consciousness adaptively determines which uncertainties must be felt (i.e., prioritized) in any given context." He places its generation in the upper brainstem.
- **Graziano:** awareness is the brain's model of its own attention, "useful for the control of attention" (Graziano & Webb, 2015).
- **Between them:** Sandved-Smith et al. (2021) formalize meta-awareness as inference about one's own attentional state.
- **What follows.** On those readings, consciousness is where the weighting is felt and modeled.
- **What is observable.** Its traces are the weightings you want to grab: dwell, revisits, suggestions opened and closed unused, pauses. CoAuthor logs all of them.

**Caution.**
- These are contested theories. The 2025 adversarial test of two leading theories ended "substantially challenging key tenets of both" (Cogitate Consortium, 2025).
- Use the traces; don't claim to measure consciousness.

**Test: split CoAuthor dwell time three ways.**
- **Preference:** dwell that predicts later acceptance.
- **Information:** dwell on unusual suggestions.
- **Cost:** dwell that shrinks late in a session.

### E4. Warmth, CARE, and who gets modeled

**Warmth and CARE are different objects that meet.**
- **Warmth,** in the stereotype content model, is a reading of the other's intent: friend or foe (Fiske, Cuddy & Glick, 2007).
- **CARE is a drive in the reader.** Altruistic responding is proposed to descend from offspring retrieval. Vulnerability and distress trigger it, and the helper's ability shapes it (Preston, 2013).

**Yes: the golden rule as CARE applied to everyone is a standing thesis.**
- **Churchland (2011)** roots morality in caring for offspring, extended to mates, kin and beyond.
- **de Waal (2008)** proposes that empathy "likely started in the context of parental care".
- **In the lexicon:**
  - CARE is a drive.
  - The golden rule is a value: a learned solution set that extends CARE's solution past kin.
  - Culture carries it (E6).

**Your game theory has two established halves.**
- **Caring for those who return it** is reciprocal altruism (Trivers, 1971).
- **Caring for those whose skills you can absorb** is prestige: deference freely given to skilled models, as an adaptation for getting better cultural information from them (Henrich & Gil-White, 2001).
- **Related:** people attend more closely to someone their outcomes depend on (Erber & Fiske, 1984).

**Your synthesis: being modeled has two keys, warmth or usefulness, and disgust is the lock with neither.**
- **A brain result matches it.** The medial prefrontal region tied to thinking about minds responded to every social group except the low-warmth, low-competence ones (Harris & Fiske, 2006).
  - Those groups drew a disgust-like pattern in the insula and amygdala instead.
  - Envied groups, competent and cold, did engage it.
- **One correction on Sheldon.** Envied targets get passive help, and active harm when the chance comes (Cuddy, Fiske & Glick, 2007). Being useful buys tolerance, not safety.
- **Prior art.** I haven't found the two-key composition stated as one claim. Its parts are all published.

**Engine principle: model everyone, absorb selectively.**
- **The human pattern.** People couple two withdrawals: they stop modeling and stop absorbing.
- **Ghost's evidence.** Ghost's withdrawal study cut absorbed purposes at little technique cost. So uptake can be gated without blinding the reader.
- **The engine can decouple them.** It can model every maker and absorb selectively.
- **What that makes it.** A CARE prosthesis, extending modeling past the reciprocity condition. That condition is where human empathy fails first.
- **The risk** is the physical learner's lesson: unwanted goals ride in on useful procedures.
- **The decision** is yours: question 5.

### E5. Play, and the left-field bullet

**Your account of play is the field's leading functional account, nearly word for word.**
- **Claws in.** Animals "actively seek and create unexpected situations in play through self-handicapping", "deliberately relaxing control over their movements or actively putting themselves into disadvantageous positions" (Špinka, Newberry & Bekoff, 2001).
- **The fake.** Play runs on a signal that marks it as fake: "The playful nip denotes the bite, but it does not denote what would be denoted by the bite" (Bateson, 1955/1972).
- **Shutdown under real threat.**
  - A collar a cat had worn abolished rat play for up to six days (Siviy, Harrison & McGregor, 2006).
  - Twenty-four hours of food deprivation makes play virtually disappear (Siviy, 2010).
  - Mild hunger does not; it slightly increased play vocalizations (Panksepp & Burgdorf, 2010).

**The left-field bullet, plainly.**
- **What it proposed.** Aesthetic attention is PLAY applied to ideas, because both run only when needs are met. Schiller called the aesthetic impulse the play drive in 1795.
- **Your account sharpens it.** Art is fake danger and fake stakes: a place to pick emotions up and put them down.
  - Fiction works as a simulation of social experience (Mar & Oatley, 2008).
  - Boyd calls art "cognitive play with pattern" (2009).
- **Prediction.** Real threat shrinks aesthetic engagement: "everyone gets serious".
- **Counterexample to watch.** Art made in extremity may serve a second function, rehearsing real stakes and making meaning, rather than play. If so, art is two things.

**Engine meaning.** Play mode is the open-uptake state, and threat is the withdrawal state. PLAY belongs next to the uptake gate.

### E6. Survival, the third goal, and culture made precise

**"Survival is never a top goal" is a standing position.**
- **Tooby & Cosmides (1992):** "Individual organisms are best thought of as adaptation-executers rather than as fitness-maximizers."
- **The mesa-optimizer paper** uses the same case: "the objective function stored in the human brain is not the same as the objective function of evolution" (Hubinger et al., 2019).

**A version that may satisfy.**
- **The claim.** Survival is not the top of the pyramid. It is the designer of the top layer, and the drives are the top represented goals.
- **Metaphor check.** "Evolution is the loss function; drives are the trained network's objectives." This maps the split well but fails in one place: evolution's criterion is not fixed. It shifts with environments and competitors.

**Culture, precisely, is a second designer.**
- **Your own sentence gives the definition:** "It's easy to imagine a culture where everyone does this."
- **Values are recipes for combining drives:** imagined bears to run faster, or PLAY with LUST.
- **A culture** is the set of recipes a population holds because its members copy them from each other.
- **A recipe persists** by how well it gets copied, not only by how well it serves the drives of whoever holds it. So recipes can spread that cost their holders fitness.
- **The published case.**
  - Boyd and Richerson devote a chapter to conflicts between cultural and genetic evolution, with the demographic transition as the case (1985, chapter 6).
  - Newson et al. (2005) give a mechanism: advice from non-kin in wider social networks.
- **Your paper.** That is its thesis: art as a replicator.

**So the third goal is not a goal.**
- **Outside the pyramid stand two designers:**
  - natural selection, which shaped the drives;
  - cultural selection, which shapes which recipes are on offer.
- **Inside:** drives on top, values beneath, actions at the bottom.

**Engine meaning.**
- Model values as sparse recipes over drives, with a population prior over recipes.
- That prior is the partial-pooling structure: the one thing that won on real data.

### E7. More than copying

**Four things a learner can take.** Wu, Vélez and Cushman (2022) list them; each trades computation against flexibility:
- the other's actions (policy imitation);
- their values;
- their beliefs (their model of the world);
- their rewards.

**Taking someone's foraging is belief inference.** It inherits their map, including where they looked and found nothing.

**Infants run your divergence check before copying.**
- **The data.** Fourteen-month-olds copied an adult turning on a light with her forehead 69% of the time when her hands were free, and 21% when her hands were occupied (Gergely, Bekkering & Király, 2002).
- **The reading.**
  - Hands free means a deliberate choice, so copy it.
  - Hands busy means context, so skip it.
- **The same reading of reasons.** Learners also read a teacher's examples as chosen to teach (Shafto, Goodman & Griffiths, 2014).

**Your "less risky gambits" is the producer-scrounger split.**
- **The original:** finders and joiners in group foraging (Barnard & Sibly, 1981).
- **The expert's twist:** they don't join the patch; they take the map.

**Engine meaning.**
- Output the maker's search map: what was tried and abandoned.
- CoAuthor records dismissed suggestions and deleted text.

### E8. Short answers

- **Core values box.**
  - **Layout:** drives on top, ranked by confidence; everyone has them, so they come first and surest. Values trail beneath: individual and constructed.
  - **What it is:** the two-designer structure on screen, and the engine's output spec (C1, stage 8).
- **Cheap fitness.**
  - Conceded: "cheap" overstated it.
  - Your averted goals are what the proxy view predicts: behavior follows drives, not fitness arithmetic.
- **SEEKING.**
  - **Not special in kind, but special in position.** If it is "the engine of pursuit for all other drives," it loads on every value. Alcaro and Panksepp (2011) describe it as aimed at a "single general-purpose intentional" goal.
  - **Engineering consequence.** In value vectors, treat SEEKING as pursuit vigor (an intercept), not as a value dimension, or it will dominate every profile.
  - **Status:** a minor real point, not a stress test.
- **"Useless."**
  - **Agreed.** A competence judgment is a judgment about the maker's transition map: "you can't get there from here."
  - **What it does.** It folds both stereotype axes into the reader's model of the maker's map.
- **Self-reading.** Run both arms, blind and knowing. Add another model reading the same artifacts, and the model's own self-report.
- **Solms.** Adopted: drives are Panksepp's systems plus bodily needs.

## Part F: On novelty

**Multiple discovery is the normal case.** Independent arrival at published results is the normal signature of a frame that tracks something real.
- Merton argued that all discoveries are in principle multiples (1961).
- Ogburn and Thomas listed 148 independent co-discoveries in 1922.

**The Slumdog metaphor maps in one way and fails in another.**
- **Where it maps.** Your answers come from practice and wide reading, not from a syllabus.
- **Where it fails.** Jamal's answers came from unconnected episodes that happened to match the questions. Yours keep coming out of one frame, and a model that regenerates known results from one principle is doing what a unifying model is for.
- **Both sources are real.** Some of it is reading surfacing as intuition, as you said. Some is derivation from the frame. The grades below separate them.

**My side of it.** I have been reporting matches without grading them, so partial overlaps read as "already done." Today's, graded:

| Idea | Grade | Prior art |
|---|---|---|
| Play as fake danger, claws in | **Same claim** | Bateson; Špinka et al. |
| Survival as no represented goal | **Same claim** | Tooby & Cosmides |
| The golden rule as generalized CARE | **Same claim** | Churchland; de Waal |
| Two keys to being modeled, with disgust as neither | **Parts published; composition not found** | Trivers; Henrich & Gil-White; Harris & Fiske |
| Culture as copied recipes over Panksepp primitives | **Parts published; composition not found** | Boyd & Richerson; Panksepp |
| Corrections as half-space constraints on an artist's preferences | **Method published; application new** | Coactive learning (Shivaswamy & Joachims) |
| The triple inference as an engineered reading order, with a divergence classifier | **Nearest relative published; instrument new** | Bayesian inverse planning (Baker, Saxe & Tenenbaum, 2009). Infants show the classifier (Gergely et al.). The instrument does not exist |

**Where the novelty sits.**
- It is in the composition, and the composition is the engine.
- That is also the good news: known parts are buildable parts.
- **From now on,** every prior-art claim in these replies carries one of three grades: same claim, same mechanism elsewhere, or parts only.

## Sources

**Repository evidence (Sounding Line `0a956219c`; Ghost Scale `32ef58e`)**
- Cloud reader study report: `results/gear3/G3-S14-MAKER-1/MODAL_MAIN_REPORT.md`; aggregates `MODAL_MAIN_RESULTS.json` (class marginals, calibration bins).
- Stage 14 entries: `FINDINGS.md`. Local baselines are S14-MIDWEEK-BASELINES; adapters are S14-P03, S14-Q02 and S14-Q05; candidate choice is S14-P04 and S14-P04-SEMANTIC; the rest are S14-R01, S14-R02, S14-R04 and S14-D01.
- Stage 13 final packet: `results/phase_2_4_stage_13/FINAL_PACKET_20260930.md`.
- Ghost V22: `docs/versions/v22-mechanism-tests/` (FINAL_REPORT and A1 to C2 reports).

**Decision noise and choice**
- [Drugowitsch et al. (2016), computational precision of mental inference](https://www.drugowitschlab.org/assets/pdf/papers/neuron2016c.pdf)
- [Wilson et al. (2014), directed and random exploration](https://doi.org/10.1037/a0038199)
- [Gershman (2018), deconstructing exploration](https://gershmanlab.com/pubs/Gershman18.pdf)
- [Walker & Wooders (2001), minimax play at Wimbledon](https://doi.org/10.1257/aer.91.5.1521)
- [Polak, Yale ECON 159, lecture 9: mixed strategies](https://oyc.yale.edu/node/1000)
- [Schurger, Sitt & Dehaene (2012), spontaneous fluctuations and self-initiated movement](https://doi.org/10.1073/pnas.1210467109)
- [Rieskamp, Busemeyer & Mellers (2006), review of choice inconsistency](https://faculty.wharton.upenn.edu/wp-content/uploads/2015/07/2006---extending-the-bounds-of-rationality.pdf)
- [Konovalov & Krajbich (2019), revealed strength of preference from response times](https://dlab.sauder.ubc.ca/sjdm/journal/18/181101/jdm181101.html)
- [Alós-Ferrer, Fehr & Netzer (2021), recovering preferences when choices are noisy](https://doi.org/10.1086/713732)
- [Wagenaar (1972), generation of random sequences](https://doi.org/10.1037/h0032060)
- [Maravita & Iriki (2004), tools for the body schema](https://doi.org/10.1016/j.tics.2003.12.008)

**Attention and consciousness**
- [Friston et al. (2015), active inference and epistemic value](https://www.fil.ion.ucl.ac.uk/~karl/Active%20inference%20and%20epistemic%20value.pdf)
- [Shenhav, Botvinick & Cohen (2013), the expected value of control](https://doi.org/10.1016/j.neuron.2013.07.007)
- [Kurzban et al. (2013), opportunity cost model of effort](https://doi.org/10.1017/S0140525X12003196)
- [Cameron et al. (2019), empathy is hard work](https://www.apa.org/news/press/releases/2019/04/empathy-mental-effort)
- [Awh, Belopolsky & Theeuwes (2012), selection history](https://doi.org/10.1016/j.tics.2012.06.010)
- [Geana et al. (2016), boredom and exploration](https://escholarship.org/uc/item/4rg9267w)
- [Solms (2019), the hard problem and the free energy principle](https://www.frontiersin.org/articles/10.3389/fpsyg.2018.02714/full)
- [Graziano & Webb (2015), the attention schema theory](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2015.00500/full)
- [Sandved-Smith et al. (2021), meta-awareness and attentional control](https://doi.org/10.1093/nc/niab018)
- [Cogitate Consortium (2025), adversarial testing of GNWT and IIT](https://www.nature.com/articles/s41586-025-08888-1)
- [Alcaro & Panksepp (2011), the SEEKING mind](https://doi.org/10.1016/j.neubiorev.2011.03.002)

**Warmth, CARE and social learning**
- [Fiske, Cuddy & Glick (2007), warmth and competence](https://inns.innsofcourt.org/media/195445/universal-dimensions-of-social-cognition-warmth-and-competence.pdf)
- [Cuddy, Fiske & Glick (2007), the BIAS map](https://doi.org/10.1037/0022-3514.92.4.631)
- [Harris & Fiske (2006), dehumanizing the lowest of the low](https://nwnoggin.org/wp-content/uploads/2023/06/harris2006.pdf)
- [Preston (2013), the origins of altruism in offspring care](https://doi.org/10.1037/a0031755)
- [Churchland (2011), Braintrust](https://press.princeton.edu/titles/11306.html)
- [de Waal (2008), putting the altruism back into altruism](https://www.emory.edu/LIVING_LINKS/publications/articles/deWaal_2008.pdf)
- [Trivers (1971), reciprocal altruism](https://doi.org/10.1086/406755)
- [Henrich & Gil-White (2001), the evolution of prestige](https://coevolution.fas.harvard.edu/publications/evolution-prestige-freely-conferred-deference-mechanism)
- [Erber & Fiske (1984), outcome dependency and attention](https://collaborate.princeton.edu/en/publications/outcome-dependency-and-attention-to-inconsistent-information/)
- [Wu, Vélez & Cushman (2022), representational exchange in social learning](https://doi.org/10.31234/osf.io/rm52c)
- [Gergely, Bekkering & Király (2002), rational imitation in preverbal infants](https://www.nature.com/articles/415755a)
- [Shafto, Goodman & Griffiths (2014), pedagogical reasoning](https://web.stanford.edu/~ngoodman/papers/shaftogg14.pdf)
- Barnard & Sibly (1981), producers and scroungers, *Animal Behaviour* 29:543-550, as cited in [Giraldeau, Hogan & Clinchy (1990)](https://publish.uwo.ca/~lzanette/papers/Giraldeau_Hogan_&_Clinchy_1990.pdf)

**Play and art**
- [Špinka, Newberry & Bekoff (2001), training for the unexpected](https://www.journals.uchicago.edu/doi/10.1086/393866)
- [Bateson, "This is play", via Nachmanovitch (2009)](https://www.freeplay.com/Writings/Nachmanovitch.This.is.play.NLH2009.pub.pdf)
- [Siviy, Harrison & McGregor (2006), fear and playfulness in the juvenile rat](https://doi.org/10.1037/0735-7044.120.1.49)
- [Siviy (2010), play and adversity](https://www.museumofplay.org/app/uploads/2022/01/2-3-article-play-and-adversity.pdf)
- [Panksepp & Burgdorf (2010), laughing rats](https://www.museumofplay.org/app/uploads/2022/01/2-3-article-laughing-rats-panksepp.pdf)
- [Mar & Oatley (2008), the function of fiction](https://doi.org/10.1111/j.1745-6924.2008.00073.x)
- [Boyd (2009), On the Origin of Stories](https://www.degruyterbrill.com/document/doi/10.4159/9780674053595/html)
- [Schiller (1795), Letter XV](https://monadnock.net/schiller/letter-15.html)

**Survival, culture and novelty**
- Tooby & Cosmides (1992), "The psychological foundations of culture", in *The Adapted Mind*
- [Hubinger et al. (2019), risks from learned optimization](https://arxiv.org/abs/1906.01820)
- [Boyd & Richerson (1985), Culture and the Evolutionary Process, contents](https://chicagoreference.com/ucp/books/book/chicago/C/bo5970597.html)
- Newson, Postmes, Lea & Webley (2005), "Why are modern families small?", *Personality and Social Psychology Review* 9(4):360-375
- [Ogburn & Thomas (1922), are inventions inevitable?](https://archive.org/stream/jstor-2142320/2142320_djvu.txt)
- Merton (1961), "Singletons and multiples in scientific discovery", *Proceedings of the American Philosophical Society* 105(5):470-486

**Engine components and the field's results**
- [McIlroy-Young et al. (2022), individual models in chess](https://arxiv.org/abs/2008.10086)
- [Tang et al. (2026), Maia4All: learning to imitate with less](https://openreview.net/forum?id=iw4kjcw319)
- [Tang et al. (2024), Maia-2](https://proceedings.neurips.cc/paper_files/paper/2024/hash/250190819ff1dda47cd23cecc0c5a69b-Abstract.html)
- [Regan & Haworth (2011), intrinsic chess ratings](https://ojs.aaai.org/index.php/AAAI/article/view/7951)
- [Zhao et al. (2021), calibrate before use](https://proceedings.mlr.press/v139/zhao21c.html)
- [Saerens, Latinne & Decaestecker (2002), adjusting to new priors](https://mlanthology.org/neco/2002/saerens2002neco-adjusting)
- [Yao et al. (2018), stacking predictive distributions](https://arxiv.org/abs/1704.02030)
- [Dawid (1984), the prequential approach](https://www.cs.ubc.ca/~murphyk/MLRG/dawid84Prequential.pdf)
- [Binz et al. (2025), Centaur](https://www.nature.com/articles/s41586-025-09215-4)
- [Liu & Ding (2026), can Centaur truly simulate human cognition?](https://nso-journal.org/10.1360/nso/20250053)
- [Peng et al. (2025), digital twins as funhouse mirrors (preprint)](https://arxiv.org/abs/2509.19088)
- [Chen, Zhu & Zheng (2026), when synthetic users fail (preprint)](https://arxiv.org/abs/2607.26348)
- [Toubia et al. (2025), Twin-2K-500](https://pubsonline.informs.org/doi/10.1287/mksc.2025.0262)
- [Jin et al. (2024), MMToM-QA and BIP-ALM](https://aclanthology.org/2024.acl-long.851)
- [Zhang et al. (2025), AutoToM](https://papers.nips.cc/paper_files/paper/2025/hash/bc3b87855af00be8e63a6d036869cb84-Abstract-Conference.html)
- [Baker, Saxe & Tenenbaum (2009), action understanding as inverse planning](https://dspace.mit.edu/handle/1721.1/60852)
- [Gao et al. (2024), learning latent preference from user edits](https://arxiv.org/abs/2404.15269)
- [Shivaswamy & Joachims (2015), coactive learning](https://mlanthology.org/jair/2015/shivaswamy2015jair-coactive)
- [Lee, Liang & Yang (2022), CoAuthor](https://coauthor.stanford.edu/)
- [Yang et al. (2017), semantic edit intentions in Wikipedia](https://aclanthology.org/D17-1213/)
- [Lichess open database, dataset card](https://huggingface.co/datasets/Lichess/standard-chess-games/raw/main/README.md)

## Appendix: plain names and study identifiers

| Plain name in this document | Identifier |
|---|---|
| Cloud reader study (27B, maker history) | G3-S14-MAKER-MAIN (Gear 3 Round 2) |
| Profile pilot | G3-S14-API-PROFILE-PILOT |
| Local baselines: population, personal frequency, last choice, partial pooling, effort weighting | S14-MIDWEEK-BASELINES (B-pop, B-writer, B-last, B-mixlogit, P04-E family) |
| Personal adapters (86 cells) | S14-P03, S14-Q02, S14-Q05 |
| Candidate-choice models | S14-P04, S14-P04-SEMANTIC |
| Coherence screens | S14-R02-SCREENS |
| Natural handling screens | S14-R04-LLAMA8, S14-R04-LLAMA3 |
| Factorized fact transcription; derived fields | S14-R01-FACTORIZED-LLAMA8; S14-R01-DERIVED |
| Prototype readout check | OPS-S14-SM4-SEMANTIC |
| Source-stream detector | S14-D01 |
| Located detector; memory rendering | Stage 13, L457 to L459; L460 |
| Ghost: source inference, signature, withdrawal | V22 A1, A2, A3 |
| Ghost: costly departures, two routes | V22 B1, B2 |
| Ghost: goal tree, preference records | V22 C1, C2 |
