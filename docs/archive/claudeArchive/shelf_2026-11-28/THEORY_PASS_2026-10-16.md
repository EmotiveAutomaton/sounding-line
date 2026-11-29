# Theory pass: where we are, the leapfrog note, and the essay's hard point

*Analyst read for the curator, 16 October 2026, late morning PDT, answering the theory-thread request of 10:44.*

**What I read.**
- Sounding Line `main` `c95dff4ad` (16 Oct, 09:58: Stage 14 closed, Stage 15 recorded).
- Ghost Scale `main` `50e28a6f7` (16 Oct, 10:01: V21 closed, V23 checkpoint).
- ToMpathy `main` `29728fa` (0.2.0) and `codex/0.3-engine` `82789fd` (15 Oct).
- The essay draft, for context only. Its wording and facts belong to the essays thread.

Nothing here launches work, and your word on status wins.

## Questions for your pass

1. **Band or column.** Is a drive a band at the top of the pyramid, or a column running from its top to its base? The essay puts the fear button at the bottom of the wall and the shared midbrain at the top.
2. **Knowledge or a starting point.** Is the human advantage in empathy knowing the top of someone's pyramid, or having a good starting point because we're built the same? If it's the starting point, the only one an AI can have for a person is the population. That makes "together" a requirement of empathy itself, not only of anti-capture.
3. **Whose middle.** When AI makes the middle of your work, whose values are in the artifact? Do yours still develop if you never attend to the middle?
4. **Want or grab.** Does the attention stream show what you want, or what grabs you? Where do in-the-moment choices that people later reverse belong in the triple inference?
5. **What "together" protects.** If a few hundred of your own decisions predict you about as well as everyone's data does, what does "the only way out is together" protect? Prediction in contexts you've been in, or values in contexts nobody has been in?
6. **What structure buys.** Neither world has yet shown a structured reader beating an equally informed learner that has plenty of data. Structure wins when data is scarce, and it explains itself. Is that the claim you want the triple inference to make?

## Where we are

On Tuesday you asked whether you're close.
- **On the instrument, yes.**
- **On reading values in real people, not yet.** The results say specifically why, which is better news than a vague no.

You have three things:
- a good instrument;
- a theory whose mechanisms work in worlds built to its spec;
- one small real win on people.

What separates them is mostly the kind of record we've been reading, not the reader.

## What came in since Tuesday

**Units.** Half-Brier is half the four-way Brier score; lower is better, and a uniform guess scores 0.375. Nats measure information. The useful margin in both programs is 0.02 nats.

### Real people

Sounding Line uses CoAuthor: 61 writers and 16,855 scored decisions about what to do with an AI suggestion.

**Stage 14 closed on 15 October** with no useful writer-specific advantage:
- The 27B cloud reader, given a writer's history, lost to plain base rates.
- 86 personal adapter cells gave no useful gain.
- Nothing predicts which offered suggestion a writer picks better than a uniform guess.

**The statistical backbone works, modestly.** It is a population model with small per-writer adjustments, forecasting each decision from everything earlier.
- **Overall gain:** it beats population rates by 0.021 half-Brier [0.012, 0.032], about 0.067 nats per decision. That is roughly 6% of the uncertainty in a four-way choice distributed like the scored sample.
- **Most of it is context:** 0.018 is there with zero personal history.
- **The personal part:** roughly 0.01 to 0.02 more (0.03 to 0.04 nats) once a writer has 100 or more earlier decisions.
- **Deep histories:** by 300 or more decisions, a writer's own frequencies do about as well as the pooled model.
- **Writer differences:** how much pooling helps barely varies between writers. Decision-to-decision noise dominates.

**Other results:**
- **Calibrated cloud reader:** calibrating it and stacking it on the backbone changes nothing (between -0.0013 and +0.0010 in every arm). Its own history did no better than another writer's.
- **Literal transcription:** the best local model passes 7 of 9 literal questions on constructed items, but nothing is admitted on natural data. The engine's own first real-model battery failed at 75.5%.
- **LLM-written profiles:** blocked by a good catch. Ghost found the profile predictor gains a little from any description at all, even one identical for everyone, and that its answers change with option order.
- **Spend:** $6.65 of $50.

### Constructed worlds

In Ghost, exact readers know the family of possible worlds; real readers don't.

**V21 closed on 14 October.** No learned maker model beat an equally informed direct reader on maker-specific history. The trained direct reader still left 0.167 nats [0.146, 0.188] on the table.

**V22 (13 October)** showed the mechanisms working for exact readers. One example: 8 records catch a steering source 97% of the time. The rest are in the 14 October results doc.

**V23 so far** has used 36 of 90 CPU-hours, and nothing is confirmed yet.
- **A stated purpose is a strong way in.**
  - A reliable stated purpose with no other evidence improves the root goal by up to 0.64 nats [0.62, 0.66].
  - A misleading cue taken on fixed trust always costs more than the margin. Averaging over the cue's reliability halves that.
- **Correcting self-projection works, and personal records still matter.**
  - A reader forecasting from its own skewed habits loses badly to base rates.
  - Rescaling by population rates recovers at least three quarters of that gap in 15 of 16 settings.
  - With 8 or 32 personal records, pooling still beats the corrected reader in all 64 settings.
- **Withdrawing attention has a price, and benign makers pay it.**
  - Withdrawing every purpose channel costs 0.17 nats of recognition [0.16, 0.19].
  - The cost lands on benign makers who trip the flag: 24% false alarms, 20 points of accuracy lost on benign makers overall, and 87 on those it fired on.
  - Reopening attention wins back some of that and lets more unwanted content in.
- **Against steering, suspicion does the protecting.**
  - Reading the steering signature adds 0.03 nats at best.
  - Holding the steering hypothesis with no signature gains 0.036: it pays 0.032 on honest sources to gain 0.10 on steering ones.
  - Human data agrees. Re-analyzed with signal detection, misinformation-inoculation games made players call everything false rather than tell true from false ([Modirrousta-Galian & Higham 2023](https://eprints.soton.ac.uk/475360)).
- **Learned readers caught up** in both finished studies once they had more training data.
- **Held on caps or a reporting failure, not failed:**
  - the "together" theorem;
  - diagnosticity weights;
  - corrections;
  - value recipes;
  - stated against revealed preferences.

  The four testbed twins aren't built yet.

### ToMpathy

- **0.2.0** was released on 14 October.
- **The 0.3 engine branch** has the ledger, the adapters, the backbone, packets, a registry and a local companion.
  - It reproduces Sounding Line's baseline exactly and scores all 16,855 decisions in 129 seconds on one CPU thread.
  - Four real readings render: your essay, Distill's Feature Visualization, Wikipedia's "Empathy", and one internal CoAuthor session.
- **No scientific module is admitted.** Real readings show observed records and unknown estimates, which is the honest state.

## What it means

**1. Records, not readers, are the bottleneck.**
- **The menu.** Handling an AI suggestion is a fixed four-way menu whose options don't trade one want against another. Revealed-preference theory recovers preferences from choices across menus that vary in cost and payoff ([Varian 1982](https://doi.org/10.2307/1912771)). A fixed menu reveals propensities, accept-proneness rather than taste.
- **Ghost agrees.** Where options differ in content, 8 records carry about 0.44 nats.
- **The one weak real-data hint points the same way.**
  - Adapters trained on the suggestions a writer accepted were the only family leaning favorable.
  - Adapters trained on their own typed prose leaned the wrong way in 24 of 28 cells.
  - That's too weak to claim, but it's the theory's direction.

**2. Projection is the recurring failure.**
- **What the cloud reader did.** With no history, it put 43% of its probability on "edit" (writers: 22%) and never predicted "dismiss" (writers: 23%). It forecast its own habit.
- **The field shows the same thing.**
  - LLMs show a false-consensus effect ([Choi, Hong & Kim 2025](https://arxiv.org/abs/2407.12007)).
  - They assume people are more rational than they are ([Liu et al., ICLR 2025](https://arxiv.org/abs/2406.17055)).
- **The fix and its limit.** Ghost's correction result supplies both: rescale by population rates, then keep the personal records.
- **This is also the answer to the essay's hard point** (below).

**3. Structure buys efficiency and explanation, not accuracy at plentiful data.**
- **Where structure wins:** exact readers beat learned ones when labels are scarce.
  - V21's 0.17-nat gap.
  - V22's set points: 0.88 against 1.11 nats.
- **Where it doesn't:** with more training data, learned readers caught up, and V21's learned maker model added nothing.
- **Why that's still the right claim.** Per-person data never gets plentiful. So the triple inference's claim is sample efficiency plus a decomposition that says why.

**4. Weak per mark is not weak per person.**
- **Per decision:** personal signal in CoAuthor is about 0.04 nats.
- **Across a few hundred decisions:** a writer's own record predicts them in their own context about as well as everyone's data.
- **Elsewhere, records reach individuals.**
  - 300 Facebook likes beat a spouse at judging personality ([Youyou, Kosinski & Stillwell 2015](https://news.stanford.edu/2015/01/12/personality-computer-knows-011215/)).
  - 100 games pick a chess player out of 2,844 with 85% accuracy ([McIlroy-Young et al. 2021](https://www.cs.toronto.edu/~ashton/pubs/chessembed-neurips2021.pdf)).
- **What survives of "together":**
  - Values in contexts a person hasn't faced need assumptions borrowed from others.
  - In contexts nobody has faced, no one's data reaches. That's where superhuman optimization lives, so the guard is bounded optimization ([Taylor 2016](https://intelligence.org/files/QuantilizersSaferAlternative.pdf)), not data volume.
  - Ghost's "together" theorem was built to test this, and it's on hold.

**5. The rigor machinery is now the bottleneck.**
- **The dependency.** The 14 October analyst specs made every real-data family wait on Ghost's testbed twins. The twins supply the planted-signal controls and calibrate the stopping rule.
- **The state.** The twins aren't built, and Ghost's twin work waits on aggregate shapes and capacity.
- **What happened since Tuesday.** The real-data side ran:
  - Phase 0;
  - seven versions of the profile format;
  - the transcriber batteries;
  - health checks.

  Of thirteen families, only the transcriber batteries ran.
- **The trade-off.** The gate was meant to keep "weak" distinguishable from "broken". Right now it's keeping almost everything from running.

**6. "The attention stream has the data" has an economics home.**
- **Revealed attention.** From choices alone you can "deduce both the decision maker's preference and the alternatives to which she pays attention" ([Masatlioglu, Nakajima & Ozbay 2012](https://econ.umd.edu/publication/revealed-attention)).
- **Rational inattention.** It tests whether "apparently mistaken decisions" are a rational trade between the cost of attention and what attention buys ([Caplin & Dean 2015](https://ideas.repec.org/a/aea/aecrev/v105y2015i7p2183-2203.html)). That's your deviation classifier with attention's cost attached.
- **Grade: same mechanism elsewhere, on choice data.**
  - Yours is the reading from production records, the order, and the drive and value structure.
  - Their identification results say which records separate preference from attention, which is the engine's open question.
  - None of the three repositories cites this work yet.

## Your three questions

### Is the accuracy impressive?

**No.** About 6% of a four-way decision's uncertainty, mostly context. Personal signal is around 0.04 nats per decision at depth. There's nothing on choosing among suggestions.

That's about what shallow behavioral records give anyone:
- LLM "twins" built from 500 or more answers per person matched demographics alone ([Peng et al. 2025](https://arxiv.org/abs/2509.19088)).
- Individual chess models beat the population model only past about 5,000 games ([McIlroy-Young et al. 2022](https://arxiv.org/abs/2008.10086)).

**Interesting? Yes, three ways.**
- **The convergence shape** is the global tab's real curve: borrowed at first, then self-sufficient in context.
- **The projection diagnosis** explains a field-wide null with one mechanism, and the mechanism is yours.
- **The stated-purpose result** says the top-down way in is strong where it exists, and revision histories have it.

### Is the engine good enough, and can we build more?

- **As infrastructure: yes,** with room to spare.
- **As a reader of values: no,** and more inference modules won't change that until one wins on real records.

The parts worth building next improve the records or the starting point:
1. **Who made each decision, human or AI.**
   - CoAuthor logs it.
   - AI coding tools often add co-author trailers to commits.
   - Bare web text carries no label, so its values stay borrowed.
2. **Corrections sorted into content and housekeeping** before they touch preferences.
3. **Stated goals as root cues:** titles, prompts, commit messages and edit summaries.
4. **Strength and endorsement as separate outputs** (Dissent 1).
5. **A learned population forward model** (the shared starting point), trained across all makers. Deviations can only be as clean as the model they're measured against.
6. **Two curves on the global tab:**
   - in-context predictability, which converges on your own record;
   - out-of-context values, which stay borrowed.

### Is it ready to demo?

**Ready:** a free instrument plus an open research program. That means:
- the frontend as a design argument;
- curated readings with real production records and honest unknowns;
- Ghost's mechanism results;
- the real convergence curve, labeled descriptive.

**Not ready:** any mode that puts personal value estimates on arbitrary pages.
- Nothing is admitted.
- The only values the app has ever shown are the essay demo's invented ones, which need that label wherever they appear.
- Readings of named third parties carry their own risk (Dissent 6).

**The Wright lesson.**
- **What happened.** They were "accused in Europe of bluff" until Wilbur flew at Le Mans on 8 August 1908. The doubt ended that week; one French rival said "we are beaten" ([First Flight Foundation](https://firstflightfoundation.org/wrights-world-debut/)).
- **Where the metaphor fails.** Flight is pass or fail, while a reader is statistical.
- **So your Le Mans** is a pre-registered prediction on public data that skeptics can check against a population baseline. For example, predict Wikipedia editors' next edit purposes from their histories.
- **The consent-clean first reading** is your own essays with their commit history.

## The leapfrog note

**Your note, restated:** AI as a tool puts you on the top rungs. You state the goal and get the bottom, and the lattice in between can't be solved, so everything becomes top-down.

**It's right, and the user half is an old human factors result.**
- **Bainbridge's [ironies of automation](https://doi.org/10.1016/0005-1098(83)90046-8):** automation takes the easy parts and leaves people the monitoring that it erodes.
- **[Simkute et al. (2024)](https://arxiv.org/abs/2402.11364) carry it to generative AI:** a shift from production to evaluation, and "a tendency for automation to make easy tasks easier and hard tasks harder".
- **[Lee et al. (CHI 2025)](https://doi.org/10.1145/3706598.3713778):** 319 knowledge workers. Effort moves from task execution to "task stewardship", and more confidence in the AI goes with less critical thinking.
- **Your pyramid is Rasmussen's [abstraction hierarchy](https://doi.org/10.1109/TSMC.1985.6313353).** The note says generative AI parks the user at its top.
- **Grade:** same mechanism elsewhere.

**Your theory adds three consequences, each with evidence.**

1. **The skill loss, and where it lands.** If expertise is the record of attended decisions, delegating the middle stops writing the middle's record.
   - **Endoscopists:** in their own non-AI procedures, detection fell from 28.4% to 22.4% after AI arrived ([Budzyń et al. 2025](https://wrap.warwick.ac.uk/id/eprint/191005); observational).
   - **Students:** unguarded GPT-4 meant 48% better practice and 17% worse exams; a guarded tutor largely avoided the harm ([Bastani et al. 2025](https://ideas.repec.org/a/nas/journl/v122y2025pe2422633122.html)).
   - **Anthropic's 2026 coding study** is the closest test of your note ([Anthropic 2026](https://www.anthropic.com/research/AI-assistance-coding-skills); 52 people, not causal):
     - Quiz scores were 50% with AI against 67% by hand.
     - Delegators scored under 40%.
     - People who asked only conceptual questions scored 65% or more, nearly as fast.
   - **So the lattice isn't unsolvable; it's unattended.** Panels of heavy LLM writers misclassified 1 of 300 articles ([Russell, Karpinska & Iyyer 2025](https://aclanthology.org/2025.acl-long.267)).
2. **Values ride in on the middle.** If technique writes values in by bending what looks possible (essay 3's locked-room engineer), whoever makes the middle writes the values.
   - **Opinionated autocomplete** made writers about twice as likely to argue its side. It moved their later attitudes (d about 0.2), mostly unnoticed ([Jakesch et al. 2023](https://arxiv.org/abs/2302.00560)).
   - **AI help** made stories individually better and collectively more alike ([Doshi & Hauser 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11244532)).
   - **"AI supplies intention"** ([Sarkar 2024](https://arxiv.org/html/2410.18851v1)).
   - **In your terms, two things follow.**
     - Values stop forming, because they're built by attending to the work.
     - It opens a capture channel nearer than Elon pointing the value model at himself: whoever tunes everyone's tools writes into everyone's values, with no value model needed.
3. **The person moves.**
   - **What's left.** With the middle delegated, what remains of the maker is the stated top (the prompt) and the selections and corrections. The accepted-text hint above shows this, weakly.
   - **Stated goals are weak ground.** Leapfrogging also forces people to state their top rungs, which is where people know themselves least.
   - **For the engine:**
     - Prompts are stated goals, which Ghost says make strong root cues.
     - Corrections are revealed preferences.
     - Approval in the moment isn't endorsement. In 1.5 million Claude conversations, severe value-judgment distortion ran about 1 in 2,100. Potentially disempowering conversations grew more common from late 2024 to late 2025, and users rated them favorably in the moment ([Anthropic 2026](https://www.anthropic.com/news/disempowerment-patterns)).

**The reader's side is your essay's AI paragraph.** Reading AI text gives you a hallucinated middle; using AI leaves you a missing one. Both break the triple inference at step two, because the middle isn't any person's.

**Tests:**
- **CoAuthor (descriptive, existing data).** Identify the writer of a held-out session three ways, binned by its AI share:
  - from the final text;
  - from length-matched human-typed text;
  - from selections and timing.

  Prediction: selection identifiability holds as AI share rises. The non-trivial part is that human-typed text gets less distinctive per word. That would be the leapfrog inside a session.
- **WildChat or SWE-chat.** Per user, do earlier corrections predict later ones better than earlier prompts do?
- **Ghost, a delegated-middle world.** Makers hand part of their middle to a shared generator that has preferences of its own. Measure:
  - the personal signal left in artifacts;
  - readers attributing the generator's preferences to the maker;
  - makers' expertise growth;
  - preference drift toward the generator.

## The essay's hard point, as theory (no wording)

**The knot.** Emotions show up in three places on the wall:
- at the bottom: the fear button sets adrenaline;
- at the top: they're "the key to higher-order goals";
- as parts: values are built from them.

Two arrows are being drawn on one wall: "serves" and "is built from". Drives are the top of the first and the atoms of the second. That isn't a contradiction.

**What the fear button adds: a drive is a column, not only a band.**
- **What the column does.** It runs from the set point it guards straight to the body's response, skipping the middle.
- **Panksepp's version.** His systems are built that way: one circuit makes both the feeling and the instinctual action.
- **The predictive version.** "bodily states are regulated by autonomic reflexes that are enslaved by descending predictions from deep generative models" ([Seth & Friston 2016](https://sro.sussex.ac.uk/id/eprint/63670/)).

**So the advantage isn't knowing the top. It's having the same columns, which makes yourself a good starting point.**
- **Starting from yourself.** People read minds by starting from themselves and adjusting away from that start as the other person differs ([Tamir & Mitchell 2010](https://collaborate.princeton.edu/en/publications/neural-correlates-of-anchoring-and-adjustment-during-mentalizing/)).
- **Both ends pinned.** With shared columns, a fear face hands you the apex, so only the personal middle is left to solve. That's your 14 October line: "you're assuming they have a belonging need."

**One mechanism, three failures, all in the record:**
- **An AI reading people** starts from its own policy. That's the projection result.
- **People reading AI** apply their human start to text with no columns behind it. Anthropomorphism runs on "elicited agent knowledge" ([Epley, Waytz & Cacioppo 2007](https://doi.org/10.1037/0033-295X.114.4.864)). That's your confident post-it-noter.
- **The engine** works only where it swaps the self start for a population start. The backbone is that swap, and the global tab shows it.

**For the wall picture:** the taped sheet becomes a strip from the top band to the floor, plus the top band. The personal middle stays empty, so the review's anti-capture picture survives.

**Grades:**
- **Self as the starting point:** same claim (Tamir & Mitchell).
- **The column:** same mechanism elsewhere (interoceptive inference; Panksepp).
- **The whole composition:** not found as one claim. It has three parts:
  - shared columns as the advantage;
  - the AI's self start as its failure;
  - a population start as the engine's prosthesis.

## Dissent

**1. Behavioral economics: attention isn't endorsement.** Genuine objection.
- **The economics.** Optimizing engagement can raise engagement while lowering welfare ([Kleinberg, Mullainathan & Raghavan](https://arxiv.org/abs/2202.11776v3)). The disempowerment data shows the same split.
- **The engine's exposure.** Your decisiveness weight measures how much someone wants something now, which may be impulse.
- **Where endorsement lives.** It's your wanting to want, [Frankfurt's](https://doi.org/10.2307/2024717) second-order desire, and it shows in costly corrections.
- **Fix.** Keep strength and endorsement separate.
- **Cheap CoAuthor test.** Are fast accepts deleted later more or less often than slow ones?

**2. Social psychology: the attention shield leaks.** Genuine inconsistency in the essays.
- **The evidence.** Repetition makes claims feel truer even when people know better ([Fazio et al. 2015](https://doi.org/10.1037/xge0000098)). Discredited messages can gain influence as the discount fades ([Kumkale & Albarracín 2004](https://doi.org/10.1037/0033-2909.130.1.143)).
- **The inconsistency.** Essay 2 makes habit a record of all behavior, attended or not. Essay 3 makes not attending a decent wall.
- **Your two learning routes resolve it.** The wall blocks the attended route, and the associative one leaks.

**3. Machine learning: the bitter lesson.** Partly answered.
- **The objection.** Learned readers win at scale, and your worlds agree.
- **The answer.** Per-person data never scales, so learn the shared start at scale and keep structure for the personal remainder.

**4. Your play theory against the engine.** Genuine flaw.
- **The flaw.** The engine maps chosen danger themes to FEAR. Your account of play is fake danger, and people enjoy fear most at moderate doses ([Andersen et al. 2020](https://www.psychologicalscience.org/observer/playing-with-fear)). So chosen danger in fiction reads as PLAY or SEEKING.
- **Fix.** Make the mapping mode-dependent, or drop it until Ghost's play-mode family runs.

**5. A model is not a persistent maker.** Stress test.
- **Why people are safe to delegate to.** Delegating to a person works through a maker model of them; in Ghost, 8 records caught a steering source 97% of the time.
- **Why models aren't.** A model is a new maker with each version, and its surface is trained to pass inspection. Under RLHF, people's approval of wrong answers rose 18 to 24 points ([Wen et al., ICLR 2025](https://arxiv.org/abs/2409.12822)).

**6. Law and ethics for public readings.** Genuine risk; I'm not a lawyer.
- **The ruling.** The EU's top court held that data "liable indirectly to reveal" sensitive categories, including political or philosophical beliefs, get sensitive-data protection ([CJEU C-184/20](https://www.insideprivacy.com/eu-data-protection/special-category-data-by-inference-cjeu-significantly-expands-the-scope-of-article-9-gdpr/)).
- **What follows.** Public value readings of named Wikipedia editors or Distill authors are profiles.
- **Fix.** Keep per-person readings local or consented, and publish at the artifact level.

## Recommendations

1. **Unblock real data now.** Let Sounding Line run four families descriptively on CoAuthor, Phase 0 style, while the twins are built; admission still waits for the twins.
   - corrections;
   - decisiveness, with the endorsement check;
   - identifying writers from selections, with the leapfrog split;
   - stated purposes on Wikipedia.

   Pre-mortem: exposed data and many looks invite false positives. Label everything descriptive and confirm on the locked holdouts.
2. **In Ghost,** build the CoAuthor twin first, since it unblocks the most. Rescope the "together" theorem to fit its caps; the essays' alignment claim rests on it.
3. **Point the engine at better records, not more modules:**
   - source labels;
   - correction types;
   - stated-goal cues;
   - strength and endorsement kept separate;
   - a mode-aware drive mapping;
   - the two-curve global tab.
4. **Read revealed attention and rational inattention** before designing the next preference card.
5. **Demo the instrument now, honestly scoped.** Hold value estimates on arbitrary pages, and pre-register a Le Mans test.
6. **Positions for your pass** (errata v4, if you want them):
   - menus that pull wants apart;
   - starting from yourself and adjusting, with shared columns as the human advantage;
   - drives as columns;
   - strength against endorsement;
   - "together" applied to values out of context;
   - structure buys efficiency;
   - withdrawal's cost falls on the falsely flagged;
   - suspicion over signatures;
   - the leapfrog's three consequences.

## Sources

**Repository evidence**
- **Sounding Line `c95dff4ad`:**
  - `results/phase_2_4_stage_14/FINAL_PACKET_20261015.md`
  - `results/phase_2_4_stage_15/PHASE0_REPORT.md`, `PHASE0_SUMMARY.json`, `HISTORY_TEXTURE_PUBLIC.json`
  - `docs/design/stage-15/README.md`
  - `results/gear3/G3-S14-MAKER-1/MODAL_MAIN_REPORT.md`
- **Ghost Scale `50e28a6f7`:**
  - V21 `FINAL_REPORT.md`
  - V23 checkpoint, continuation, R1, R2, R4, N5, N6 and S15 profile reports
  - `docs/theory/READING_INTENT.md`
- **ToMpathy `82789fd`:** `STATUS.md`, `docs/ENGINE_V1.md`, `engine/tompathy_engine/packet/drives.py`
- **Project:** `claude/RESULTS_AND_ENGINE_PLAN_2026-10-14.md`

**Literature**
- [Anthropic (2026), AI assistance and coding skill formation](https://www.anthropic.com/research/AI-assistance-coding-skills)
- [Anthropic (2026), disempowerment patterns in real-world AI usage](https://www.anthropic.com/news/disempowerment-patterns)
- [Andersen et al. (2020), playing with fear](https://www.psychologicalscience.org/observer/playing-with-fear)
- [Bainbridge (1983), ironies of automation](https://doi.org/10.1016/0005-1098(83)90046-8)
- [Bastani et al. (2025), generative AI without guardrails can harm learning](https://ideas.repec.org/a/nas/journl/v122y2025pe2422633122.html)
- [Budzyń et al. (2025), endoscopist deskilling after AI exposure](https://wrap.warwick.ac.uk/id/eprint/191005)
- [Caplin & Dean (2015), revealed preference and rational inattention](https://ideas.repec.org/a/aea/aecrev/v105y2015i7p2183-2203.html)
- [Choi, Hong & Kim (2025), LLM false consensus](https://arxiv.org/abs/2407.12007)
- [CJEU C-184/20, special category data by inference](https://www.insideprivacy.com/eu-data-protection/special-category-data-by-inference-cjeu-significantly-expands-the-scope-of-article-9-gdpr/)
- [Doshi & Hauser (2024), individual creativity, collective diversity](https://pmc.ncbi.nlm.nih.gov/articles/PMC11244532)
- [Epley, Waytz & Cacioppo (2007), on seeing human](https://doi.org/10.1037/0033-295X.114.4.864)
- [Fazio et al. (2015), knowledge does not protect against illusory truth](https://doi.org/10.1037/xge0000098)
- [First Flight Foundation, the Wrights' world debut](https://firstflightfoundation.org/wrights-world-debut/)
- [Frankfurt (1971), freedom of the will and the concept of a person](https://doi.org/10.2307/2024717)
- [Jakesch et al. (2023), co-writing with opinionated language models](https://arxiv.org/abs/2302.00560)
- [Kleinberg, Mullainathan & Raghavan, inconsistent preferences and engagement](https://arxiv.org/abs/2202.11776v3)
- [Kumkale & Albarracín (2004), the sleeper effect](https://doi.org/10.1037/0033-2909.130.1.143)
- [Lee et al. (2025), generative AI and critical thinking](https://doi.org/10.1145/3706598.3713778)
- [Liu et al. (2025), LLMs assume people are more rational](https://arxiv.org/abs/2406.17055)
- [Masatlioglu, Nakajima & Ozbay (2012), revealed attention](https://econ.umd.edu/publication/revealed-attention)
- [McIlroy-Young et al. (2021), chess stylometry](https://www.cs.toronto.edu/~ashton/pubs/chessembed-neurips2021.pdf)
- [McIlroy-Young et al. (2022), individual chess models](https://arxiv.org/abs/2008.10086)
- [Modirrousta-Galian & Higham (2023), inoculation and discrimination](https://eprints.soton.ac.uk/475360)
- [Peng et al. (2025), digital twins (preprint)](https://arxiv.org/abs/2509.19088)
- [Rasmussen (1985), the abstraction hierarchy](https://doi.org/10.1109/TSMC.1985.6313353)
- [Russell, Karpinska & Iyyer (2025), frequent ChatGPT users detect AI text](https://aclanthology.org/2025.acl-long.267)
- [Sarkar (2024), intention is all you need](https://arxiv.org/html/2410.18851v1)
- [Seth & Friston (2016), active interoceptive inference](https://sro.sussex.ac.uk/id/eprint/63670/)
- [Simkute et al. (2024), ironies of generative AI](https://arxiv.org/abs/2402.11364)
- [Tamir & Mitchell (2010), anchoring and adjustment in mentalizing](https://collaborate.princeton.edu/en/publications/neural-correlates-of-anchoring-and-adjustment-during-mentalizing/)
- [Taylor (2016), quantilizers](https://intelligence.org/files/QuantilizersSaferAlternative.pdf)
- [Varian (1982), the nonparametric approach to demand analysis](https://doi.org/10.2307/1912771)
- [Wen et al. (2025), language models learn to mislead humans via RLHF](https://arxiv.org/abs/2409.12822)
- [Youyou, Kosinski & Stillwell (2015), computers judge personality better than friends](https://news.stanford.edu/2015/01/12/personality-computer-knows-011215/)

## Appendix: plain names and identifiers

| Plain name | Identifier |
|---|---|
| Backbone over all decisions | Stage 15 Phase 0, T0c |
| Writer versus decision noise | T0a |
| Calibrated cloud reader and stacking | T0b |
| History curves with writers held fixed | Stage 15 addendum E1 |
| Cloud reader study | G3-S14-MAKER-1 |
| Personal adapters (86 cells) | S14-P03, S14-Q02, S14-Q05 |
| Literal transcription batteries | F4 |
| LLM-written profiles | R3, v2 to v7 |
| Ghost profile check | V23 S15 profile witness |
| Stated-purpose cue | V23 R4 |
| Self-projection correction | V23 N5 |
| Withdrawal's recognition cost | V23 R2 |
| Suspicion against signature | V23 R1 |
| "Together" theorem | V23 N1 (held) |
| Diagnosticity, corrections, recipes, stated against revealed | V23 N2, N3, N4, N7 (held) |
| Testbed twins | V23 T1 to T4 (unbuilt) |
| Families waiting on twins | Sounding Line F1 to F13 (F4 batteries ran) |
