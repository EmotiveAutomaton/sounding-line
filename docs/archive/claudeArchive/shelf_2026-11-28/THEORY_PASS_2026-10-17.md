# Theory pass, 17 October: the lens, the humility, and where the person might be

*Analyst prompts for the curator's verbal walkthrough, 17 October 2026, morning PDT, answering the 04:52 request.*

*Read against Sounding Line `bffa4925f` (04:30), Ghost Scale `a77c84113` (04:49) and ToMpathy `codex/0.3-engine` `82789fd` (15 October; nothing newer is pushed).*

*Questions only; specs follow your walkthrough. Every suggested answer is mine and is labeled as a suggestion. Where the literature comes from the research pass, "read" means a source was fetched and read, and preprints are marked.*

## Three things you may not be tracking

1. **The full-scale forecaster behind our handling nulls could never have seen taste.** Its per-writer part is four intercepts, with no writer-specific slope anywhere. Planted content taste and planted habit were invisible to it at every size tested, including sizes a perfect knower would have profited from. The lenses that could see taste ran only on picking, with about 340 choices from 45 writers, and came back unresolved (prompt 1).
2. **Ghost's N2 stop hides a more specific result.** In point estimates read after the fact, response-time weighting beats the matched-tempering reader Ghost already runs by more than the margin in 25 of 124 settings. All of them have informative timing, and it loses only where context drives the uninformative choices (prompt 3).
3. **The engine's question gate admits non-binary questions at any accuracy.** It recorded tone change as "admitted" at 6.5% on Haiku, and themes as "admitted" despite a failed empty-set class. Thursday's preview is safe only while it keeps to the driver's question list (free move F3).

## The state, really

- **Sounding Line built instruments overnight, not findings.**
  - It finished the full replay, the content features, the saved-forecast decomposition, the paid literal check ($0.04) and one calibration.
  - Of the 31 commissioned cards, 30 have no runner yet. Nine of those need only the replay that's already done.
  - No worker is running now.
  - The largest reader is parked because something else holds 5.6 GB of the 12 GB GPU.
- **Ghost closed three families and is waiting on you for three decisions.**
  - N2 stopped on its pooled rule, N3's literal corrections left its primary unavailable in every setting, and R3 stopped where it predicted it would.
  - N7's second burn-in should land this morning, though a further rung is possible.
  - Four nominations wait on the confirmation schedule.
  - It has charged 85.5 of 285 CPU-hours, about 1.6 workers on average since it opened. Per-study caps and pending decisions are holding it back, not the machine.
- **ToMpathy hasn't pushed since Thursday,** five days before the talk. Ghost's twins also wait on two ToMpathy inputs (driver section 11), which the driver schedules after Thursday unless ToMpathy is ahead by Monday night. V23's twins will probably go unadmitted.
- **On real records and on weighting questions, what works is trust-setting.** Tempering, recalibration and per-person offsets account for most of those gains. The clear information gains are constructed: a stated root cue (R4), the cost of withdrawing attention (R2) and a contingency probe (N4b). Information about a real person beyond trust-setting is small, unresolved, or hasn't been looked for at scale with a lens that could show it (prompt 2).

You asked whether we're still grinding to find the secrets. Yes, but the grind just turned. The likeliest place for one, a writer's own taste carried across sessions, has been examined with a capable lens only on about 340 choices from 45 writers, where it came back unresolved. It has never been examined on the full roster of 16,855 decisions. That's better news than another null.

**Secrets in hand, all qualified:**
- **Projection is the recurring failure.** Readers forecast their own habits, and recalibrating to population rates fixes most of it.
- **Trust-setting does most of the work** (prompt 2).
- **A stated purpose is a strong way in,** in worlds built to spec.
- **Process records pick people out elsewhere,** in chess and in essay keystrokes.

**Secrets still hidden, each with a cheap first test:**
- **Do writers differ in taste at all?** D2's hierarchical logit can run on the full roster, on features that already exist.
- **Does timing show how strongly a real writer prefers something?** D17 runs on the finished replay.
- **Do edits reveal what a writer protects?** D4, D14 and D22, which wait behind P3.

## The prompts at a glance

1. What did our personal-signal nulls actually rule out?
2. Is most of what works just humility?
3. Does the "how" show the "what", and which "person" does G197 mean?
4. Was "useful" set where only an oracle could clear it?
5. What should the essays make a reader do with a panel: believe it, or check it?
6. Is a correction a constraint or a vote?
7. Where would taste show: in accepting, in picking, or in editing?
8. Do we need to know why, to predict what?
9. Habit: is it a value-free kernel, and can we ever see it?
10. N7 lands this morning. Before you see it, what would each outcome mean?
11. What does a reader that can't say "nothing here" tell us?
12. Are our guards producing more "unavailable" verdicts than answers?
13. Do you want confirmed results before Thursday?
14. N4c and T4's sensitivity: define them now, or defer them?

## Prompts, most interesting first

### 1. What did our personal-signal nulls actually rule out?

**What came in.**
- **The calibration.** Sounding Line planted three kinds of personal effect into the real CoAuthor records (61 writers, 1,399 sessions, 16,855 decisions). Each went into a random half of the writers, at five sizes with ten worlds per size, and the unchanged forecaster was refit ([V1 report](https://github.com/EmotiveAutomaton/sounding-line/blob/bffa4925f999b56a540851a10fe4b85df6bc7934/results/phase_2_4_stage_15/DRIVE/V1_PHASE0.md)).
  - **A constant accept offset** was recovered only at the largest size, 0.8 log-odds, in 10 of 10 worlds.
  - **Content taste** was a writer-specific sign times the similarity between the offered suggestions and that writer's earlier sessions on other prompts. It was recovered in 0 of 40 nonzero worlds.
  - **Habit,** the average of the last three choices, was also recovered in 0 of 40.
  - **No false positives** came from the 30 null worlds.
- **The code says why.** The forecaster is one pooled multinomial model plus four per-writer intercepts with their own shrinkage ([`phase0.py`](https://github.com/EmotiveAutomaton/sounding-line/blob/bffa4925f999b56a540851a10fe4b85df6bc7934/runners/next_round/phase0.py), [`baselines.py`](https://github.com/EmotiveAutomaton/sounding-line/blob/bffa4925f999b56a540851a10fe4b85df6bc7934/runners/stage14_midweek/baselines.py)). A writer-specific slope has nowhere to live, so the taste arm's 0 of 40 was built in. What the calibration measured is how much it misses.
- **What was on the table at 0.8** (the two gains use slightly different baselines, so compare ranges, not ratios):

  | Planted effect | Perfect knower's gain (half-Brier) | Fitted forecaster's gain |
  |---|---|---|
  | Constant offset | 0.007 to 0.014 | 0.002 to 0.004 |
  | Content taste | 0.005 to 0.011 | −0.001 to 0.0004 |

- **Capable lenses did run, on picking, at small n.** S14-P04 fit a candidate-level panel logit with two or four random-coefficient classes, after a planted heterogeneous-choice ruler passed. A semantic-feature rerun and the S14-P03 adapters trained on each writer's earlier prose followed. All of them ran on the Stage 14 reader cohort (324 to 341 candidate choices from 43 to 45 writers) and came back unresolved, not negative (FINDINGS, S14-P04, S14-P04-SEMANTIC and the S14-P03 cells).

**Suggested answer.** At full scale they ruled out one thing: a large, stable difference in how accept-prone writers are, hiding unseen. The capable lenses ruled out nothing at their n. So taste and habit, the two places your own account puts values, have never been read at full scale. Section 5 of the triple inference files three of your lines:
- drives show up through "long-term stochastic views of your behaviour";
- habit "could preserve traces of persistent motivational organization";
- "It's noise. It looks like noise, but it's the noise of habit."

The planted taste is a crude version of that cross-episode residue, and the forecaster had nowhere to put it.

**Two filed claims need a qualification.**
- **G197's evidence clause** says the outcome channels "resolve no personal advantage (test, S14-P04)". S14-P04 is unresolved at small n, and the full-scale forecaster couldn't see taste at all, so G197 has no project evidence on the "what" side either way.
- **"Records, not readers, are the bottleneck"** is mine, from yesterday's pass. For handling at full scale, the planted record carried the taste and the reader couldn't hold it. For picking, capable readers ran and couldn't resolve at about 340 choices, which fits thin records at that n. So it was the reader at scale and the records at small n.

**Neighbors.**
- **Recommender systems.** User and item offsets carry much of the signal: "Since biases tend to capture much of the observed signal, their accurate modeling is vital" ([Koren, Bell & Volinsky, 2009](https://ieeexplore.ieee.org/document/5197422), read). The remaining interaction is learned through a few shared taste dimensions, not free per-user slopes.
- **Survey prediction.** Once each question's average answer is removed, how a person departs on particular questions outweighs their stable overall tendency by about 8.9 to 1 ([Ahn, Mao & Lee, 2026](https://arxiv.org/abs/2608.29455), preprint, abstract read). If writing behaves like that, the personal signal sits in the interaction our forecaster lacks.

**Pre-mortem on the obvious fix** (a taste term inside D2's hierarchical logit):
- **Circularity.** If we plant lexical overlap and model lexical overlap, recovery is guaranteed and means nothing. "A plasmode can refute a universal claim about an estimator but cannot certify one" ([Karim, 2026](https://arxiv.org/abs/2609.26186), preprint, abstract read). Plant in one representation and read with another.
- **Sparsity.** The median writer has 81 decisions; 34 of 61 have fewer than 100, and the busiest has 2,486. In a Monte Carlo study of risky choice, estimates from 100 observations per person explained "barely ten percent" of between-person variance, where the true parameters would explain 60 to 70 percent ([Wilcox, 2007](https://www.uh.edu/econpapers/RePEc/hou/wpaper/2007-01.pdf), read).
  - Prefer a few shared taste dimensions with partial pooling over 61 free slopes.
  - Test the variance of the taste term directly, not only its forecast gain.
- **The wrong target.** Taste may not live in whether a writer accepts at all (prompt 7).

### 2. Is most of what works just humility?

**What came in.**
- **Ghost N2.** A reader that only lowers its confidence, with no timing at all, beats the everything-is-preference reader by more than the margin in 47 of 124 settings. Response-time weighting does so in 50 by the same reading (48 of 120 nonstructural settings by Ghost's pooled count), and 45 of those 50 are settings where tempering alone also clears the margin.
  - Where timing carries no information, the two readers are the same: 18.534 against 18.538 nats in the largest such setting.
  - Matched tempering raises the naive reader's likelihood to one constant power, the average of the timing reader's weights. This is my equal-batch reading of that reader, which Ghost already runs ([N2 diagnostics](https://github.com/EmotiveAutomaton/ghost-scale-sim/blob/a77c841130007ecb1b9354ee0e8306521a8f5c94/results/v23/n2-decision-review/README.md)). It's descriptive and after the fact.
- **Ghost R3.** Generic tempering reproduces at least half of effort weighting's narrowing in all 24 relevant-cost settings ([R3](https://github.com/EmotiveAutomaton/ghost-scale-sim/blob/a77c841130007ecb1b9354ee0e8306521a8f5c94/docs/versions/v23-research-division/R3_REPORT.md)).
- **Ghost N5.** Its nominated 0.95-nat gain is a rescaling by supplied population rates that "algebraically recovers the base-rate predictor" ([N5](https://github.com/EmotiveAutomaton/ghost-scale-sim/blob/a77c841130007ecb1b9354ee0e8306521a8f5c94/docs/versions/v23-research-division/N5_REPORT.md)).
- **Sounding Line V2.** Recalibration cuts the cloud reader's calibration error from 0.123 to 0.005 with no history, and the recalibrated reader still adds nothing over the backbone ([V2](https://github.com/EmotiveAutomaton/sounding-line/blob/bffa4925f999b56a540851a10fe4b85df6bc7934/results/phase_2_4_stage_15/DRIVE/V2.md)).
- **Ghost N3.** The one family built without humility, where every correction was a hard constraint, lost its primary in all 96 settings to empty support (prompt 6).
- **Real people.** The one personal win is a base rate: a writer's own frequencies beat population rates by 0.017 half-Brier [0.008, 0.026].
- **Outside the project.**
  - A frequency-plus-recency rule predicted people's next locations better than an LLM reading the same history: 0.330 against 0.185 ([Wang et al., 2026](https://arxiv.org/abs/2609.09609), preprint, read).
  - Gmail's personal language model worked best blended at weight 0.4 with the global one; alone it was worse ([Chen et al., 2019](https://arxiv.org/abs/1906.00080), read).

**Suggested answer.** On real records and on weighting questions, yes, so far. In practice the theory has been winning as a theory of how much to trust each channel: entry points weighted by reliability, α = n/(n + r), suspicion over signature. The constructed information wins (R4, R2, N4b) are the exception, and they haven't met people yet.

That's respectable company:
- Perception weights cues by their reliability ([Ernst & Banks, 2002](https://doi.org/10.1038/415429a)).
- One temperature parameter is "surprisingly effective" at fixing a modern network's overconfidence ([Guo et al., 2017](https://arxiv.org/abs/1706.04599), abstract read).

But it means we haven't yet shown information about a person beyond trust-setting. Two consequences follow:
- Every weighting claim gets matched tempering as its comparator. Ghost already runs that reader, and V24 can make it the primary contrast.
- Whether the essays present calibration as the reader's first task is your call.

**Pushback, labeled.** If humility becomes the finding, the theory risks being unable to lose, because every gain can be renamed calibration. Keep the test sharp: information means a gain beyond matched tempering and beyond per-person offsets.

### 3. Does the "how" show the "what", and which "person" does G197 mean?

**What came in from N2.**
- **The design's own prediction.** Prediction 2 reads "response-time weights at least a quarter when s_RT ≥ 1, and nothing at 0", where s_RT = 0 means timing carries no preference information.
- **Against the naive reader, that control fails.** With s_RT = 0, 15 of 40 settings still gain more than the margin. That's the tempering in prompt 2.
- **Against matched tempering, half the prediction holds exactly and half holds partly** (point estimates, read after the fact):
  - Response-time weighting adds more than 0.02 nats in 25 of 124 settings. All 25 have informative timing, in the near-tie, mixed-strategy and spontaneous classes. None has s_RT = 0, so the "nothing at 0" half holds.
  - It loses by more than 0.02 in 4 settings, all where context drives the uninformative choices.
  - The largest timing-specific gain is about 6 nats per case, at a three-quarter uninformative share, 128 records and high choice precision. There the timing reader is nearly exact: a loss under 0.001 nats per case, against about 6.2 to 6.5 for tempering.
  - The "at least a quarter" half holds only partly. Measured against the gap tempering leaves, timing recovers a quarter of it in 27 of 35 eligible settings; measured against the full gap to the exact reader, in 13 of 41.
- **Why the frozen stop said otherwise.** Settings with standard errors as small as 1e-158 swamped the pooled model. An inverse-variance weight of 1/(1e-158)² is about 1e316, beyond the largest double-precision number (about 1.8e308). That's worth an overflow check (F4).

**What came in from outside.**
- **In models, timing helps most where choices saturate.** "For queries with strong preferences ("easy" queries), choices alone provide limited information, while response times offer valuable additional insights into preference strength" ([Li et al., NeurIPS 2024](https://arxiv.org/abs/2409.05798), read). And "even when every subject chooses the same alternative, we can still rank them based on their RTs" ([Konovalov & Krajbich, 2019](https://dlab.sauder.ubc.ca/sjdm/journal/18/181101/jdm181101.html), read).
- **In real data, the gains are modest and placed differently.**
  - Response times lifted out-of-sample prediction from 73.8% to 80.7% ([Alós-Ferrer, Fehr & Netzer, 2021](https://doi.org/10.1086/713732), working paper read). Those authors locate the need for timing near indifference.
  - Another study's gain was "small for the case in which items have very similar or very different values" ([Clithero, 2018](https://doi.org/10.1016/j.jebo.2018.02.007), abstract read).
- **Timing mostly tracks how hard a choice is.** "After controlling for discriminability (that is, strength-of-preference), there is no evidence that one type of choice is systematically faster than the other" ([Krajbich et al., 2015](https://doi.org/10.1038/ncomms8455), abstract read). Display time in the field showed "no general, direct relationship" with usefulness ([Kelly & Belkin, 2004](https://doi.org/10.1145/1008992.1009057), read).
- **"The person" splits three ways, with different winners:**
  - **Identity:** process wins. On the same writers, attribution F1 was 90.2 from keystrokes against 50.2 from text ([Plank, 2018](https://aclanthology.org/W18-1113), read).
  - **The next choice:** outcome history wins. In code completion, a developer's own past acceptance ratio was worth 0.065 accuracy and their timing habits 0.003 and 0.014 ([Jiang et al., 2026](https://arxiv.org/abs/2601.21379), preprint, read).
  - **Traits:** text wins. "User traits are disclosed to a larger degree in written text" (Plank, 2018).
- **The stable part of writing process looks motor.** "Most keystroke-derived writing process features should not be treated as stable individual traits"; the stable ones were within-word and word-initial insertion timings (Babalola et al., EDM 2026, pp. 256-266, read).

**Suggested answer.** Restate G197 conditionally:
- Process identifies **who**.
- Timing can tell a reader **which choices to believe**, and N2 shows that pattern in part, in constructed worlds.
- Neither shows yet **what someone values**.

So the "what" can become visible through the "how", but only where uninformative choices have a timing signature. When context drives them, timing weights hurt.

The CoAuthor test is real and could go either way:
- There are 16,719 observed selection or close times, with a median of 6.5 seconds and an interquartile range of 3.9 to 10.6.
- Latency includes reading up to five suggestions, so reading time has to be modeled.
- Motor timing should be taken out so a "process wins" result can't be biometrics.
- Card D17 needs only the replay.

**For your call (statistics).** V23 can't change N2's stop after seeing results. Two options:
- **(a)** Record the matched-tempering reading as descriptive and leave N2 stopped.
- **(b)** Declare a V24 N2b on fresh worlds. Its primary would be response-time weighting minus matched tempering. It would ask for a gain "in at least u of the n settings where timing is informative", a partial-conjunction test, or for the share of settings above the margin, rather than a pooled mean ([Mathur & VanderWeele, 2019](https://doi.org/10.1002/sim.8057), abstract read). By the research pass's reading of e-LOND's guarantee, which the paper itself doesn't address, a new hypothesis at the next index stays valid if its evidence comes only from fresh worlds ([Xu & Ramdas, 2024](https://arxiv.org/abs/2311.06412), read).

**Suggested:** (a) now, (b) in V24.

### 4. Was "useful" set where only an oracle could clear it?

**What came in.**
- **The screen is large relative to everything else.** The useful-gain screen on real data is 0.01 half-Brier. The whole backbone gains 0.021 to 0.024 over population rates, so the screen asks any add-on for 40 to 50% of everything the backbone does.
- **A perfect knower barely clears it.** At the largest planted effects, a perfect knower gains 0.007 to 0.014 for an offset and 0.005 to 0.011 for taste. A reader that knew a strong planted taste exactly would clear our "useful" bar in some worlds and miss it in others.
- **The gain shrinks fast with effect size.** Brier gains are second order in the planted effect, so at 0.4 log-odds a perfect knower gets roughly a quarter as much, and nothing could pass the screen.
- **The rare class is nearly invisible.** One handling class is 0.8% of decisions, and Brier is close to blind to improvements on it, where log loss is not.
- **Ceilings in other fields.** Economists report "completeness": the share of the achievable error reduction a model gets, "defined for a fixed feature set X". In one of their tasks, an absolute gain of 0.0008 was 14% of what was achievable ([Fudenberg, Kleinberg, Liang & Mullainathan, 2022](https://doi.org/10.1086/718371), read). Neuroscience reports "both the observed accuracies and the noise ceiling" ([Lage-Castellanos et al., 2019](https://doi.org/10.1371/journal.pcbi.1006397), read).
- **An exact identity, from the research pass.** A perfect forecaster's expected half-Brier is half the probability that two independent repeats of the same decision disagree.
  - The backbone's 0.270 is what a perfect knower would score on writers who agree with themselves only 46% of the time.
  - In risky choice, people reverse themselves on repeats "of the order of 20 to 30 per cent" ([Loomes, Moffatt & Sugden, 2002](https://web.mit.edu/astomper/www/papers/randomeff/randomeff2.pdf), read).
  - If writers reversed themselves that often and no more, the backbone would be about 12 to 17% complete. That's an illustration, not a measurement.

**Suggested answer.** Split the two questions the screen has been doing double duty for:
- **"Is there a personal effect?"** That's an existence test: an interval above zero, or a variance test on the taste term, in a lens that can see it. The theory needs this one.
- **"Is it worth building?"** That's a usefulness test, best reported as completeness against a measured ceiling, with log loss beside Brier. The product needs this one.

The ceiling is measurable:
- About 10,700 CoAuthor decisions are on prompts the writer had already written on, so near-repeats exist. They bias a ceiling both ways: context differences inflate it, and memory deflates it.
- A small re-presentation probe would give exact repeats.

**Caution.** Zero recoveries in 30 null worlds is what you'd see 47% of the time even with a 2.5% false-positive rate, so the null cells show the instrument isn't wildly loose, not that it's tight. They also show a price: 26 of the 30 null intervals sit wholly below zero. Where there's nothing to find, the fitted forecaster loses to a refitted population forecast.

### 5. What should the essays make a reader do with a panel: believe it, or check it?

**What came in.**
- **Explanations can raise acceptance regardless of correctness.** In a study of AI-assisted decisions, explanations "increased the chance that humans will accept the AI's recommendation, regardless of its correctness" ([Bansal et al., CHI 2021](https://arxiv.org/abs/2006.14779), abstract read).
- **Forcing people to think works, and they dislike it.** Cognitive forcing "significantly reduced overreliance compared to the simple explainable AI approaches". Yet people "assigned the least favorable subjective ratings to the designs that reduced the overreliance the most" ([Buçinca, Malaya & Gajos, 2021](https://arxiv.org/abs/2102.09692), abstract read).
- **Explanations help when they make checking cheap.** Where explanations fail, it may be because they don't sufficiently reduce "the costs of verifying the AI's prediction" ([Vasconcelos et al., 2023](https://arxiv.org/abs/2212.06823), abstract read).
- **Today's results point the same way.**
  - What works is trust-setting (prompt 2).
  - The forecaster couldn't see taste (prompt 1).
  - Readers can't say "nothing here" (prompt 11).

**Suggested answer.** Structure each essay so it makes checking its panel cheap rather than making the panel persuasive. Each essay would:
- show the reader where that panel's evidence sits on the page;
- say what would change the reading;
- say what the panel can't see yet.

That carries the talk plan's badges and "untested" defaults into the essays. The words are yours.

**Pre-mortem.** The essays are also the pitch, and a verification-first structure can read as less exciting. Buçinca's result says people will like it less, which is a real cost for a launch.

### 6. Is a correction a constraint or a vote?

**What came in.**
- **N3's result.** N3 treated each correction as a hard constraint, a half-space the preference must lie in. At finite precision some corrections point against the true preference, so the intersection emptied the catalog in at least one world of every setting. 62,209 of 98,304 predictions (63%) are unavailable, and the primary is unavailable in all 96 settings ([N3](https://github.com/EmotiveAutomaton/ghost-scale-sim/blob/a77c841130007ecb1b9354ee0e8306521a8f5c94/docs/versions/v23-research-division/N3_REPORT.md)).
- **What the theory says now.** "Under a linear model of preference a comparison is one constraint, a half-space the preference vector must lie in". That's the analyst's gloss on your 14 October "more constraints".
- **The robotics view.** Hard constraints are the "highly rational (β → ∞)" limit of treating a correction as a noisy choice ([Jeon, Milli & Dragan, 2020](https://arxiv.org/abs/2002.04833), read). Coactive learning lets each piece of feedback carry slack, so a bad correction costs regret instead of emptying anything ([Shivaswamy & Joachims, 2015](https://doi.org/10.1613/jair.4539), read).
- **Misspecification is a known blind spot.** Learners "reason about which hypothesis might be correct, and not whether any of the hypotheses are correct". A per-correction confidence can flag corrections aimed at something the model lacks ([Bobu et al., 2020](https://arxiv.org/abs/2002.00941), read). Their limits:
  - "confusing misspecification for slight noise in the human input";
  - a confidently wrong answer when the missing goal correlates with a modeled one.

**Suggested answer.** A vote with a weight. Keep "more constraints" as the intuition, since a correction says less than a full vector, and drop "must lie in".

The more interesting reading is about corrections nothing can satisfy:
- **In N3 itself, emptiness was noise.** No unmodeled goal was planted, so emptiness says nothing about one.
- **Calibrated, it becomes a signal.** Score each correction against the best hypothesis, plant corrections driven by a goal outside the catalog, and see whether the scores separate the two.
- **If they do,** that's deviation in the theory's second sense, a departure from the reconstructed process, working as a detector of a set point outside the reader's hypothesis space.
- **Neighbors make the same move.** In brains, an outcome's influence depends on the prediction error and on "the probability of a fundamental change in the process by which outcomes are generated" ([Nassar et al., 2010](https://pmc.ncbi.nlm.nih.gov/articles/PMC2945906), abstract read). In statistics it's called prior-data conflict ([Evans & Moshonov, 2006](https://doi.org/10.1214/06-BA129)).

**Your call.** A V24 N3b with soft corrections as the primary and a planted out-of-catalog goal as its misspecification arm.

### 7. Where would taste show: in accepting, in picking, or in editing?

**What came in.**
- **Handling is a fixed menu,** and fixed menus reveal propensities.
- **Parallel suggestions are probably near-ties.** D2 predicts no gain in the most similar quintile.
- **The theory already points at edits.** The analyst's condition in Decision Traces says expertise "should show more in what is edited after acceptance than in which option is taken".
- **Effortful acts carry more value evidence.** On a social feed, the estimated probability that an item was valued was 1.0 given a quote, 0.956 given a retweet and 0.652 given a click ([Milli, Belli & Hardt, 2021](https://arxiv.org/abs/2008.12623), read).
- **Choices stop revealing preferences** under defaults, complexity, inexperience, marketing and choices that play out over time ([Beshears et al., 2008](https://www.nber.org/papers/w13976), read). Rushed choices carried more than twice the own-group bias of unhurried ones (3.1 against 1.4 points), and algorithms trained on them inherited it ([Agan et al., 2023, NBER w30981](https://doi.org/10.3386/w30981), read).
- **Most accepted text survives.** In CoAuthor, 93% of AI-inserted characters reach the final text ([Davalos & Zhang, 2026](https://arxiv.org/abs/2609.17883), preprint, abstract read). What writers do change is the minority and costs effort, which makes it a candidate anchor.
- **The edit-content cards are stuck.** D4, D14 and D22 all wait on P3, the blind native edit references, which aren't built.
- **D2's taste test needs only the content features, which are done.** Sounding Line also lists the reader as a dependency, presumably for a surprisal attribute the taste test doesn't need.

**Suggested answer.** Point the lens at edits:
- Move P3 ahead of the reader-dependent cards.
- Run D2's hierarchical logit now, without the reader attribute and with one added attribute: similarity to the writer's own earlier text.
- Run a planted-taste check matched to D2's target, which is picking rather than V1's accept odds, planted in a different representation from the one D2 reads. That's the target-matched check Sounding Line already says it owes.

**Pre-mortem.**
- P3 needs labels independent of the reader under evaluation (amendment 4 of Sounding Line's review).
- The edit-learning papers mostly learned style and format, largely from simulated users ([Gao et al., 2024](https://arxiv.org/abs/2404.15269), read). Edits revealing goals is still our hypothesis, not a finding.

### 8. Do we need to know why, to predict what?

**What came in.**
- **Ghost R3: prediction arrives long before identification.**
  - At 128 records, inferring the cost role matches the loss of knowing the true role in 18 of 18 settings.
  - Yet the true role reaches 0.9 probability by 32 records in 0 of 36 settings.
- **N4b: one changed contingency separates two of three mechanisms.** It splits a mistaken belief from a learned end (0.149 to 0.179 nats); habit stays aliased.
- **The backbone beats writers' own frequencies** without knowing why anyone accepts anything.

**Suggested answer.** For the engine, no: ship forecasts. For the theory and the essays, yes. ToMpathy's panels make identification claims ("what's on the creator's mind"), and the evidence so far supports prediction. "Conflation between explanation and prediction is common" ([Shmueli, 2010](https://arxiv.org/abs/1101.0891), abstract read). What the evidence supports is a forecast plus a labeled hypothesis about why. How far the essays lean on that is yours.

### 9. Habit: is it a value-free kernel, and can we ever see it?

**What came in.**
- **Our results.**
  - V1: the forecaster missed a planted habit at every size, and it has a single last-choice indicator.
  - N4b: habit stays aliased under one probe.
  - Your filed position: "the noise of habit" carries values once the rest is removed.
- **Habit as a choice kernel.** In the leading computational account, habit is "a recency-weighted average" of past actions, "sensitive only to the history of selected actions, and not to the outcomes" ([Miller, Shenhav & Ludvig, 2019](https://doi.org/10.1037/rev0000120), read).
  - A last-choice indicator is the fastest-decay corner of that kernel ([Wilson & Collins, 2019](https://doi.org/10.7554/eLife.49547), read).
  - Leaving a gradual trace out of a model produced a spurious learning bias that vanished once it was included ([Sugawara & Katahira, 2021](https://doi.org/10.1038/s41598-020-80593-7), read).
  - Past choices can stand in for stable personal differences, which economists call "spurious state dependence" (Heckman, 1981, in *Studies in Labor Markets*, introduction read).
- **Human habit is hard to show.**
  - Five habit-induction experiments failed. "Current outcome-devaluation tasks tap predominantly into goal-directed control" ([de Wit et al., 2018](https://doi.org/10.1037/xge0000402), read).
  - A four-lab study found "no statistical evidence for a main effect of the amount of training" ([Pool et al., 2022](https://doi.org/10.1101/lm.053413.121), read).
  - Habit did appear after 20,000 trials, but only when people were "forced to respond at low latencies" ([Hardwick et al., 2019](https://doi.org/10.1038/s41562-019-0725-0), read).

**Suggested answer.**
- **Engine.** Add a choice kernel to the backbone, a decaying average of the writer's recent choices with its own weight. Recalibrate with two plants: a habit, and a pure-offset null it must not mistake for one.
- **Theory.** Don't let habit be the verdict by elimination. Insensitivity to devaluation mostly indexes weak goal-directed control. Require a positive marker instead.
- **A marker CoAuthor already has: speed.** The fastest twentieth of observed selection or close times are under 1.8 seconds. If habit shows anywhere in writing, it should show more there.

### 10. N7 lands this morning. Before you see it, what would each outcome mean?

**What came in.**
- **The design.** N7 asks how a reader should combine stated values with choices when statements are noisy, flattering and sometimes aspirational. Its primary is choices-only loss minus the loss of a reader that corrects statements by a population-learned shift, at 8 records or fewer.
- **The timing.** The second burn-in had 6 of 8 parts done at 04:49, with a boundary near 06:10 to 06:25 PDT, then assembly. A further rung is possible.
- **I haven't looked** at N7's first-burn-in curve, so these pre-commitments are blind.
- **Outside, stated preferences predict behavior weakly.**
  - Ratings in conversation showed "weak correlations" with preferences people stated in a survey ([Kirk et al., PRISM, 2024](https://arxiv.org/abs/2404.16019), read).
  - Personas built from past behavior predicted privacy decisions at 88.4%, against 71.0% from stated attitudes ([Fawaz et al., 2026](https://arxiv.org/abs/2603.19791), preprint, read).
  - A platform "cannot distinguish these possibilities purely from the user's in-session behavior" ([Kleinberg, Mullainathan & Raghavan, 2024](https://doi.org/10.1287/mnsc.2022.03683), read).

**Suggested answer, as pre-commitments:**
- **If the shift-corrected reader keeps the statements' value,** stated purposes enter the engine as noisy measurements corrected by a learned shift. That supports R4's root-cue path, and it's humility again (prompt 2).
- **If statements mislead even when corrected,** the root cue needs a different trust model before the essays lean on stated purpose.
- **Prediction 4, that aspirational statements predict future choices better than past choices do, is close to built in,** since the generator plants the drift. If it holds, the generator works. If it fails, that's informative: the reader can't use a signal it was handed.

Deciding this now keeps the reading honest when the number arrives.

### 11. What does a reader that can't say "nothing here" tell us?

**What came in.**
- **Neither reader will return an empty theme set.**
  - Qwen answered "care" for 19 of 20 sentences about a rectangular object with no listed theme (FINDINGS, S15-F4-MODELS-QWEN9-Q10).
  - Haiku returned no empty sets either: 0 of 20 ([A0](https://github.com/EmotiveAutomaton/sounding-line/blob/bffa4925f999b56a540851a10fe4b85df6bc7934/results/phase_2_4_stage_15/DRIVE/G3-A0.md)).
- **Haiku fails two questions Qwen passes.**
  - Tone change: 13 of 200 correct, and "same" right once in 100.
  - Contradiction: it said yes to 2 of 100 real contradictions.
  - This may be the paid route rather than the model. The same tone battery passed 200 of 200 on a local model, so check the paid prompt's context path before concluding anything about Haiku.
- **Qwen's fixed-reader prompt fails grammatical person,** which Haiku passes at 199 of 200.
- **Model readers of people flatten them.** LLM "digital twins" were less variable than the humans they modeled in 154 of 164 outcomes, and no more accurate than demographic personas ([Peng et al., 2025](https://arxiv.org/abs/2509.19088), preprint, read).

**Suggested answer.**
- **Theory.** An abstention deficit is projection's cousin: a reader that can't say "nothing here" finds a motive in everything. In HH-READER-CONVERGENCE's terms, "nothing here" is a move neither reader can represent, so no amount of shared context will make them converge on it. LLM abstention is now studied in its own right, as a guard against hallucination ([Wen et al., 2025](https://arxiv.org/abs/2407.18418), abstract read).
- **Instrument.** Route each literal question to a reader that passed it, with identity bound per question. Keep themes off until some reader passes the empty set.

### 12. Are our guards producing more "unavailable" verdicts than answers?

**What came in.** V23's twelve R and N families, plus the conditional N4b study:

| Outcome | Families |
|---|---|
| Nominated | R1, R2, R4, N5 |
| Stopped | R3, as predicted; N2, on its pooled rule |
| Unavailable on an empty cell | N3 (its support); N6 (one world with no eligible target in 2 of 108 settings) |
| Capped or deferred on CPU | N1, N4 |
| Running | N7 |
| Not admitted | N8 |
| Conditional study complete | N4b |

None of the four twins is admitted, and in Sounding Line all four reader attempts stopped on apparatus.

The tools exist:
- A variance floor stops near-zero-error cells from dominating a pool. SAM's added constant is one example ([Tusher, Tibshirani & Chu, 2001](https://doi.org/10.1073/pnas.091062498), read).
- Meta-analysts report the proportion of true effects above a threshold, which can "detect some large effects despite an apparently null point estimate" (Mathur & VanderWeele, 2019).

**Suggested answer.** Keep the anti-cherry-picking rules and change three design habits for V24:
- **Defined estimands.** Declare estimands that exist in every cell, or declare the handling of empty cells before running.
- **Targeted tests.** Test heterogeneous families as "a gain in at least u of the settings theory picks" or as a share above the margin, not as a pooled mean.
- **Adaptive search.** Search big maps adaptively instead of enumerating them, per yesterday's N1 notes.

### 13. Do you want confirmed results before Thursday?

**What came in.**
- **Four nominations wait on a frozen confirmation order:**
  - R4, a root cue: 0.643 nats;
  - R2, the cost of withdrawing attention: 0.174;
  - R1, the steering signature: 0.031, though its broader prediction failed in 4 of 8 strong settings;
  - N5, projection recalibration: 0.949, algebraic given supplied rates.
- The science cutoff is Wednesday 21 October, 20:04 PDT.

**Suggested answer.** Yes. Freeze the order when N7 reaches its family decision, or by Sunday noon if that comes first. Confirm R4, R2 and R1 in that order, and put N5 last or drop it, since confirming it confirms algebra.

**Pre-mortem.** Confirming best-case constructed settings adds credibility to "the mechanisms work in worlds built to spec". It adds nothing about people, and the talk shouldn't imply otherwise; the talk plan already flags simulated plates titled as human findings.

### 14. N4c and T4's sensitivity: define them now, or defer them?

**What came in.**
- **What Ghost needs before it can run N4c:**
  - the generator;
  - the intervention information;
  - the learning schedule;
  - the probe order and sham controls;
  - the identification metric;
  - the twelve-setting allocation.
- N4's main grid has capped twice.
- **T4.** Ghost's primary reference is the released 123-rater panel. The 104-rater sensitivity needs the actual exclusion roster, which isn't released, plus a frozen mapping from data to generator. Ghost left that mapping to you.
- **The literature narrows the probes.**
  - Contingency degradation has a standard form, the outcome as likely without the action as with it (Balleine & Dickinson, 2000, *Journal of Neuroscience* 20(23), read). It can only show that a behavior isn't goal-directed toward that outcome.
  - Insensitivity counts as habit only if the probe targets the outcome that actually controls the behavior ([De Houwer et al., 2018](https://doi.org/10.1037/mot0000065), abstract read).
  - Habitual goal selection has its own signature ([Cushman & Morris, 2015](https://doi.org/10.1073/pnas.1506367112), read): people kept choosing goals that had been incidentally rewarded, in four studies.

**Suggested answer.** Defer N4c to V24 as its first study, built with three probes: degradation, a correct-end disturbance with a wrong-end control, and a goal-selection probe. Run no 104-rater T4 sensitivity in V23, since it changes a comparison table, not science. Spend V23's hours on confirmation.

## Free moves: defaults unless you object

These cost nothing and settle no theory, so I'm not asking. Say no to any you don't want.

- **F1. Accept Sounding Line's seven amendments to the drive packet as written** ([review](https://github.com/EmotiveAutomaton/sounding-line/blob/bffa4925f999b56a540851a10fe4b85df6bc7934/docs/design/stage-15/DRIVE_PACKET_REVIEW_20261016.md)). Several fix errors of mine:
  - the four-class Brier formula;
  - "unhovered means unseen", which the review shows is unsupported because CoAuthor allows arrow-key selection;
  - AUC ratios presented as information shares;
  - the cloud-GPU arithmetic, which exceeds G3-F's $25 cap at about $29.
- **F2. Give the reader a GPU window.** Something holds 5.6 GB of the 12 GB card, and the 1.4B reader needs 8,500 MiB free. If it's an idle local model, letting it unload when idle is enough. No other project's worker is touched.
- **F3. Fix the engine's question gate.**
  - The bug: [`admission.py`](https://github.com/EmotiveAutomaton/tompathy/blob/82789fdb50d9366ab9352129b01ee37622554dfa/engine/tompathy_engine/transcribe/admission.py) checks accuracy only for the five binary questions. Any other question passes on valid format alone, which is how tone change was "admitted" at 6.5% and themes despite a failed empty-set class.
  - The fix: apply the accuracy floor to every question, plus Sounding Line's per-class floor.
  - The same gap appears in `Labels.require` in `features/records.py`.
  - Ghost's module gates should cite the fixed version.
- **F4. Check N2's pooled model for floating-point overflow,** with no new runs. Whether to record the matched-tempering reading is prompt 3's call.
- **F5. Compute word surprisal with the word-boundary correction.**
  - The problem: subword models leave out the chance that a word ends where it does, so a spike can land one word late ([Pimentel & Meister, 2024](https://doi.org/10.18653/v1/2024.emnlp-main.1020), read; [Oh & Schuler, 2024](https://aclanthology.org/2024.emnlp-main.202), read).
  - The tool trap: minicons ships with the correction off by default.
- **F6. Make the live map fast by making it small.**
  - **Reader.** Use GPT-2 small in full precision in the Python companion. "The finding that GPT-2-small substantially outperforms GPT-3 is striking" ([Shain et al., PNAS 2024](https://doi.org/10.1073/pnas.2307876121), read). Larger variants give "strictly poorer fits" to reading times ([Oh & Schuler, 2023](https://aclanthology.org/2023.tacl-1.20), read). The theory's own HH-READER-CONVERGENCE text already says a reader built to model people "has to model a human reader rather than an ideal one".
  - **Window.** Score 1,024-token windows at stride 768, visible region first.
  - **Second reader.** Pythia-160M.
  - **No 8-bit weights** until checked against full precision.
  - **Compression progress** after the main map.
  - **Label it honestly.** It shows a model's surprise, not attention, and small models best match less-skilled readers ([Haller, Bolliger & Jäger, 2024](https://arxiv.org/abs/2406.04988), preprint, read).
  - **Measure first.** The research pass estimates 3.5 to 14 seconds a page on a laptop CPU. That's arithmetic, not a measurement, so time one forward pass on the demo machine first. GLTR is the nearest precedent for this kind of display ([Gehrmann, Strobelt & Rush, 2019](https://arxiv.org/abs/1906.04043), read).
- **F7. Change how Sounding Line queues work.**
  - **Skip blocked cards.** When a ranked card's input is blocked, start the next-ranked card whose inputs exist.
  - **Build ahead.** Keep two cards built and validated ahead of whatever is running, so a drained queue never idles the machine until the next six-hour health check.
  - The drive reports Tuesday 20 October and freezes Wednesday 21.
- **F8. Keep quiet hours for the talk.** If the demo runs on the shared machine, run no Sounding Line GPU work and admit no new Ghost work from Thursday 03:30 to 06:30 PDT.

## Background engine work while you write

None of this waits on your answers.

- **Sounding Line**
  - The P4/D1 fit, already its next item.
  - The replay-only cards in rank order with the amendments: D29, D24, D20, D15, D3, D17, D5 and D7. D6 follows once its exposure model is repaired.
  - The healing passes you asked for.
- **Ghost Scale**
  - N7 to its family decision.
  - F4.
  - Its current queue, unchanged.
- **ToMpathy**
  - Thursday's research preview and the speed work you set.
  - F3, F5 and F6.
  - The two twin inputs Ghost is waiting on, only if the driver's Monday-night condition is met; otherwise after Thursday.

Specs for anything your walkthrough changes come after it, as a separate packet.

## What the suggested answers add up to

If you take every suggestion, this week has five instrumental goals:
1. **A lens that can see taste and habit,** checked against planted effects it wasn't built around, before Tuesday's report (prompts 1, 7 and 9).
2. **Edits as the main channel,** which means P3 first (prompt 7).
3. **Matched tempering as the comparator** for every weighting claim, in both programs (prompts 2 and 3).
4. **The first confirmed constructed results** by Wednesday's cutoff, labeled as constructed (prompt 13).
5. **A live map that's fast because it's small,** for Thursday (F6).

The fundamental checks this pass turned up are qualifications to G197, to the half-space sentence and to my "records, not readers". They go into an errata after your walkthrough, not before.

## Dissent

- **Human factors, ecological validity.** CoAuthor's writers were Mechanical Turk workers paid $2.50 a session, choosing among a fixed set of prompts and allowed up to five sessions per prompt ([Lee, Liang & Yang, 2022](https://cs.stanford.edu/~minalee/pdf/chi2022-coauthor.pdf), section 4.3.1, read). Their strongest set point may be finishing the job. A perfect taste lens could find little, and that would be a fact about the setting, not about people.
- **Psychometrics.** Reliability caps validity. Until we measure how consistent writers are with themselves, every usefulness margin is a guess about the ceiling (prompt 4).
- **Statistics, about my own re-reading.** The slope-zero control was declared in N2's spec. The matched-tempering reader was in the frozen code but isn't named in N2's spec or report, and I chose to read both after seeing the stop. Treat prompt 3's pattern as hypothesis-generating until a V24 study declares it on fresh worlds.
- **Machine learning.** Simple global fixes keep beating structured ones in our results and in others'. The structure has to earn its keep beyond them, in efficiency or explanation, which was yesterday's claim and still is.
- **The analyst's record.** On 14 October I read the adapter hint as "what a writer selects predicts what they select; how they write does not". On 16 October I proposed G197, which leans the other way. They aren't strictly contradictory, since typed prose isn't timing, but neither reading rested on a full-scale lens that could see taste. Weigh both lightly.

## Repositories read

Read-only; nothing was launched, changed or pushed from this thread. Literature is linked inline.

- Sounding Line `bffa4925f`:
  - [walkthrough handoff](https://github.com/EmotiveAutomaton/sounding-line/blob/bffa4925f999b56a540851a10fe4b85df6bc7934/results/phase_2_4_stage_15/WALKTHROUGH_HANDOFF_20261017.md);
  - [drive index](https://github.com/EmotiveAutomaton/sounding-line/blob/bffa4925f999b56a540851a10fe4b85df6bc7934/results/phase_2_4_stage_15/DRIVE/INDEX.md);
  - [V1 calibration](https://github.com/EmotiveAutomaton/sounding-line/blob/bffa4925f999b56a540851a10fe4b85df6bc7934/results/phase_2_4_stage_15/DRIVE/V1_PHASE0.md) and its [construction](https://github.com/EmotiveAutomaton/sounding-line/blob/bffa4925f999b56a540851a10fe4b85df6bc7934/docs/design/stage-15/drive/V1_PHASE0_V2.md);
  - [V2 decomposition](https://github.com/EmotiveAutomaton/sounding-line/blob/bffa4925f999b56a540851a10fe4b85df6bc7934/results/phase_2_4_stage_15/DRIVE/V2.md);
  - [paid literal admission](https://github.com/EmotiveAutomaton/sounding-line/blob/bffa4925f999b56a540851a10fe4b85df6bc7934/results/phase_2_4_stage_15/DRIVE/G3-A0.md);
  - [reader apparatus](https://github.com/EmotiveAutomaton/sounding-line/blob/bffa4925f999b56a540851a10fe4b85df6bc7934/results/phase_2_4_stage_15/DRIVE/P1.md);
  - [packet review](https://github.com/EmotiveAutomaton/sounding-line/blob/bffa4925f999b56a540851a10fe4b85df6bc7934/docs/design/stage-15/DRIVE_PACKET_REVIEW_20261016.md);
  - [latest health receipt](https://github.com/EmotiveAutomaton/sounding-line/blob/bffa4925f999b56a540851a10fe4b85df6bc7934/results/phase_2_4_stage_15/HEALTH_20261017_0245_PUBLIC.json);
  - [T1 aggregate](https://github.com/EmotiveAutomaton/sounding-line/blob/bffa4925f999b56a540851a10fe4b85df6bc7934/results/phase_2_4_stage_15/TWIN_REFERENCES/T1.json);
  - the forecaster code in [`phase0.py`](https://github.com/EmotiveAutomaton/sounding-line/blob/bffa4925f999b56a540851a10fe4b85df6bc7934/runners/next_round/phase0.py) and [`baselines.py`](https://github.com/EmotiveAutomaton/sounding-line/blob/bffa4925f999b56a540851a10fe4b85df6bc7934/runners/stage14_midweek/baselines.py);
  - FINDINGS entries S15-DRIVE-V1-PHASE0, S15-DRIVE-A0-V2 and S15-F4-MODELS-ENDPOINT;
  - the theory files, especially §5 of [the triple inference](https://github.com/EmotiveAutomaton/sounding-line/blob/bffa4925f999b56a540851a10fe4b85df6bc7934/docs/theory/THE_TRIPLE_INFERENCE.md).
- Ghost Scale `a77c84113`:
  - [walkthrough checkpoint](https://github.com/EmotiveAutomaton/ghost-scale-sim/blob/a77c841130007ecb1b9354ee0e8306521a8f5c94/docs/versions/v23-research-division/THEORY_WALKTHROUGH_2026-10-17.md);
  - [N2](https://github.com/EmotiveAutomaton/ghost-scale-sim/blob/a77c841130007ecb1b9354ee0e8306521a8f5c94/docs/versions/v23-research-division/N2_REPORT.md), [N3](https://github.com/EmotiveAutomaton/ghost-scale-sim/blob/a77c841130007ecb1b9354ee0e8306521a8f5c94/docs/versions/v23-research-division/N3_REPORT.md) and [R3](https://github.com/EmotiveAutomaton/ghost-scale-sim/blob/a77c841130007ecb1b9354ee0e8306521a8f5c94/docs/versions/v23-research-division/R3_REPORT.md) reports;
  - N2's [retained diagnostics](https://github.com/EmotiveAutomaton/ghost-scale-sim/blob/a77c841130007ecb1b9354ee0e8306521a8f5c94/results/v23/n2-decision-review/README.md), the source of the matched-tempering reading;
  - the [N5](https://github.com/EmotiveAutomaton/ghost-scale-sim/blob/a77c841130007ecb1b9354ee0e8306521a8f5c94/docs/versions/v23-research-division/N5_REPORT.md), [R1](https://github.com/EmotiveAutomaton/ghost-scale-sim/blob/a77c841130007ecb1b9354ee0e8306521a8f5c94/docs/versions/v23-research-division/R1_REPORT.md), [R2](https://github.com/EmotiveAutomaton/ghost-scale-sim/blob/a77c841130007ecb1b9354ee0e8306521a8f5c94/docs/versions/v23-research-division/R2_REPORT.md) and [R4](https://github.com/EmotiveAutomaton/ghost-scale-sim/blob/a77c841130007ecb1b9354ee0e8306521a8f5c94/docs/versions/v23-research-division/R4_REPORT.md) reports;
  - the [addendum implementation](https://github.com/EmotiveAutomaton/ghost-scale-sim/blob/a77c841130007ecb1b9354ee0e8306521a8f5c94/docs/versions/v23-research-division/ADDENDUM_IMPLEMENTATION_2026-10-16.md);
  - the [current status](https://github.com/EmotiveAutomaton/ghost-scale-sim/blob/a77c841130007ecb1b9354ee0e8306521a8f5c94/results/v23/CURRENT_STATUS.json).
- ToMpathy `codex/0.3-engine` `82789fd`:
  - the question gate, [`admission.py`](https://github.com/EmotiveAutomaton/tompathy/blob/82789fdb50d9366ab9352129b01ee37622554dfa/engine/tompathy_engine/transcribe/admission.py);
  - the [batteries](https://github.com/EmotiveAutomaton/tompathy/blob/82789fdb50d9366ab9352129b01ee37622554dfa/engine/tompathy_engine/transcribe/batteries.py).
