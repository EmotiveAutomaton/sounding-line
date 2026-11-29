**Yes: walk through first, then I build the week.** Since Friday, Ghost's five theory cards ran, and they mostly came out as their designs predicted. Sounding Line's eleven theory-day cards produced:
- one solid description on people;
- four inconclusive or mixed results;
- one card short of writers;
- five cards that never ran: four on data access (one of them also on licence), and one on licence and on missing data.

That isn't enough for me to write a week of research programs alone, because the week forks on the questions below. The data news is good, though. Rutledge's happiness data have a legitimate CC0 mirror on Zenodo, and today's scouting found licensed corpora for most of the programs at the end. After the walkthrough, the packets take me a few hours.

*As of Saturday 7 November, 05:30 PST: Sounding Line at `dcbcc26de` (its newest commit is operational only), Ghost at `3a6b87ff4` (its newest adds the last variant, in finding 3). Questions come first. The findings, the trouble studies and my answers follow in separate sections. Anything marked (mine) is my synthesis. Confidence labels: solid (controlled, and held across a replication, a second genre or a second world), one bad test away (one run, or one way of measuring), a hint, nothing yet.*

## Questions for the walkthrough

The first three decide the week; the last two can wait if time is short.

1. **What would an identity leave in a record that a very strongly held value wouldn't?** You described the ladder (habits, heuristics, values, identity) as the same pieces, where "more and more of them is assumed to be a terminal output" as you climb. Where does a value stop and an identity start, in anything an observer could see?
2. **What in a record would show a channel firing, and what would show where a set point sits?**
3. **If a need stays unmet for years, what does mood do?** Does it keep sliding, recover, or settle at a lower level?
4. **How do uncertainty and your triggers fit together?** You've said the trigger "would be, in humans, sufficiently certain futures", attenuated by uncertainty. You've also said stress "is caused by irreducible uncertainty" (3 November) and that "uncertainty leads to things like anxiety" (4 November). How do those fit?
5. **When DISGUST closes the model on a source, what happens to what that source already taught you?** You said people "never take one step further" once they find the piece that can't be slotted. Does closing keep what you learned from them before, or throw it out?

## Where we are

- **Your theory has a working shape.**
  - Channels are pre-solved functions with triggers and outputs.
  - Triggers are slopes, measured against the balance of all needs ("maybe", you said on Friday), with PLAY and part of CARE as exceptions in the 4 November table.
  - There's a short list of set points.
  - A ladder runs from habits to identity.
  - A vector field holds the whole.
- **Your moves on Friday:**
  - DISGUST follows a read of harmful intent, then stops inquiry.
  - A frame that puts another value "front and center" makes values "compete a little bit", and "often" the first answer "gets precedence a little bit".
  - Mood drift probably has several causes at once, among them unmet needs drifting further from acceptable.
- **On people, the evidence sits at the bottom of the ladder.**
  - *Solid, in one corpus and one interface:* a writer's working rhythm is a fingerprint. Her pauses, place by place, matched her to the other half of her sessions 72% of the time across 25 writers, against 4% for context alone, and 60% against 0% in creative writing. Device and typing mechanics may carry part of it.
  - *One bad test away:* her pauses lengthen before words that are surprising given her own past writing, even with the current prompt excluded ([0.051, interval 0.036 to 0.076](https://github.com/EmotiveAutomaton/sounding-line/blob/dcbcc26de488dcc4f1213dbbd7abf7fab4d8d024/results/phase_2_4_stage_15/DRIVE/WEEK4_D33_PROMPT_EXCLUDED_FULL_20261105.md)). But a matched other writer's history carries a larger coefficient (0.125, with no valid interval), so how much of this is personal is open.
  - *Nothing yet* on channels, set points, goals, values or identity. Last week every instrument aimed there stopped before an estimate:
    - two paid coders failed their agreement gates;
    - a reader missed by one item;
    - a values coder lost its run to one refused label;
    - a card fell short of writers;
    - two cards were held for cost.
- **In constructed worlds, Ghost has mapped what a reader could recover**, which is not how people work.
- **ToMpathy's engine hasn't moved since 18 October**, and nothing on people yet licenses a display.
- **Access and instruments are the bottleneck, not compute** (mine).
  - By Sounding Line's own count at its 01:01 check, its four research slots had sat unused for 388 of the roughly 456 slot-hours since Week 4 began on 2 November, about 85% (the 456 and the 85% are my arithmetic). The theory days used or reserved 5,558 of 54,000 CPU-seconds, and Ghost has 61 of 110 CPU-hours left.
  - What stopped work: unreachable data, support floors (CoAuthor has 61 writers), agreement gates for paid coders, and cost holds as small as 20.55 CPU-seconds.

## What we found since Friday, one level above the experiments

In Ghost's constructed worlds, a "record" is one choice or event the reader sees, and a nat is a unit of evidence, about a 2.7-fold change in odds. Links: [Ghost's final report](https://github.com/EmotiveAutomaton/ghost-scale-sim/blob/3a6b87ff408f2b034ce86686981fb4ff25238c35/docs/versions/v26-top-and-ends/day-20261106/FINAL_REPORT.md) and [Sounding Line's theory-days index](https://github.com/EmotiveAutomaton/sounding-line/blob/dcbcc26de488dcc4f1213dbbd7abf7fab4d8d024/results/phase_2_4_stage_15/THEORY_DAYS/INDEX.md).

1. **Feelings can show how needs are weighed, but not where set points sit (mine, from these results).**
   - **Telling the laws apart.** *Constructed; met in its world and in all four variants.* Your 4 November trigger law (C3) and your 6 November balance answer could be told apart in 22 and 26 records without the reader ever seeing a need's level. That used the evidence in her choices beside the feelings; feelings alone took 36 to 45 records.
   - **Placing the set points.** The same reader placed set points barely above chance: 0.49 to 0.53 on the true one, against chance at 0.33, and 0.99 to 1.00 when it could see the levels.
   - **With the reserve in view.** *Constructed; unresolved.* Telling a defended set point from a plain preference for more took 50 to 68 records, and 46 to 131 across variants. A reader that assumed the defence and surplus slopes almost never recognized set points whose slopes it hadn't assumed (1.6%).
2. **Refusals can't certify an identity.** *Constructed, and mostly fixed by the definitions.*
   - **Weight 0.9:** a value weighted at 0.9 showed itself in about 12 well-priced offers (11 to 12.5).
   - **Weight 1.0:** a value weighted at 1.0 and a locked rule separate only through choice noise, about 0.05 nats per offer, so only after many offers, and the difference isn't in the values.
   - **What offers add:** the card's one open quantity. Adding offers to ordinary choices shortened the median read of the 0.9-weight makers by 39.5 records (interval 0 to 104), but for 59% of them it saved nothing at all.
   - **On people.** *Solid as a description of this cohort.* Among 301,689 returning Moral Machine users, counted as browser fingerprints and compared at equal numbers of dilemmas, 51% always chose the same side on humans versus pets. The figures were 18% on gender, 19% on fitness, and 15% on swerving versus staying. That can't tell a protected value from a strong preference.
3. **Closing a source model protects only narrowly.** *Constructed; the main values were exact by construction.*
   - **A con caught soon after turning:** closing helps. Against a con who turned after 16 claims, closing on a read of harmful intent cut capture by 0.083. It also closed on 9% of honest sources, missing its bar of 5%.
   - **A steady over-pusher the reader can't model:** closing does nothing. By construction he never looks harmful, so the gate never fires, and he captures the open reader almost completely.
   - **A long con:** closing hurts. Capture rose by 0.18 when the con turned after 32 claims (a variant).
   - **Reverting instead of freezing:** reverting to what you believed before helped a little more against the 16-claim con (−0.096) and on honest sources. It did worse against a manipulator the reader could model, and on the contamination grid it never beat staying open.
   - **Contamination:** my formalization of your "that's how you would do so" is that modelling a harmful source drags you a little toward its agenda each record. Freezing beat staying open once that drag reached 0.1 nats per record. At 0.05 the result was unresolved, and smaller drags favoured staying open.
   - **A reader who can model more kinds of source** (a variant approved and run this morning, built outside the card's premise, since the reader can now model the over-pusher):
     - with full-strength agenda sources added to the reader's models (taking half the prior from the half-strength ones), the over-pusher captured the open reader on 10% of sources instead of all of them (an exact check). Closing on him then fired on 90% of them and raised the average capture by 0.10;
     - but against the 16-claim con pushing a falsehood, closing then almost never fired (0.1% of sources, against 21% before), so it no longer protected (−0.0004, interval −0.0012 to 0.0004), and it closed on fewer honest sources (3.3% and 4.7%, against 9%);
     - where the con's agenda happened to be the truth, the richer models read it as a manipulator pushing the other way. The gate fired on 64% of those sources, late, and both readers ended up leaning to the false hypothesis: 0.70 average belief in it for the open reader and 0.59 for the gated one, where the original models had left both on the truth;
     - the contamination answer didn't change.

     Ghost's summary: "the closure comparison depends on which source models the reader admits" ([summary](https://github.com/EmotiveAutomaton/ghost-scale-sim/blob/3a6b87ff408f2b034ce86686981fb4ff25238c35/docs/theory/READING_INTENT.md), [report](https://github.com/EmotiveAutomaton/ghost-scale-sim/blob/3a6b87ff408f2b034ce86686981fb4ff25238c35/docs/versions/v26-top-and-ends/day-20261106/G3-T09_REPORT.md)).
4. **Preemptive identity can be read without knowing the frame, at a price.** *Constructed; the verdict was fixed by design, so the ratio is the result.* A reader blind to which value the situation put first needed 21.5 records, 3.6 times as many as one that saw it. Where competing values are rarely cued, it needed 184 records, and the frame mattered (a variant outside the card's premise).
5. **The everyday word lists held best where the trigger is sharp, and failed where channels mix (mine, from these results).** *People; one way of measuring each; overall inconclusive.* Lift is how often two labels substitute for each other, relative to chance.
   - **When raters disagree about a Reddit comment:**
     - fear and nervousness substitute for each other well beyond their strongest rival (+2.8 in lift), and so do grief and sadness (+2.9);
     - curiosity and excitement don't, because excitement goes with joy;
     - nor do caring and love.
   - **In published word norms:** PLAY's word order failed. FEAR's order held exactly and RAGE's nearly, but both spread widely in felt control, so neither met the support rule.
6. **Nothing yet on people for the rest.**
   - **Too weak to decide:** DISGUST and talk of minds, and effort times skill in chess.
   - **Too few writers:** what happens after an examined rejection.
   - **Unreachable data:**
     - levels against momentum, the uncertainty gate and security, all on Rutledge's data on Dryad;
     - mood drift by condition, on Jangraw's data.
   - **Held:** whether winning standing satiates (B3), on licence and because the records don't say who started each contest.

## Trouble studies, vetted

Sorted by what they actually hit. Four of these were in Friday morning's disagreeing list. You answered the mood-drift one (Jangraw) and skipped the rest: Lucas, de Berker and Van Iddekinge.

### Against a current position

1. **A lasting deficit settles as a level** ([Lucas 2007](https://doi.org/10.1037/0022-3514.92.4.717)). It hits "I think it is slopes, not levels" (4 November).
   - **Life satisfaction:** in two national panels, it fell before and at a disability's onset, then stayed down for years, with "no significant trends back to baseline" and no continued decline.
   - **Distress:** in the British panel, it partly rebounded but stayed about 0.40 SD above baseline.

   *Why it should surprise you:* years after onset nothing is changing, so slopes predict a return. Unmet needs drifting predicts a continued slide (my extrapolation, from your minutes-scale answer). A flat, lower level fits neither.

   *Caveat:* life satisfaction is a judgment, so the distress residue is the part that bites. The panels may also miss people who adapted without disability benefits.
2. **Uncertainty strengthens a FEAR-family state.** In [de Berker et al. 2016](https://doi.org/10.1038/ncomms10996), subjective stress, pupil size and skin conductance all tracked irreducible uncertainty about a shock, peaking when the shock was a coin flip. You've taken the stress half on board.

   *Why it should still surprise you:* it cuts against your "the uncertainty is attenuating that" (4 November).
   - In Davis et al.'s review, anxiety "is elicited by less specific and less predictable threats, or by those that are physically or psychologically more distant".
   - It's called sustained fear, "also mediated by the amygdala", and the amygdala and the BNST (part of the extended amygdala) send outputs to the same hypothalamic and brainstem targets ([Davis et al. 2010](https://doi.org/10.1038/npp.2009.109), abstract).
   - Pupil size and skin conductance are among those outputs (mine).

   Question 4 is where this lands.

### Costs your account implies

These aren't contradictions, but you'd want to know them.

3. **Closing keeps the damage** (finding 3). You never said closing protects. But if people close and "never take one step further", then whatever a long con taught them stays.
   - People do keep discredited claims. They "continued to make inferences involving discredited information when it afforded causal structure", and a plausible causal alternative, rather than a simple negation, mitigated that ([Johnson & Seifert 1994](https://doi.org/10.1037/0278-7393.20.6.1420), abstract; also [Ecker et al. 2022](https://doi.org/10.1038/s44159-021-00006-y)).
   - *Scope:* that's evidence on retracted claims, not yet on closing on a source.
4. **No number of refusals proves an identity** (finding 2). Your 4 November definition, "you cannot trade a willingness to be worse at this thing for anything else, or it's not an identity", makes one trade a disproof and refusals never a proof.

### Trouble for the engine or its instruments, not the theory

5. **Set points don't show in feelings** (finding 1). A values panel can't show set points from text alone. It needs records of a reserve and of choices on both sides of it, then dozens to over a hundred of them, with the defence and surplus slopes inferred rather than assumed. Your vector-field shape, where velocity gives the feeling, predicts this.
6. **Three word lists don't hold** (finding 5): PLAY's order, "excited" at the top of SEEKING, and "love" at the top of CARE.
   - **The losses are robust:** the instrument caught a reversal of this kind in 100 of 100 test worlds.
   - **They hit the lists, not the channels.** That matters because the engine was going to lean on words.

### Beside the point, as the evidence stands

7. **Effort and ability mostly add** ([Van Iddekinge et al. 2018](https://doi.org/10.1177/0149206317702220)).
   - **The interaction is small.** Across 40 to 55 job, training and lab samples, the ability-by-motivation interaction carried about 9% of the explained variance, and 17% for job performance.
   - **The constructs aren't yours.** Ability there is cognitive ability, and motivation isn't effort. Your "I guess everything in power is multiplicative" is about accurate expertise and resources.
   - **The faint signs point your way.** The slopes rose slightly with motivation (0.22, 0.24, 0.25). Friday's chess regression, a descriptive companion to a test that couldn't decide, ran in the multiplicative direction (+2.5 centipawns, 1.3 to 3.8).
   - **The one direct hit is small:** among 34 strong players, masters gained nothing from extra time while near-experts did ([Medvegy et al. 2022](https://doi.org/10.1002/acp.3958)).
8. **Mood falls at rest** ([Jangraw et al. 2023](https://doi.org/10.1038/s41562-023-01519-7)): 1.89% of the scale per minute in 886 online participants. In the free-choice cohort, mood didn't fall: 450 people with 7 minutes to do as they liked went from 65.7% to 66.6%. Your Friday answer covers this.
9. **Caring goes with nervousness** (finding 5). Raters were told caring means "displaying kindness and concern for others", and nervousness "apprehension, worry, anxiety" ([Demszky et al. 2020](https://doi.org/10.18653/v1/2020.acl-main.372)). My reading is that the substitution describes concern for someone, which is CARE's trigger in your table. That's untested, and among comments with exactly three raters, the strongest rival was love with joy instead.
10. **Swerving versus staying isn't protected** (finding 2). The theory never made omission an identity. In a symmetric design, protected values went with acts, not omissions ([Tanner & Medin 2004](https://doi.org/10.3758/BF03206481)). And the Moral Machine's preference for inaction was the smallest of its nine effects ([Awad et al. 2018](https://doi.org/10.1038/s41586-018-0637-6)).

## Answers and discussion areas (mine)

### 1. What an identity leaves in a record

**My answer.** Not refusal (finding 2). But you proposed a better mark on 3 November. An honorable person who would "nest it as part of a larger function" isn't holding honor as identity, because using honor in service of something else "would feel disingenuous to the honor". That predicts something refusal can't show: a sweetener should turn a hard trade into an insult.
- **The literature agrees.**
  - Among moral absolutists, adding a material incentive to a compromise over a sacred issue raised anger, disgust and support for violence; among everyone else it lowered opposition ([Ginges et al. 2007](https://doi.org/10.1073/pnas.0701768104)).
  - Taboo trade-offs drew far more outrage than routine ones ([Tetlock et al. 2000](https://doi.org/10.1037/0022-3514.78.5.853)).
  - Anger went with resistance to trade-offs ([Baron & Spranca 1997](https://doi.org/10.1006/obhd.1997.2690), abstract).
- **In channel terms:** an offer against an identity fires RAGE or DISGUST, while the same offer against a strong value makes compromise easier.
- **Two more marks.**
  - *Ease:* taboo trade-offs were rated easier than routine ones (2.34 against 2.89 on a 7-point difficulty scale), and tragic ones hardest (5.25) ([Hanselmann & Tanner 2008](https://doi.org/10.1017/S1930297500000164)).
  - *Insensitivity to quantity* (Baron & Spranca). But pointing attention at consequences made holders of protected values *more* sensitive to quantity than others ([Bartels & Medin 2007](https://doi.org/10.1111/j.1467-9280.2007.01843.x), abstract).

**Discussion areas.**
- **Secrecy.** You said "identity can be something deeply held and kept secret". If so, the insult reaction may be the only public trace. Is it reliable, or can it be hidden too?
- **Where a goal sits.** Ghost's "settled goal" is the goal revision aligns to. On 3 November you said the second look "makes sure that the actions one takes align properly with the far off higher level end goals that one has". Is that end goal a value, an identity, or neither?
- **For the engine.** Mark a value "identity" only on one of these marks. Otherwise mark it "strongly held, no trade seen up to price X".

**For the week:** program B, and whether program A sits at the top.

### 2. What shows a channel, and what shows a set point

**My answer.**
- **A channel shows in its trigger and its function, not its words** (finding 5, trouble item 6).
  - Words carry other dimensions too. Emotion words need four, with potency-control second only to pleasantness ([Fontaine et al. 2007](https://doi.org/10.1111/j.1467-9280.2007.02024.x), abstract), and that's close to the felt-control spread in FEAR's and RAGE's words.
  - Reported emotions also have "fuzzy rather than discrete" boundaries ([Cowen & Keltner 2017](https://doi.org/10.1073/pnas.1702247114)).
- **A set point shows in a reserve and the choices around it, not in the feelings** (finding 1).
  - Economics has the shape the thread summarized for your security set point (defended from below, spent from above). Buffer-stock savers hold a target ratio of wealth to permanent income: below it, precaution dominates and they save; above it, impatience dominates and they spend down ([Carroll 1997](https://doi.org/10.1162/003355397555109), read in its 1996 working-paper version).
  - That model is calibrated to household data and matched to its stylized facts, and the evidence lives in savings records, not in feelings.

**Discussion areas.**
- **Word scales.** Are they a working tool, or part of the theory? Should CARE's top word be about concern rather than love?
- **Security.** On 3 November you wanted to be "as far away from dissolution as possible". By 4 November you called security a set point. In Ghost's terms, the first is a plain preference for more. Which did you mean?
- **Reserves.** Which reserves do our kinds of records hold? Time to a deadline, finished pages, a chess clock.

**For the week:** programs C and D.

### 3. What mood does under a lasting deficit

**My answer.** Life satisfaction settles lower and stays there, and distress keeps a residue (trouble item 1): that's a level. The simplest repair is that the slope part fades while the deficit itself, the distance below the set point, stays as a standing input. That's close to what drive is in [Keramati & Gutkin 2014](https://doi.org/10.7554/eLife.04811), and Ghost's version of your balance answer already uses it, as urgency. The open part is whether felt valence has a level component too.

**Stress test.** On "all of them are probably true at the same time": if baseline return and drift both run, any trajectory fits. The claim needs a rule for which wins, and when.

**Discussion areas.**
- Is a chronic deficit felt as a level, or does it become stress, the line you endorsed on 3 November ("what's left when nothing reduces")?
- Grief, open since 4 November: slope or level?

**For the week:** program F. The levels-against-momentum test should be able to run, from the Zenodo mirror.

### 4. Uncertainty and the triggers

**My answer,** as a repair candidate. Uncertainty doesn't damp FEAR's machinery; it shifts it into a sustained mode (trouble item 2). So the gate belongs to the brief, cue-bound (phasic) firing, the capitals:
- certain, near threat fires FEAR at full strength;
- uncertain or distant threat runs the same machinery in its sustained mode, which feels like worry and anxiety.

That keeps "sufficiently certain futures" for capitals and gives your stress line its place. It also splits the FEAR scale: "uneasy, worried, anxious" sit on the uncertain side, and "scared, terrified" on the certain side.

It's only a candidate, for two reasons:
- the clean circuit split between the two modes is disputed ([Shackman & Fox 2016](https://doi.org/10.1523/JNEUROSCI.0982-16.2016), abstract);
- the threat-imminence account warns that the two kinds of computation are "often intertwined" ([Mobbs et al. 2020](https://doi.org/10.1016/j.tics.2019.12.016), abstract).

**Discussion areas.**
- Is anxiety FEAR's lowercase, or FEAR in a sustained mode? Is that the same thing in your vocabulary?
- Does the same split hold for RAGE: irritation under uncertain blame, anger under certain blame?

**For the week:** the uncertainty-gate test on Rutledge's gambles (TD2) tests the gate as stated. The repair needs a measure of the two modes, which none of our corpora has yet.

### 5. What closing does with what a source taught

**My answer.** Neither keeping nor throwing out is clean (finding 3).
- **Keeping:** it lets a long con win.
- **Reverting:** it did a little better than freezing against the 16-claim con and on honest sources. But it did worse against a manipulator you could model, and once modelling drags you, it never beats staying open. Whether it throws away a long con's honest stretch is untested.
- **Re-checking, the untested option:** go back over what you believe because of them, with an explanation in hand. That's what reduces the effect in the misinformation research, and it is a step further.

Your own exception fits: "There's just no reason to ask why someone is racist... unless you yourself are considering becoming racist, and that's how you would do so." So the step further is both the dangerous one and the one that cleans up.

**Knowing the kind (mine).** In Ghost's worlds, what protected against a steady manipulator was having his kind among your models of sources, not closing, which then made things worse (finding 3).
- Against the con it didn't help, and it moved closing from the cons pushing a falsehood to the ones whose agenda happened to be true.
- That was its cost: a con pushing the truth read as a manipulator pushing the other way, so both readers, gated or not, ended up leaning to the false hypothesis.
- Research on people has both halves, though in different interventions and measures. Short videos, each teaching one of five manipulation techniques, improved recognition of that technique and, in most tests, discernment between manipulative and neutral posts, across six randomized studies with 6,464 people ([Roozenbeek et al. 2022](https://doi.org/10.1126/sciadv.abo6254)). A reanalysis of five studies of two inoculation games found they made people answer "false" to all news more often, without better discrimination between true and fake news ([Modirrousta-Galian & Higham 2023](https://doi.org/10.1037/xge0001395), read in its accepted manuscript).

**Discussion areas.**
- Does closing on someone include re-checking what they told you, or is that a separate, effortful act?
- If separate, is it RAGE's work (wanting something to stop) rather than DISGUST's?
- An early read is what makes closing pay. Is other people's warning, gossip, the theory's early read?
- Is learning manipulators' kinds in advance, from others, the step further you described, or a different act?
- For the engine: a "closed" source should flag its earlier claims for re-checking. Ghost's note is that a closed state needs validated models of sources first.

**For the week:** program E.

## Going forward: the week as research programs

Each program runs the whole week. Groundwork comes first (access, instruments, calibration), then a primary, then a replication where a second corpus exists. Where possible, Ghost builds the reader before the human data arrive. Every source the programs use is licensed for research, except two that need you: Jangraw's archive and ISEAR.

- **A. Goals from revision histories** (the top of the engine).
  - **The tests:** is a writer's revision rate stable enough to learn, and do her rarer revisions carry more about her goal?
  - **The hard part is the goal measure.**
    - Only ArgRewrite V.2 records writers' own revision goals (86 writers, three drafts each, behind a request form).
    - ScholaWrite has annotated intentions for 10 writers.
    - IteraTeR (Apache-2.0) has labelled edit intents but no writers.
    - Wikipedia's edit summaries give each edit's stated intent, per editor, but not goals.
  - **CoAuthor's own revision source** is cost-held, about 20.55 CPU-seconds short of its allowance.
  - **Ghost:** a reader that learns each writer's revision rate before reading her goals.
- **B. Identity's marks** (the top). This program has the thinnest human data.
  - **On people:** the admitted Moral Machine data can test quantity insensitivity, but only in the rare fully random scenarios where pets outnumber humans. By extrapolation there are roughly a few thousand, so it may fail its support floor. Nothing we found records reactions to sweetened offers.
  - **Ghost:** build your nesting test and the sweetener reaction into offers, and learn how many records each mark needs.
- **C. Channels from triggers** (the channel panel). Here appraisals measure the triggers of your channels; they don't replace Panksepp's vocabulary.
  - **The data:** [Crowd-enVENT](https://doi.org/10.1162/coli_a_00461) (CC BY 4.0). 2,379 people wrote 6,600 descriptions of events in which they felt a prompted emotion, rating 21 appraisals of each. For 1,200 texts, five readers reconstructed the emotion and the appraisals, with the emotion words masked.
  - **Its headline finding looks like your population filter (mine):** readers agreed with each other on appraisals more than with the authors, and text models did about as well as the human readers.
  - **The tests:**
    - Do writers' own appraisals predict the channel the trigger table names?
    - Where do readers miss? That's the backward run, and the engine's actual job.
  - **The limits:**
    - its prompted emotions cover FEAR, RAGE, PANIC/GRIEF and DISGUST directly, touch PLAY only through joy and SEEKING only through boredom, and have nothing for CARE or LUST;
    - it has no certainty item, only consequence anticipation, which its authors call "close but not identical";
    - no second corpus has writers' own appraisals;
    - capitals versus lowercase needs an operational definition first. A reader-annotated certainty set exists ([Appraisal-enISEAR](https://www.romanklinger.de/data-sets/appraisalEnISEAR.zip), CC BY 4.0).
- **D. Reserves and set points** (groundwork, exploratory). The [Lichess database](https://database.lichess.org/) (CC0) records the remaining clock on every move since April 2017.
  - **The reserve:** the clock is refilled by the increment and voluntarily halved by berserk, which is inferred from the first clock reading.
  - **What has to be rebuilt:** there are no prices, and position difficulty drives time use, so the set-point test in finding 1 has to be rebuilt for this.
  - **Effort times power** needs a better handle than Friday's chess test. An opponent's berserk is outside the player's control.
- **E. Closing and re-checking** (Ghost). Build on the long-con, revert and richer-library variants already run. Add re-checking with an explanation and early warnings from others, and score what each costs on sources that push the truth, not only what it saves against manipulators.
- **F. Mood, levels and the gate** (on people).
  - The three Rutledge-data tests (levels against momentum, the uncertainty gate, and security) run from the Zenodo mirror if the agent's retrieval reaches it, with the substitution authorized in the packet. The theory days freeze new starts tonight at 19:00 PST, so these belong to the new packet.
  - Mood drift by condition, on Jangraw's cohorts.
- **G. Throughput.** Licences are cleared before the packets go out, and a shared ready buffer of at least eight cards runs across programs, so slots stop sitting idle.
- **Status** has no program. You've said "status is where my theory is weakest currently", and the one card for it is held, because DomArchive has no licence and records only winners and losers, not who started each contest. Today's scouting didn't look for a substitute.

**Three things only you can do:**
1. **Jangraw's licence.** Decide whether the NIMH public-domain notice inside Jangraw's OSF archive counts as its licence. The OSF licence field is blank, and Sounding Line's tool couldn't reach the page, though the files were reachable through OSF's API from our environment.
2. **ArgRewrite V.2.** Submit its request form: it's the only goal measure we found.
3. **Optional sources.** Fetch ScholaWrite (it needs a Hugging Face login) and ISEAR (its university page blocks automated access, and its licence is unverified).

*Method note:* a research agent briefly fetched a few PMC pages with a browser user-agent string. It stopped when that was flagged and re-confirmed the quoted passages through official APIs. The Davis quotes above are from the abstract.
