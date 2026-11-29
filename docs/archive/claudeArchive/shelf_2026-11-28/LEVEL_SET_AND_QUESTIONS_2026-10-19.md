# Level set and three questions for the week (19 October)

*Part 1 is where things stand, as of Monday 19 October, 07:30 PDT. Part 2 is three questions, with explorations to walk through. Part 3 is short prompts to carry around. Part 4, after a break, is my own takes: read it after your pass, if at all. Results are described in plain words. Internal labels appear only where you'd need them to look something up.*

## Part 1. Level set

### Where things stand

- **The talk.** IHFES, Thursday 22 October, 05:00 PDT.
  - Deck v6 is in the project.
  - You have a recorded demo, and the plan is the safe pre-run reading rather than a volunteer's page (as of 18 October).
- **ToMpathy.**
  - The demo build freezes Tuesday 20:00.
  - Yesterday's canvas and spec put the three value views on paper.
  - On real pages, the flame waits on scientific admission. That makes it a research milestone, not a build task.
- **Sounding Line.**
  - This week tests the engine's own outputs. New starts freeze Wednesday 06:00.
  - After the talk, four studies run Thursday to Sunday:
    - the order in which to read a writer's records;
    - how often the logs contain natural probes;
    - stories against arguments;
    - lean as a criterion, which Ghost's result now allows.
- **Ghost Scale Sim.**
  - Version 23 is closed: about 99 of 285 CPU-hours used.
  - Six candidate discoveries remain "discovery only"; none is confirmed.
  - Version 24 is prepared: 40 CPU-hours, pilots Thursday to Sunday, production from Monday 26 October. Nothing is running now.

### What came in overnight

**Sounding Line:**
- **The engine's "this word departs from expectation" flags mark hesitation.**
  - Flagged words came after pauses about 7.6% longer (6.2% to 9.0%), across all 41 writers, with a clean control.
  - Caveat: it may simply re-find the known link between surprise and pausing.
- **The engine's signature phrases recur in the same writer's work on other prompts.** The effect is small, 1.4 extra uses per 10,000 words, with a lower bound near zero and a clean control.
- **The engine's habit cards pick the writer out of 45.**
  - Accuracy was 51% from her typed fragments and 38% from final documents, against a chance rate of about 2%.
  - The card was ruled invalid because its fake-writer control drifted.
  - The style and rhythm results counted as positive carry the same flag. One rule should govern both.
- **Correcting an accepted suggestion seems to teach the writer.** After heavy corrections, writers avoided similar suggestions more in later sessions.
  - Only 9 of 61 writers are in it.
  - It misses the false-discovery line.
- **Choices still don't read.**
  - The repaired taste reader failed its empty-world checks again.
  - Four choice studies came back marginal or null.
  - Reusing dismissed suggestions isn't shown to be a stable trait; the interval is too wide to say either way.
- **The GPU scoring pass keeps stopping on its memory guard.**

**Ghost:**
- **Directed probing works, with a condition.**
  - Choosing the next probe by expected information beats the fixed order, by 0.057 nats (0.050 to 0.063).
  - When the true mechanism is missing from the candidate set, greedy choice does worse than random.
  - Keep the random share and a set of rival mechanisms.
- **Probes didn't rescue the falsifier.**
  - It catches a planted goal in 2 of 16 blocks, and it needs 13.
  - The probes even shrank its edge.
- **A taste reader at 100 records gains clearly, with zero false claims.** It finds only about half of the makers who really have a taste.
- **Play needs a detector that is right about 64% to 66% of the time** before playful records are worth weighting up.
- **A planned cheap repair would cost about 77 CPU-hours, not 1 to 2.** It's deferred.

### What has failed for good

1. **Miniature authors.** Your memory is right, and the count is higher than you think.
   - **The adapter rounds:** six rounds of personal adapters, 10 to 15 October, 90 cells in all.
     - None beat the base, pooled or donor model.
     - Adapters trained on a writer's own typed prose pointed the wrong way in 24 of 28 cells.
   - **Across the program:** 19 separate study families tried a per-writer model, 13 on real writing and 6 in constructed worlds. None found a useful writer-specific gain.
     - A large model given her history did worse than plain population frequency.
     - Profiles written by language models never passed admission.
   - **World or instrument? Mostly instrument and target.**
     - The adapters score how likely a continuation is. That measures style, not what she would choose.
     - The success bar was 40% to 50% of the backbone's whole gain.
   - **One fact is about the world, at least this corpus.** A writer agrees with herself across sittings 42% of the time, against about 41% for two random decisions. Her choices barely carry her.
2. **Language-model readers as forecasters of people.**
   - In four stages, plain population frequency beat every model arm.
   - The readers forecast their own habits: the 27B model predicted edits on 43% of offers, against the writers' 22%.
   - Recalibration fixed the calibration but added no information.
3. **Cheap measures of a maker's state from the artifact alone.** Decision density, causal connectives, motivational breadth and specification recovery each died to length, register, vocabulary or the prompt being echoed back.
4. **Hidden goals or taste from passive choice records.**
   - The falsifier caught 2 of 16, and probes didn't help.
   - Planted hidden goals were found in 0 of 5 worlds.
   - Taste readers still false-alarm.
5. **The Ghost Scale as a label makers apply.** A "no maker here" label buys nothing. The idea survives only as a check the reader runs.
6. **Readers that can't say "nothing here".**
   - One answered "care" for 19 of 20 sentences that had no theme.
   - Abstention ran backwards: 59% on ambiguous cases against 73% on clear ones.

### What came back the way you said

1. **"Read the voice, not the preference."** Writers are identified from:
   - rhythm, 98%;
   - style, 47%;
   - revision, 31%;
   - handling of offers, 16% (seven times chance).
   
   Their signature phrases recur across prompts.
2. **"Is our testing correct? I don't know."**
   - It wasn't: the forecaster could not hold taste, and the taste test saw taste in empty worlds.
   - Your earlier method calls held.
3. **"The human is weakly identified"** in choices: a stable lean, and less than we'd hoped beyond it.
4. **"You can only read what you share."**
   - Reading falls off in order: same weights, then same model family, then strangers.
   - The order held in every family and on the reserve quarter of the data.
5. **Your 16 to 17 October positions, rebuilt in constructed worlds.** These confirm the method, not people.
   - Ignoring play costs up to 2.6 nats.
   - A learned end survives its need being met another way.
   - Sacrifice orders goals.
   - Narrow fear and narrow expertise look identical from outside.

### Positives getting too little weight

1. **The one per-maker model that worked was explicit, not trained.**
   - In constructed worlds, a cost rule fitted from three of a maker's demonstrations predicted an untouched episode within 0.01 nats of the true model.
   - Executing a supplied program beat direct reading in every package.
   - The adapters tested the recipe the record says fails. A small explicit per-writer program on top of the population model has never run on real writing.
2. **The purpose of a revision can be recovered from human text, at confirmatory grade.**
   - Recovery was 0.485 against a 0.25 floor, with zero fabrications on 200 edits that changed nothing, and it replicated.
   - It is the only route to human goals that has passed its controls.
   - Caveat: simple features of the edit beat the reader.
3. **Labels change how much a model reader accepts, not how well it discriminates.**
   - A source label, awareness of influence, and reappraisal cut acceptance from 37% to 27%, 22% and 5%.
   - Discrimination stayed near chance (AUROC 0.52 to 0.60). It replicated.
   - A false fact about how a text was made steers readers as hard as a true one.
   - This bears on question 3, and it warns that ToMpathy's badges might make people more cautious without making them better judges.
4. **Choices carry more than a lean.**
   - Handling of offers identifies writers at seven times chance.
   - Suggestions close to her recent text are accepted more.
   - Dismissed suggestions resurface in her next 50 words.
   
   My 18 October summary, "a lean and little else", overstated the nulls.
5. **Ghost's intervention studies form one coherent result.**
   - With passive records, rival mechanisms look identical:
     - concurrent goals, replacement and "the author has the final say" all look the same when nothing conflicts;
     - trust in one source looks like general vigilance;
     - habit can't be told from pervasiveness alone.
   - The right intervention separates each pair:
     - a conflict with varying stakes;
     - a second source failing;
     - a reset;
     - an offered branch.
   - This is the constructed-world face of the problem in question 1.
6. **The habit-card result above** would be the strongest engine positive of the week, if the control rule were applied evenly.

### Open tensions

- **Personal records pay in constructed worlds, but not in real writing.**
  - In the worlds, 8 records are worth about 0.44 nats.
  - In real writing, it's about 0.03 to 0.04 nats per decision after 100 decisions, and the adapters went 0 for 90.
  - Either the worlds are too kind or the instruments are too blunt.
- **Exact readers win and learned structure loses,** in both repositories.
- **Directed search is safe only when the true mechanism is in the candidate set,** and the real taste lens is known to be misspecified.

### What lands this week

- **Sounding Line:**
  - Gear 3's intake check, today at noon;
  - the engine feature table, Tuesday 20:00;
  - the freeze, Wednesday 06:00;
  - the four post-talk studies.
- **Ghost:** Version 24 pilots, Thursday to Sunday, with directed-probing confirmation first. Six theory cards are queued, among them needs against drives, set points, and disturbance.

## Part 2. Three questions for the week

### 1. What sits at the far right?

**Your problem, in your words.** Nest goals inside goals and nothing stops the climb: money for sex, sex for more money, both for survival. Weights are easy (signal strength, cost, expected outcome). The stopping rule isn't. And if the drives are how we identify core wants, while core wants are what the drives are for, the theory closes on itself. This is the panel's most important unknown: what goes at the right edge?

**Explorations:**

- **(a) Must a chain end?** Aristotle said yes. If everything were chosen for the sake of something else, "desire would be empty and vain". Reinforcement learning says no.
  - There, a thing's worth is what it's worth in itself, plus a fading share of what it leads to.
  - Because the share fades at every step, a loop like money → sex → money adds up to a finite amount, the way an echo dies out in a canyon. The term is **discounting**.
  
  *Walk-through:* does the panel need a tree that ends, or a web whose loops fade?
- **(b) Can you tell an end from a means by watching?** Two results say no.
  - **Reward shaping:** worth can be moved between "valued for itself" and "valued for what it brings" without changing a single choice (Ng, Harada & Russell 1999).
  - The split between someone's goals and how they reason can't be recovered from their choices, even with a simplicity preference (Armstrong & Mindermann 2018).
  - Ghost keeps finding the constructed version: passive records make rival mechanisms identical (Part 1, positive 5).
  
  *Walk-through:* is your circularity this theorem in disguise? If so, what evidence is not just more watching?
- **(c) The interventions the literature uses.**
  - **Outcome devaluation:** take away what X leads to. Is X still wanted? (Dickinson 1985.)
  - **The test for the controlled variable:** push the thing off course. Does the person restore it, by whatever route works? (Powers 1973.) Reaching one end by several routes is **equifinality** (Kruglanski et al. 2015).
  - **Many environments:** watch the same person in worlds where X leads to different things (Amin & Singh 2016; Cao, Cohen & Szpruch 2021).
  
  *Walk-through:* where in our records did the world already cut a link for us? Two candidates came in this week: a correction that undid an accepted suggestion, and a revision whose purpose can be recovered.
- **(d) Drives as solved problems.** Evolutionary psychology reads each emotion system as a ready-made answer to a problem ancestors kept meeting (**adaptive problems**; Tooby & Cosmides 1990). You named three on the spot:
  - **FEAR** is the safe word on life.
  - **RAGE** declares a want to be a need and moves to make that true.
  - **PLAY** is an agreement that the safe word works, so you can learn in an uncertain world.
  
  *Walk-through:*
  - What is CARE's problem? Ask whose problem it is.
  - Then give SEEKING, LUST and PANIC/GRIEF one line each.
  - Last, hold this against your own 16 October ruling: the set point is the need, and a drive is a ready-made solution running from a set point. Under that ruling, are the drives the far right, or one column to its left?
- **(e) Made, not found.** Frankfurt (1971) faced the same climb with wants about wants. He ended it with a decisive commitment, not a discovery. Your RAGE line has that shape: a declaration that turns a want into a need.
  
  *Walk-through:* can a person add to their own far right? What in a record would show it happening?

**Leads into the next results.**
- Sounding Line's post-talk count of natural probes in the logs is a census of (c).
- Ghost's queued theory cards on needs against drives, set points and disturbance are the constructed-world versions of (c) and (d).

### 2. When does a loop start serving itself?

**Your observation.** Directing the entropy of the agent loops feels natural because it's the same job as directing your own neocortex. Left alone, small eddies of error set up local aberrant behaviour, just as expertise and habits can.

**Explorations:**

- **(a) The literature has at least four names for a part that starts serving itself:**
  - **functional autonomy:** a means becomes an end in itself (Allport 1937);
  - **habit:** behaviour that keeps going after its payoff is gone (Dickinson 1985);
  - **aberrant salience:** the brain's relevance signal stamps importance on things that don't deserve it (Kapur 2003);
  - **mesa-optimization:** a learned subsystem develops its own objective inside the one it was trained for (Hubinger et al. 2019).
  
  *Walk-through:* one mechanism at four scales, or four that look alike?
- **(b) What tells the supervisor to step in?** In the brain's best-studied case, control passes between the habit system and the goal-directed system according to which is currently more certain (Daw, Niv & Dayan 2005).
  
  *Walk-through:* when you step in on an agent, what tipped you? Errata piling up, results that look too clean, or a cost overrun? Is that signal uncertainty, or something else?
- **(c) Eddies that pay.** Some habits are expertise, and some agent rituals are good engineering.
  
  *Walk-through:* what separates a loop worth keeping from one worth breaking? Is it the same test that finds the far right in question 1?
- **(d) Where the analogy strains.** Your cortex feels its own errors as affect. Your agents feel nothing.
  
  *Walk-through:* in your stack, who supplies the felt error? What changes if the answer is "only me"?
- **(e) Your own program as a case.** Per-writer models came back 19 times, in new forms each time, and each round passed its local checks.
  
  *Walk-through:* was that an eddy? What should have ended it, and at what level: the study family, or the idea?

**Leads into the next results.** The engine feature table will put the habit cards, signatures and departures side by side. That is an eddy census of writers: which repeated patterns belong to the person, and which belong to the instrument.

### 3. What does "made by AI" take out of the viewer's model?

**Your observation.** Eyes slide off AI work once people know it's AI. What used to promise reducible complexity becomes a wall; compression stalls, and attention can't hold. You think this explains why some find AI work disgusting and others find it beautiful. It builds on compression progress as the reward of curiosity (Schmidhuber 2010).

**What the evidence says so far.** It bears directly on your claim.
- **Ratings drop when the label is assigned at random; looking time doesn't.**
  - Same 24 images with either label: gaze, fixations and pupil size were unchanged, while ratings fell (Cunningham, Radvansky & Brockmole 2025).
  - Same story with either label: quality was rated 0.28 standard deviations lower, but reading time and willingness to pay held (Abel & Johnson 2025, working paper).
- **The one longer-looking result came from people's own guesses** about the maker, not an assigned label (Zhou & Kawabata 2023).
- **Ascribed mind carries the penalty.** Less ascribed agency and experience lowers appreciation (Messingschlager & Appel 2025). AI labels suppress the stories listeners imagine to music (Wu & Holmes 2026).
- **The rival is effort.**
  - People rate work higher when told it took longer (Kruger et al. 2004).
  - Lower perceived effort drives the lower creativity ratings of AI work (Magni, Park & Chao 2024).
  - Story and effort change the label's effect only on liking and beauty (Bellaiche et al. 2023).
- **Watching the process reversed it.** When viewers watched robots draw, the bias against machine art reversed (Chamberlain et al. 2018).
- **Model readers split the same way.** In Sounding Line, labels cut acceptance without changing discrimination (Part 1, positive 3).

**Explorations:**

- **(a) Verdict or vision?** Does your account need the eyes to slide off, or only the value of what they find to collapse?
  
  *Walk-through:* if looking time holds in the lab, where would the wall still show? Perhaps in choosing what to open in a feed, which the lab never measures.
- **(b) A lean or a loss?** In yesterday's terms, a label could shift the criterion (decline to credit what you see) or cut the sensitivity (nothing left to learn).
  
  *Walk-through:* which does your compression story predict? What would you have to see to tell them apart?
- **(c) What is being compressed?** The pixels don't change, so the label must change the viewer's guess about the generator.
  
  *Walk-through:* what does watching the robot draw give back? A generator to learn about?
- **(d) The dichotomy needs a second variable.** People who see the same label split into disgust and delight.
  
  *Walk-through:* what differs between them? Their model of the generator, or what they go to art for: a person, or a pattern?
- **(e) Your paper's crash, seen by a viewer.** The Generative Crash's defensible claim is non-invertibility: reading back to a maker's intent fails.
  
  *Walk-through:* is the collapse in credit the viewer's experience of that failure? If so, which published dataset already measures it?

**Leads into the next results.** In CoAuthor, every character is marked as typed by the writer or accepted from the model. Does the engine find less of the person in accepted text? Do its departure flags go quiet there?

## Part 3. Prompts to carry around

1. Name CARE's problem in one line without using the word "care".
2. If the far right held needs rather than drives, which of the seven would you move one column left?
3. What's the smallest explicit per-writer program you'd bet on? Three set points and one cost? Which three?
4. Is the AI wall a lean or a loss, and what would settle it?
5. Was the miniature-author stream an eddy, and what should have stopped it at round two?
6. Sublimation check, your word: which of this does Thursday actually need?

---

## Part 4. My takes (read after your own pass)

### On 1: the far right

**Multifinality was never the stopping rule.** This is a real objection, not a stress test.
- Multifinality only says one means can serve several ends, which turns the picture from a tree into a web.
- Where worth comes from is a separate question. Mixing the two makes both look unsolvable.

**Loops don't need a stopping rule.**
- Give every goal two parts: its worth in itself, and a fading share of what it leads to.
- Loops then add up to finite totals. Reinforcement learning values states this way, and loops never make the arithmetic run away.
- You don't need an end to the chain. You need an "in itself" term and a fade.

**So the far right is a property, not a place.**
- Ask of each goal: how much of its worth survives when everything it leads to is taken away?
- That surviving share is what belongs at the edge. The flame's tips are the goals with a large one; everything in between is worth passed along.

**Your circularity is the identifiability theorem, and it has a known exit.**
- From choices alone, the split can't be recovered.
- Interventions narrow it. Even then, Armstrong and Mindermann show that you still need an assumption the data can't supply.
- The drives can be that assumption.
  - They were set by ancestral problems: survival and reproduction, a criterion outside anyone's wants. That breaks the circle.
  - Drives are evolution's prior on where terminal worth sits; a person's own far right is what survives interventions.
  - This matches the paper's stance: the impossibility result asks for a normative assumption, and you supply one.

**Interventions sort goals three ways:**

| When the payoff is taken away | When the usual route is blocked | Kind of goal |
|---|---|---|
| It fades | (doesn't apply) | instrumental |
| It persists | Only the old route, in the old setting | habit (a means that became autonomous) |
| It persists | A new route is found | terminal |

**Your own 16 October vocabulary already places the edge.**
- If a drive is a ready-made solution running from a set point, drives are means: the oldest ones.
- The far right is then the needs they solve, your "implied problems".
- Homeostatic reinforcement learning formalizes exactly this: reward is movement toward the body's set points (Keramati & Gutkin 2014).

**CARE's problem belongs to someone else.**
- It is a dependent who can't meet their own needs (Panksepp: evolution's safeguard that parents look after offspring, extended to social bonds).
- In control terms, CARE takes another's error as your own reference.
- PANIC/GRIEF is the mirror: keep close the people whose care keeps you alive.

**Your lines read as operations on the web of wants:**

| System | Operation |
|---|---|
| SEEKING | go and get the means |
| RAGE | promote a want to a need |
| FEAR | stop; safety overrides |
| LUST | reproduce |
| CARE | adopt another's need |
| PANIC/GRIEF | restore the bond |
| PLAY | rehearse, with the stop guaranteed |

**Made values exist, so the edge isn't fixed.**
- Your RAGE line and Frankfurt's commitment both promote a want into a need.
- Frankfurt draws the standard objection: why isn't the commitment arbitrary? The display should at least date when a want became a need.

**For the panel, the right edge becomes a short column of needs,** labelled by the problems they solve:
- safety;
- resources;
- obstacles;
- offspring;
- dependents;
- bonds;
- learning while safe.

The seven systems sit just left of it, as the ready-made solutions. Each tip says how it was identified:
- survived devaluation;
- defended by a new route;
- declared;
- or "prior only".

On a page of final text, everything reads "prior only". That's honest, and it shows why probes matter.

**What carries it per person is the recipe that worked.** A short explicit list of set points and costs, fitted from interventions, on top of the population model. Not a trained network: that's the recipe that has failed 19 times.

### On 2: loops that start serving themselves

**The analogy holds at the level of mechanism.**
- In all three settings, a part trained on a local signal develops its own objective:
  - habit and functional autonomy in people;
  - specification gaming and mesa-optimization in machine learning;
  - procedure for its own sake in an agent loop.
- The cure is the same in all three: cut the part's local reward and see whether it still serves the whole. That is question 1's devaluation test.
- The test that finds the far right also finds eddies.

**Expertise is an eddy that still pays. Habit is one that doesn't.**
- Both survive the loss of their payoff.
- The second intervention tells them apart: block the route and see whether the part adapts.

**Where the analogy breaks.**
- Your cortex feels its errors; affect is that feeling, in Solms's account, which you follow. Your agents feel nothing.
- Their nearest thing to a felt error is a standing known-answer check that fails loudly. Those checks worked: the empty-world gates caught the taste lens.
- The miniature-author stream had no such check at the level of the idea. It re-entered as a new family each time and passed every family-level rule.
- The fix is cheap: count failures per idea, across families, against the same five-to-seven stopping rule you set for families.

### On 3: the wall

**The evidence redirects the claim rather than refuting it.**
- In the lab, the label lowers the verdict, not the looking.
- What collapses is the credit given to what is seen. It tracks ascribed mind (agency, intention, story) and reverses when a process is visible.
- That fits your paper more closely than "eyes slide off" does. The viewer stops modelling a maker, so what they see stops paying.
- The sliding-off you describe may still be real in the wild, in what people choose to open. No study above measures that.

**Lean or loss.** The model-reader data and the human data both look like a criterion shift: less credit, with the same or no discrimination. Your compression account predicts a loss of learnable signal. The test is to hold looking time equal and ask whether the labelled works teach the viewer less (recall, later recognition), or only earn less credit.

**The dichotomy's second variable** is very likely the generator the viewer posits. The ascribed-mind studies show the penalty runs through it. People who posit "all of us", or the model itself, still have something to learn.

**The bridge to the paper is real.** Collapse of credit when no maker can be read back is the generative crash as a viewer lives it. Published label studies already measure credit; none of them needs a new human study from you.

## Sources

**Ends, means and identification:**
- [Aristotle, Nicomachean Ethics I.2](http://classics.mit.edu/Aristotle/nicomachaen.1.i.html)
- [Allport 1937](https://doi.org/10.2307/1416626)
- [Dickinson 1985](https://doi.org/10.1098/rstb.1985.0010)
- [Ng, Harada & Russell 1999](https://ai.stanford.edu/~ang/papers/shaping-icml99.pdf)
- [Armstrong & Mindermann 2018](https://proceedings.neurips.cc/paper_files/paper/2018/hash/d89a66c7c80a29b1bdbab0f2a1a94af8-Abstract.html)
- [Amin & Singh 2016](https://arxiv.org/abs/1601.06569)
- [Cao, Cohen & Szpruch 2021](https://proceedings.neurips.cc/paper/2021/hash/671f0311e2754fcdd37f70a8550379bc-Abstract.html)
- Powers 1973, *Behavior: The Control of Perception*
- [Kruglanski et al. 2015](https://doi.org/10.1016/bs.adms.2015.04.001)
- [Keramati & Gutkin 2014](https://doi.org/10.7554/eLife.04811)
- [Frankfurt 1971](https://doi.org/10.2307/2024717)
- [Tooby & Cosmides 1990](https://doi.org/10.1016/0162-3095(90)90017-Z)
- [Panksepp 2010](https://doi.org/10.31887/DCNS.2010.12.4/jpanksepp)

**Loops that serve themselves:**
- [Daw, Niv & Dayan 2005](https://doi.org/10.1038/nn1560)
- [Kapur 2003](https://doi.org/10.1176/appi.ajp.160.1.13)
- [Hubinger et al. 2019](https://arxiv.org/abs/1906.01820)

**The AI label:**
- [Cunningham, Radvansky & Brockmole 2025](https://doi.org/10.3389/fpsyg.2025.1509974)
- [Abel & Johnson 2025](https://docs.iza.org/dp17646.pdf)
- [Zhou & Kawabata 2023](https://doi.org/10.1177/20416695231209846)
- [Messingschlager & Appel 2025](https://doi.org/10.1177/14614448231200248)
- [Wu & Holmes 2026](https://doi.org/10.1186/s41235-026-00715-z)
- [Chamberlain et al. 2018](https://doi.org/10.1037/aca0000136)
- [Kruger et al. 2004](https://doi.org/10.1016/S0022-1031(03)00065-9)
- [Magni, Park & Chao 2024](https://doi.org/10.1007/s10869-023-09910-x)
- [Bellaiche et al. 2023](https://doi.org/10.1186/s41235-023-00499-6)
- [Schmidhuber 2010](https://doi.org/10.1109/TAMD.2010.2056368)

**Program record, for lookup:**
- Sounding Line `ba36b9a84`: `FINDINGS.md` and `results/phase_2_4_stage_15/DRIVE/`, including PMAP, the EV1 to EV3 cards, the D38 canonical rerun and V4.c.
- Ghost `fe96686bd`: `docs/versions/v23-research-division/` (final report; reports N4d, N9, N11, N12, N14 to N18) and `docs/versions/v24-powered-readers/`.
