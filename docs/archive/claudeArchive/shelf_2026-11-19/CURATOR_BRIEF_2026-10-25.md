# Where we are, and three questions for a walk (25 October)

*Part 1 is the report you asked for. Part 2 is three questions to talk through out loud. Part 3 sits below a break and holds suggested answers. Read it after your own pass.*

## Part 1. Where we are

### What came back this week

**Sounding Line** (CoAuthor, real logs):
- **Stories against arguments: no support for "you find the author in fiction".**
  - Style identified 41.7% of 24 writers from their stories and 50.0% from their arguments (difference −8.3 points, interval −20.8 to 0.0).
  - Rhythm identified all of them in both genres.
  - The per-genre fake-writer references failed their checks; the genre-difference references passed. So read this as "not supported", not "refuted". Genres stay equally weighted.
- **Reading order: unresolved, with one awkward fact.**
  - On style, identifying a writer stably took 1.48 sessions read in directed order, 1.79 in random order and 3.59 in date order. On rhythm, all three took about one session.
  - The comparison is retrospective, its interval crosses zero, and its controls never ran. So the engine keeps date order as its fallback, the slowest of the three on style.
- **Probe-like events: about one per session, of mixed kinds.**
  - 1,513 events turned up in 1,399 sessions:
    - 429 accepted AI spans the writer later mostly deleted;
    - 292 runs of three or more dismissals;
    - 792 returns to a prompt she had already written on.
  - That's 1.08 per session pooled, or 0.69 averaged by writer.
  - Only the deletions are clear cases of a means failing in view: 0.31 per session pooled, 0.21 by writer. The census counts events. Whether they reveal anything is a separate question, which this week's WC2 asks.
- **The engine feature table reached both repositories.** Ghost committed it. ToMpathy hasn't pushed anything since 18 October.
- **Operations went badly.**
  - No research worker has run since GEN1 landed on Friday at 13:53, about 40 hours, because nothing admitted was ready.
  - The GPU pass sat under its memory guard all week, and three cards waited on cost.
  - Gear 3 spent $0.04 of $10.

**Ghost** (constructed worlds and exact readers; everything here is "constructed, architecture untested"):
- **Directed probing.** Choosing questions by expected information gained 0.067 nats over the fixed order, positive in all four blocks. It is descriptive. A powered confirmation would cost about 39 CPU-hours by linear extrapolation, or 54 by a design forecast the README itself calls optimistic.
- **Two cost profiles failed with zero worlds.** Their reservations are about 70% of everything V24 charged.
- **Eight follow-ups for 314 CPU-seconds in all.** This was the week's best value:
  - **Identification can look strong for the wrong reasons.**
    - Shared context alone identifies 5.8%, against 2.2% chance.
    - A reused sample gives 100%.
    - A reference that excludes the true identity sits *below* chance by construction, at (1 − accuracy)/(N − 1).
    
    Ghost calls this a methods warning, not a diagnosis of Sounding Line. One of Sounding Line's failed references fits it closely: EV3's final documents, 0.0143 observed against 0.0141 predicted. Most of PMAP's sit above chance, which that construction can't produce. So the warning is a reason to replace the control rule, not an explanation of the failures.
  - **The need behind a drive is readable only where consequences or satiation vary** in the records. It reached 98% in informative cells. Elsewhere it tied exactly, at 25%, which is chance among four.
  - **Higher goals show only where drafts conflict with them and the goal can be seen.** Accuracy was 81%; otherwise the goals tie.
  - **More context doesn't supply a missing hypothesis.** A reader without the true mechanism stays wrong: 0.150 error, against 0.025. And readers with different priors still disagree after 64 observations.
  - **Play reads as information-seeking** only with informative feedback and no urgent need.
  - **Set points and disturbance scored 100% and 99%,** but on public set points and supplied policies. Neither yet tests recovering a hidden one; W2 does this week.
  - **A chooser missing the true mechanism can do worse than a fixed questionnaire run with the correct model.** That happened in 6 of 48 such cells, down to −0.044 nats.
- **One documentation error.** The results page says truth-omitted choosers score log(0.1). The saved cells run from −0.044 to +0.087.

### Did we learn anything?

Yes, though less than the headlines suggest. In order of weight:
1. **Ends are aliased in records that lack the right variation. That part is structural.**
   - Every real-data attempt to read what a writer is after from what she picks has come back null or unresolved. One of them, the personal adapters, may not have been able to see choices at all (below).
   - Ghost's miniatures show the mechanism, within their own assumptions. Ends that share means tie exactly unless the records vary consequences, satiation or conflict. With that variation, even passive records separate them: 98% in the informative cells.
   - Separately, any reading of values rests on an assumed model of how choices are made, and no amount of data supplies one ([Armstrong & Mindermann 2018](https://arxiv.org/abs/1712.05812)). My 19 October level set said the drives could serve as that assumption. Either way, the engine has to state its choice model as an assumption.
2. **The logs hold some of the needed variation, untested.** There are 429 accepted spans later mostly deleted, about 0.3 per session. Whether they reveal ends is WC2.
3. **The identity controls need replacing, and the replacement is cheap (WA0).** If it holds, ToMpathy gets its first licensed badge about a person.
4. **On style, the engine's fallback reading order was the slowest measured.** That's retrospective and pending controls.
5. **Fiction didn't reveal the author more,** on these writers and this task.

**Two corrections to my 19 October level set.**
- **I called the miniature authors failed for good.** The 20 October audit found two problems:
  - their "true choice" labels were wrong in about 20% of accepted menus;
  - their base readout was worse than uniform for three of four models.
  
  So the nulls may come from a blind instrument. This week's WA1 re-scores them with corrected labels and asks whether the rounds had the power to see a useful advantage at all, if the per-decision likelihoods were kept. The direct test, retraining adapters on a planted preference, needs the GPU and stays deferred.
- **The "explicit per-maker rule within 0.01 nats" was a Sounding Line constructed-world result.** And "within 0.01" compared point estimates only, without intervals.

### Can the engine be improved?

Yes, in five ways, in the order they can land:
1. **Licensed badges for web pages.**
   - A habit badge comes if WA0's final-document check passes: real minus context-only, against permutations, with AI text partialled out.
   - A style badge needs the same from a final-document version of PMAP's style features. PMAP's own style channel reads typed text, which web pages don't carry.
2. **A better order for reading a maker's other works.** On style, date order was the slowest. DR1's controls wait in the backlog; this week's packet lifts their cost hold for idle slots. The current implementation projects about seven times the budget it had left.
3. **A process layer.**
   - Today the engine's habits are rates of connectives, punctuation and sentence length, plus repeated word sequences, all from final text. Nothing in it sees actions.
   - Suppose pieces exist beyond the grammar of writing (WB1), and inverse planning over them beats a plain sequence model (WC1). Then the engine gets its first goal readout grounded in what someone did, such as "finishing a sentence" or "looking at alternatives".
   - These are goals of the moment, not values. They reach research inputs first, because live pages carry final text only.
4. **Trust measured as two numbers.** WD1 separates lean (how much she accepts) from sensitivity (whether she accepts the good ones).
5. **Owner questions chosen by the alias map.** Ghost's three interventions become three questions the owner card asks when ends tie. Once Ghost's W1 map lands, they're ordered by how many ties each one breaks; until then, in this default order:
   - **Satiate:** "If X no longer led to Y, would you still want X?"
   - **Switch:** "Would you keep this phrase for a different audience?"
   - **Block:** "If this way were closed, what would you do instead?"

### Are we closer to the goal?

**On the headline claim, no.** No result yet reads values from a real person, and the 20 October audit's nine publishable findings say so outright. Choices carry a stable lean and a little more: how a writer handles offers identifies her at seven times chance, with the same control caveat as rhythm and style below. None of it reads as what someone values.

**In two other senses, yes.**
- **We can name what could explain the failure.**
  - Two structural limits: aliasing without variation, and the need for an assumed choice model. Neither has yet been tested as the cause on CoAuthor.
  - Two instrument faults, which WA1 tests: the adapters' labels, and whether the rounds had the power to see a useful advantage.
- **The route that could work has real-data hooks for the first time:**
  - natural variation, such as deleted acceptances;
  - process pieces;
  - inverse planning, already rebuilt exactly in Sounding Line for the first experiment of [Baker, Saxe & Tenenbaum 2009](https://doi.org/10.1016/j.cognition.2009.07.005);
  - partial uptake, a filter you can watch.

**Pushback on "solve the whole puzzle or get none of it."** This is a real objection, not a stress test. The goal is a chain:
1. who is writing;
2. what moves she has;
3. what she's doing now;
4. what she's after;
5. where she differs;
6. whether to trust her.

Each link pays on its own, and some already stand:
- **Who.**
  - Rhythm identifies 98% of 45 writers and style 47%, within one interface.
  - Both failed the old control flag, and rhythm may carry the keyboard as well as the person.
  - So this stands as identification, not yet as a licensed claim about the person. WA0 re-adjudicates it.
- **Why a revision was made.**
  - Annotators' purpose labels were recovered at 0.485 against a 0.25 floor, with zero fabrications on 200 null edits, and it replicated.
  - Caveats: simple features of the edit beat the reader, it needs both drafts, and it's one corpus.
  - It is still the only route to goals in human text that has passed its controls.
- **The measuring sticks.** The audits of four published studies are publishable as they stand.
- **What watching can't tell you.** The alias results are a finding in their own right:
  - for human factors: design for probes, not inference;
  - for alignment: value learning needs variation and a stated choice model;
  - for your paper: the non-invertibility claim.

"Whole puzzle or nothing" is true of exactly one display: "this person values X". That display needs variation the passive record rarely has, plus a stated choice model. So the feeling is the identifiability problem showing up, not the program failing.

**Pre-mortem on my own answer.** It turns false if two things fail together:
- **pieces aren't real units:** WB1 fails, and the process layer falls back to single events;
- **natural variation carries too little:** after a deleted acceptance, her writing shows no direction beyond what the prompt explains (WC2), so the logs can't separate ends from means.

Then reading a stranger's values from records would rest on assumptions nobody can check. The remaining route is a consenting owner answering probes. That's still a product, but not the one you've been picturing.

**Dissent from psychometrics.** Even a perfect reader may find values only modestly predictive of any one act.
- Mischel's 1968 review put the typical correlation between a trait measure and behaviour in a given situation at about .30, the "personality coefficient".
- Text measures of values are weak themselves. The Personal Values Dictionary agrees with self-report at r = .1 to .4 for seven of its ten values ([Ponizovskiy et al. 2020](https://doi.org/10.1002/per.2294)).
- Mischel's own way out was the if-then signature: the person shows in how behaviour changes across situations, not in its average ([Mischel & Shoda 1995](https://doi.org/10.1037/0033-295X.102.2.246)). WB3 tests that this week.

"Closer" may end up meaning signatures, not a ranked list of values.

### Your robotics question

**Yes. The formal version of your puzzle pieces is decades old, and it has been applied to people.**

- **The pieces.**
  - **Options** are a policy plus the conditions under which it can start and stops ([Sutton, Precup & Singh 1999](https://doi.org/10.1016/S0004-3702(99)00052-1)). That is "inputs, outputs and expected outcomes".
  - **Robotics:**
    - skill trees segmented from human demonstrations ([Konidaris et al. 2012](https://doi.org/10.1177/0278364911428653));
    - movement primitives ([Ijspeert et al. 2013](https://doi.org/10.1162/NECO_a_00393));
    - behaviour trees ([Colledanchise & Ögren 2018](https://doi.org/10.1201/9780429489105)).
  - **Psychology:**
    - action schemas competing for control ([Norman & Shallice 1986](https://doi.org/10.1007/978-1-4757-0629-1_1); [Cooper & Shallice 2000](https://doi.org/10.1080/026432900380427));
    - scripts (Schank & Abelson 1977).
- **What the pieces are for.**
  - **Inverse optimal control** has been applied to human walking ([Mombaur, Truong & Laumond 2010](https://doi.org/10.1007/s10514-009-9170-7)).
  - **Inverse planning** reads goals from action ([Baker, Saxe & Tenenbaum 2009](https://doi.org/10.1016/j.cognition.2009.07.005)).
  - **The naive utility calculus** reads costs and rewards from action ([Jara-Ettinger et al. 2016](https://doi.org/10.1016/j.tics.2016.05.011)).
  - **Plan recognition over a plan library** is your model in formal terms: a library of pieces, and the goal that best explains the ones in use ([Geib & Goldman 2009](https://doi.org/10.1016/j.artint.2009.01.003)).
- **Control theory on humans.**
  - **Perceptual control theory** holds that behaviour controls perception. To find what someone controls, push it and see what gets restored (Powers 1973; [Marken 2014](https://doi.org/10.3758/s13414-013-0552-8)).
  - **Optimal feedback control** says variability is suppressed only where it matters to the goal ([Todorov & Jordan 2002](https://doi.org/10.1038/nn963)). So what someone holds steady points at what they control, or at what nothing happened to disturb. WC4 tests the first reading, and Ghost's W2 measures when the second fools it.
- **Divergence from a population mean.** Multitask inverse reinforcement learning gives a shared prior over goals and each person's departure from it ([Dimitrakakis & Rothkopf 2012](https://doi.org/10.1007/978-3-642-29946-9_27)).
- **The far end ("we're optimising for Jesus").**
  - **Terminal values:** Rokeach 1973; [Schwartz 1992](https://doi.org/10.1016/S0065-2601(08)60281-6).
  - **The ladder to them:** means-end chains and laddering ask "why is that important to you?" until the answer stops changing ([Gutman 1982](https://doi.org/10.1177/002224298204600207); [Reynolds & Gutman 1988](https://doi.org/10.1080/00218499.1988.12467766)).
  - **The pyramid lives in descriptions.** People describe one act at several levels and drop to lower levels when it gets hard ([Vallacher & Wegner 1987](https://doi.org/10.1037/0033-295X.94.1.3)). The pieces live in the action. Both of your pictures may be right, about different things.

**Three cautions from the same literatures:**
- **People may not act in discrete pieces.** Routine sequences can be learned without schemas ([Botvinick & Plaut 2004](https://doi.org/10.1037/0033-295X.111.2.395)). WB1 tests it.
- **A planner and its values can't be told apart** from behaviour without added assumptions ([Armstrong & Mindermann 2018](https://arxiv.org/abs/1712.05812)).
- **Biases have to be modelled, or they get read as values** ([Evans, Stuhlmüller & Goodman 2016](https://doi.org/10.1609/aaai.v30i1.10010)).

### What kicks off

```
Sounding Line, from handoff to Sunday 1 November
  A  ready now:  WA0 the control rule, applied backwards
                 WB1 does the process reuse pieces beyond its grammar?
                 WC2 does the direction outlive a deleted acceptance?
                 WA1 were the personal adapters blind?
                 WD1 lean and sensitivity   WC4 what she holds steady
                 WD2 what she cuts from what she accepts
  B  after WB1:  WB2 are the pieces hers?   WB3 if-then signatures
                 WC1 goals over pieces   then WC3 goal profiles
  E  idle:       WE1 value words, then the backlog (holds lifted)
Ghost, W0 today; W1 to W5 from Monday 08:00 to Sunday 1 November
                 (a new V25 acceptance: 16 CPU-hours, plus 4 for checks)
     W0 fix   W1 alias map   W2 hidden set points   W3 selective uptake
     W4 population deviation   W5 wrong piece libraries
ToMpathy
     commit the feature table; claim rules; pieces and goals in the
     CoAuthor path if they pass
```

Hand each agent its packet. Sounding Line's opens a new window at handoff, superseding tonight's close. Ghost's studies open Monday at 08:00. Daylight saving ends on 1 November, so the packets give the closing times in UTC as well.

## Part 2. Three questions for the walk

**1. When you know someone well enough to trust them, what have you learned: their pieces, their ends, or their track record?**

You named the target: "whatever trick humans do to know someone well enough to decide whether to trust them, and in doing so update their neural weights." The three can come apart.
- Think of someone you trust in one domain and not another. What differs between the domains?
- When trust broke with someone, what exactly did you learn?
- How long did it take to know someone well, and what happened in that time?
- Does trusting someone mean taking their pieces, their ends, or neither?

**2. What makes a piece someone's own rather than their culture's?**

You want "divergences from a population mean". But which population? Everyone writing to a timer with an AI menu shares pieces, and so do the members of a church or a party. You also called natalism and republicanism "dearly held structures", learned rather than innate. Are they pieces or ends?
- Pick a habit of yours. Who else does it? At what population does it stop being shared?
- Is a structure like republicanism a means to something, or an end? How would you tell in yourself?
- When someone departs from their own group, what is showing?

**3. When you decline someone's bad parts, what unit are you filtering?**

"You can know someone but still choose not to engage with the bad parts of them in order to preserve your own neural weights." The unit could be:
- a piece: that move;
- an end: that goal;
- a domain: not about money;
- a state: not when they're angry.

Some prompts:
- Think of a mentor whose skill you took and whose values you didn't. What did you do to keep them apart?
- Have you ever found that you'd absorbed something you thought you'd declined? How did you notice?
- When a useful move comes bundled with an end you reject, what do you do?
- What does filtering cost you?

---

*Part 3 is below. Answer out loud first.*

---

## Part 3. Suggested answers (after your own pass)

### On 1: pieces, ends or track record

**Suggested answer: two ledgers about a person, kept apart: competence and benevolence.** Pieces and track record feed the first; ends feed the second. "Knowing someone well" is mostly the second.

- **The literature on trust in what people tell us names the two.** We check whether a source is competent and whether it means well ([Sperber et al. 2010](https://doi.org/10.1111/j.1468-0017.2010.01394.x); [Mercier 2017](https://doi.org/10.1037/gpr0000111); [Mercier 2020](https://doi.org/10.1515/9780691198842)).
- **People also keep the person apart from the world.**
  - In [Behrens et al. 2008](https://doi.org/10.1038/nature07538), people learned the options' reward history and an adviser's fidelity in parallel streams, and combined them at the choice.
  - The adviser had hidden incentives that could change. So the social stream tracked whether to follow the adviser, not the adviser's skill.
- **Track record measures competence only where your interests coincided.** It says little about the cases where they diverge.
- **So the trick is predicting someone where your ends and theirs diverge.**
  - That needs a model of their ends, which is inverse planning.
  - It's why seeing someone under pressure tells so much. Pressure is where ends come apart, and conflict is where Ghost found higher goals show.
- **Even three-year-olds weigh intent.** They prefer a benevolent informant to a malevolent one. Recognising lies told to deceive comes later, from about four ([Mascaro & Sperber 2009](https://doi.org/10.1016/j.cognition.2009.05.012)).
- **Adopting is a second step.** In [Kleiman-Weiner, Saxe & Tenenbaum 2017](https://doi.org/10.1016/j.cognition.2017.03.005), learners infer the values behind others' choices. They then take those values on, weighted by how much they value each person. Knowing and adopting come apart, which is question 3.
- **Trust should be local, and often isn't.**
  - [Lee & See 2004](https://doi.org/10.1518/hfes.46.1.50_30392) argue that trust in automation should be calibrated per function and per period.
  - In a simulated flight task, operators merged their trust across aids rather than keeping it per aid ([Keller & Rice 2010](https://doi.org/10.1080/00221300903266713)).
  - Children don't extend an expert's credit to other domains. But an informant shown to be incompetent in one domain loses trust in others: a pitchfork without a halo ([Koenig & Jaswal 2011](https://doi.org/10.1111/j.1467-8624.2011.01618.x)).

**A rival answer, as a stress test: "track record is enough".**
- It is reputation as the history of repeated play.
- It holds when interests rarely diverge, as with most tools. It fails for agents with ends of their own.
- It predicts that global trust (Ghost's W3, strategy 3) does as well as modelling ends (strategy 4).

**What your answer changes:**
- **"Ends"** puts Ghost's W3 and Sounding Line's WC1 and WC2 at the centre of the week.
- **"Track record"** puts WD1's sensitivity there, with W3 as the check.

### On 2: own or culture

**Suggested answer: "own" is what's left after the narrowest population that shares the situation.** It lives in configuration more than content.

- **Choose the population by situation.** For a writer that is "same prompt, same interface, other writers", which is WA0's context-only reference. Departures from the global mean mix person, genre and community.
- **A departure can be a second group.**
  - A Catholic natalist and a secular natalist depart in the same direction for different reasons. One population mean can't tell them apart.
  - Hierarchical models handle nesting. [Dimitrakakis & Rothkopf](https://doi.org/10.1007/978-3-642-29946-9_27) use two levels, a shared prior and each person. Adding communities between them is a natural extension.
- **Learned doesn't mean instrumental.**
  - Rokeach's and Schwartz's terminal values are largely socialised, and still ends.
  - Natalism or republicanism is an end for someone if it survives devaluation, and if they defend it by a new route when one is blocked.
  - A republican who leaves the party when it stops serving fairness held fairness. One who stays held the party: a means that became an end.
- **"Own" is often the pattern, not the parts.**
  - Everyone types, and few type alike. Rhythm identified 98% of writers within one interface, though some of that may be the keyboard.
  - [Mischel & Shoda's](https://doi.org/10.1037/0033-295X.102.2.246) if-then signatures put individuality in how common pieces are used across situations. WB3 tests it.
- **Laddering, from the top.** Laddering interviews code the top rungs into a short list of values ([Reynolds & Gutman 1988](https://doi.org/10.1080/00218499.1988.12467766)). On my reading, that leaves the rungs below to tell people apart. That inference is mine, not theirs.

**A rival answer, as a stress test: "there is no 'own'; it's groups all the way down."**
- On this view, each person is a unique intersection of groups. It amounts to the same hierarchical model with more levels.
- It predicts that WB2's piece use is mostly context: real minus context-only comes out small.

**What your answer changes:**
- **"The situation"** keeps WA0's context-only reference as the baseline everywhere.
- **"Her communities"** needs cluster models the program hasn't built, and a privacy review, since group membership is sensitive.

### On 3: the unit you filter

**Suggested answer: the piece in its context, judged by the end it serves.** People approximate it with something cheaper: trust by source and domain, with a pitchfork when a source fails.

- **Filtering by source is the default.**
  - Epistemic vigilance checks the source and the plausibility of what's said ([Sperber et al. 2010](https://doi.org/10.1111/j.1468-0017.2010.01394.x)).
  - Children choose among informants ([Koenig & Harris 2005](https://doi.org/10.1111/j.1467-8624.2005.00849.x); [Harris et al. 2018](https://doi.org/10.1146/annurev-psych-122216-011710)).
  - People also copy causally useless steps from a model they're learning from. Over-imitation depends on context and is usually functional, but it means filtering piece by piece isn't the default ([Hoehl et al. 2019](https://doi.org/10.1016/j.dr.2018.12.002)).
- **Bundling defeats filtering by source.** In Ghost's V22, withdrawing attention from a flagged maker cut absorbed purpose from 0.43 to 0.04 when its procedures didn't carry the goal. It couldn't remove the goal when they did.
- **Unbundling needs knowledge piece by piece:** either a model of the source's ends, or enough outcomes to judge each piece directly. This week's W3 pits the two against global trust.
- **Writers already do a version of it.** Sounding Line's WD2 measures what they cut from AI text they accepted.
- **The pitchfork is a cheap guard that costs utility.**
  - One bad showing downgrades a source beyond its domain. Koenig & Jaswal showed it for incompetence, in three- and four-year-olds.
  - You lose the source's useful pieces to keep your weights. That is your "preserve my weights", with its price.
- **The mentor case.** Keep the technique, and refuse it when it's used for status. The unit is technique in context, judged by its end.

**A rival answer, as a stress test: "it's attention, not inference".**
- You don't model their ends; you stop looking at the parts you dislike.
- It's cheaper. V22 shows it works when procedures don't carry the goal, though at that setting it also flagged about a third of benign makers.
- If that's the human trick, ToMpathy's job is to show where pieces and ends are bundled, not to model ends.

**What your answer changes:**
- **"Piece by end"** makes W3's strategies 4 and 5 the design targets for any uptake view in ToMpathy.
- **"Attention"** makes the bundling map the product: W1's alias map plus WD2's partial uptake.
