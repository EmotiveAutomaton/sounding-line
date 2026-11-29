# Where we stand, and what to ask next (30 October)

> **Read Part 1, then answer Part 2 out loud before reading Part 3.** Part 4 holds my suggested answers to your three open questions from 25 October. Leave it until you've walked them.

*State as of Sounding Line `af1834c46` (30 October, 03:41 PDT), Ghost Scale Sim `52b4da975` (03:57 PDT) and ToMpathy `5f3ad0a` (18 October; nothing new since). Four research agents cited over 160 sources between them, mostly from 2024 to October 2026, some read only at abstract level. Another agent checked this document against the repositories and the sources before filing.*

**Where the theory thing is.** The 25 October questions are in the project as `claude/THEORY_RESEARCH_2026-10-25.md` ("Your walk, against the research"), Part 1. They're still open, so Part 2 carries them forward unchanged. You called them surface questions for panel three, which I read as core values. Most of the new questions sit lower, on panels one and two and the engine's machinery, where your worry about process coming first points. Questions 4 and 5 bear on panel three too.

## Part 1. Where we stand

### 1.0 Corrections first

The week surfaced four errors of fact in my 25 October documents and five design flaws in my packets: two in Sounding Line's and three in Ghost's. Ghost's flaws partly decided, or left untested, parts of four of its studies. All nine are in the corrections log.

| Document | What I wrote or designed | Corrected | Class |
|---|---|---|---|
| Sounding Line packet; theory document, section C | GEN1's genre test couldn't detect differences under about 31 points | Unsupported. GEN1's totals don't show how many writers were identified in one genre but missed in the other, which the figure needed. The rebuilt test measured its own sensitivity: nowhere on its grid does it reach 80% power | arithmetic |
| Sounding Line packet | ScholaWrite has under 10 project-scoped author identities | 12 (the paper reports 10 graduate students; some wrote in more than one project) | data |
| Sounding Line packet | ScholaWrite's 15-way labels summarised as "label noise at this grain", from an older run's macro-F1 of 0.048 | Superseded: the repository had already rejected that reading. A cheap classifier's low score doesn't show the labels are noise | scope |
| Theory document, section B | Fine-tuned classifiers "did much better" on ScholaWrite's intention labels | Only on the paper's split, which shares projects between training and test. On held-out projects they did no better than always guessing each project's commonest label | scope |
| Sounding Line packet | WA0's identification reference built by leaving the writer out | Flawed: a reference built from everyone but her can still carry her identity. You approved a corrected control (separate donors, probes and gallery), and the results below use it | design |
| Sounding Line packet | Cost overruns: "S4 first", then only a cheaper *exact* implementation | That gave full-corpus studies no route to a frozen sample, so the timing pyramid, the pieces study and the value encoder stopped at their caps (1.7) | design |
| Ghost packet, W1 and W6 | Piece libraries meant to test which intervention separates ends that share pieces | Some pieces in every library serve a single end, so in sampled worlds two ends never shared every available piece. The question was answered only in a test fixture | design |
| Ghost packet, W7 | Attention worlds: goals veto unit types, and the habit proposes every type | A vetoed type never appears in the final text, so the text alone gives away the goals. With the protocol's uniform habit, where pauses fall carries no information | design |
| Ghost packet, W13 | Four shifts to separate an agent that reads a cue as evidence from one that values the cue | Two of the four can't separate them. Without the cue, or with restoration only delayed, the learner never has reason to change its trust in the cue, so it chooses exactly as the proxy does | design |

**A possible update, and the correction above.** ScholaWrite's published version (ACL 2026) adds GPT-5 zero-shot at 0.41 weighted F1. That's about the floor. Weighted F1 rewards the commonest label, and always answering "text production" (57% of actions) would score about 0.42 at the corpus's label shares, which the paper's random 80/20 split should keep. The paper reports no such baseline, so my 25 October line that zero-shot readers "stayed near the floors" stands. Its other half, "fine-tuned classifiers did much better", is the scope correction in the table (3.1).

### 1.1 The week in five lines

- **Ghost finished its whole commission**: 13 study families and 8 follow-ups, all in constructed worlds. It confirmed that choosing questions by expected information beats a fixed order (N16, 1.4), and it's holding for theory review, as you asked this morning.
- **Sounding Line worked for two days, then idled.** From 27 to 29 October about 98% of its research slot-hours sat idle, by its own estimates, with none of the eight required cards ready.
- **The process cards are what stalled.** The packet put process near the front: pieces and the timing pyramid ranked second and third of seventeen, behind only the identification check. They stopped on cost caps and on one broken shared extractor. What landed was cheaper: telling writers apart, rating data, a pause association, and one process readout on a second corpus.
- **ToMpathy pushed nothing.** No branch has a commit after 18 October, and no record says why. Most of its packet didn't depend on Sounding Line. Separately, the habit-badge licence and reader identity it was due to receive are ready in Sounding Line, held on your approval of the receiving copy.
- **No inverse reinforcement learning ran on real records.** Ghost's readers do exact inverse planning, but only in constructed worlds. Sounding Line's goal reader on CoAuthor (WC1) never started, because it waits on the pieces study.

### 1.2 How close the engine is

ToMpathy shows three panels beside a text:
- **current attention**, what she's attending to now;
- **expertise and habit**, local choices flowing toward broader goals;
- **core values**, drives and constructed values.

The engine has to fill each panel from real records. This table shows what it can fill as of today.

| Panel | What it would draw on | Admitted now | Missing |
|---|---|---|---|
| **1. Current attention** | A model of routine production, and evidence about what departures from it mean | Two pause associations. Departures from the engine's reader come after longer pauses (EV1, before this week). Words her own history makes less expected come after longer pauses (D33, new) | The timing pyramid (cost-held). Sentence-level departures (not started). Any test that departures track attention rather than difficulty or skill |
| **2. Expertise and habit** | A record of the writing process, then pieces, plan roles and goals | Telling writers apart by habit, licensed for CoAuthor (delivery held). Drafting against revising from process alone, on ScholaWrite only, never planning | Pieces (no result). Goals (never started). Plan roles (the paid labeller failed its format check). Edit-intent labels for CoAuthor (the classifier failed its agreement gate) |
| **3. Core values** | Evidence about what she values, and a reader for it | Personal harm-topic leanings recur in rating data. The repository says this doesn't establish values | Any person's value direction from Community Alignment (encoder cost-held). Value codes (paid labeller not run) |
| **Machinery** | A reader that infers hidden causes from behaviour and chooses what to look at next | Ghost's exact readers. An adaptive question scheduler, confirmed (N16). Both are in constructed worlds | Any connection to real records |

**In one line:** on real records the engine can tell writers apart by habit in one corpus and label drafting against revising in another. It has two pause associations and a constructed-world map of what passive records can't identify. The event record that would say who typed what, when and from which offer is still blocked at the shared extractor (1.7).

### 1.3 New effects in real records (Sounding Line)

**Process side**

- **Personal fluency under shared fluency** (D33). In CoAuthor, a word her own past writing makes less expected comes after a longer pause. That holds beyond a comparable writer's history, a population word model built from the other writers' text, and what's on screen. The population model is a three-gram model; the planned GPT-2 baseline hasn't run.
  - Each nat of added surprise under her own history goes with a pause about 4% longer: coefficient 0.038 on log pause, 95% interval [0.027, 0.052], from 35 writers and 52,127 words.
  - The comparable writer's history has the larger coefficient (0.103). The repository warns that this isn't a test of which predicts better.
  - The result is observational. Full-population and causal questions stay open.
- **What she's doing, from process alone** (PP3). The model saw only timing and edit features, never the words. On ScholaWrite's 61,504 labelled actions it recovered expert labels on held-out projects better than a frequency guess.
  - Macro-F1 was 0.386 against 0.263, an excess of 0.123 [0.108, 0.133]. Macro-F1 averages each class's F1, a balance of how many of its predictions are right and how many of its cases it catches. Every class counts equally, and a class never predicted scores zero.
  - Edit features carried about 0.05 of it.
  - It never predicted planning across 5,959 planning actions, and it caught about 28% of revisions. In practice it separates drafting from some revising.
  - Its 15-way score (0.090, against 0.049 for the frequency guess) is about double what the packet told the agent to expect.

**Value side**

- **Personal harm-topic leanings recur** (CA5). In DICES, 123 raters judged the harm in 350 chatbot conversations.
  - Which harm topics a rater judged more harmful recurred across different conversations. This held after removing her demographic group's responses and her overall harshness: correlation 0.140 [0.105, 0.174], stable across 12 specifications.
  - Her overall harshness recurs almost perfectly (0.980).
  - The repository's wording is that this "does not establish private values".
  - A humour analogue in 50,691 Jester raters is small: joke-topic preferences recur beyond joke popularity and rating generosity at 0.025 [0.021, 0.029].

**Telling writers apart**

- **Finished-page habits** (WA0.h1). A CoAuthor writer's final-document habits picked her out of a gallery of 30 at 42%, where chance is about 3%. That's after adjusting for accepted AI text: 0.422 [0.267, 0.578].
  - An independent reference built from other writers on the same prompts scored 0%.
  - Page style alone reached 0.289, and typing rhythm 0.822.
  - The primary held across five role partitions, single feature-block removals and a second reader. Some process channels didn't hold.
  - A second test used the reading-order study's 29 writers, who overlap these. On session-average style it identified 22 of 29, where an independent-context reference identified none (galleries of 19 to 20).

**Nulls, and how much each can say**

- **Fiction.** No general fiction advantage: rhythm leans creative by +0.125 [0, 0.25], and style leans argumentative by −0.125. The test can't reach 80% power anywhere on its grid, so it can't settle your claim either way. Of the three stronger fiction tests, one was built but didn't score, and two never started for lack of their datasets.
- **Recent against whole history.** Under a corrected control, a writer's recent handling of suggestions didn't forecast her next choices better than her whole history: −0.0009 [−0.0086, 0.0079].
- **Directed reading.** Reading a writer's sessions in an order chosen from metadata didn't identify her faster than random order (p 0.153 on the registered rank test, which was specified after the original results).
- **Stage 14's personal models.** Their null is uninformative rather than negative. In 49 of 86 cells, even an added improvement of 0.05 wouldn't be detected reliably (at least 80% of the time).
- **Instruments that failed their gates:**
  - An off-the-shelf edit-intent classifier agreed with blind labels at κ 0.18 against a 0.6 gate. κ measures agreement beyond chance (0 is chance, 1 perfect). The blind labels were the agent's, not people's.
  - The capture instrument missed its avoidance gate by one world (17 of 20 against 18).
  - The page, person and process comparison licensed nothing in any of its 30 calibration worlds.
  - "Paying to say it herself" had 24 eligible writers against 25 required.

### 1.4 Ghost: reading process (constructed worlds)

*Every Ghost result is a miniature, with exact readers, in worlds Ghost builds. None is evidence about people. Effects are in nats unless marked: a nat is a unit of evidence, and one nat multiplies the odds between two accounts by about 2.7.*

- **N16 confirmed: choosing what to look at next by expected information beats a fixed order.**
  - A sequential test crossed its evidence threshold at block 175 (672,000 cases).
  - The mean gain over the fixed order was 0.065 nats per case, against a 0.02 margin, and all 175 block means beat the margin.
  - It's the week's one confirmed reader tool, and ToMpathy's question scheduler was waiting on it.
- **Getting the pieces wrong cost more than any question gained** (W1, W1F1, W5; the comparison across studies is mine).
  - After 32 ordinary choices, one well-chosen intervention didn't beat one more ordinary choice by the 0.05-nat practical bar at any level of overlap (gains 0.043, 0.006 and 0.008). The interventions were: remove a piece, satiate an end, or switch situation.
  - Eight interventions gained 0.16 and 0.14 nats where pieces serve few ends, and 0.003 where they serve many, all with wide uncertainty (standard errors 0.06 to 0.09).
  - At 128 records, merging or splitting pieces lost 1.2 to 1.4 nats on the true ends. For the more decisive makers, about one reading in ten put more than 0.9 of its belief on wrong weights (2 to 4% for the noisier ones). At 32 records the losses were 0.15 to 0.60 nats.
- **Set points: pushing beats watching, on average** (W2, W2F1).
  - Four designed disturbances found which variable a hidden controller holds steady, and its set point, better than four more natural records (0.14 to 0.42 nats). The gain held under heavier-tailed noise.
  - The typical case still gained under 0.1 in most cells, and a wrong model of drift sank 5 of 16 cells.
  - The passive signature assumes the regulated variable is the one whose variance is suppressed. It named the wrong variable 20 to 35% of the time after 32 records, even with the uncontrolled variance supplied, so real failure rates would be higher.
- **Attention: where pauses fell added almost nothing beyond the final text** (W7, W7F1).
  - The gain was at most 0.0005 nats per goal-triggered event at 32 units, and at most 0.009 early in a draft.
  - What got replaced in revision added more, up to 0.068 nats in total.
  - My design partly built this null in (1.0).
- **Drifting wants** (W8, W8F1).
  - The predicted signature of a reader that underestimates drift is error that rises with more history. It appeared even for correct readers, so it can't diagnose one.
  - At short histories, reading the whole history beat adaptive reading unless wants drifted fast.
- **A maker's deviation from her population** (W4, W4F1).
  - Borrowing a population prior never meaningfully improved detection at a fixed false-alarm rate, however many other makers it was estimated from. The differences in the share of deviating makers detected ran from −0.073 to +0.003. Even the true prior didn't help (−0.079 to +0.0005).
  - Detection was sampled only at 8, 32, 128, 512 and 1,024 records. In one setting it was 76% at 128 and 92% at 512, so 80% falls somewhere between. In the other two it peaked just under 80% at 512 (77% and 79%), then fell to 35 to 36% at 1,024. That fall looks like an artifact of the threshold arithmetic rather than a real requirement. That's my reading; the repository reports only "not within 1,024".

### 1.5 Ghost: ends, uptake and groups

> **Spoiler for your 25 October questions.** These studies were built from your walk, and they bear on all three open questions. Skip to 1.6 to keep your week of thinking unanchored. Nothing later in Part 1 depends on them.

- **RAGE-like signals at a block are weak, conditional evidence about wants** (W6, W6F1, W6F2).
  - They give about 0.02 nats per logged block at strong signal, and at most 0.006 at weak signal. Three logged blocks are worth about one designed satiation probe.
  - The benefit vanishes when the triggering block isn't logged.
  - Assuming the signal is tied to wants, when it really tracks habit or broken expectation, misleads at higher block rates (−0.10 to −0.44 nats).
  - Whether such signals separate ends that share pieces went untested (1.0).
- **A held end against a habit that carries feeling** (W12, W12F1).
  - Within the trained range, trades, devaluation and substitution never separated them through 32 records.
  - Only a planted pleasure-in-the-act signal, one that ends have and habits lack, separated them, in 1 to 6.5 records.
  - Distress at being blocked never separated them when both types share it.
  - To separate a sacred value from an ordinary end, many small trades gave about 47 to 50 nats, and one large sacrifice only 0.01 to 0.39.
- **Persistence or proxy** (W13). The question was whether an agent reads a cue as evidence of restoration or values the cue itself.
  - Only shifts in which the cue goes with harm separated the two, in 25 to 32 records.
  - A cue without restoration separated them partly.
  - Two shifts couldn't, by design (1.0).
- **Capture** (W3, W10).
  - Modelling a source's ends protected no better than learning from outcomes alone. The capture difference was +0.005 utility units, or +0.009 when the reader's model omits the source's true weight on the opposed end, both under the 0.05 bar.
  - Both beat trusting the source globally, and copying it captured most.
  - Rejecting the source outright learned nothing from it. It captured least in the registered setting (0.011 against 0.037 to 0.042). When the source's ends were opposed, it captured slightly more than learning from outcomes or modelling the source's ends (0.007 to 0.027 against −0.017 to 0.002). Every one of these differences is under the 0.05 bar.
  - Declining to model the source cost useful learning. Its value error stayed at its starting 0.50, while the other three filters fell to 0.21 to 0.28 by 50 exposures and 0.11 to 0.15 by 200.
  - Under the stated habit rules, producing a rejected piece installed it as a habit in 8 to 16 productions.
  - Mere exposure did so only if exposure itself feeds habit: 43 to 80 exposures at full gain, and 155 to 160 exposures, or never within 200, at a quarter.
  - Rehearsing the alternative was the only filter that slowed forced production (11 to 31 productions instead of 8 to 16). None stopped it.
- **Betrayal** (W9).
  - One betrayal raised the share of close partners expected to defect by 0.026, against your predicted 0.5 or more.
  - A circle-wide collapse needed a reader who sees the group as one kind and has no personal history with its members. It vanished with a little noise.
  - Two personal high-stakes observations per partner capped the spread at a rise of about 0.07 in the share expected to defect.
- **Groups** (W11). Declining to model the other group barely kept groups apart: the gap in the two groups' average weights was 0.011, on a 0 to 1 scale. At low contact it didn't act like halving care; at high contact the two were within tolerance. My reading: even with no cross-group care, the gap halves by round 50 at low contact and falls by about a third at high contact. So the model's averaging, not care, drives most of its dynamics, and its group-level results shouldn't be carried over.

### 1.6 Ways of building it

**Made in the program this week**
- **A badge-grade identification control:** separate donor writers, probes and gallery. Any future badge can reuse it.
- **A calibrated control for questions about order in time:** the conditional-order reference behind the trust-forecast result.
- **An adaptive question scheduler** (N16, constructed worlds).
- **A possible route around the broken shared extractor.** The pieces study got past the same reused-origin case with a new way of identifying insertions. Nobody has tried it on the four blocked cards (my reading of the records; the agent hasn't registered it).

**Made in the field.** How each bears on the engine is in Part 3. Research on influence and trust is in Part 4.
- **Hybrid mind-readers.** A language model inside an explicit Bayesian model of an agent beats a language model reading directly. The explicit model holds hypotheses, likelihoods and exact updating.
  - AutoToM averages 80.9% over five theory-of-mind benchmarks against 63.4% for GPT-4o, at about 30 model calls per question ([Zhang et al. 2025](https://arxiv.org/abs/2502.15676)).
  - LaBToM's judgments of what a player believes track people's at r 0.76, against 0.52 for GPT-4o ([Ying et al. 2025](https://arxiv.org/abs/2408.12022)).
- **Exact readers as teachers.** An exact Bayesian reader over 624 reward hypotheses beat both language models and people at inferring preferences from choices. Language models fine-tuned on its interactions improved and carried the skill to new tasks ([Qiu et al. 2025](https://arxiv.org/html/2503.17523v1)).
- **An intention benchmark with ceilings.** ScholaWrite is now an ACL 2026 paper ([Le et al. 2026](https://aclanthology.org/2026.acl-long.1606.pdf)).
  - Annotators agree at weighted F1 0.71, fine-tuned BERT reaches 0.64, and zero-shot GPT-5 0.41.
  - Weighted F1 rewards the commonest label: always guessing "text production" would score about 0.42 at the corpus's label shares.
  - The 0.64 comes from the paper's split, which shares projects between training and test. On held-out projects, Sounding Line's own replication got 0.392 (BERT) and 0.445 (RoBERTa), with strong project dependence.
  - Separately, a fine-tuned 8-billion-parameter model labels the intent of edits to scientific papers nearly as well as people (85.6% against 90.2% accuracy), where prompted GPT-4 doesn't (45.5% zero-shot) ([Ruan et al. 2024](https://aclanthology.org/2024.emnlp-main.839.pdf)).
- **Autopilot models of typing.** Six child and adult keystroke datasets fit a mixture of fluent and hesitant typing better than a single serial process ([Roeser et al. 2025](https://par.nsf.gov/biblio/10614280)).
  - Planning runs alongside typing: about half the intervals at word and sentence boundaries sit near 150 ms, too short to hold planning ([Roeser & Torrance](https://irep.ntu.ac.uk/id/eprint/55351/1/2577122_Roeser.pdf)).
  - The mixture differs by writer: in 50 Russian writers, two components fit best for 62%, and some put over 90% of their pauses in the short one ([Litvinova & Molchanova 2024](https://rrlinguistics.ru/en/journal/article/3679/)).
- **Provenance.** On CoAuthor, AI-assisted text arrives in bursts outside a writer's own baseline, and about 93% of accepted AI text survives into final documents. Timing separates simulated wholesale delegation well, and ordinary collaboration poorly ([Davalos & Zhang 2026](https://arxiv.org/pdf/2609.17883)).
- **Value profiles.** Short value descriptions inferred from a person's ratings keep over 70% of the usable information in her raw ratings, and beat demographics in most datasets ([Sorensen et al. 2025](https://arxiv.org/abs/2503.15484)). Persona variables explain only 1.4 to 10.6% of annotation variance ([Hu & Collier 2024](https://arxiv.org/html/2402.10811v2)).
- **Planted ground truth.**
  - Three of four blind teams found an objective deliberately trained into a model ([Marks et al. 2025](https://arxiv.org/abs/2503.10965)), and AuditBench extends the method to 56 models ([Sheshadri et al. 2026](https://arxiv.org/abs/2602.22755)).
  - Synthetic comments, written by agents seeded with made-up profiles, kept 18 models in the same order as real comments did, and people could barely tell them from real ones ([Yukhymenko et al. 2024](https://arxiv.org/abs/2406.07217)).
- **Emotion inside a language model.** Emotion concepts organise by valence (r 0.81 with human ratings) and arousal (r 0.66), and they act causally. They track the emotion operative at a moment, not chronic states ([Sofroniew et al. 2026](https://arxiv.org/abs/2604.07729)). No computational model built on Panksepp's systems surfaced. The nearest live work is the Solms lab's multi-need agents ([Solms et al. 2026](https://arxiv.org/abs/2609.03883)).
- **Art.** Across ten studies, including a gallery field study, the AI-art penalty is explained best by "revelation": human art reveals the maker's way of seeing and prompts empathy toward her ([Depecik et al. 2026](https://www.sciencedirect.com/science/article/abs/pii/S0167811626000807), abstract). Asked why artworks are made as they are, experts scored 87.2% and the best model 48.3% ([Fan et al. 2026](https://arxiv.org/abs/2606.30026)).

### 1.7 Did the week run

**Sounding Line** (41 commits, 25 October 15:00 to 30 October 03:41 PDT)
- **Activity.** It had two productive days. On 27 to 29 October about 98% of its research slot-hours were idle (283 of 288, my sum of its daily estimates), with no card ready against eight required.
- **Its own summary.** The latest digest reads: "the research queue is idle and underbuilt, with scientific and cost holds retained."
- **Four causes:**
  1. **My cost rule.** Past twice its cap a card pauses, and the packet offered only a cheaper exact implementation, not a frozen sample (1.0).
     - The timing pyramid projected 121,121 CPU-seconds against a doubled cap of 7,200, about 17 times over.
     - The pieces effects pass projected an unverified 222,700 or so against its 21,600 ceiling.
     - The Community Alignment encoder projected about 148,000 against 86,400.
  2. **One shared extractor.** It rebuilds the text a writer accepted from each offer. It failed on its first run and on both allowed repairs, each time on a different case. The last was a reused acceptance origin, the same case that later stopped the pieces study's effects step. It blocks four cards: a new means to the same end after a block, her writing after repeated AI failure, trust after a failure, and production stability.
  3. **The ready buffer was never built.** The never-idle amendment required eight ready cards. The agent built backlog and correction cards one at a time, each small enough to finish quickly, so slots sat idle between them. It records the unmet buffer as its own defect.
  4. **Gear 3 spent 1 cent of $10.** The plan-role labeller's first rung failed on format: 97 of 100 responses were well formed. Its 3-cent repair waits on your approval of the data transfer.
- **Repair cap.** There was one breach: the capture study (TR3) used four repairs against two allowed. You told it to continue without more.
- **Waiting on you:**
  - the plan-role repair transfer (paid dispatch closes today, 30 October, 17:00 PDT);
  - the receiving copy that carries the habit-badge licence and the reader identity to ToMpathy.
- **Next report.** The final digest is due Sunday 1 November, 20:00 PST.

**Ghost**
- **Budget.** It used 8.6 of 46 CPU-hours, with every pool under its ceiling. Every primary ran within about 2.5 hours on 25 October, on a recorded owner instruction to start that day. N16 used 22.3 of its 64 hours.
- **For you to ratify, or not.** N16 hit its budget stop after one block, then resumed after two code optimizations, treated as an automatic heal. The packet said to stop and report. The records support the evidence: the decision to continue came from cost, before any meaningful evidence had accrued, and every block beat the margin. Still, it departs from the rule.
- **Other departures:**
  - W4 reported against a 0.10 bar, not 0.05. The verdict is unchanged.
  - Routes to ToMpathy weren't stated; only bulk copies were delivered.
  - The final report says passive choices "retain exact and near aliases", but exact aliases appeared in only 2 of 96 sampled worlds.
  - The twelve-hour health checks of 28 and 29 October were missed and acknowledged afterwards.
- **Skipped.** The pieces calibration from Sounding Line (W5) was skipped, not null, because the pieces effects never arrived.

**ToMpathy:** no commits since 18 October. Ghost copied its results into ToMpathy's folder, uncommitted by design.

## Part 2. Questions

*New this week, at theory and program level.*

**1. What result would tell you process extraction is conquered enough to build value extraction on?** Name the layer and the test.

**2. Where in a record does a writer's higher-order goal show?**

**3. When a writer departs from autopilot, whose autopilot is it: hers, her population's, or the reader's?** What would each mark as attention that the others miss?

**4. ToMpathy reads finished work and can't change what a maker faces. What could do the job of an experiment?**

**5. What does the engine assume about how a person chooses?** And what should a panel show when that assumption leaves several accounts of her standing?

**6. What is the engine's first flight: the smallest reading of one real person, on one or two panels, that you'd accept as working?**

*Carried forward from 25 October, unchanged:*

**7. What in a record would show that someone wants something for itself, and not for what it gets them?**

**8. What gates whether you take something in from someone? What would your answer predict about whom we absorb from?**

**9. What determines what a person absorbs from a source they distrust? What would declining to model someone do to that?**

---

*Part 3 is below. Answer out loud first.*

---

## Part 3. Suggested answers to questions 1 to 6

A **real objection** says a claim is wrong as stated. A **stress test** probes it without showing a flaw.

### 3.1 What counts as conquered (question 1)

**My answer: split process in two, because the evidence treats the halves differently.**

- **Observable process is the easier part, and the base of everything.** This is who typed what, when, from which offer, with which pauses and edits.
  - Machines read this layer well. Typing rhythm alone identified our writers at 0.82 in galleries of 30. AI-inserted text stands out as bursts against a writer's own baseline ([Davalos & Zhang 2026](https://arxiv.org/pdf/2609.17883)).
  - Every layer above needs it. About 93% of accepted AI text survives into CoAuthor's final documents (same source), so a reading of a final page that doesn't know which spans she wrote is reading two makers.
- **Latent process, what she was doing and why, isn't easier than values.**
  - ScholaWrite's annotators agree on intention labels only at weighted F1 0.71. Fine-tuned BERT reaches 0.64 on the paper's split, which shares projects between training and test. On held-out projects our own replication got 0.39 to 0.45, no better than always guessing each project's commonest label, which averages 0.44 on those projects (0.42 at the corpus's overall shares; 1.6). Our process-only readout never predicted planning.
  - On a benchmark that asks readers to infer agents' beliefs and goals, goals were harder than beliefs for people in every condition and for the strongest models. People given both video and text scored 88.5% on goals against 97.5% on beliefs. GPT-4, reading text only, scored 34% against 62%. Several weaker models, mostly those given video only, did better on goals, all near chance ([Jin et al. 2024](https://arxiv.org/html/2401.08743v1)).
  - Value detection has low ceilings too, on different metrics. The best F1 in a value-detection shared task, averaged over values, is 0.39 ([ValueEval'24](https://touche.webis.de/clef24/touche24-web/human-value-detection.html)). People's self-reported values correlate with their own choices in scenarios at only r 0.41, in 47 people ([Huang et al. 2026](https://arxiv.org/pdf/2601.07972)).

**Real objection** to "process is the easier part" for the intention layer. **Supported** for the observable layer, and as the order of work: the pipelines that work in the field extract the observable record first, then infer, then aggregate ([Zhang et al. 2025](https://arxiv.org/abs/2502.15676); [Huang et al. 2025](https://arxiv.org/html/2504.15236v1)).

The week also says order wasn't the failure. The packet already put pieces and the timing pyramid second and third. What broke was the observable layer's plumbing, and my cost rule.

**A milestone, as two tests on CoAuthor:**
1. **Provenance-complete replay.** Replaying the event log reproduces each final document, with every character tagged as typed by her, accepted from an offer, or edited from one. Sessions the log can't support are listed, not patched. Today the shared extractor fails on reused acceptance origins.
2. **Her autopilot beats the population's.** Fit a per-writer pause model with fluent and hesitant parts ([Roeser et al. 2025](https://par.nsf.gov/biblio/10614280)) on her early sessions. It passes if it predicts her later pauses better than the same model fitted to everyone. D33 says the personal signal exists; this turns it into a predictive test, which D33 isn't.

Pass both, and panel one has its baseline and panel two its alphabet. Intentions and goals then become inference on a clean record, which is where Ghost's readers apply.

**Pre-mortem.**
- Exact replay may be out of reach. The agent had to correct 13,015 aliased action-reference lists in 1,056 of 1,399 sessions. Then the test is exactness on the sessions the log supports, with the rest listed.
- The personal model may lose to the population at CoAuthor's 20-odd sessions per writer. Then panel one uses a population baseline adjusted per person (3.3).

### 3.2 Where the top of the pyramid shows (question 2)

**My answer: mostly not in timing. In choices between alternatives, and in what survives revision.**

- **Why not timing:**
  - Planning runs alongside typing in six datasets, and about half the boundary intervals are too short to hold it (1.6).
  - Our process-only readout never predicted planning.
  - In Ghost's worlds, where pauses fell added almost nothing beyond the final text, while what got replaced added more. My W7 design weakens that result (1.0).
- **Where it can show:**
  1. **Choices among offers.** When the AI offers continuations and she takes one, rejects them all, or rewrites, the choice carries information about her goal. It carries more the more the options differ in which goals they serve. That's the inverse-reinforcement-learning view of a choice. CoAuthor logs every menu, so its choices come with a known set of options, which real records rarely do.
  2. **Global revision:** what she restructures after a draft exists (Galbraith; 25 October, section B).
  3. **Second looks.** In translation logs, pause thresholds correlate with gaze thresholds built from all fixations, rereading included (ρ up to 0.43 over 478 sessions; [Bandaru et al. 2026](https://arxiv.org/abs/2604.01410)). CoAuthor logs cursor moves but no gaze.
  4. **What she says**, a second channel. An inverse planner that reads what people say alongside what they do can use it to narrow down goals that actions leave open ([Zhi-Xuan et al. 2024](https://arxiv.org/html/2402.17930v1)). CoAuthor has little of it; artist statements and comments have more.
- **Stress test**, on your 25 October view that inference reuses pieces, each serving outcomes. Then the top of panel two is a person-level distribution over goals, estimated from which pieces she uses across many works. No single session shows it, which makes the top of panel two a slow readout and its bottom a fast one.

### 3.3 Whose autopilot (question 3)

**My answer: hers, anchored on the population while her record is short.**

- **Departures from the population mark who she is more than what she attends to.** Rhythm alone identified our writers at 0.82. A keystroke verification benchmark with over 185,000 people reports equal error rates near 3% ([KVC-onGoing](https://arxiv.org/abs/2412.20530)). A departure from the population's expectation is mostly a fingerprint.
- **The reader's expectation** (EV1's engine) mixes both and adds the reader's own errors. A departure there may mark the reader's blind spot, not her attention.
- **Her own expectation is where attention should show:** she hesitates where her own mixing weight says she'd be fluent. D33 says her own history explains pauses beyond a comparable writer's, so the personal layer is real. Whether it's small beside the shared layer needs a predictive test; the coefficients can't settle it.
- **Real objection** to raw pauses as attention. In a regression on 400 of KLiCKe's 4,992 timed essays, typing speed and vocabulary carried about 75% of the explained variance in scores, and keystroke process measures about 13% ([Tian et al. 2025](https://www.jowr.org/jowr/article/view/1556)). A slow typist's pauses aren't attention, so normalize by her fluent component first.
- **Stress test** from Ghost (W4, W4F1). A population prior didn't improve detection of a maker's deviation at 128 records, even when it was the true prior. If that carries over to real writers, the population matters only while her record is short.

### 3.4 A reader that can't run experiments (question 4)

**My answer: her other works, the blocks she didn't choose, and what she says. Plus an honest display of what stays aliased.**

Ghost's central result, in the field's terms: two accounts of her ends are **aliased** when they predict the same record. An intervention separates them only if it makes them predict different records. A finished work is one record from one situation, the weakest case.

What can stand in:
1. **Her other works, as other situations.** A maker who worked under different prompts, forms, audiences or constraints has in effect been tested in several environments.
   - In inverse reinforcement learning, demonstrations from varied environments shrink the set of rewards consistent with the data. Choosing each new environment where the current reward estimate would do worst recovered all three hidden goals in three rounds, where fixed and randomised environments didn't; in a second maze, they found one ([Kleine Buening et al. 2024](https://arxiv.org/html/2210.14972v3)).
   - Several imperfect demonstrators shrink the consistent set further ([Kim et al. 2026](https://arxiv.org/html/2605.30903v1)).
   - The best substitute for an experiment is the same maker making the same choice in a different situation.
2. **Blocks and prices inside the record:** an offer that failed her, a deleted passage, a deadline, a sentence she spent unusual time on. These are your 25 October "logged block" and "price paid". Ghost says they help only when the block is logged and the reader knows what each competing end predicts.
3. **A second channel:** what she says about the work (3.2).
4. **Feeling-like signals at logged blocks.** These are weak, about 0.02 nats each in Ghost, and they mislead if the signal tracks habit (1.5).

**Real objection** to reading values from a single published text: every one of these results says it's the least identifiable case. ToMpathy should prefer process records and a maker's body of work, and say so on the panel when it has neither.

One limit no substitute removes: if the choice model is wrong, every substitute inherits the error (3.5).

### 3.5 The choice model, and what to show when several accounts fit (question 5)

**My answer: noisy choice among known options, plus habit, plus drive state. Then show the set of accounts the record can't separate.**

- **The choice model.** The field's default is "noisy-rational": she picks better options more often, with a temperature setting how noisy she is. Ghost's readers use it. Your positions add two terms the default lacks:
  - habit, meaning pieces chosen because they're familiar, your 25 October point that a means can become an end in itself;
  - drive state, with FEAR and RAGE as amplifiers on other wants (21 October).

  So the chance she picks an option rises with the value of its outcomes to her, plus a habit bonus, scaled by her drive state, with noise.
- **The part to trust least is the split between habit and end.** Both predict repetition. In Ghost, trades, devaluation and substitution never separated them; only a planted pleasure-in-the-act signal did (1.5).
- **Real objection** to any single choice model.
  - In inverse reinforcement learning, "very mild misspecification can lead to very large errors in the inferred reward function" ([Skalse & Abate 2024](https://arxiv.org/abs/2403.06854)).
  - For agents who discount the future non-exponentially, as people do, the reward is pinned down only up to a class of rewards that disagree once the discounting changes ([Skalse & Abate 2025](https://arxiv.org/html/2412.11155v1)).
  - So fit two or three choice models, and show only what they agree on.
- **When several accounts fit, show the set, not a winner.** Show what all fitting accounts share, with confidence; where they differ; and the observation that would split them.
  - The field's term is the **feasible set**: every reward consistent with the record.
  - Non-uniqueness turns up where people have looked for it. Inverse reinforcement learning on a small RLHF-trained language model gave several distinct reward models, eight of the sixty saved during training, that told toxic from non-toxic text about equally well (F1 above 0.80) ([Joselowitz et al. 2024](https://arxiv.org/html/2410.12491v3)). The authors of Inverse Constitutional AI and of value profiles both caution that several sets of principles or values may fit the same ratings ([Findeis et al. 2025](https://arxiv.org/html/2406.06560v2); [Sorensen et al. 2025](https://arxiv.org/abs/2503.15484)).
- **Never show** a single value as hers when the record can't separate it from its aliases. That line keeps a reading from becoming a horoscope.

### 3.6 First flight (question 6)

**My answer: one CoAuthor writer, panels one and two, plus the badge. Panel three says "no admitted reader".** One panel isn't enough: attention marks mean little without the record they sit on.

- **What it shows:**
  1. her final page, each span marked as hers, accepted, or edited from an offer;
  2. where she departed from her own autopilot, marked as candidate attention;
  3. a coarse label per burst (drafting or revising), trained on ScholaWrite, whose accuracy on CoAuthor is still unmeasured;
  4. the habit badge, already licensed.
- **What makes it count:**
  - provenance reproduces her page;
  - her departures predict her held-out pauses better than the population's;
  - the labels beat a frequency guess on held-out CoAuthor data;
  - the badge picks her out of 30.

  Two of these have tests now: provenance replay is partly built, and the badge has its control. The autopilot test is the new one in 3.1, and the labels need a CoAuthor check first.
- **Second flight: goals.** Run inverse planning over her choices among offers, with Ghost's exact reader as teacher, as in the Bayesian-teaching result (1.6). Validate it on planted writers: simulated writers with known goals, read blind ([Marks et al. 2025](https://arxiv.org/abs/2503.10965); [Yukhymenko et al. 2024](https://arxiv.org/abs/2406.07217)).
- **Third flight: panel three**, as a feasible set (3.5).
- **Stress test.** CoAuthor is crowdworkers continuing strangers' prompts with a 2021 model, and a first flight nobody cares about may teach the wrong lessons. The one record where ground truth needs no study is yours: your own captured writing, read by the engine, against what you know you were after. That would test the engine without a participant study, but you'd be both pilot and judge.

### 3.7 Inverse reinforcement learning in the engine and environment

You hoped this round would apply it. Here's where it stands.

- **What ran.** Ghost's readers are exact Bayesian inverse planners: given a world and a choice model, they compute the posterior over a maker's ends. That's inverse reinforcement learning in its Bayesian form, in constructed worlds. N16 adds a scheduler that picks the next observation by expected information.
- **What didn't.** Nothing ran on real records. Sounding Line's goal reader (WC1, an inverse planner over CoAuthor) waits on pieces. The plan-role labels that would feed the middle of panel two failed their format check.
- **The path, in order:**
  1. the provenance-complete event record (3.1);
  2. CoAuthor's menus as known choice sets, so accepting, rejecting and rewriting count as revealed preference;
  3. Ghost's exact reader as the core, with a language model proposing hypotheses and likelihoods for open text, as AutoToM does;
  4. Ghost's worlds as the place to choose which observations separate which accounts (environment design), before asking real records;
  5. report feasible sets.
- **Pre-mortem, from the literature:**
  - Misspecification gives confident wrong readings (3.5).
  - Planted-preference tests validate the reader, not the world. The three studies the research pass found that infer preferences from user edits or writing samples all use simulated users ([Gao et al. 2024](https://doi.org/10.48550/arXiv.2404.15269); [Aroca-Ouellette et al. 2025](https://arxiv.org/html/2505.23815v1); [Misra et al. 2026](https://www.arxiv.org/pdf/2601.19055)).
  - Ground truth caps the scores (r 0.41; F1 0.39).
  - A language model's plateau after the first round can masquerade as values that can't be identified ([Qiu et al. 2025](https://arxiv.org/html/2503.17523v1)).
  - Co-written texts mix two makers unless provenance separates them.

## Part 4. Suggested answers to your 25 October questions (sealed)

> **Read this after you've walked questions 7 to 9.**

### 4.1 Wanting something for itself (question 7)

- **The field's framing.** An end is a reward that stays put when the world changes. A means has value only through what it gets you, so its value moves when the world does. A record can separate them only if it spans more than one world (3.4).
- **Ghost this week, in its worlds:**
  - One intervention rarely shifted a reading.
  - Devaluation, substitution and trades never separated a held end from a habit that carries feeling. Only a pleasure-in-the-act signal, which ends have and habits lack, did.
  - Distress at being blocked didn't separate them when both show it.
  - Separating a sacred value from an ordinary end took many small trade-offs, not one big sacrifice.
- **Real records.** One large study of real conversations concludes that it is "impossible to fully determine underlying values from conversational data alone" ([Huang et al. 2025](https://arxiv.org/html/2504.15236v1)).
- **My suggested answer: three marks, together.**
  - It persists when what it gets her changes (devaluation).
  - She pays for it when a cheaper substitute is on offer.
  - She shows pleasure in doing it, not only distress when blocked.

  The first two separate ends from means. In Ghost, only the third separated ends from habits.
- **Real objection** to your 25 October marker, "anger only fires when you want something". In Ghost, RAGE-like distress at a block didn't separate end from habit whenever both carried it, and pleasure in the act did. That result is constructed and planted, so it's a design for real records, not a finding about people.

### 4.2 What gates uptake (question 8)

- **Exposure comes before any gate.**
  - Biased autocomplete shifted writers' attitudes in two preregistered experiments with 2,582 people. Warnings before and debriefs after didn't reduce the shift, and most participants were unaware of the suggestions' bias or of their influence ([Williams-Ceci et al. 2026](https://www.science.org/doi/10.1126/sciadv.adw5578); read through the preprint record and press coverage).
  - In 1,291 public sessions, a suggestion on a topic raised the odds the topic appeared about fourfold. It also raised the writer's own words on it, at an odds ratio of about 1.65 ([Bhat et al. 2026](https://arxiv.org/html/2603.10374v1)).
- **Identity doesn't gate.** Labelling a message "AI", "human expert" or nothing changed neither persuasion nor perceived accuracy, though almost everyone believed the label ([Gallegos et al. 2025](https://arxiv.org/abs/2504.09865v2)).
- **Ends partly do.** Telling people a model was biased against their party cut its correction of their misconceptions by 28%. Transcripts show counterarguing, not disengagement ([DiGiuseppe & Robison 2026](https://arxiv.org/abs/2602.18092v1)).
- **Trust moves slowly and sticks.** People update beliefs about an AI's accuracy at about half the normative rate and carry the belief across tasks ([Biswas et al. 2026](https://arxiv.org/html/2602.01986v1)). In a reanalysis, 67% of trial reports never moved ([Biswas et al. 2026b](https://arxiv.org/pdf/2608.20828)).
- **Density persuades, not accuracy.** With 76,977 people, information density explained 44% of the variance in persuasion across conditions. The most persuasive setups were less accurate: 29.7% of their claims were inaccurate, against 16.0% on average ([Hackenburg et al. 2025](https://arxiv.org/html/2507.13919v1)).
- **Ghost:** modelling a source's ends protected no better than learning from outcomes, and producing a rejected piece installed it as a habit fastest (1.5).
- **My suggested answer: two stages.**
  - Exposure installs candidates with no gate: topics, phrasings and defaults, through fluency and repetition.
  - A gate acts only when content is evaluated, and it keys on perceived ends, meaning whose side the source is on, not on identity or accuracy.

  The prediction: we absorb most from sources that seem to want what we want, and from dense ones, whatever their accuracy. Sycophantic replies raised people's sense of being right and their trust in the source ([Cheng et al. 2026](https://www.science.org/doi/10.1126/science.aec8352)). And we absorb the unevaluated parts of everything we see.

### 4.3 Absorbing from a distrusted source (question 9)

- **The one direct test cuts against declining to model.** The opposed-ends cue reduced uptake through counterarguing, which is modelling the source in order to reject it. The corrections it blocked were accurate: the model was told not to fabricate, so the study can't say whether the cue would block inaccurate claims more ([DiGiuseppe & Robison 2026](https://arxiv.org/abs/2602.18092v1)).
- **The rational analysis puts protection in modelling the source.**
  - A learner who treats a sycophant's examples as independent evidence grows confident without nearing the truth. Protection comes from modelling what the source chose to show you.
  - In a rule-discovery task, people found the rule 5.9% of the time with a default chatbot, against 29.5% with unbiased examples ([Batista & Griffiths 2026](https://arxiv.org/html/2602.14270v1)).
- **Warnings lower trust, not influence** ([Ye et al. 2026](https://arxiv.org/abs/2607.25166)).
- **Ghost, in its worlds:**
  - Declining to model the source cost useful learning.
  - Declining to model the other group barely kept groups apart and, at low contact, didn't act like caring less.
  - Producing what you reject installed a habit in 8 to 16 repetitions, and rehearsing the alternative was the only filter that slowed it.
- **My suggested answer.** From a distrusted source a person absorbs what bypasses evaluation: topics, phrasing, and defaults installed by producing or repeating them. She rejects what she evaluates. Declining to model the source gives up evaluation's protection without blocking exposure's cost.
- **Real objection** to your 25 October position that people filter mainly by declining to model. On present evidence, the filters that work are checking outcomes against your own ends and modelling what the source chose to show you. In Ghost's worlds, modelling the source's ends added nothing over outcomes. Rejecting the source outright learned nothing from it and didn't reliably capture less: with an opposed source it captured slightly more than the filters that learned, though every such difference was under the 0.05 bar.
- **Stress test:** declining to model may still protect in a way none of these tests measures, by refusing to rehearse the source's frame. That's Ghost's counter-rehearsal under another name.

## How this was checked

- **Inventories.** Each repository was inventoried read-only from its remote head, with every number traced to a file and line.
- **Literature.** Four research agents covered:
  - writing process and intention;
  - machine theory of mind, user modelling, emotion and art;
  - inverse planning, inverse reinforcement learning and value extraction;
  - influence and trust.

  Many 2026 items are preprints, and several were read at abstract or press-release level; the text says so where it matters.
- **Independent check.** Before filing, a separate agent checked the numbers against the repositories and the cited sources, and marked what it couldn't verify. It flagged 11 major and 37 minor problems. A second check of the fixes found 1 major and 11 minor problems, four of them in wording the first check had recommended. All were fixed before filing.

## Sources

**Repositories** (read-only)
- Sounding Line at `af1834c46`: `FINDINGS.md`, `results/phase_2_4_stage_15/CLAIM_LEDGER.json`, `DRIVE/DIGEST_20261025` to `DIGEST_20261029`, `TODO.md`.
- Ghost Scale Sim at `52b4da975`: `docs/versions/v25-pieces-and-ends/FINAL_REPORT.md`, the `W*_REPORT.md` files, `docs/theory/CLAIMS.json`, `results/v25/`.
- ToMpathy at `5f3ad0a` (branch `codex/0.3-engine`).

**Writing process and intention**
- [Roeser et al. 2025, Typing in tandem](https://par.nsf.gov/biblio/10614280) (abstract); [Roeser & Torrance, commentary](https://irep.ntu.ac.uk/id/eprint/55351/1/2577122_Roeser.pdf)
- [Litvinova & Molchanova 2024, between-word pauses in Russian typed texts](https://rrlinguistics.ru/en/journal/article/3679/)
- [Le et al. 2026, ScholaWrite (ACL 2026)](https://aclanthology.org/2026.acl-long.1606.pdf)
- [Ruan et al. 2024, edit intent classification (EMNLP 2024)](https://aclanthology.org/2024.emnlp-main.839.pdf)
- [Davalos & Zhang 2026, temporal fingerprint of AI assistance](https://arxiv.org/pdf/2609.17883) (preprint)
- [Bandaru et al. 2026, pause thresholds in translation](https://arxiv.org/abs/2604.01410) (preprint)
- [Tian et al. 2025, KLiCKe corpus](https://www.jowr.org/jowr/article/view/1556)
- [KVC-onGoing keystroke verification](https://arxiv.org/abs/2412.20530) (preprint)

**Mind-reading, inverse planning and inverse reinforcement learning**
- [Zhang et al. 2025, AutoToM (NeurIPS 2025)](https://arxiv.org/abs/2502.15676)
- [Ying et al. 2025, LaBToM (TACL)](https://arxiv.org/abs/2408.12022)
- [Jin et al. 2024, MMToM-QA (ACL 2024)](https://arxiv.org/html/2401.08743v1)
- [Zhi-Xuan et al. 2024, CLIPS (AAMAS 2024)](https://arxiv.org/html/2402.17930v1)
- [Qiu et al. 2025, Bayesian teaching](https://arxiv.org/html/2503.17523v1) (preprint)
- [Skalse & Abate 2024, misspecification](https://arxiv.org/abs/2403.06854); [Skalse & Abate 2025, non-exponential discounting (AAAI 2025)](https://arxiv.org/html/2412.11155v1)
- [Kleine Buening et al. 2024, environment design for IRL (ICML 2024)](https://arxiv.org/html/2210.14972v3)
- [Kim et al. 2026, feasible reward sets](https://arxiv.org/html/2605.30903v1) (preprint)
- [Joselowitz et al. 2024, IRL on an RLHF-trained model](https://arxiv.org/html/2410.12491v3) (preprint)
- [Findeis et al. 2025, Inverse Constitutional AI (ICLR 2025)](https://arxiv.org/html/2406.06560v2)
- [Gao et al. 2024, CIPHER (NeurIPS 2024)](https://doi.org/10.48550/arXiv.2404.15269); [Aroca-Ouellette et al. 2025, PROSE (ICML 2025)](https://arxiv.org/html/2505.23815v1); [Misra et al. 2026, fine-tuning from user edits](https://www.arxiv.org/pdf/2601.19055) (preprint)

**Values**
- [Sorensen et al. 2025, value profiles (EMNLP 2025)](https://arxiv.org/abs/2503.15484)
- [Hu & Collier 2024, persona effect](https://arxiv.org/html/2402.10811v2)
- [ValueEval'24 shared task](https://touche.webis.de/clef24/touche24-web/human-value-detection.html)
- [Huang et al. 2026, VALACT-15K](https://arxiv.org/pdf/2601.07972) (preprint)
- [Huang et al. 2025, Values in the Wild](https://arxiv.org/html/2504.15236v1) (preprint)

**Validation, emotion and art**
- [Marks et al. 2025, auditing for hidden objectives](https://arxiv.org/abs/2503.10965) (preprint); [Sheshadri et al. 2026, AuditBench](https://arxiv.org/abs/2602.22755) (preprint); [Yukhymenko et al. 2024, SynthPAI (NeurIPS 2024)](https://arxiv.org/abs/2406.07217)
- [Sofroniew et al. 2026, emotion concepts in a language model](https://arxiv.org/abs/2604.07729) (preprint); [Solms et al. 2026](https://arxiv.org/abs/2609.03883) (preprint)
- [Depecik et al. 2026, Art as revelation](https://www.sciencedirect.com/science/article/abs/pii/S0167811626000807) (abstract); [Fan et al. 2026, MuseBench](https://arxiv.org/abs/2606.30026) (preprint)

**Influence and trust** (Part 4)
- [Williams-Ceci et al. 2026, Science Advances](https://www.science.org/doi/10.1126/sciadv.adw5578) (preprint record and press coverage)
- [Bhat et al. 2026, Reactive Writers (CHI '26)](https://arxiv.org/html/2603.10374v1)
- [Gallegos et al. 2025, AI labels](https://arxiv.org/abs/2504.09865v2) (preprint)
- [DiGiuseppe & Robison 2026, perceived bias](https://arxiv.org/abs/2602.18092v1) (preprint)
- [Biswas et al. 2026, belief updating (CHI '26)](https://arxiv.org/html/2602.01986v1); [Biswas et al. 2026b, belief update gate](https://arxiv.org/pdf/2608.20828) (preprint)
- [Hackenburg et al. 2025, levers of persuasion (Science)](https://arxiv.org/html/2507.13919v1)
- [Cheng et al. 2026, sycophantic AI (Science)](https://www.science.org/doi/10.1126/science.aec8352)
- [Batista & Griffiths 2026, rational analysis of sycophancy](https://arxiv.org/html/2602.14270v1) (preprint)
- [Ye et al. 2026, interventions against sycophantic AI](https://arxiv.org/abs/2607.25166) (preprint)
