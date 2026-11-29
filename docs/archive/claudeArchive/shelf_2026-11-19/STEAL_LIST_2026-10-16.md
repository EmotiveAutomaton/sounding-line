# Methods to borrow: a catalog for Sounding Line, Ghost Scale and ToMpathy

16 October 2026, theory and analyst thread. The curator asked for "processes and things we can steal and adapt or copy," as many as possible. Each entry says what the method is, where it goes, the effort, and how well it was checked. Priorities: **A** use this week; **B** next round; **C** worth knowing.

Verification key: **[checked]** means a primary source was fetched this session and the key claim confirmed there; **[abstract]** means only the abstract or landing page was available; **[known]** means a standard reference not re-fetched today. The research ran out of web-search budget partway through, so a few items rest on abstracts.

**If you read nothing else, the twelve that matter most:**

| Method | Problem it solves | Where it goes |
|---|---|---|
| C1. Click models on CoAuthor's randomized menus | Attention against preference, as a natural experiment | Sounding Line D6 |
| E1, E2. Plasmode and injection-recovery | "Is our testing correct?" | Sounding Line V1 |
| A1 to A3. Speaker verification and chess identification | "Where's the difference?" (in how, not what) | Sounding Line D16 |
| B1. The test for the controlled variable | Finding set points from corrections | Sounding Line D14; Ghost V24 |
| B4. Outcome devaluation | Learned ends against habits; the date example | Ghost N4c |
| D1, D2. Evidence-first provenance, PAN's output contract | Two makers without accusations | ToMpathy makers panel |
| F1. Non-binding futility stopping | Spend little on negatives | Gear 3 ladder |
| A5. The reliability paradox | Why group effects come with weak individual differences | Sounding Line V3; ToMpathy display gate |
| G1. Preferences implicit in the state of the world | The thesis's formal twin | Theory; a later Sounding Line test |
| H1, H5. Compression progress, and language-model payoff with controls | Aesthetics, measured on a page | ToMpathy payoff map |
| F5. History matching with emulators | Exploring Ghost's whole space | Ghost V24 |
| G9. Edit-intent classifiers | Content against housekeeping corrections | Sounding Line D4; ToMpathy T1 |

## A. Where the person is: personal signal

**A1. Speaker verification: a background model plus adaptation** (speech biometrics). Priority: **A**
- **What.** A universal background model (UBM) of everyone, adapted toward each speaker with weight α = n/(n + r). Verification scores the likelihood ratio of the adapted model against the background ([Reynolds, Quatieri & Dunn 2000](https://www.ll.mit.edu/r-d/publications/speaker-verification-using-adapted-gaussian-mixture-models)) [checked].
  - Later systems compress each recording into a vector (i-vectors) and use probabilistic linear discriminant analysis (PLDA), which separates within-speaker from between-speaker variability.
  - Results: an equal error rate of 1.12% on a standard benchmark with i-vectors (Dehak et al. 2011) [checked], and 4.16% for x-vectors against 6.09% for i-vectors on real-world speech (Snyder et al. 2018) [checked].
- **Steal.** The population model is the background; each writer gets an offset shrunk by α.
  - With r the ratio of within-person to between-person variance, α is exactly the Spearman-Brown reliability of the writer's own average. So r is the number of records at which a writer's own data and the population count equally. Estimate r for handling and for each how feature (Sounding Line V3). Phase 0's 0.025 is the between-writer share of the backbone's gain on 234 decisions, not of handling, so it can't supply r.
  - Use PLDA on session vectors for verification, with trials that hold the prompt constant.
- **Where.** Sounding Line D16; the engine's writer offsets; the talk, once V3 has measured r.
- **Effort:** one to two days, CPU.
- **Caveat.** Repeated prompts and decoding settings act like a recording channel and can fake identity. Speech systems needed channel normalization for exactly this.

**A2. Keystroke dynamics as a positive control** (behavioral biometrics). Priority: **A**
- **What:**
  - Fixed passwords: best equal error rate 9.6% across 14 detectors ([Killourhy & Maxion 2009](https://www.cs.cmu.edu/~keystroke/KillourhyMaxion09.pdf)) [checked].
  - Free text at scale: 2.2% (TypeNet, desktop).
  - Real essay composition: 4.7%, separating same from different writers among 3,110 repeat test takers, from timing plus writing-process features ([Hao & Fauss 2024](https://arxiv.org/abs/2411.13699)) [checked].
- **Steal.** Compute insert-interval, letter-pair and burst features from CoAuthor's timestamps. If our pipeline can't identify writers from these, the pipeline is broken.
- **Where.** Sounding Line D16.
- **Effort:** half a day.
- **Caveat.** CoAuthor logs inserts, not key presses and releases. Motor timing identifies person plus machine, so success validates the pipeline, not a cognitive claim.

**A3. Chess: tiny per-move gains, near-perfect identification** (machine learning). Priority: **A**
- **What.** Game embeddings trained with a loss borrowed from speaker verification identify an unseen player among 2,844 from 100 games 86% of the time ([McIlroy-Young et al. 2021](https://arxiv.org/pdf/2208.01366)) [checked]. Fine-tuning a move model per player adds 4.19 percentage points, hurts at 1,000 games and helps from 5,000. The same models identify a player among 400 at 98.3% from 100 games ([McIlroy-Young et al. 2022](https://arxiv.org/abs/2008.10086)) [checked].
- **Steal.** It's the same dissociation Sounding Line sees: weak per decision, strong per person. Report both numbers side by side for every dataset.
- **Where:** Sounding Line D16 and G3-D; the talk.

**A4. Hyperalignment: hold the shared response constant** (neuroscience). Priority: **A**
- **What.** Aligning brains into a shared space learned from a movie raised between-subject classification from 32.0% to 70.6%, matching within-subject accuracy ([Haxby et al. 2011](https://www.cfn.upenn.edu/stslab/wiki/lib/exe/fetch.php/fmri_club:preprocess2:neuron_2011_haxby.pdf)) [checked]. After alignment, the split-half reliability of fine-grained individual differences rose from 0.782 to 0.865; coarse differences stayed flat (Feilong et al. 2018) [checked].
- **Steal.** Crossed random effects for writer, prompt, decoding setting and writer × prompt; read writers from the residual.
- **Where:** Sounding Line D15.

**A5. The reliability paradox** (psychometrics). Priority: **A**
- **What.** Robust group effects arise "when between-subject variability is low", so classic tasks have poor test-retest reliability: Stroop 0.60 to 0.66, flanker 0.40 to 0.57, the Navon global effect 0 ([Hedge, Powell & Sumner 2018](https://orca.cardiff.ac.uk/id/eprint/102138/1/Hedge.%20The%20reliability%20paradox.pub.pdf)) [checked]. Behavioral risk measures retest at 0.46 against 0.68 for self-report (Frey et al. 2017) [checked].
- **Steal.** The decisions needed for reliability R are n = R(1 - ICC)/(ICC(1 - R)). For illustration only, at an intraclass correlation of 0.025 that's about 156 decisions for 0.8 and 351 for 0.9 (V3 supplies the real values). Use trial-level hierarchical models; avoid difference scores.
- **Where.** Sounding Line V3; ToMpathy shows a personal feature only past its reliability threshold.

**A6. Per-user adaptation in production: Smart Compose** (industry). Priority: **B**
- **What.** Gmail blends a per-user n-gram model with the global model at α = 0.4, for +6% click-through ([Chen et al. 2019](https://arxiv.org/abs/1906.00080)) [checked]. A background model with per-user adaptation, running at scale.
- **Where:** an existence proof for the engine's design.

**A7. Hierarchical Bayes choice models and efficient designs** (marketing). Priority: **B**
- **What.** Individual preference weights from 13 to 20 choices each, under a population prior (Allenby & Rossi) [checked]. Utility-balanced designs cut the respondents needed by 10% to 50% (Huber & Zwerina 1996) [checked].
- **Steal:**
  - Fit a hierarchical multinomial logit on CoAuthor menus. The population spread of coefficients tests whether writers differ in taste at all.
  - For future studies, use 12 to 20 designed choices per person.
- **Where.** Sounding Line D2; ToMpathy's "test this reading" feature.

**A8. Best-worst scaling and forced-choice scoring** (choice modeling, psychometrics). Priority: **B**
- **What.** People pick the best and worst in small balanced subsets. Seven items in seven blocks of three cover every pair once, in about two minutes ([Louviere, Flynn & Marley 2015](https://researchers.westernsydney.edu.au/en/publications/best-worst-scaling-theory-methods-and-applications/)) [checked]. Thurstonian item response models score forced choices (Brown & Maydeu-Olivares 2011, Educational and Psychological Measurement) [checked].
- **Steal.** A two-minute self-report of need priorities: an external check on the engine's third inference.
- **Where:** ToMpathy self-reading; future studies.
- **Caveat.** Stated and revealed priorities will differ; that difference is itself data (Ghost N7).

**A9. Anchoring vignettes** (survey methodology). Priority: **C**
- **What.** Everyone rates the same hypothetical cases, so differences in how people use the scale can be corrected ([King et al. 2004](https://gking.harvard.edu/files/vign.pdf)) [checked].
- **Steal.** Future studies: six to ten fixed anchor decisions per participant, and the same anchors given to the AI readers, so their projection is measured in the same units.

**A10. Prior CoAuthor timing work to read first**. Priority: **A**
- Davalos & Zhang (arXiv 2609.17883, September 2026) analyze CoAuthor timing against each author's own baseline [checked].
- Yang et al. (arXiv 2406.14885) cluster sessions into four temporal patterns [checked].
- The CoAuthor paper reports 63 writers; Sounding Line's prepared source has 61.

## B. Set points, needs and goal order

**B1. The test for the controlled variable** (perceptual control theory). Priority: **A**
- **What.**
  - Guess the variable, then "apply disturbances that are expected to have an effect on the variable if it is not under control". If they don't have that effect, the variable is controlled ([Marken 2014](https://livingcontrolsystems.com/download/DoingResearchOnPurposeMarken2014.pdf)) [checked].
  - Higher loops set lower loops' references, and a separate system holds "intrinsic reference-signals" for "critical organismic variables" ([Powers, Clark & McFarland 1960](https://www.iapct.org/wp-content/uploads/2023/08/Powers-et-al-1960-part2.pdf)) [checked].
  - Outfielders don't compute where a ball will land; they keep its optical trajectory straight (McBeath, Shaffer & Kaiser 1995, Science) [abstract].
- **Steal.** Every AI suggestion is a disturbance. Variables writers restore are their set points.
- **Where:** Sounding Line D14; a Ghost V24 family; ToMpathy's corrections panel.
- **Caveat.** The controlled variable often differs from what people report.

**B2. Needs, affects and instinctual predictions** (neuropsychoanalysis). Priority: **A**
- **What.** Need thresholds trigger affects, which "trigger instinctual predictions as to which stereotyped behaviour is adequate" ([Solms & Friston 2018](https://discovery.ucl.ac.uk/10057681/1/Friston_Paper.pdf)) [checked]. "Each individual has to learn what to fear" ([Solms 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6363942/)) [checked].
- **Where:** the vocabulary decision (needs against drives).

**B3. Value is a learned cue times the current need** (affective neuroscience). Priority: **A**
- **What.** A cue for disgustingly salty water became "an attractive and powerful motivational magnet" at rats' first sodium depletion ([Robinson & Berridge 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC3580026/)) [checked]. Pleasantness depends on internal state (Cabanac 1971) [checked via Crossref].
- **Steal.** Model each value as a learned piece times a live need state, not a stored number. Ghost's N4 "needs vary by episode" is the beginning of this.

**B4. Outcome devaluation** (animal learning). Priority: **A**
- **What.** Goal-directed action needs "the belief criterion and the desire criterion"; making the outcome worthless exposes habits ([de Wit & Dickinson 2009](https://pmc.ncbi.nlm.nih.gov/articles/PMC2694930/)) [checked].
- **Steal:**
  - Ghost N4c: a devaluation probe that separates habit from learned ends.
  - Real data: the curator's date example. Remove the hypothesized parent goal and see whether the subordinate behavior continues.

**B5. Homeostatic reinforcement learning and allostasis** (computational and physiological). Priority: **A**
- **What.**
  - Drive is "the distance of the internal state from the setpoint", and reward is its reduction ([Keramati & Gutkin 2014](https://elifesciences.org/articles/04811)) [checked].
  - Regulation "is not to preserve constancy". The design "constrains anxieties to be non-adapting and pleasures to be brief" ([Sterling 2012](https://europepmc.org/article/MED/21684297)) [checked].
- **Steal.** Decaying set points produce periodic behavior: the care puzzle. Model re-engagement hazard against time since last satisfaction.

**B6. Set points from stopping rules** (cognitive neuroscience). Priority: **B**
- **What.** Agents "track current and desired internal states" and choose to minimize "the maximum distance to setpoints". Set points are partly "arbitrary" and tied to identity. Example: taxi drivers quit at a daily earnings set point even when fares are plentiful ([Juechems & Summerfield 2019](https://ora.ox.ac.uk/objects/uuid:02f3af5e-bc2d-49f5-bf1d-f2e3d7e2f545/files/m912294907691555c3e38afc843306587)) [checked].
- **Steal.** Where people stop (end a session, stop revising, stop accepting) reveals a set point. CoAuthor session endings and Wikipedia editors' last edits are stopping data.

**B7. Rate of progress and affect** (self-regulation). Priority: **B**
- **What.** "Another loop monitors the rate of progress toward discrepancy reduction"; affect tracks progress against expectation. Faster-than-needed progress causes coasting on that goal and a shift to another ([Thürmer, Scheier & Carver 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC8022896/)) [checked].
- **Steal.** A neglected goal may be ahead of schedule, not lower in the hierarchy. This joins the curator's compression progress (section H).

**B8. Functional autonomy** (personality psychology). Priority: **B**
- **What.** Adult motives are "self-sustaining, contemporary systems, growing out of antecedent systems, but functionally independent of them" ([Allport 1937](https://psychclassics.yorku.ca/Allport/autonomy.htm)) [checked].
- **Steal.** The classic statement of learned ends. Pair it with devaluation (B4) to tell learned ends from habits.

**B9. Displacement activities as tie markers** (ethology). Priority: **B**
- **What.** Out-of-context acts appear in "motivational conflict, frustration of consummatory acts and physical thwarting" ([Delius 1967](https://kops.uni-konstanz.de/server/api/core/bitstreams/20de85bc-ba44-4693-bf33-6473d615f634/content)) [checked].
- **Steal.** Flag out-of-context comfort acts at decision points (fidgety edits, cursor wandering, undo and redo) as markers of near-balanced conflict.

**B10. Goal shielding** (social cognition). Priority: **B**
- **What.** Focal goals inhibit alternatives, more strongly when they "serve the same overarching purpose", and less when the alternatives help the focal goal ([Shah, Friedman & Kruglanski 2002](https://europepmc.org/article/MED/12500810)) [checked].
- **Steal.** Goal order is readable from which goals suppress which, without any sacrifice data.

**B11. Laddering and implication matrices** (consumer research). Priority: **B**
- **What.** Repeated "why is that important to you?" yields chains from attributes to consequences to values, tallied in an implication matrix (method checked via [Torres et al.](https://arxiv.org/pdf/1607.07796)) [checked].
- **Steal.** Extract "in order to" and "because" chains from text (essays, edit summaries, commit messages) into an implication matrix. That's a structural goal tree from stated reasons.
- **Where:** ToMpathy's goal tree root cues; Sounding Line D8.

**B12. Sacred values and taboo trade-offs** (moral psychology). Priority: **B**
- **What:**
  - Protected values are "absolute rules concerning actions, rather than the consequences", with "quantity insensitivity" ([Baron & Spranca 1997](https://www.rand.org/pubs/external_publications/EP19970407.html)) [checked].
  - Material incentives increased opposition to compromise ([Ginges et al. 2007](https://europepmc.org/article/MED/17460042)) [checked].
  - People "often acquiesce when secular violations of sacred values are rhetorically reframed as routine or tragic trade-offs" (Tetlock 2003) [checked].
- **Steal.** Code trade-offs as routine, taboo or tragic. Quantity insensitivity marks a rule, not a set point.
- **Pre-mortem for the curator's question 2:** sacrifice ordering fails here.

**B13. Emergent set points** (physiology). Priority: **C**
- **What.** Body temperature is held by "independent thermoeffector loops", with no integrated set point compared anywhere (Romanovsky 2007) [checked via Crossref].
- **Pre-mortem.** A set point can be a balance between buttons, true in function and absent in anatomy.

## C. Attention against preference

**C1. Click models and latent exposure** (web search, recommender systems). Priority: **A**
- **What.** Search engines separate whether a result was examined from whether it was attractive: P(click) = examination at rank × attractiveness of item. A rank-swapping experiment found the cascade model (scan down, stop at the first worthwhile result) explained early-rank position bias best (Craswell et al. 2008) [bibliographic record only]. Recommender systems add latent exposure: an unclicked item the user would probably like is probably unseen, not disliked ([Liang et al. 2016](https://arxiv.org/pdf/1510.07025)) [checked].
- **Why it's urgent.** In the analyst's rerun on the public CoAuthor release:
  - display order is independent of GPT-3's probability (9,084 five-item menus);
  - selections fall from 23.5% at the top slot to 17.9% at the bottom (7,345 selections);
  - 77,684 undocumented hover events give an examination signal.

  That's a natural experiment for attention against preference.
- **Where:** Sounding Line D6.
- **Effort:** one to three days.

**C2. Revealed attention and consideration sets** (economics). Priority: **A**
- **What.** From choices alone, one can "deduce both the decision maker's preference and the alternatives to which she pays attention" ([Masatlioglu, Nakajima & Ozbay 2012](https://econ.umd.edu/publication/revealed-attention)). There are random-attention ([Cattaneo et al. 2020](https://arxiv.org/abs/1712.03448v3)) and stochastic-consideration (Manzini & Mariotti 2014) versions.
- **Where:** Sounding Line D6, as the econometric twin of C1.

**C3. Programmer-state taxonomies for suggestion use** (HCI). Priority: **B**
- **What.** Twenty-one programmers labeled their own Copilot screen recordings with 12 states. Verifying suggestions took 22.4% of session time, 34% of shown suggestions were accepted, and transitions were far from random (entropy rate 2.24, against 3.58 for random) ([Mozannar et al. 2024](https://arxiv.org/pdf/2210.14306)) [checked]. An email study with parallel suggestions found 11 interaction states by an unsupervised hidden Markov model (Buschek, Zürn & Eiband 2021) [checked].
- **Steal.** A writing analog of the state set, fitted unsupervised to CoAuthor; per-writer transition entropy as a process trait.
- **Where:** Sounding Line D17 and D16.

**C4. Keystroke-logging research in writing** (writing studies). Priority: **A**
- **What.** Pauses are classified by location (within a word, between words, sentences, paragraphs). Production bursts end in a pause and revision bursts end in a revision (Chenoweth & Hayes 2001) [abstract]. Per-location mixtures of log pause durations replace fixed thresholds; between-word components map roughly to word retrieval, planning and reflection ([Hall, Baaijen & Galbraith 2022](https://eprints.soton.ac.uk/457616/1/Hall2022_Article_ConstructingTheoreticallyInfor.pdf)) [checked].
- **Steal.** Add a suggestion burst, which ends in a request, to the burst types.
- **Where:** Sounding Line D17; ToMpathy's future "how this was made" timeline.

**C5. Influence without selection** (HCI). Priority: **A**
- **What.** Writers "abstracted and extracted" parts of suggestions they rejected, and suggestions shifted their plans (Bhat et al. 2023) [checked]. Showing suggestions made captions shorter and more predictable (Arnold, Chauncey & Gajos 2020) [checked]. With 1, 3 and 6 parallel suggestions, acceptance ran 0.10, 0.15 and 0.19, and 21.3% of accepted suggestions were later edited (Buschek et al. 2021) [checked].
- **Where:** Sounding Line D20; the talk (the leapfrog at its smallest scale).

## D. Two makers: provenance and detection

**D1. Evidence-first provenance** (standards and tooling). Priority: **A**
- **C2PA 2.4** (April 2026) [checked]:
  - records an action history with a `digitalSourceType`; for generative AI, "trainedAlgorithmicMedia" and "compositeWithTrainedAlgorithmicMedia";
  - adds an AI-disclosure assertion with the model's name and the level of human oversight;
  - lets HTML pages carry a manifest through a `<link rel="c2pa-manifest">` tag.

  The browser library is `@contentauth/c2pa-web` (WebAssembly), which needs `'wasm-unsafe-eval'` in an extension's content security policy ([spec](https://spec.c2pa.org/specifications/specifications/2.4/specs/C2PA_Specification.html); [library](https://github.com/contentauth/c2pa-js)).
- **Git trailers.** Claude Code adds a co-author trailer by default; GitHub's Copilot coding agent authors commits itself; Cursor adds a trailer; Aider renames the author. All are unsigned and editable [checked].
- **Wikipedia.**
  - Editors are told to "avoid publishing content on Wikipedia obtained by asking LLMs to write original content" ([Wikipedia:Large language models](https://en.wikipedia.org/wiki/Wikipedia:Large_language_models)) [checked]. The AI Cleanup project page reports a stricter rule from March 2026 [checked by the research pass; not re-checked].
  - The {{AI-generated}} template and edit tags such as "possible AI-generated citations" (9,422 edits) and the deliberately neutral "possible prose issues" are community evidence, not findings ([WikiProject AI Cleanup](https://en.wikipedia.org/wiki/Wikipedia:WikiProject_AI_Cleanup)) [checked].
- **Where:** ToMpathy's makers panel, tiers 1 to 4.

**D2. PAN's output contract and categories** (authorship shared tasks). Priority: **A**
- **What:**
  - The 2025 tasks: binary human-against-machine reached 0.989 for the winner.
  - Six-way collaboration classes reached only 65 F1.
  - Style-change detection reached 0.83 to 0.96 macro-F1 by difficulty ([PAN 2025](https://pan.webis.de/clef25/pan25-web/generated-content-analysis.html); [overview](https://ceur-ws.org/Vol-4038/paper_279.pdf)) [checked].
- **Steal.** Scores in [0, 1] with 0.5 meaning "can't tell", scoring that rewards abstaining, and false positives and negatives reported separately. Use the six classes as role labels for hypotheses.

**D3. Small-model statistics, if ever** (detection research). Priority: **C**
- **What.** Binoculars compares perplexity with cross-perplexity between two related models; its thresholds were fitted on a 7B pair, and its authors caution against use without human supervision ([code](https://github.com/ahans30/Binoculars)) [checked]. Small models can be better detectors: a 125M model reached AUC 0.90 on GPT-4 text where a 6B model reached 0.65 ([Mireshghallah et al. 2024](https://aclanthology.org/2024.eacl-short.25)) [checked].
- **Gate before use:**
  - a measured false-positive rate on known-human text (pre-December 2022 Wikipedia and git, bots excluded);
  - a non-native-writer slice ([Liang et al. 2023](https://arxiv.org/html/2304.02819v3): 61% false positives on non-native essays across seven detectors) [checked];
  - a length floor;
  - English only;
  - page-level only.

**D4. Model attribution** (machine learning). Priority: **C**
- **What.** A classifier tells ChatGPT, Claude, Grok, Gemini and DeepSeek apart with 97.1% accuracy, robust to rewriting ([Sun et al. 2025](https://proceedings.mlr.press/v267/sun25z.html)) [checked]. It's closed-world, so new models and human edits break it.
- **Steal.** Research mode only, never on a person's work. A declared model name always beats a classifier.

## E. Testing our tests

**E1. Plasmode simulation** (epidemiology). Priority: **A**
- **What.** Keep real covariates and structure, and simulate outcomes with a known planted effect, under "conditions that allow some aspect of the truth to be known" ([Vaughan et al. 2009](https://pmc.ncbi.nlm.nih.gov/articles/PMC2678733); Franklin et al. 2014) [checked].
- **Steal.** Sounding Line V1. With a planted logit shift, the true half-Brier gain over a baseline forecast q₀ is the mean of (q₀ - p)².

**E2. Injection-recovery completeness curves** (astronomy). Priority: **A**
- **What.** Kepler's planet search injected synthetic transits into real pixel data and ran the real pipeline. Detection probability is fitted as a gamma curve in expected signal-to-noise; only 25.8% were recovered at the nominal 7.1-sigma threshold ([Christiansen et al. 2015](https://arxiv.org/pdf/1507.05097)) [checked].
- **Steal.** Plot recovery against injected gain divided by the pipeline's standard error, and read off 50% and 90% detection.

**E3. Negative and positive controls with empirical calibration** (drug safety). Priority: **B**
- **What.**
  - Negative controls share the confounding structure but can't be causal, so a non-null result exposes bias (Lipsitch, Tchetgen Tchetgen & Cohen 2010) [abstract].
  - Positive controls inject known effects onto negative controls. A fitted error model then widens confidence intervals: one example went from 0.70 [0.61, 0.80] to 0.73 [0.48, 1.11] (Schuemie et al. 2018) [checked through the package vignette].
- **Steal.** Calibrate Sounding Line's intervals with V1's injections.

**E4. Forecast verification: reliability and resolution** (meteorology). Priority: **A**
- **What.** The Brier score splits into reliability, resolution and uncertainty (Murphy 1973). There is a small-bin correction for reliability ([Siegert 2013](https://arxiv.org/pdf/1303.6182)) [checked] and a multi-category form (Bröcker) [checked].
- **Where:** Sounding Line V2.

**E5. Simulation-based calibration** (Bayesian computation). Priority: **A, for Ghost**
- **What.** Draw a truth from the prior, simulate data, draw 100 posterior samples from the reader, and record the truth's rank. Calibrated readers give uniform ranks. A ∪-shaped histogram means overconfident, a ∩-shape means overdispersed, a skew means bias ([Talts et al. 2018](https://arxiv.org/pdf/1804.06788)) [checked]. Simulation-based inference reviews warn that "passing these sanity checks does not guarantee that an estimator is correct" ([Cranmer, Brehmer & Louppe 2020](https://arxiv.org/pdf/1911.01429)) [checked].
- **Where.** Ghost's direct readers. They must emit samples or quantiles, not point estimates.

**E6. Specification curves and multiverse analysis** (meta-science). Priority: **A**
- **What.** Run every theoretically justified, valid, non-redundant specification. Plot the sorted effects above a panel of choices, and test against a forced null (Simonsohn, Simmons & Nelson 2020) [checked]. In the multiverse paper's example, 7 of 120 specifications were significant, which the authors called "too fragile to be taken seriously" ([Steegen et al. 2016](https://errorstatistics.com/wp-content/uploads/2016/10/steegen-et-al-2016-increasing-transparency.pdf)) [checked].
- **Where:** every descriptive card.

## F. Spending and search

**F1. Non-binding futility stopping** (clinical trials). Priority: **A**
- **What.** Conditional power and Bayesian predictive probability at an interim look ([Kunzmann et al.](https://arxiv.org/pdf/2010.06567)) [checked]. Non-binding futility bounds "preserve Type I error control regardless" of whether the stop is taken (gsDesign documentation) [checked].
- **Rule adopted for Sounding Line.** Looks at 20% and 50% of sessions; stop at 20% if z < -0.5, or at 50% if z < 0; otherwise run in full.
  - Simulated with no real effect: about 63% of full spend, false-positive rate about 0.046.
  - At the design effect: power 0.77 against 0.80 without looks.

**F2. The promising zone** (clinical trials). Priority: **C**
- **What.** Increase the sample when the interim result is promising but not conclusive ([Mehta & Pocock 2011](https://pubmed.ncbi.nlm.nih.gov/22105690/)) [abstract]. Critics found the biggest power gains per added observation often lie outside that zone (Jennison & Turnbull 2015) [checked].
- **Steal.** Only for simulation seeds (Ghost), where there's more data to draw; cap growth at 2×.

**F3. E-values for open-ended batches** (statistics). Priority: **B**
- **What.** Safe-testing methods keep error guarantees "under such optional continuation" ([Grünwald, de Heide & Koolen](https://arxiv.org/abs/1906.07801)) [abstract].
- **Steal.** The curator's "try another batch and so on" needs this.

**F4. Successive halving and Hyperband** (machine learning). Priority: **B, for Ghost**
- **What.** Give every configuration a small budget, keep the best half (or third), and grow the budget for survivors. Hyperband runs several such brackets with different starting budgets ([Jamieson & Talwalkar 2016](https://proceedings.mlr.press/v51/jamieson16.html); [Li et al. 2018](https://jmlr.org/papers/volume18/16-558/16-558.pdf)) [checked].
- **Caveat.** It only works if early results predict final ones; noisy per-seed results break it.

**F5. History matching with emulators** (computer experiments). Priority: **B, for Ghost**
- **What:**
  1. Run a space-filling design.
  2. Fit a Gaussian-process emulator per output.
  3. Compute implausibility I(x)² = (E[f(x)] - z)² / (Var[f(x)] + model-discrepancy variance + observation variance).
  4. Keep settings with I < 3, then repeat in waves.

  One galaxy-formation study used 993 runs over 8 inputs ([Vernon, Goldstein & Bower 2010](https://durham-repository.worktribe.com/OutputFile/1510260)). An HIV model used 220 runs over 22 inputs, ran 9 waves, and 65% of its final-region runs fit all 18 outputs ([Andrianakis et al. 2015](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1003968)) [both checked]. If the whole space is ruled out, that's a finding: the model can't fit.
- **Where:** Ghost V24 grids.

**F6. Learning-progress allocation** (developmental robotics, curriculum learning). Priority: **C**
- **What.** A bandit picks the task with the most recent prediction gain. Uniform sampling was "a surprisingly strong benchmark" ([Graves et al. 2017](https://proceedings.mlr.press/v70/graves17a.html)) [checked]. A robot picks the region of its experience where error is falling fastest ([Oudeyer, Kaplan & Hafner 2007](https://adapt.informatik.hu-berlin.de/pub/papers/ims.pdf)) [partly checked].
- **Steal.** The curator's aesthetics (compression progress) as a research-allocation rule: spend where estimates are still moving. The research pass's caveat: these choose training data for a learner, not where to probe a fixed simulator. Use F5 for that.

## G. From artifact to process

**G1. Preferences implicit in the state of the world** (AI alignment). Priority: **A for theory, B for build**
- **What.** A robot infers what people want from the state it finds a room in, because people already acted on it. Simulating the past that led to the state teaches it "don't break the vase" ([Shah et al. 2019](https://arxiv.org/abs/1902.04198)) [checked]. It fails for options people never had in reach (the "far-away vase").
- **Why it matters.** This is the formal version of the essays' central claim: art is physical evidence of compressed decision-making.
- **Steal, as a test of the thesis.** Infer preferences from CoAuthor's final texts alone, and separately from the full logs. The gap in held-out prediction measures what the artifact loses. Do the same for Wikipedia (current article against revision history).
- **Effort:** weeks.

**G2. One likelihood for every kind of act** (AI alignment). Priority: **B**
- **What.** Every feedback type (comparisons, demonstrations, corrections, improvements, the off-switch, even the initial state) is a choice from an implicit set, with one shared likelihood. Which feedback type a person picks is itself evidence ([Jeon, Milli & Dragan 2020](https://papers.nips.cc/paper/2020/hash/2f10c1578a0706e06b6d7db6f0b4a6af-Abstract.html)) [checked].
- **Steal:**
  - CoAuthor: select (menu plus dismiss), dismiss-then-type (an improvement), edit (a correction), request or not (a meta-choice).
  - Wikipedia: a revert is an off-switch, and an edit is an improvement.
  - Add a typing-effort term.
- **Where:** the engine's long-run likelihood.

**G3. Learning from corrections** (robotics). Priority: **A**
- **What.** A physical correction is evidence about the objective. The update moves the objective toward the corrected trajectory's features ([Bajcsy et al. 2017](https://collab.me.vt.edu/pdfs/bajcsy_corl2017.pdf)) [checked]. When no candidate objective explains a correction, a relevance gate keeps it from teaching the wrong thing (Bobu et al. 2018) [checked].
- **Where:** Sounding Line D4; ToMpathy's corrections panel.

**G4. Preference descriptions from edits** (NLP). Priority: **B**
- **What.** Infer a text description of a user's preferences from their edits, and condition generation on it. It cut cumulative edit distance by 31% to 73%, though only with simulated users ([Gao et al. 2024](https://arxiv.org/pdf/2404.15269)) [checked].
- **Where.** ToMpathy's per-editor directions, stated in words.

**G5. Bounded-planner goal inference** (cognitive science). Priority: **B**
- **What.** Model the agent as a planner with limited search that replans when its plan runs out, and infer goals online by sequential Monte Carlo. In three of four domains, top-1 goal accuracy reached 0.74 to 0.91, against 0.05 to 0.56 for standard Bayesian inverse reinforcement learning; it did worse in the fourth. It correlated with human goal judgments at r = 0.89 ([Zhi-Xuan et al. 2020](https://arxiv.org/abs/2006.07532)) [checked].
- **Why it matters.** This is the curator's bounded rationality, built into the inference: abandoned sentences read as replanning, not irrationality.

**G6. Perspective getting beats perspective taking** (social psychology). Priority: **A for theory**
- **What.** Across 25 experiments, imagining another's perspective gave no consistent accuracy gain and sometimes raised confidence. Getting their perspective (asking) raised accuracy ([Eyal, Steffel & Epley 2018](https://cris.iucc.ac.il/en/publications/perspective-mistaking-accurately-understanding-the-mind-of-anothe/)) [abstract].
- **Why it matters.** The curator's "you need context to produce the writer's" has direct evidence. A reader that projects is taking; a reader that reads records is getting.

**G7. Process from finished artifacts** (graphics, cognitive science). Priority: **C**
- **What:**
  - Handwritten characters are parsed into the stroke programs that drew them, with one-shot classification error of 3.3% against 4.5% for people ([Lake, Salakhutdinov & Tenenbaum 2015](https://cims.nyu.edu/~brenden/papers/LakeEtAl2015Science.pdf)) [checked].
  - Paintings are reconstructed into plausible time-lapse painting processes ([Chen et al. 2024, "Inverse Painting"](https://arxiv.org/html/2409.20556v1)) [checked]. Its authors warn the outputs aren't accurate reconstructions of any specific painting.
- **Where.** The talk and the Figma package. The visual version of ToMpathy's premise already exists, with honest caveats.

**G8. Process mining and conformance checking** (operations research). Priority: **C**
- **What.** Align observed event traces against a reference process model. Deviations cost 1, matches 0, and fitness is one minus cost over worst case ([van der Aalst, Adriansyah & van Dongen 2012](https://www.vdaalst.com/publications/p664.pdf)) [checked]. pm4py implements alignments, token replay and temporal profiles (AGPL licensed).
- **Steal.** Abstract sessions into activities, mine a reference process, and read each writer's deviations: the essays' definition of attention, as an existing tool. GitHub pull-request lifecycles fit natively.

**G9. Edit-intent classifiers** (NLP). Priority: **A**
- **IteraTeR** ([Du et al. 2022](https://arxiv.org/pdf/2203.03802)) [checked]:
  - intents: fluency, coherence, clarity, style and meaning-changed;
  - 4,018 human-labeled edits, κ = 0.50;
  - classifier F1 from 0.80 (fluency) down to 0.13 (style);
  - released model: `wanyu/IteraTeR-ROBERTA-Intention-Classifier`.
- **Wikipedia intents:** 13 categories, micro-F1 0.62, data linked in the paper ([Yang et al. 2017](https://aclanthology.org/D17-1213/)).
- **Where:** Sounding Line D4 and D8; ToMpathy's T1 corrections.

## H. Aesthetics: payoff, suspense and surprise

**H1. Compression progress, precisely** (artificial curiosity). Priority: **A for theory**
- **What.** Beauty is current compressibility; interestingness is "the first derivative of subjective beauty or compressibility". "What's beautiful is not necessarily interesting." Of "rewards for achieving prewired target values", he writes: "Obviously this is not what we have in mind here" ([Schmidhuber 2009](https://arxiv.org/pdf/0812.4360)) [checked]. The joke is the canonical fast case: the punch line makes the whole history more compressible ([Schmidhuber 2010](https://www.ece.uvic.ca/~bctill/papers/ememcog/Schmidhuber_2010.pdf)) [checked].

**H2. Pleasure as better-than-expected ease** (cognitive and social psychology). Priority: **A for theory**
- **What:**
  - Pleasure peaks "when processing is expected to be difficult, yet turns out to be easy" ([Reber, Schwarz & Winkielman 2004](https://pages.ucsd.edu/~pwinkielman/reber-schwarz-winkielman-beauty-PSPR-2004.pdf)) [checked].
  - Ease is felt only "if it is discrepant from their expected fluency" ([Graf & Landwehr 2015](https://docenti.unimc.it/ivana.bianchi/teaching/2023/28153/files/articoli/pla-model_pleasure-and-interest-aesthetic-model)) [checked].
  - Feeling good comes from "reducing error at a faster than expected rate" ([Kiverstein, Miller & Rietveld 2019](https://pure.uva.nl/ws/files/37405887/Kiverstein2019_Article_TheFeelingOfGripNoveltyErrorDy.pdf)) [checked].
  - An active-inference account of art adds that aesthetic experience needs primary needs met and "prior preferences recede into the background" ([Van de Cruys, Frascaroli & Friston 2024](https://discovery.ucl.ac.uk/id/eprint/10184831/1/van-de-cruys-et-al-2023-order-and-change-in-art-towards-an-active-inference-account-of-aesthetic-experience.pdf)) [checked].

**H3. The Goldilocks pattern** (developmental and music cognition). Priority: **A**
- **What.** Infants look away from events that are too predictable or too surprising ([Kidd, Piantadosi & Aslin 2012](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0036399)) [checked]. Liking of music is an inverted U in surprisal and in uncertainty, and repetition lowers it ([Gold et al. 2019](https://www.jneurosci.org/content/39/47/9397)) [checked].
- **Where:** Sounding Line D13.

**H4. Suspense and surprise as belief dynamics** (economics, NLP). Priority: **B**
- **What.** A moment has more suspense "if the variance of the next period's beliefs is greater", and more surprise "if the current belief is further from the last period's belief" ([Ely, Frankel & Kamenica 2015](https://www.journals.uchicago.edu/doi/10.1086/677350)) [checked]. Applied to stories with sentence embeddings, uncertainty reduction matched human suspense ratings closely (τ = 0.620 against a human ceiling of 0.652); probability-based measures did worse ([Wilmot & Keller 2020](https://aclanthology.org/2020.acl-main.161.pdf)) [checked].
- **Where:** ToMpathy's payoff map, after Thursday.

**H5. Language-model payoff measures** (NLP). Priority: **A**
- **What.** Narrative flow is the drop in a sentence's surprisal when preceding sentences are added to a summary ([Sap et al. 2020](https://aclanthology.org/2020.acl-main.178.pdf)) [checked]. Context-free sentence entropy rises with position in a document, which is a confound ([Genzel & Charniak 2002](https://aclanthology.org/P02-1026.pdf)) [checked]. Induction heads copy repeated patterns mechanically ([Olsson et al. 2022](https://transformer-circuits.pub/2022/in-context-learning-and-induction-heads/index.html)) [checked].
- **Where:** ToMpathy's payoff map (section 3 of the driver), with the shuffled, novel-span and position controls.


## I. Interpretability: duplicated structures, and recipes in behavior

**Verdict on the curator's question.** Plausible, with partial evidence, and stronger when narrowed.
- **Across positions: contradicted as framed.** A transformer runs the same weights at every position, so a feature appearing at many positions is one copy applied many times.
- **Across depth: established in principle, shown in a toy, visible as a failure in real models.**
  - Networks learn transformed copies of a feature along any axis where weights aren't shared. Vision models learn rotated copies of curve detectors, and convolution removes the need for translated copies ([Olah et al. 2020, equivariance](https://distill.pub/2020/circuits/equivariance/)) [checked].
  - In a two-hop composition task, a transformer stores a second copy of facts for use as the second hop, because its untied layers can't share memory. Sharing parameters across layers unlocks generalization the standard model never reaches ([Wang et al. 2024](https://arxiv.org/html/2405.15071v3)) [checked; the gain is shown in a figure only].
  - In real models the second hop sometimes resolves too late, in layers that lack the needed knowledge. Copying a later state back to an earlier layer fixes up to 66% of failures ([Biran et al. 2024](https://aclanthology.org/2024.emnlp-main.781)) [abstract].
- **Rival explanations with direct evidence:**
  - features that simply persist through the residual stream: crosscoders exist to merge "duplicate features across layers" ([Anthropic 2024](https://transformer-circuits.pub/2024/crosscoders/index.html)) [checked];
  - backups at the same depth: ablating the main name-mover heads costs only 5% because backup heads take over ([Wang et al. 2022](https://arxiv.org/pdf/2211.00593)) [checked];
  - ensembling of similar layers ([Liu et al. 2026](https://www.arxiv.org/pdf/2602.05970)) [checked];
  - dictionary artifacts that fake copies or absences ([Chanin et al. 2024](https://arxiv.org/abs/2409.14507v6)) [checked].
- **Pushback on the framing.** "The same concept, or used in multiple places?" is a false choice: a copy at another depth is both. The real contrast is one copy read many times against one re-derived at each site.
  - Brains are recurrent, so they can call one copy: one region is active across about 9 of 11 task domains in [Anderson's 2010](https://www.doi.org/10.1017/S0140525X10000853) meta-analysis [checked].
  - A single-pass transformer can't, except by generating tokens (chain of thought) or looping.
- **Prediction for the theory.** Stapled recipes are functions. Single-pass models should duplicate them wherever depth demands; looped models and models that reason in tokens shouldn't need to.

**Cheap tests (B):**
- **Observational.** Per-layer transcoders on Gemma-2-2B through the open circuit-tracing tools. Flag cross-layer feature pairs whose encoders and decoders both match beyond a shuffled null. Then ask:
  - Are the copies far apart in depth, and driven independently (recomputation) or by each other (persistence)?
  - Do they have distinct downstream consumers?
  - Depth reuse predicts distant, independent copies with separate consumers.
- **Interventional.** Wang's two-hop task, varying the share of facts used as second hops, untied against looped models at matched compute.

**Borrowing it for human behavior (B):**
- **MoSeq** treats mouse behavior as reused, stereotyped modules with transition probabilities. Shifts in how often modules are used reveal genetic and neural manipulations ([Wiltschko et al. 2015](https://collaborate.princeton.edu/en/publications/mapping-sub-second-structure-in-mouse-behavior/)) [abstract]. Recipes are sequences, so sequence dictionaries (seqNMF, [Mackevicius et al. 2019](https://www.braincogs.org/publications-brain-cogs/unsupervised-discovery-of-temporal-sequences-in-high-dimensional-datasets-with-applications-to-neuroscience)) fit better than static ones [abstract].
- **A reuse test borrowed from weight tying.** Fit behavioral dictionaries tied against untied across goal contexts. If tying loses little held-out fit, the recipes are stapled; if it loses a lot, there are context-specific copies.
- **Caveats:**
  - Dictionaries aren't identifiable; only 30% of features were shared across seeds in one Llama 3 8B setting ([Paulo & Belrose 2025](https://arxiv.org/abs/2501.16615v2)) [checked]. Interpret only atoms stable across bootstraps.
  - Absorption hits exactly the hierarchy the theory posits (a general drive plus a personal variant) and can fake "no reuse".
  - Build from behavioral primitives (edits, pauses, revisions), not language-model embeddings, which import the model's own features.
- **Where:** Sounding Line card D19.

## J. ToMpathy's technical stack

All facts below are as checked on 16 October 2026 against official documentation, package registries and source. The speed figures are from one 2-vCPU server with no GPU.

**J1. Per-token surprisal in the browser.** Priority: **A**
- **What.** Transformers.js 4.3.1 (`@huggingface/transformers`) returns logits for the whole input on a plain forward call, so a page can be scored without the companion. WebLLM's log-probabilities cover generated tokens only.
- **Measured.** SmolLM2-135M int8 scored 4,096 tokens in about 36 seconds in WebAssembly with two threads. Folding the log-softmax and token gather into the ONNX graph cut that to 24.7 seconds, with identical mean surprisal. q4 was about 4.4 times slower than int8.
- **Steal:**
  - SmolLM2-135M, q4f16 on WebGPU and int8 on WebAssembly;
  - 512-token windows with stride 256;
  - within-page normalization;
  - backend, data type and window shown on the badge, because surprisal shifts with each.

**J2. Manifest V3 rules that bite.** Priority: **A**
- **What:**
  - The minimum security policy includes `'wasm-unsafe-eval'`, and remote code is banned. Transformers.js loads its WebAssembly from a CDN outside service workers unless `wasmPaths` points at bundled copies.
  - Service workers stop after 30 seconds idle. Offscreen documents (one at a time) can host Workers.
  - Multi-threaded WebAssembly needs the manifest's cross-origin isolation keys.
  - Chrome 142's Local Network Access prompt applies to public pages reaching loopback. Call the companion from the service worker.

**J3. Chrome's built-in AI.** Priority: **B**
- **What:**
  - The Prompt API has been in extensions since Chrome 138 and on the web since Chrome 148. It exposes no token log-probabilities, so it can't draw a surprisal map.
  - Translator, Language Detector and Summarizer are stable. Writer, Rewriter and Proofreader are in developer trial.
  - Hardware: at least 22 GB free, and either more than 4 GB of video memory or 16 GB of RAM with 4 cores.
  - Chrome 156 ships 20 October.
- **Steal.** The Language Detector as the language gate for the deviation map; the Prompt API for literal questions, with a battery per question.

**J4. Wikimedia's APIs, models and limits.** Priority: **A**
- **APIs.** History through the Action API (`prop=revisions`, with comments, tags and sizes) or REST (`/page/{title}/history`, filterable by reverted, bot, anonymous or minor). Diffs through `action=compare` or REST `compare`.
- **Limits (2026).** 10 requests a minute for clients identified only by IP; 200 for browsers and clients with a proper user agent. Stay at 3 or fewer concurrent requests.
- **Models.** Lift Wing serves revert-risk, damaging, good-faith, article-quality and topic models.
- **Edit types.** `mwedittypes` 3.1.0 (MIT, now on Wikimedia's GitLab) classifies edits by wikitext node type. Python, so it runs in the companion. It took about 200 milliseconds on a 141 KB article.

**J5. Token-level authorship for Wikipedia (WikiWho).** Priority: **A**
- **What.** WikiWho returns every token's authorship and in and out history for about 70 wikis (data under CC BY-SA 4.0). Wikimedia's MIT-licensed "Who Wrote That?" extension colors article text by author with it.
- **Steal.** This is the makers panel's `spans` for Wikipedia, and the backbone of a "how this was made" timeline.

**J6. GitHub history and trailers.** Priority: **A**
- **What.** One commits call returns up to 100 commits with full messages. Unauthenticated limit: 60 requests an hour per IP. Trailers sit in the last paragraph after a blank line; match keys case-insensitively, since tools differ ("Co-authored-by" against "Co-Authored-By").

**J7. Uncertainty displays.** Priority: **B**
- **What.** Quantile dotplots got people to 97% of the optimal payoff in an incentivized task (Fernandes et al. 2018). Hypothetical outcome plots beat error bars for comparing two or three quantities (Hullman, Resnick & Adar 2015). Vega 6.4.0 has examples of both; use `vega-interpreter` under the extension's security policy.

**J8. Content credentials in the extension.** Priority: **B**
- **What.** `@contentauth/c2pa-web` 0.15.3 replaces the deprecated `c2pa` package. Its 8.6 MB WebAssembly should be bundled. It spawns a Worker, so it runs in an offscreen document or extension page. Most web images will carry no manifest, which is absence of evidence, not evidence.

**J9. Visual ideas for a process timeline.** Priority: **C**
- **What:**
  - History flow, which drew a wiki page's authorship as stacked bands (Viégas, Wattenberg & Dave, CHI 2004).
  - Etherpad's timeslider (Apache-2.0).
  - Gource (GPL-3.0; borrow the idea, not the code).
  - Draftback (commercial) and Inputlog (licensed) aren't copyable.

## K. From the curator's 14:17 answers

**K1. Contingency degradation and devaluation: the test for a learned end** (animal learning). Priority: **A**
- **What.** Goal-directed actions are sensitive both to outcome devaluation and to contingency degradation, where the outcome arrives whether or not the animal acts ([Balleine & Dickinson 1998](https://doi.org/10.1016/S0028-3908(98)00033-1)) [abstract].
- **Steal.** Two probes separate three cases:
  - need met another way: a solution stops, while a habit and a learned end persist;
  - disturb or satisfy the candidate end: a learned end is defended and satiates, a habit neither.
- **Where:** Ghost N4c; Sounding Line D24 and D24b; ToMpathy's constructed-value card.
- **Caveat.** Overtraining failed to induce habits in humans in five experiments ([de Wit et al. 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6033090/)) [checked]. A devaluation null in human data is weak evidence.

**K2. Habitual goal selection** (cognitive science). Priority: **B**
- **What.** People select goals habitually and then plan toward them ([Cushman & Morris 2015](https://doi.org/10.1073/pnas.1506367112)) [abstract].
- **Steal.** A fourth case for the end test: devaluing the goal's outcome stops the means, but the goal is still chosen when offered.
- **Where:** Ghost N4c's fourth arm; the theory record.

**K3. Merging of opinions** (probability theory). Priority: **A**
- **What.** If one Bayesian's prior rules out nothing the other's allows, the first's predictions of future observations merge with the second's as information grows; priors that allow the same possibilities merge both ways ([Blackwell & Dubins 1962](https://doi.org/10.1214/aoms/1177704456)) [metadata checked; theorem checked against a secondary source]. With a common prior and common knowledge of posteriors, agents can't agree to disagree ([Aumann 1976](https://doi.org/10.1214/aos/1176343654)) [checked].
- **Steal.** Read disagreement that survives full context as a support gap: one reader can't represent the move.
- **Where:** Sounding Line D21; ToMpathy's two-reader view.

**K4. Convergence across models, and its limit** (machine learning; psycholinguistics). Priority: **A**
- **What.** A position paper argues that representations in different models are converging as models grow ([Huh et al. 2024](https://arxiv.org/abs/2405.07987)) [checked]. But larger models' surprisal fits human reading times worse ([Oh & Schuler 2023](https://aclanthology.org/2023.tacl-1.20)) [checked].
- **Steal.** Test convergence along a size ladder that shares training data: the Pythia suite ([Biderman et al. 2023](https://arxiv.org/abs/2304.01373)) [known].
- **Where:** Sounding Line P1 and D21.

**K5. Play as uncertainty work** (ethology; predictive processing). Priority: **A**
- **What:**
  - play trains responses to unexpected loss of control, and animals create such events by self-handicapping ([Špinka, Newberry & Bekoff 2001](https://doi.org/10.1086/393866)) [abstract];
  - play "is initiated when an animal is adequately fed, healthy, and free from acute or chronic stress", and mild stress such as boredom can facilitate it ([Burghardt 2010](https://www.museumofplay.org/app/uploads/2022/01/2-3-article-comparative-reach-play-and-brain.pdf)) [checked];
  - play "deliberately seeks out or creates surprising situations that gravitate toward sweet-spots of relative complexity with the goal of resolving surprise" ([Andersen et al. 2023](https://doi.org/10.1037/rev0000369)) [abstract];
  - reduced juvenile play leaves adult rats with "impoverished social skills" ([Ham et al. 2024](https://opus.uleth.ca/items/9ee9a037-9ad9-43b8-91ab-da64d394edad)) [abstract].
- **Steal.** Exploration should fall with familiarity and experience, and drop when another deviation is large.
- **Where:** Sounding Line D23 and D23b; Ghost V24 family 3.

**K6. Shared novelty and closeness** (social psychology). Priority: **C**
- **What.** Couples who did novel and arousing activities together reported higher relationship quality ([Aron et al. 2000](https://doi.org/10.1037/0022-3514.78.2.273)) [abstract]. Couples whose consensual sadomasochistic activity went well reported increased closeness ([Sagarin et al. 2009](https://pubmed.ncbi.nlm.nih.gov/18563549/)) [abstract].
- **Where:** the theory record (the curator's closeness mechanism).

**K7. Bunching at reference points** (behavioral economics). Priority: **A**
- **What.** Marathon finishing times bunch just ahead of round-number goals ([Allen et al. 2017](https://doi.org/10.1287/mnsc.2015.2417); working paper [NBER w20343](https://www.nber.org/papers/w20343)) [checked].
- **Steal.** Bunching estimators find set points in stopping data.
- **Where:** Sounding Line D29.

**K8. The writing model, and when the check fails** (writing research; HCI). Priority: **A**
- **What.** Writing is hierarchical and goal-directed, and reviewing evaluates text against goals ([Flower & Hayes 1981](https://doi.org/10.58680/ccc198115885)) [known]. Opinionated suggestions shifted the opinions in participants' essays and their later attitudes ([Jakesch et al. 2023](https://arxiv.org/abs/2302.00560)) [checked].
- **Steal.** Editing protects strongly held goals; weakly held goals drift.
- **Where:** Sounding Line D22; ToMpathy's decision roles.

**K9. Panksepp's three kinds of affect** (affective neuroscience). Priority: **B**
- **What.** Emotional (the seven systems), homeostatic (hunger, thirst) and sensory affects ([Panksepp 2011](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0021236)) [checked].
- **Steal.** Homeostatic affects are felt deviations; emotional systems are the curator's drives.
- **Where:** vocabulary; ToMpathy's drives panel.

