# Where we go from here, 18 October

*Analyst read after the ToMpathy push, Sounding Line's mid-run results and Ghost's eight studies. The three packets and the theory filing are separate files. This one is for you.*

## Bottom line

- **Yes to engineering, starting now.** This morning's results settled the question that would have kept us in theory. The person shows far more in how she produces than in what she picks, at least within one writing interface.
  - Sounding Line recognized writers across different prompts:
    - 98% of the time from typing rhythm;
    - 47% from her common words and punctuation;
    - 31% from how she revises;
    - 16% from how she handles suggestions, still seven times chance.
  - The content of what she accepts can't be read yet: that channel's control failed, and our taste instruments are blind.
  - Watching choices doesn't find goals even when we plant them: Ghost's falsifier found a planted goal in 2 of 16 blocks at 81 records. Probes did better. In Ghost's constructed worlds, questions or situations built to be informative added information in most settings, up to 3.6 nats, though some pairs survive every probe tested.
- **"Directed search" therefore means three things:**
  - the engine reads production first;
  - it chooses its next evidence or probe by what it expects to learn;
  - research only answers engine questions: does this badge hold on human logs, which records should be read first, which probe should come next.
- **This week:**
  - **ToMpathy** gets your demo ready by Tuesday 20:00. Your essay's reading is unfinished: goals 1 of 21 and technique 15 of 100. There is one real bug.
  - **Sounding Line** finishes its wave, then tests ToMpathy's own outputs on human writing logs before Wednesday's freeze.
  - **Ghost**, idle since about 07:30, simulates directed probing before its Wednesday deadline.
- **Theory:**
  - Three optional questions, each with a default. No pass is needed from you this week.
  - Your walkthrough goes into the theory docs from a brief the agent applies.
- **Your part:** hand over three packets. Answer the three questions only if you want to.

## You were right about the positives

I struck down too much.
- The controls I applied were fair: when a fake-writer control shows the same effect, the effect isn't personal.
- But I let "not personal" stand in for "not interesting", and buried findings that are both real and useful.

Here they are first, with their controls.

| What we found | Number | Control |
|---|---|---|
| Typing rhythm identifies the writer across separate prompts | 98% of 45 writers (chance 2%) | Fake writers identified at 3%. The channel's chance check flags this small offset; the rhythm-minus-handling contrast's control is clean |
| Common words and punctuation identify her | 47% | Fake writers at 0.7%. Both the channel's chance check and the style-minus-handling contrast's control flag |
| The share of slow pauses is a stable trait | ICC 0.72 [0.54, 0.80] | Shuffled writers about 0 |
| Where she stops is stable | split-half 0.91 [0.84, 0.96] | Shuffled writers 0.19, marginal |
| Hover switching is stable | odd/even 0.98 [0.81, 0.99] | No shuffle run for this measure |
| Menu latency and typed text between requests are hers | ICC 0.24 and 0.25 per decision; about 13 decisions for 0.8 reliability | Shuffles at 0 |
| Her acceptance rate is a stable lean | split-half 0.78 [0.59, 0.90] across sessions; ICC 0.093 per decision | Shuffles near 0. V5.d's own fake-writer control is invalid |
| Words her history predicts come faster | 0.047 log-seconds per nat [0.033, 0.060] | A history pooled from shuffled writers predicts about as well (unpaired); one other writer's history gave 0.019, marginal. Personal or communal is undecided until the same-row control lands. New for free composition either way |
| Dismissed suggestions overlap her next 50 words more than a matched baseline | +0.077 recall [0.056, 0.101] | Single-draw shuffle marginal; 200 permutations pending. No causal claim |
| Suggestions close to her recent text get accepted | coefficient 1.83 [0.66, 3.22] | Shuffle null |
| Locally unusual words get longer pauses than her everywhere words | 0.105 [0.006, 0.216] | Writer-shuffle warning stands |

For the process results (pauses, stopping, latency, rhythm), the controls sit far below the effects: 3% against 98%, 0.19 against 0.91, about 0 against 0.72. They are the strongest results the project has produced on human data. The Q12 answer you accepted this morning ("read voice, not preference") became an empirical result at 09:23, when PMAP landed.

## What else came in

**The choice nulls.** Ten more screen cards on choices and preferences came back null, marginal or reversed, and some of them are also on hold for the data defect below:
- rank of the chosen suggestion;
- requests with familiarity;
- corrections predicting choices;
- prompt-fit sacrifice;
- topic drift;
- fine against coarse profiles;
- hover reversal;
- model against own errors;
- context-specific handling;
- the model's-favourite departure.

That pattern, beside PMAP's, is the finding: in this corpus, choices among offers carry a lean and little else. The repaired taste instrument (V4.c) still fails its null gate, so "little else" is as far as we can see with it; see the last pre-mortem item.

**A data defect, found and handled.** Sounding Line found 2,510 menus where the prepared "chosen suggestion" wasn't the text actually inserted.
- Six cards' inferences are on hold until canonical reruns, including D38's positive (avoidance narrowing after model errors).
- ToMpathy's adapter leaves the choice unknown on those rows, so the engine never mislabels them.

**A premise of mine was wrong.** This morning's question 3 ("the person or the sitting") assumed choices agree more within a sitting. V5.d's timing curve says that excess is short-range:
- decisions under a minute apart agree at 0.546 against the lean's 0.459;
- beyond a minute, same-session agreement equals the lean.

That is carry-over between neighbouring decisions, not a mood that lasts the sitting.

**Ghost**, all eight studies verified, all in constructed worlds:
- Probes add information, by study:
  - conflict probes: 0.10 to 0.99 nats;
  - reset probes: 0.27 to 0.72;
  - overlays when recommendations conflict: 0.77 to 3.57, though they cost 0.48 to 0.51 nats for an author who never changed course;
  - failures of both sources: 0.009 to 0.54.
- Some pairs survive every tested probe: narrow fear against narrow expertise, and source tracking against general vigilance without a second source.
- The falsifier is underpowered on passive records.

**ToMpathy:**
- **The packet landed:** the question gate, the certified fit, strict parsing and privacy.
- **Batteries:** six of seven questions pass at 100% on constructed items. Q9 ("does the edit change the claim?") fails.
- **My clean rebuild:**
  - 44 of 44 core tests pass;
  - 237 engine tests pass, with 2 skipped and 1 failing only because my machine lacks torch;
  - of 25 demo-path browser tests, 18 pass, 1 is skipped and 6 fail. Five of the failures are stale tests. One is a real bug: the Core values heading covers the RAGE row.
- **Demo risks:**
  - each goal call takes about three minutes on the pinned single CPU thread;
  - the cache key hashes the engine's code, so any engine edit after preparation breaks the prepared reading.

## Am I chasing puzzles?

Partly, yes. Of this morning's twelve questions, maybe five changed something we build:
- the lean;
- person or sitting;
- shared coordinates;
- play;
- where the person lives.

The rest were interesting. The screen's yield has also dropped:
- the last ten choice cards returned nothing;
- the process cards and PMAP returned everything.

So the honest call is to stop screening choices and build on production.

The case for staying in theory longer is real, and here it is in full:
- The engine's goal and technique readers are validated only on templated items.
- Its value layer has no real-data anchor at all.
- Engineering momentum can freeze a bad abstraction into code.

The packets answer each one:
- Sounding Line tests the engine's own departure, signature and habit outputs on human logs this week (EV1 to EV3), so badges stop saying "untested" or start saying "tested: no".
- Values stay unknown on screen until a probe moves them.
- The scheduler keeps a random share so it can't lock in its own first guesses.

## What directed search means here

**The idea has a name.** It is **Bayesian experimental design**: pick the next observation by how much you expect to learn from it ([Lindley 1956](https://doi.org/10.1214/aoms/1177728069); review in [Rainforth et al. 2024](https://doi.org/10.1214/23-STS915)).
- **In psychology it's adaptive design optimization.** In delay discounting it reached test-retest reliability of 0.95 or more within 10 to 20 trials, and was 3 to 8 times more efficient than a staircase ([Ahn et al. 2020](https://doi.org/10.1038/s41598-020-68587-x)).
- **Our case is the cheap one.** A small table of hypotheses with countable outcomes means the expected information is computed exactly in about a second on a laptop.
- **The refinement that matters for us:** score information about the hypotheses that would change what the engine shows, not uncertainty in general. Spending effort to separate two readings that lead to the same panel is waste ([Chajewska, Koller & Parr 2000](https://aaai.org/papers/00363-aaai00-056-making-rational-decisions-using-adaptive-utility-elicitation/) often needed only 2 to 3 questions that way).

**Three places it goes in ToMpathy:**
1. **Reading order within a page.** The engine runs its expensive calls on the passages expected to teach it most, so the first minute shows the best findings. This answers your demo latency problem too.
2. **Which of a maker's other works to read.** I found no prior work on choosing which of an author's documents to read. Sounding Line's DR1 tests it on CoAuthor first.
3. **Which question to ask.** This is owner mode only: the engine asks you about your own writing when two readings can't be told apart.

Language models fit in a known pattern:
- the model proposes questions, hypotheses and wording;
- an explicit probabilistic model scores and updates them.

With that split, 20-questions success rose to 86%, against 64% for entropy-only questions and 45% for naive ones ([BED-LLM, Choudhury et al. 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/87eb265e8898a7e245d61f01cea4d906-Abstract-Conference.html); see also [GATE](https://arxiv.org/abs/2310.11589) and [OPEN](https://arxiv.org/abs/2403.05534)).

**Three cautions:**
- **When the model is wrong, adaptive selection can do worse than random.** It keeps asking where the wrong model is surest ([Sloman et al. 2022](https://arxiv.org/abs/2205.13698)). The safeguards:
  - a share of random picks;
  - likelihoods that assume more noise;
  - a catch-all hypothesis;
  - logged selection probabilities.
  
  That is why Ghost's N16 has a misspecified arm. ToMpathy ships the directed order only if it at least matches random there and on a replay benchmark of real pages.
- **It can't create signal.** Where noise is high, as with taste, active selection gains about twofold at most ([Mussmann & Liang 2018](https://proceedings.mlr.press/v80/mussmann18a.html)). Directed search is for production and goals, not a rescue for taste.
- **Probes change the person.** Preferences are partly built in the act of eliciting them ([Slovic 1995](https://doi.org/10.1037/0003-066X.50.5.364)). An owner probe is an intervention on you, with your consent. That's the reason it's owner-only.

**The budget arithmetic.** An average of k records has reliability k·ICC / (1 + (k − 1)·ICC). With Sounding Line's numbers, reaching 0.8 takes:
- about 39 decisions for acceptance (ICC 0.093 per decision), or three to four sessions;
- about 13 decisions for menu latency and typed text (about 0.24 per decision), or one to two sessions;
- two sessions for the slow-pause share (0.72 per session).

So the lean is quick to estimate. What stays invisible is taste, not the lean.

## Your walkthrough, in the literature's words

Most of what you said this morning already has a name. Where the field disagrees, I say so plainly. The full filing, with your quotes, goes to Sounding Line's theory docs; you don't need to read it.

**The name you asked for.** For "an action taken to fulfil a preference":
- **personal striving** for the recurring unit, "what a person is characteristically trying to do" ([Emmons 1986](https://doi.org/10.1037/0022-3514.51.5.1058));
- **means** for the single act that serves it;
- **option** in reinforcement learning for the formal object: an action with its own policy that ends when its condition, here the set point, is met.

"Preferences are set points, actions reduce the distance" is **perceptual control theory**, almost word for word. In Powers' phrase, "behavior is the control of input", and each level's output becomes the set point of the level below.

**Competence and the lean** are **signal detection**: sensitivity (d′) against criterion. Preference is the gap between her criterion and the best one for her own d′, the base rates and the payoffs. The first preference that shows up in practice is a preference for being right: people stay conservative even when the payoffs reward boldness ([Maddox 2002](https://doi.org/10.1901/jeab.2002.78-567)).

| Your words | The field's term | Read first |
|---|---|---|
| "Everyone's doing the same signal detection" | **Sensitivity (d′) against criterion**; the optimal criterion | [Lynn & Barrett 2014](https://doi.org/10.1177/0956797614541991) |
| "Goals on goals on goals... terminal units" | **Goal hierarchy** (be-goals over do-goals); **equifinality and multifinality**; terminal values | [Carver & Scheier 1982](https://doi.org/10.1037/0033-2909.92.1.111) |
| Edits that trade a lower value for a higher one | **Naive utility calculus**: value read from what is paid. But see **counterfinality**: a costly means can just look more effective | [Jara-Ettinger et al. 2016](https://doi.org/10.1016/j.tics.2016.05.011) |
| Culture's wider error bars; deviations more telling | **Correspondent inference**; Kelley's **discounting and augmentation**; **cultural tightness**, which one study measures literally as low spread across people | [Gilbert & Malone 1995](https://doi.org/10.1037/0033-2909.117.1.21) |
| "Not just a person but a mood" | **Whole trait theory** (a trait is a distribution of states); **DynAffect** (home base, variability, pull back): your set points as a time series | [Fleeson 2001](https://doi.org/10.1037/0022-3514.80.6.1011) |
| "Deviations become patterns" | **Learning-rate control**: surprise decays as a deviation is absorbed, at a speed set by volatility | [Behrens et al. 2007](https://doi.org/10.1038/nn1954) |
| "Base rate, then variations" | **Normative against distinctive accuracy**: knowing the typical person, then this person's departures | [Biesanz 2010](https://doi.org/10.1080/00273171.2010.519262) |
| Reverse engineering "from the middle" | **Chaîne opératoire**; motor simulation from static traces | [Knoblich & Prinz 2001](https://doi.org/10.1037/0096-1523.27.2.456) |
| Habit or expertise | **Outcome devaluation**; the time-pressure test; **arrested development** | [Du, Krakauer & Haith 2022](https://doi.org/10.1016/j.tics.2022.02.002) |
| Corrections that don't stick | **Extinction as new, context-bound learning**; **renewal** | [Bouton 2004](https://doi.org/10.1101/lm.78804) |
| "Catch the thought, stop the follow-up actions" | **Implementation intentions**, in the replacement form | [Adriaanse et al. 2011](https://doi.org/10.1177/0146167210390523) |
| Trust "moves with each mistake; surprising mistakes are the most notable" | **Trust dynamics**; the easy-error effect; **functional specificity** | [Yang, Schemanske & Searle 2023](https://doi.org/10.1177/00187208211034716) |
| "Getting as close to the line as possible" | **Benign violation**, with a sweet spot | [Warren, Barsky & McGraw 2021](https://doi.org/10.1177/1088868320961909) |
| Play relaxes the rules | **"This is play" metacommunication** | [Bateson 1955](https://pubmed.ncbi.nlm.nih.gov/13297882/) |

**Where the field disagrees with you:**
- **Calories don't mark attention.**
  - Task-driven changes in brain energy are often under 5% of baseline ([Raichle 2010](https://doi.org/10.1016/j.tics.2010.01.008)).
  - The glucose account of willpower failed: two multi-lab replications found effects of d = 0.04 and 0.06 ([Hagger et al. 2016](https://doi.org/10.1177/1745691616652873); [Vohs et al. 2021](https://doi.org/10.1177/0956797621989733)).
  - Your fallback, "the constituent cost is what matters", survives. If it means the price the control system charges per operation, it is the **expected value of control** ([Shenhav, Botvinick & Cohen 2013](https://doi.org/10.1016/j.neuron.2013.07.007)). In writing, its traces are pauses, bursts and revision density.
- **Play doesn't relax the rules; it suspends the consequences.** Play is closely regulated by signals.
- **Humour isn't maximal at the line.** It peaks at a sweet spot that depends on psychological distance ([McGraw et al. 2012](https://doi.org/10.1177/0956797612443831)).
- **Shared expertise amplifies empathy rather than being required for it** ([Preston & de Waal 2002](https://doi.org/10.1017/S0140525X02000018)). Emotions are read above chance across cultures, with an in-group advantage that shrinks with exposure ([Elfenbein & Ambady 2002](https://doi.org/10.1037/0033-2909.128.2.203)).
- **"Everything becomes habit" overreaches.** Overtraining habits mostly fail to replicate in people ([de Wit et al. 2018](https://doi.org/10.1037/xge0000402)).
- **"Expertise is the attentional part" is half right.** Attending to execution makes experts worse ([Beilock et al. 2002](https://doi.org/10.1037/1076-898X.8.1.6)). Expert attention sits above execution: on outcomes, anomalies and overriding a prepared response.
- **"You find the author more in fiction" is untested,** not wrong.
  - Nobody seems to have compared the same writers across genres.
  - Weak situations help only modestly: conscientiousness predicted job performance at r = .09 to .23 across occupations, somewhat higher in weak ones ([Meyer, Dalal & Bonaccio 2009](https://doi.org/10.1002/job.602)).
  - Sounding Line's GEN1 tests it after the talk, on CoAuthor's stories against its arguments.
- **"Far easier to reattach than to break" is contested.** Counterconditioning beat extinction in people, and lost to it in rats ([Keller, Hennings & Dunsmoor 2020](https://doi.org/10.1016/j.brat.2019.103532)). And "catch the thought" needs its replacement form: plans of the kind "if X, I won't do Y" strengthened the habit.

**Where the literature agrees with you and our data are pending:** communal fluency. "Hearing other words over time counts as practice" matches the priming literature:
- primes a person only heard work about as strongly as primes she produced ([Bock et al. 2007](https://doi.org/10.1016/j.cognition.2006.07.003));
- saying a word and hearing it shorten its later production about equally ([Kahn & Arnold 2015](https://doi.org/10.1080/01690965.2013.848989)).

Nobody had tested own against other history on typing speed, so D33 is new. It fits your view, but its comparison so far is unpaired. The same-row control this week decides between personal and communal.

**Where you were ahead of the field's framing:** trust. Your "moves with each mistake; surprising ones most; expected ones become how you use the tool" fits the trust-dynamics findings almost point for point:
- failures move trust more than successes;
- errors on easy items hurt most ([Madhavan, Wiegmann & Lacson 2006](https://doi.org/10.1518/001872006777724408));
- a beta-distribution update fits trial-by-trial trust ([Guo & Yang 2021](https://doi.org/10.1007/s12369-020-00703-3)).

**Mesa-optimizers, plainly** ([Hubinger et al. 2019](https://arxiv.org/abs/1906.01820)):
- **The parts.** Training is the base optimizer: it picks a model by its loss. If the trained model itself searches over options using a goal represented inside it, the model is a mesa-optimizer, and that inner goal is its mesa-objective.
- **The analogy.** Evolution selected for genetic fitness and produced brains that pursue proxies: pleasure, status, affection. Contraception is where the proxies and fitness come apart.
- **For your pyramid:**
  - If people are mesa-optimizers of evolution, culture and reinforcement, the bottom layer is a set of learned proxies, not a true terminal goal.
  - Behaviour in familiar settings can't tell a terminal value from an instrumental one. Only new situations pull them apart.
  - That is one more argument for probes.

## The week

| When (PDT) | ToMpathy | Sounding Line | Ghost |
|---|---|---|---|
| Sun 18 | Tag `certified-fit-1` (done 09:45); fix the hit target and stale tests; restart the essay preparation with a measured memory guard | D33 supported match (launched 10:26); canonical reruns, D38 first; demo-preparation reservation | Stage 15 profile-witness rerun (built 10:01); protocols and pilots for N16 to N18 |
| Mon 19 | Essay reading done by 20:00; feature export for Sounding Line by 12:00 | EV1 to EV3 on the export; Gear 3 K cutoff | N16 and N17 batches |
| Tue 20 | **Demo gate 20:00:** full suites green, reading loads in under 2 s, demo card, recording | EV4 feature table at the 20:00 digest | N16b, N18 |
| Wed 21 | Owns the machine from 12:00 | No starts after 06:00; drained by 12:00 | V23 report by 22:04 |
| Thu 22 | **Talk 05:00.** Directed scheduler and person entry from 07:00 | Directed reading (DR1), probe census (NP1) | V24 design and pilots |
| to Sun 25 | Owner probe card, lean as criterion, faster pin | SDT1 if Ghost's N17 allows; backlog | Same |

## Pre-mortem

- **The demo fails on the morning.** Most likely cause: an edit to the engine or to your essay page after preparation.
  - Freeze the engine now.
  - If you mean to change `/art/` before Thursday, do it before Monday morning.
  - The recording is the fallback.
- **EV1 to EV3 all come back null.** Then ToMpathy's departure, signature and habit badges say "tested: no association on human logs". The person entry rests on PMAP's channels alone. That is still progress: the badges become true.
- **Rhythm's 98% is mostly the keyboard.** Logged timing carries device and recording context. Typing biometrics fall from 2.2% error on one setup to 13.7% to 21.4% across device types ([TypeNet, Acien et al. 2021](https://arxiv.org/abs/2101.05570)). So ToMpathy shows rhythm only for your own captures.
- **"The person" is partly the frame.** Every CoAuthor session uses one interface and a fixed set of prompts. Across 8,576 classroom sessions with varied tasks, low-level timing held up best, at 0.45 to 0.68, while most of 41 process features had a writer intraclass correlation near zero ([Babalola et al. 2026](https://doi.org/10.5281/zenodo.21039819)).
  - So "the person shows in production" is true within one setup, and unproven across setups.
  - GEN1 (stories against arguments) is the first cross-frame check. ToMpathy compares style only within a genre.
- **Directed search optimizes the wrong model.** Adaptive designs can do worse than random when their model is wrong. Ghost's misspecification arm measures that before the engine depends on it.
- **I'm wrong that choices are a dead end.**
  - The content-taste channel's control was invalid: 55 of 200 reassignments were unsupported.
  - The taste instrument itself is still broken. V4.c landed at 09:56, and the split I prescribed didn't fix the false alarms: 2 to 3 of 10 empty worlds still "detect" taste. So my diagnosis (testing on the data that chose the directions) was at best half the cause. The rest is likely the approximate null reference.
  - The textbook remedy, a simulated null, is in the post-talk backlog. Nothing in the packets closes taste for good. But nothing this week depends on it either.
