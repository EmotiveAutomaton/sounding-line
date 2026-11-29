# ToMpathy help layer: tooltip and essay outlines

**Superseded 16 October 2026; not the plan.** The curator rejected this outline's direction and length, and wrote his own first draft in his own voice. His decisions that day:
- **Three essays,** one per panel, each behind a "?" beside its heading. Hovering previews the essay over the panel; clicking opens it in a full-window reading view.
- **Format:** alternating paragraphs and pictures, with memes, in his /art voice.
- **Roles:** essay 1 is the general intro, essay 2 the core, essay 3 the hard-science push for alignment readers.
- **Authorship:** his own words only; AI feedback only points at problems. Whether the text is labelled 100% or 95% is still open.
- **Pictures:** AI-generated and declared.

Part B's research notes may still be useful. Parts C and D are not the plan.

**15 October 2026.** Theory and analyst thread. Read against tompathy `29728faea` (0.2.0), sounding-line `0a956219c`, ghost-scale-sim `4be8d9d61`, the /art essay snapshot of 14 October, and the project docs of 13 and 14 October. Statuses move fast; your current word wins.

**What this is.** Material for you to write from: the questions only you can settle, what the copy has to respect, then outlines in variants (three heading tooltips, one essay in three arrangements), a picture plan, voice rules and an honesty ledger. Beats are ordered. Lines marked *anchor* are your own words from the theory store or the theory records, usable verbatim.

**Read order.** Part A first, so the outlines don't make your choices for you.

---

## Part A. Questions for you

1. **One essay or three?** One essay with a chapter per panel, each "?" landing on its chapter; three standalone essays; or one essay plus a short page per panel.
2. **Where does it live?** (a) Help, inside the 360 px panel. (b) A full-tab page shipped with the extension: offline, versioned with releases, no shareable link. (c) A public page on abrahamhaskins.org, which ToMpathy itself can read and the launch posts can link.
3. **Display order or reasoning order?** The panels run attention, expertise, values. Your 13 October order runs process, then departures, then preferences. Which order does the copy teach?
4. **One policy, three clocks?** *Anchor:* "The attentional policy, I'm going to argue, is the actual preference stream. It's where the information can be found. And because of that, we have a record of it through expertise." Read literally, the three panels are one object at three timescales: now, accumulated, standing. Public theory, teaching device only, or out?
5. **The expertise headline.** Lead with your live hypothesis (expertise as a lossy record of past attention and choice, flagged as a hypothesis) or with a safer claim (practice turns choices into reflexes)? And does "neurons that fire together wire together" belong to expertise, or to wanting to want, where your theory actually uses it?
6. **Attention on bare text.** The 0.3 spec shows "No attention supplied" for final-text pages, which is most of the web. Should the 0.2 tooltip set that expectation now?
7. **Which "weak"?** The 0.3 spec forbids an artificial cap and shows true shrinkage instead. Is the sentence a reader leaves with "one person's record can't settle this" (true, and shown) or "we keep individual estimates low" (a design rule)?
8. **The academic layer's tier.** Written by you at 95 or 100, or grey at 60 with the /art appendix move ("So don't read it! Copy/paste it into an AI")?
9. **Numbers.** Directions only, or a handful of numbers with their world named (real records, or a simulated world with known answers)?
10. **Specimen.** Does the essay show ToMpathy reading you (your essay, your mostly borrowed values box), a third party, or the fictional fixture?
11. **The lineup.** Invite readers, in the essay, to run the blind test themselves: strip the names from four readings and try to match them?
12. **The meme.** None or one; if one, which chapter.
13. **Survival in the values chapter.** The top goal nobody can compute, or the designer of the drives and no goal at all? Your 14 October statements go both ways, and the chapter's opening depends on it.

---

## Part B. What the copy has to respect

Findings, not recommendations.

### B1. The help layer today

- **Hover cards are mostly operating instructions:** hover, lock, scroll a reel, drag a separator. The four-step interaction guide already teaches those. Science content: attention has none, expertise has one thesis sentence, values has a long block mixing the model, the display legend and the research caution. Help string lengths: attention 120 words, expertise 140, values 315.
- **Nothing inside a card can be clicked.** `.hover-card` is `pointer-events: none` ([mind.css](https://github.com/EmotiveAutomaton/tompathy/blob/main/src/mind.css)). A "?" has to sit on or beside the heading. Clicking a heading already opens Help at its section after 500 ms, which protects double-click unlock; keyboard activation is immediate.
- **Size.** In the real panel the card is about 340 px wide, `overflow: hidden`, capped at window height. The existing picture slot is 75 px tall, 40 px in windows under 600 px tall. Long cards clip in short windows.
- **Help repeats** the three hover texts and adds "Reading the text" (the ink) and "This account".

### B2. Where the copy lags your own positions

- **"the project prefers 'latent preferences'"** predates 14 October. Now: **drives** (Panksepp's systems plus the body's needs, after Solms) and **values** (learned, personal solution sets: recipes built from drives). The label stays "core values" (your decision, 14 October).
- **Set points are Solms's synthesis,** which you adopted ("We'll use Solms: Panksepp plus bodily needs."). Panksepp kept the emotional systems apart from homeostatic needs. The essay should name Solms.
- **"nerves."** Your 14 October errata repaired the same phrase to "neurons that fire together wire together" (R4). It appears twice: the thesis line and "a measurement of the creator's nerves". The thesis line also carries an em dash.
- **Hebb's home.** In your theory the Hebbian line explains the association route to wanting to want. *Anchor:* "if you paint while you lust frequently, then you start to do them together reflexively". Expertise formation is the separate FORMATION hypothesis, "a lossy, consolidation-transformed record of prior attention and choice under prior context", with a circularity objection on file: attention has to be measured apart from its later effect on expertise.
- **"all of the creator's previous attentional focuses"** outruns the theory. *Anchor:* "Expertise is an imperfect record of previous attention given prior context."
- **Vector angle as reward horizon** rests on a conceptual analogy only ([CONTEXT_RESEARCH.md](https://github.com/EmotiveAutomaton/tompathy/blob/main/docs/CONTEXT_RESEARCH.md) cites Keramati and Gutkin for "the conceptual analogy"). Reach as cost paid has your words behind it and is OPEN.
- **"conceptual model" against "conceptual lens."** Help says the first, the card the second; the theory store calls it a live hypothesis.
- **"independent of the goal hierarchy"** (attention) is true of how the demo was authored, but reads as a theory claim. In your inference order, attention is read off departures from the process the hierarchy describes.

### B3. What 0.3 will actually show (engine spec, 14 October)

- **Every reading names its evidence tier.** T0: final text only, most pages. T1: revision history, as in git essays and Wikipedia. T2: a full process log, as in CoAuthor.
- **Attention:** T2 only (pauses, dwell, suggestions opened and dropped, revisits). T1 becomes "edit focus". T0 shows "No attention supplied".
- **Expertise and habit:** real history at T1 and T2; at T0 the goal tree is a labelled hypothesis, "explanatory and a hook". Habits are repeated patterns; expertise is "candidate expertise", habits that go with outcomes the maker kept.
- **Values:** drives first (population prior), values beneath (preference directions from choices and corrections), predictability, and a borrowed-versus-yours bar on the global tab: "With 12 decisions, 80% of this estimate is borrowed from 4,212 other makers." No artificial cap.
- **Guard rule 1:** "Text describes the artifact; only choices and corrections describe the maker." Your most quotable honesty line, and your answer to the affective fallacy.

### B4. Voice facts

- **The most quoted /art lines aren't your voice.** "Automaticity is the caching of human struggle" and "Expertise is simply the cognitive resolution required to see the load-bearing scaffolding beneath the paint" are self-labelled grey (60%). Your voice is the 95 and 100 text: 286 and 13 of 362 blocks in the snapshot. Model the new copy on those.
- **/art has no Panksepp,** no drives, and almost nothing on the maker's values; values there are mostly the viewer's. The values chapter is new ground with nothing to link back to. "Habit" appears only as automaticity, so the expertise chapter needs one bridging sentence.
- **Your hunch that voice is "its own separate channel" has your data behind it.** At fixed topic, the reader-directed surface of human essays (style, polish) carries who wrote it far more than the problem-directed side does (PD-33: two corpora, two window sizes, confirmed by a mixed-model refit). Low-visibility habits identify the author while visible features identify the situation (G87: 0.78 against 0.38). Voice is the identity channel, measured. Side fact: human polish fades across an essay while machine polish rises (PD-2), window-dependent and no use for detecting provenance.

### B5. What the essay can stand on, in plain words

As of 14 October; Friday's packet may move these.

**Real writing records (CoAuthor, 61 writers)**
- **Pooling won.** The only forecaster that beat population base rates was partial pooling: one shared model with a small personal offset per writer. Small (0.016 half-Brier), holding across writers but not across prompts. "The only way out is together" showing up in real data, at small scale.
- **The big model read itself.** A 27B model asked to forecast writers' choices lost to base rates. With no history it bet on its own habit: 43% on "edit" when writers edited 22% of the time, and never once "dismiss", which writers chose 23% of the time.
- **Prose doesn't predict choices.** Training a model on a writer's own text did not predict what they would pick (86 cells). The faint direction: what a writer selects predicts what they select; how they write does not.
- **LLMs transcribe; they don't judge.** One literal question per call: 64 of 64 exact. Probabilities about people: incoherent.

**Simulated worlds with known answers (Ghost; no human data; quote directions)**
- **One person comes into focus only through everyone.** Values sharpen from one work to fifty because the reader already knows the shared family of motives ("convergent midbrains"). Without that family the leftover error is many times larger.
- **The master can't explain.** Deeper practice makes makers worse at reporting their reasons while their method grows more readable in the work.
- **False labels mislead confidently.** A believed false "a human made this" label moves readers away from the truth, and a trusting reader can't discover the lie.
- **Absence shows under commission.** A drive the maker lacks is nearly invisible in ordinary work and obvious when the work demands it.
- **Asking "who made this and why" protected a learner** where filtering on quality did nothing.

**Not to be claimed:** anything about people from Ghost; that the ink saves effort (rejected in the sim); that Panksepp's seven, Barrett-style values, discount angles or willingness to pay were tested; that a goal hierarchy is the writing history.

---

## Part C. Recommendations

### C1. Architecture: three layers, three jobs

| Layer | Job | Budget | Opens on |
|---|---|---|---|
| Heading card | One idea of science, one picture, one honesty line | 60 to 100 words; one glyph, 316 × 56 px | hover or focus |
| Help, in panel | How to read the display; the mechanics moved out of the cards | short, per panel | existing Help |
| Essay chapter | The science in plain English, then in academic terms | 1,000 to 1,800 words per chapter | the "?" |

- **Mechanics leave the cards.** Reels, locks, separators and Escape go to the interaction guide and a "Using the reader" Help section. Cards carry science.
- **The "?" lives in the heading button,** as a small `CircleHelp` glyph after the title, because cards can't take clicks. Keep the 500 ms mouse guard and immediate keyboard activation.
- **One essay, deep-linked.** Each "?" opens its chapter; the chapters also read straight through.
- **Academic layer as a short coda at the end of each chapter,** rather than one appendix. A reviewer who arrives from a tooltip gets both registers without scrolling. Its tier is your Question 8.
- **Host on your site, drafted in a public repository with commits.** Room for pictures, a shareable link for the launch, and ToMpathy can read it. If you commit as you draft, the essay explaining how ToMpathy reads revision history becomes a T1 reading of itself, which is already the engine spec's first reading target. Keep a 150-word offline summary per panel in Help.
- **A status slot in every card and chapter,** swapped per release. 0.2: "a hand-written demo; the numbers are invented." 0.3: "evidence tier: T0, T1 or T2."

### C2. Voice rules for this copy

From /art's 95 and 100 text. The quoted lines are the models.

1. **Talk to the reader.** In /art, "you" and "your" outnumber "I" about two to one. "Let's" moves the reader: "Let's try to break the theory instead."
2. **Feeling, name, mechanism, pointer, flag.** The drive home you don't remember; then "automaticity"; then calling a function; then "If you want to Wikipedia-dive, the terms you're looking for are..."; then "A quick aside: I'm glossing some of science here."
3. **Run the demonstration on the reader.** "Notice that as I say that, you can feel your appreciation for this non-existent bridge grow." Here the instrument is sitting right next to the page.
4. **Personal, specific hedges; flat confidence.** "I suspect", "I have no idea how to prove that one, though." against "Full stop."
5. **Medium sentences broken by one-line beats.** And, But and So openers. "But not always."
6. **Spaced hyphen, never an em dash.** Keep the quirks ("grey").
7. **Swearing:** none in cards; at most one or two in the essay, at a trust or turning point, never inside a mechanism.
8. **Captions are two-line jokes:** a label, then a deflation.
9. **Confession as credential.** Say what you got wrong; the theory store's dead rows are part of the pitch.
10. **Concede, then hold.** "You'll note that definition encapsulates pretty much all of human activity. You are correct."
11. **Don't imitate the grey register.** No standalone "X is Y" aphorisms as voice models; those were the AI-assisted lines.
12. **Equations stay behind an announced wall,** with permission to skip.

### C3. Tooltip outlines

**Shared frame, fixed order, for all three cards**
1. **Clock tag,** one word: Now, Before, Always. Drop it if you reject Question 4's device.
2. **Claim,** under 20 words, addressed to "you".
3. **Glyph,** 316 × 56 px, house green, introducing no new apparent score.
4. **How to read the display,** one sentence.
5. **Honesty line,** one sentence, plus the version status slot.
6. **The "?" line:** a short tease of the chapter's best idea.

#### Current attention

**1A. Autopilot and spotlight** (divergence first)
1. Now.
2. Most of any text runs on autopilot; attention shows where the maker had to stop and choose.
3. Glyph: a row of grey predicted-word dots, two or three green dots lifted off the line under a faint spotlight.
4. Bigger, bolder phrases have more support for holding their attention at the sentence you're pointing at.
5. Read from where the text departs from what a practiced writer would do, after ruling out slips, habit and context you can't see; the hardest of the three reads. Status slot (0.2: hand-written; 0.3: only where a process record exists).
6. Tease: why a typo isn't attention and a rewrite is.

**1B. Wanting shows in attention** (preference first; bridges to values)
1. Now.
2. *Anchor:* "You want to want something, and that's how you direct attention towards it."
3. Glyph: one sentence with a back-pull (habit) and a forward pull (attention), a small tug of war.
4. Same display line as 1A.
5. My model, not a measurement; the least validated of the three reads.
6. Tease: wanting to want, and the casual email you made professional.
- *Risk:* makes an OPEN link (attention as the preference stream) the headline.

**1C. Linger** (experience first)
1. Now.
2. You've noticed a writer linger one sentence too long. Lingering, reworking and odd departures are the footprints of attention.
3. Glyph: one phrase stretched, with a dwell mark.
4. Same display line.
5. Same honesty line as 1A.
6. Tease: the feet line (*anchor:* "Someone ends up talking about feet for a sentence too long and you're like, ooh, buddy.") belongs in the essay, not the card.

#### Expertise and habit

**2A. Compressed practice** (the ensō)
1. Before.
2. Expertise is what you've decided so many times you no longer have to. My working hypothesis: a lossy record of where your attention went.
3. Glyph: one green ensō with five faint offset circles behind it.
4. Small choices on the left serve bigger goals on the right; each peak is the first goal where a group of choices all meet.
5. A reading of how the parts serve the whole, not the order it was written in. Status slot (0.3: real history where revisions exist).
6. Habit line. *Anchor:* "I think expertise is intended repetition. Habit is all repetition."
7. Tease: why a master can't tell you how they did it.

**2B. Fill in the pyramid** (reader side)
1. Before.
2. *Anchor:* "And that's the power of expertise, is filling in blocks to explain the other decisions, because you've made similar decisions."
3. Glyph: four solid base blocks, hatched unknowns, one apex.
4. The hierarchy is that pyramid on its side.
5. You see only as far up as you've built yourself, and so does any reader, this one included.
6. Tease: reading is running your own way of doing it and watching for differences.

**2C. The master can't explain** (self-blindness)
1. Before.
2. Practice hides a maker's reasons from the maker and leaves them in the work.
3. Glyph: two crossing lines, a miniature of plate 11.
4. Same display line as 2A.
5. Shown in a simulated world, not yet in people.
6. Tease: your habits are your signature.
- *Risk:* leans on a simulation result inside the card itself.

#### Core values

**3A. Drives and recipes** (two layers)
1. Always.
2. Everyone runs on the same few inherited drives. Your values are your own recipes for feeding them.
3. Glyph: the existing contour marks as a legend: rising current, drive; layered current, value.
4. Drives come first because everyone has them; values sit beneath. The arrow and the boldness show confidence in the account, not the strength of the want.
5. From one record this is mostly borrowed from everyone else, and the display says how much; a hypothesis, not a reading of anyone's mind. Status slot (0.2: invented numbers).
6. Tease: why nobody can be read alone.

**3B. Thermostats** (set points)
1. Always.
2. A want works like a thermostat: the further you drift from where you like to be, the harder it pulls and the more you'll pay to get back. *Anchor:* "If you spend a long time not doing LUST things, the LUST need grows until it eventually hits some threshold."
3. Glyph: a set-point line, a wavy life path, return arrows whose length is cost paid.
4. The curve is a proposed preferred state across a life; the tube, how unsure we are; the arrows, observed moves.
5. The curve, tube and arrows are a proposal for drawing this, not a measurement.
6. Tease: how a single edit narrows a want.

**3C. Only together** (anti-capture first)
1. Always.
2. No record, however large, settles what one person values. You can only read someone through everyone else.
3. Glyph: one wide, thin strand beside a braid that narrows.
4. Current work only, Creator and Global are the same question at three scales. Status slot (0.3: borrowed-versus-yours bar).
5. Weak because one record can't settle it, not because anyone turned the dial down.
6. Tease: the theorem behind "together", and why it matters for AI.

### C4. The essay

Chapters are modules; the variants below are arrangements of them. Each module gives ordered plain beats, then the academic coda, figures, status lines and traps.

#### M0. Cold open and contract
1. Cold open, one of: (a) the hand-walker in ice skates, *anchor:* "is this person just crazy? Are they kind of dumb? Are they doing something I don't understand?"; (b) the feet line; (c) "You're reading this next to the thing it describes."
2. Who's talking, at 100%: one line, plus a pointer to the ink on this page.
3. What ToMpathy is: theory of mind pointed at the things people make; a prosthetic for what a practiced reader already does.
4. What it isn't: not mind reading, not a diagnosis, not a detector, not live yet. Status box.
5. The core idea. *Anchor:* "An artifact gives you two different kinds of evidence. It gives you a probabilistic distribution of previous attention, compressed lossily through expertise, and it gives you a record of what the maker chose to attend to when the artifact was created." (Two slightly different filings exist; this is the DECISION_TRACES one.)
6. The map: three panels, or three steps.
7. Permission: skip around; each chapter ends with the academic version.

#### M1. Reading is reverse engineering
1. Reading is running your own forward model and watching where it parts ways with the text (your 4 September position).
2. Expertise predicts most of it. *Anchor:* "The maker's share is small by nature. Process, context, and constraints are the biggest piece."
3. Every departure has four explanations: a flaw in their method, context you can't see, habit, or a choice made under attention. Only the last points at what they want.
4. Whose steps: the true signal is departure from the maker's usual way, but you only get there by running your own steps adjusted for them. The failure is reading yourself: the 27B reader (B5).
5. *Anchor:* "Interesting is a part of the map you can almost figure out. That is why mistakes are almost always interesting."
6. In simulation, reordering the steps changed the answer by exactly zero and saved about 5% of the cost: the order is about effort, not truth.
- *Academic:* Bayesian inverse planning ([Baker, Saxe & Tenenbaum 2009](https://dspace.mit.edu/handle/1721.1/60852)); inverse planning from finished artifacts (Hurwitz, Brady & Schachner 2019); mental states from physical traces ([Lopez-Brau, Kwon & Jara-Ettinger 2020](https://cognitivesciencesociety.org/cogsci20/papers/0085/index.html)); infants copying only deliberate departures, 69% against 21% ([Gergely, Bekkering & Király 2002](https://www.nature.com/articles/415755a)); minimal covering plans (Kautz & Allen 1986); the size principle (Tenenbaum & Griffiths 2001).
- *Prior-art grade:* nearest relative published, instrument new.
- *Figures:* F1, F2, F5.
- *Trap:* this is the chapter most likely to read as solved. On real records, model readers mostly lost to cheap baselines.

#### M2. Now: current attention
1. Attention is a budget (the 20 watts callback), spent where prediction isn't enough.
2. What pulls it: what you're learning about fastest, what you want, and old pulls (habit), against the cost of steering. The first two are yours; the cost term is the analyst's addition, and you suspect "there might be another term in there."
3. Wanting to want. *Anchor:* "if you wrote something too casually and later went back to edit it to be more professional, that would be an example of wanting to want to project more credibility."
4. What a reader sees in finished text: lingering past need, reworking, polish that varies, departures that aren't slips.
5. What ToMpathy reads: process records only (pauses, dwell, suggestions opened and dropped, revisits); revisions give "edit focus"; bare text gives nothing. Why: guard rule 1.
6. The cloud: size and boldness are support; one sentence's frame against a branch's combined frames; shared phrases persist.
7. Honest limit. *Anchor:* "attention is kind of often a god-of-the-gaps thing. You just sprinkle it in where you think consciousness should be." Present and past attention aren't yet separated in tests, and the cloud isn't sentence-precise.
8. Optional, flagged as speculation: where consciousness might sit (Solms: felt prioritization; Graziano: the brain's model of its own attention).
- *Academic:* attention as precision, chosen as a mental action ([Sandved-Smith et al. 2021](https://doi.org/10.1093/nc/niab018)); extrinsic and epistemic value ([Friston et al. 2015](https://doi.org/10.1080/17588928.2015.1020053)); selection history ([Awh, Belopolsky & Theeuwes 2012](https://doi.org/10.1016/j.tics.2012.06.010)); the expected value of control ([Shenhav, Botvinick & Cohen 2013](https://doi.org/10.1016/j.neuron.2013.07.007)); second-order desire (Frankfurt 1971); event segmentation (Zacks et al. 2007).
- *Status lines:* the attention construct is OPEN, flagged suspect by its own author (G53). Human polish measurably fades across essays (PD-2), but nothing yet locates focus sentence by sentence (G88: "without localization").
- *Figures:* F3, F4.

#### M3. Before: expertise and habit
1. Bridge from /art: the drive home you don't remember is automaticity; habit is its everyday name.
2. Your live hypothesis: expertise as a lossy record of attention and choice in context. *Anchor:* "If you make those decisions repeatedly, your expertise bends in a different direction. You become your choices in a lot of ways."
3. Habit against expertise. *Anchor:* "I think expertise is intended repetition. Habit is all repetition." The elbow tic that heals and leaves a habit to unlearn.
4. Reading with it: the pyramid of inference; experts fill in blocks; the first goal where all of a work's decisions meet. *Anchor:* "Why would someone have made this whole painting?"
5. The master can't explain: practice hides reasons from the maker and leaves them in the work (simulation).
6. Voice as fingerprint (B4): hidden habits identify the author, which is why this essay sounds like me on purpose.
7. What the panel draws: this text's goal hierarchy, how parts serve wholes; real history only where revisions exist; "candidate expertise".
8. Honest limits: the formation idea is circular until attention is measured on its own; practice explains a minority of skill differences ([Macnamara, Hambrick & Oswald 2014](https://doi.org/10.1177/0956797614535810)); re-enacting a work doesn't identify its history.
- *Academic:* automaticity and consolidation; Rasmussen's skills, rules and knowledge levels (your literature file calls his abstraction hierarchy "the best unexplored formal match"); habit against goal-directed control by outcome devaluation ([Tricomi, Balleine & O'Doherty 2009](https://sites.socsci.uci.edu/~lpearl/courses/readings/TricomiEtAl2009.pdf)); Morelli's involuntary details; Gosselain's pottery (identity in low-visibility features); function-word stylometry; Hebb 1949, with the slogan's usual credit to Shatz and a flag that it simplifies.
- *Status lines:* G87 and PD-33 supported on human essays; FORMATION untested, logic only; self-blindness supported in simulation only.
- *Figures:* F6 to F9.

#### M4. Always: core values
1. Two designers: evolution built the drives; you and your culture built the values. Where survival sits is open in your own record (Question 13): on 14 October you first held it as the top goal ("it is impossible to work that math"), then floated "What if survival is never a top goal at all?" and judged that "an unsatisfying answer. But it does maybe fit." Write this beat after you decide.
2. The drives: Panksepp's seven (PANIC/GRIEF shown as Belonging) plus the body's needs, after Solms. Everyone has them. *Anchor:* "Emotions are just pre-made solutions to common problems."
3. Drives are set points: they grow when unmet. *Anchor:* "Maybe being bored is your SEEKING channel needing to do some seeking."
4. Values are recipes: combinations of drives into personal solutions, like FEAR and SEEKING as escape routes, or imagining a bear to run a faster marathon. Learned means never become ends; they bend the map. *Anchor:* "It's just a massively distorted transition map."
5. How a want shows: the cost paid to move toward a state; each correction narrows it rather than reading it whole; costly departures from your own habit show what you're trying to become.
6. Absence: what someone doesn't care about shows in how they do work they were assigned (simulation).
7. Why one person is hard: from behavior alone, what someone wants can't be pulled apart from how they plan without shared assumptions, and those come from everyone. Simulation: one maker sharpens across many works only through the shared family. Real records: the only forecaster that beat base rates borrowed from everyone.
8. Anti-capture. *Anchor:* "The anti-capture comes from the fact that the error bars are going to continue to be unacceptably large until we include a mountain of data." Present it as a proposal; the display shows true shrinkage, never a cap.
9. Reading the display: drive and value marks; confidence is not strength; curve, tube and arrows as a proposal; the three perspectives; at 0.3, the borrowed-versus-yours bar and predictability.
10. What this is not: not a diagnosis, not a personality test; a hypothesis that shows its evidence and its limits (Part D, item 2).
- *Academic:* homeostatic reinforcement learning ([Keramati & Gutkin 2014](https://elifesciences.org/articles/04811)); [Solms 2019](https://www.frontiersin.org/articles/10.3389/fpsyg.2018.02714/full); Panksepp 2007 and [Alcaro & Panksepp 2011](https://doi.org/10.1016/j.neubiorev.2011.03.002), with the seven held as "a design vocabulary, not an empirical count"; Barrett's constructionism as the values layer, flagged as your synthesis; Allport's functional autonomy against your "no learned ends"; coactive learning ([Shivaswamy & Joachims 2015](https://jair.org/index.php/jair/article/view/10939)) and preferences from edits ([Gao et al. 2024](https://arxiv.org/abs/2404.15269)); IRL (Ng & Russell 2000) and MaxEnt IRL (Ziebart et al. 2008); non-identifiability ([Armstrong & Mindermann 2018](https://arxiv.org/abs/1712.05812)); identification through variation ([Cao, Cohen & Szpruch 2021](https://arxiv.org/abs/2106.03498)); partial pooling (Efron & Morris 1977); CIRL (Hadfield-Menell et al. 2016); mesa-optimizers ([Hubinger et al. 2019](https://arxiv.org/abs/1906.01820)); adaptation-executers (Tooby & Cosmides 1992).
- *Prior-art grades:* survival as no represented goal, same claim (Tooby & Cosmides); corrections as constraints, method published and application new; values as copied recipes over drives, parts published and composition not found.
- *Status lines:* human value recovery untested; convergence and absence supported in simulation; pooling's real gain small; anti-capture an untested proposal.
- *Figures:* F10 to F13.
- *Traps:* the affective fallacy (content is not motive); LUST or RAGE beside a named person (Part D); "98% from fifty" quoted against anti-capture (it converges through the shared family).

#### M5. The ink (short)
1. The four tiers, one line each, pointing to /art for the argument.
2. Declared against inferred: in 0.2 the ink is the page's own disclosure; inference is a later question.
3. The sentence card: involvement and confidence are separate scales, up to three evidence lines, an estimated prompt for ghost text.
4. What the simulation says it's good for: a reader's habit (ask who made this and why), not a maker's signature.
5. Unmarked text keeps its styling; don't read it as human.
6. The flag-planting meme lives here, if anywhere (C6).

#### M6. What we know and don't
The honesty ledger (C7) in prose, dated, with real records and simulated worlds kept apart.

#### M7. Break it
1. The lineup: four readings, names stripped; can someone match them? *Anchor:* "if they want to run this test on it, they can run it themselves."
2. What would change your mind, panel by panel.
3. Where to send failures.

#### M8. Close
1. Why it matters. *Anchor:* "The terminal value is not the seeking. It is the SUM OF THEM BOTH."
2. Together: humanity's set points, readable only in aggregate.
3. The ask, in the register of /art's closing plea.

#### M9. Formal statements for the codas
Variables in plain words; one per panel.
- **Attention.** Where processing goes is chosen like any action: the value of an attention policy is the preference satisfaction it's expected to bring, plus the information it's expected to gain, minus the cost of the control it needs; habit sets the prior over policies.
- **Expertise.** Tomorrow's know-how is today's know-how updated by what you experienced, where your attention went and the context you were in, minus forgetting and interference.
- **Values.** The chance of a choice rises with its score; the score uses everyone's weights plus your personal offset, shrunk toward everyone's in proportion to how little of your record there is; each correction you make rules out every preference that would have kept the old version.

#### Three arrangements

| | **A. Three clocks** | **B. How to read a maker** | **C. One specimen** |
|---|---|---|---|
| **Spine** | Now, before, always | The steps of reading | One artifact through all three panels |
| **Order** | M0, M2, M3, M4, M5, M6, M7, M8; M1 folded into M0 | M0 with the hand-walker; M1; M3 as step one; M2 as step two; M4 as step three; M4 items 7 and 8 as step four; a note on why the display order differs; M5 to M8 | M0 opening (c); a specimen paragraph; M2, M3 and M4, each cut to what the panel says here, why, and how sure; voice (M3 item 6) promoted; M5 as a reveal; M8 |
| **Matches** | the panels and the cards | your 13 October inference order | the launch, and your "I've been doing it all along" move from /art |
| **Best for** | first-time users | academics and reviewers | the public drop |
| **Length** | 5,000 to 6,000 words | 6,000 to 7,500 | 3,500 to 5,000, plus screenshots |
| **Risk** | can read like a manual | asks more of a casual reader | needs a commissioned or 0.3 reading of the specimen |

### C5. Pictures

**Rules**
- Name each figure's world: real records, simulated world, or illustration.
- Label each image's Ghost Scale tier, as /art does. An essay about reading intent that skipped its own labels would become the story.
- Ghost plates with grey headlines (○) carry machine-written titles under the walkthrough's own convention. Rewrite the headline yourself or keep the label.
- Cards get small schematic glyphs in the house green; photos and memes stay in the essay.
- Brain sketches stay schematic and say so.

**Cards:** G1, autopilot and spotlight; G2, the ensō stack (or the pyramid); G3, a drive-and-value legend from the existing contour marks; G4, the braid, on a small card of its own for the Global tab. The existing hierarchy key works once its accessible label changes: "Many local attentional choices feed into fewer habits and broader goals" implies a formation history the panel disowns.

**Essay**

| # | Figure | Module | Source |
|---|---|---|---|
| F1 | Forward model against inverse reading | M1 | new |
| F2 | The four-bin classifier; only the attention bin feeds values | M1 | new |
| F3 | Autopilot and spotlight, full size | M2 | new |
| F4 | Tug of war: attention against habit, cost as length | M2 | new |
| F5 | The 27B reader reading itself: its forecasts against what writers did | M1 or M6 | new, real records |
| F6 | The ensō stack | M3 | new, or the /art ensō with a "10-millionth" callback |
| F7 | The pyramid of inference | M3 | new |
| F8 | The master can't explain | M3 | [plate 11](https://github.com/EmotiveAutomaton/ghost-scale-sim/blob/main/figures/walkthrough/11_the_master_cannot_explain.png) (◐) |
| F9 | Who against situation (G87) | M3 | new, real records |
| F10 | Two designers: evolution, drives, values, actions | M4 | new |
| F11 | The thermostat with cost arrows | M4 | value-card art, enlarged |
| F12 | Half-space narrowing: one cut per correction | M4 | new |
| F13 | The braid, beside values coming into focus | M4 | new, plus [plate 27](https://github.com/EmotiveAutomaton/ghost-scale-sim/blob/main/figures/walkthrough/27_values_into_focus.png) (○) |
| F14 | Excavating Intent | M5 | yours, from /art |
| F15 | ToMpathy reading this essay | M0 or arrangement C | screenshot |

### C6. The one meme

- **The flag:** the Ghost Scale panel's "I, Abraham the goddamn human, made this", in M5. Already yours, already argued into the theory, and it plants exactly the flag you described. One wrinkle worth a caption joke: the hand-lettered panel (credited to Lincoln Young in the preprint; [Ghostscale_creator.png](https://github.com/EmotiveAutomaton/ghost-scale-sim/blob/main/figures/Ghostscale_creator.png)) reads "Lincoln", and the rendered panel that reads "Abraham" ([ghost_scale_pair.png](https://github.com/EmotiveAutomaton/ghost-scale-sim/blob/main/figures/ghost_scale_pair.png), right) is the one /art labels Curator (60%), as the live page showed on 15 October. The only version that names you is the one a machine helped draw.
- **The joke that teaches:** "Is this a pigeon?", relabelled "Is this a preference?" and pointed at a typo, beside the four bins in M1. Projection, explained in one image.
- **The guard rule as a meme:** Drake, rejecting "what the text is about" and approving "what the maker chose", at M4's affective-fallacy beat.

The first is yours; the other two use third-party images, as /art does.

### C7. Honesty ledger

| Claim | Say it like this | Standing, as of 14 October |
|---|---|---|
| ToMpathy reads minds | It reads traces and offers hypotheses, with the evidence shown | design rule |
| Attention can be read from text | Only where a process record exists | 0.3 spec |
| Expertise is a lossy record of attention | My working hypothesis | untested, logic only |
| Masters can't explain their reasons | In a simulated world | supported (simulation) |
| Habits identify the writer | In real essays, the hidden habits do | supported (test) |
| The hierarchy is the writing history | Never | contradicted (simulation) |
| Seven drives | A working vocabulary; the count is contested | literature |
| Drives as set points | Following Solms | adopted 14 October |
| Values as recipes of drives | My model | logic only |
| Edits narrow a want | The math exists (coactive learning); applying it to makers is new | open |
| One person's values are recoverable | Only through everyone else's | theorem, simulation, small real gain |
| Anti-capture | A proposal | untested |
| Vector angle as time horizon | A proposal for drawing, or drop it | no basis yet |
| LLMs can read people | As transcribers, not judges | real records |
| The ink saves readers effort | Don't say it | rejected (simulation) |
| Asking "who made this and why" helps | In a simulated world | supported (simulation) |
| Confidence numbers | Relative, unless a module passed calibration | 0.3 spec |

### C8. Fixes regardless of variant

1. "nerves" to "neurons", in both places.
2. Remove the thesis line's em dash and drop "all of".
3. Replace "the project prefers 'latent preferences'" with the drives-and-values wording.
4. Name Solms wherever set points appear.
5. Recast "independent of the goal hierarchy" as a display fact: drawn from a separate part of the analysis.
6. Make "conceptual model" and "conceptual lens" one phrase: "working hypothesis".
7. Relabel the hierarchy key's accessible description.
8. Move the mechanics from cards to the guide and Help.
9. Put the "?" glyph in the heading button.
10. Angle as horizon: call it a proposal, or take it out.

### C9. My picks, and why

- **Cards: 1A, 2A and 3A, plus 3C as the Global tab's card.** One frame across three panels, so each teaches the others; each explains its display; the hard honesty sits where readers look.
- **Essay: arrangement B's body inside C's bookends.** B is the most faithful to your theory and the most defensible to a reviewer; C's opening and its reveal give the drop a hook and your voice a stage.
- **Host:** your site, drafted in a public repository with commits.
- **Meme:** the Excavating Intent flag.
- **Pre-mortem on my own picks:** B's body is long for a casual reader arriving from a tooltip. If the drop audience bounces, arrangement A is the fallback.

---

## Part D. Dissent and pre-mortem

Each item is marked as a genuine objection or a stress test.

1. **Forer** (genuine). Value text that fits anyone feels eerily right. The people you want judging this will run a lineup before anything else; if the eeriness is generic, the lineup becomes the story. Invite it (M7).
2. **Clinical ethics** (genuine). You introduce yourself as a psychologist. The APA code allows opinions about a person's psychological characteristics only after an adequate examination, and otherwise requires psychologists to "clarify the probable impact of their limited information" ([Standard 9.01](https://www.apa.org/ethics/code)). Psychiatry's Goldwater rule bars professional opinions on people not examined ([The Ethics of APA's Goldwater Rule](https://jaapl.org/content/44/2/226); [Interpreting the Goldwater Rule](https://jaapl.org/content/45/2/233)). A card reading LUST or RAGE beside a named essayist is that kind of opinion. The borrowed-versus-yours bar, the tier label and the evidence list are the 9.01 move; say so in M4 item 10, and decide whether charged drive names need gentler labels on third parties.
3. **Literary theory** (genuine). The intentional fallacy (Wimsatt & Beardsley 1946) will be the humanists' first objection, the affective fallacy (1949) their second. Guard rule 1 answers the second. For the first: intention as an inference from the object rather than a biographical fact (Baxandall), and never as the measure of a work's worth.
4. **Neuroscience** (genuine). "nerves"; the slogan drops Hebb's causal "takes part in firing it" and skips reward-driven and error-driven learning; schematic brains look more exact than the account. Keep the drive-card qualification and repeat it in the essay.
5. **Interface** (genuine). Hover-only content fails on touch; cards can't be clicked; long cards clip in short windows; a card that teaches competes with the page beside it. Short cards, depth in the essay, and Help mirroring the cards for keyboard and touch.
6. **Statistics** (genuine). The "98% from fifty" plate will be quoted against anti-capture. The answer is in the plate's own footnote: it converges through a shared six-profile family.
7. **Versioning** (genuine). Copy written for the 0.2 demo goes wrong at 0.3: attention vanishes on bare text and values become mostly borrowed. The status slot is the cheap fix.
8. **Your own labels** (genuine). If any figure, caption or coda is AI-assisted, mark it. This essay is the one place a missing label would sink the argument.
9. **Drives as set points or as programs** (stress test). Solms reads them as felt needs; Tooby and Cosmides as superordinate programs. The essay needn't choose, but a reviewer may ask.
10. **"Core values" over a list led by drives** (stress test). You kept the label on 14 October; flagged only so the essay names the choice once.

---

## Sources

**Repositories**
- tompathy: [HoverCard.tsx](https://github.com/EmotiveAutomaton/tompathy/blob/main/src/components/HoverCard.tsx) (current card text), [App.tsx](https://github.com/EmotiveAutomaton/tompathy/blob/main/src/App.tsx) (Help and the interaction guide), [mind.css](https://github.com/EmotiveAutomaton/tompathy/blob/main/src/mind.css), [CORE_VALUES_DESIGN.md](https://github.com/EmotiveAutomaton/tompathy/blob/main/docs/CORE_VALUES_DESIGN.md), [CONTEXT_RESEARCH.md](https://github.com/EmotiveAutomaton/tompathy/blob/main/docs/CONTEXT_RESEARCH.md), [art-snapshot.json](https://github.com/EmotiveAutomaton/tompathy/blob/main/src/core/art-snapshot.json) (per-block Ghost Scale tiers).
- sounding-line theory: [THE_TRIPLE_INFERENCE.md](https://github.com/EmotiveAutomaton/sounding-line/blob/main/docs/theory/THE_TRIPLE_INFERENCE.md), [THREE_COGNITIVE_LAYERS.md](https://github.com/EmotiveAutomaton/sounding-line/blob/main/docs/theory/THREE_COGNITIVE_LAYERS.md), [DECISION_TRACES.md](https://github.com/EmotiveAutomaton/sounding-line/blob/main/docs/theory/DECISION_TRACES.md), [READER_HEURISTICS.md](https://github.com/EmotiveAutomaton/sounding-line/blob/main/docs/theory/READER_HEURISTICS.md), [ALIGNMENT.md](https://github.com/EmotiveAutomaton/sounding-line/blob/main/docs/theory/ALIGNMENT.md), [the 14 October errata](https://github.com/EmotiveAutomaton/sounding-line/blob/main/docs/design/archive/SOUNDING_LINE_THEORY_ERRATA_2026-10-14.md).
- ghost-scale-sim: [READING_INTENT.md](https://github.com/EmotiveAutomaton/ghost-scale-sim/blob/main/docs/theory/READING_INTENT.md), [WALKTHROUGH.md](https://github.com/EmotiveAutomaton/ghost-scale-sim/blob/main/WALKTHROUGH.md), [walkthrough figures](https://github.com/EmotiveAutomaton/ghost-scale-sim/tree/main/figures/walkthrough).
- The essay: [Art: A Unifying Model](https://abrahamhaskins.org/art/).

**Project docs:** `claude/THEORY_RECORD_2026-10-14.md`, `claude/LEVEL_SET_2026-10-14.md`, `claude/TOMPATHY_ENGINE_SKELETON_SPEC_2026-10-14.md`, `claude/RESULTS_AND_ENGINE_PLAN_2026-10-14.md`, `claude/LEXICON_DRAFT_2026-10-13.md`.

**Ethics:** [APA Ethical Principles, Standard 9.01](https://www.apa.org/ethics/code); [The Ethics of APA's Goldwater Rule](https://jaapl.org/content/44/2/226); [Interpreting the Goldwater Rule](https://jaapl.org/content/45/2/233).

Literature links sit inline in C4.
