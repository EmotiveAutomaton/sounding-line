# Three cognitive layers: the latent architecture, and what a model reconstructs of it

> If human empathy relies on a **constraint of the solution space in the midbrain**, then we are going
> to have to similarly constrain the solution space somehow. That's the only way we can get closer to
> actual value extraction, given the intractability of the problem. **We can get there through a
> mechanism analogous to empathy that I'm calling the triple inference.**

> There are **three functional levels** of human cognition, which correlate with the three brain
> regions described in affective neuroscience. We'll have some similar analog – **though softened** –
> in neural network blocks, because they're trying to model us using an imperfect version of our own
> mechanism for empathy, which at the end of the day is just **inverse reinforcement learning with a
> whole bunch of tricks**.

> We're not assuming that there's a similar three-level structure. We expect to find some types of
> commonalities that we can elaborate on as **a vertex for exploration**, much like the proposed
> triple inference process of empathy itself.

Four claims, stated separately because they live or die separately:

1. **Human proposal.** Core affect/salience, drive constraints, and expertise-conditioned
   construction are distinct functional levels of one system.
2. **Model proposal.** A next-token model may *reconstruct* aspects of those functions, without
   feeling anything.
3. **Load-bearing prediction.** The drive constraints are reconstructed *worst*, because they are
   conserved but under-expressed in text; the shape of that error is a large source of failed goal
   inference.
4. **Current verdict.** Coherent affect geometry exists in every model checked; three depth bands
   do not; dose *tracking* exists and transfers; and abstract affect is decodable; one rank-one
   intervention was inert, while a different additive intervention steered valenced continuations.
   Neither result establishes improved maker inference.

**This file owns** the latent architecture: what human structure exists, what a model might
reconstruct, where reconstruction fails, and what intervention could follow. **It does not own** the
artifact-facing traces ([`DECISION_TRACES.md`](DECISION_TRACES.md)), the inference itself
([`THE_TRIPLE_INFERENCE.md`](THE_TRIPLE_INFERENCE.md)), or the alignment consequence
([`ALIGNMENT.md`](ALIGNMENT.md)). Per the program (2026-08-09) this file is **instrument research**:
its open question is whether any model quantity improves recovery of recorded choices, and it
supports the artifact criterion rather than becoming the criterion.

---

# Part I: The theory

## §1. The human functional scaffold

| function | what it is | quality of the training signal |
|---|---|---|
| **core affect / salience** | valence and arousal, the lowest-level, most universal thing in the signal | good; easiest to capture |
| **drive constraints** | the ancestral, conserved affective systems | present but **pre-verbal, never written down directly** |
| **expertise-conditioned construction** | trajectories, higher-order predictions and controls, the goal machinery that runs on them | individual, chaotic, high-variance |

The middle row is a provisional functional aggregate (2026-08-21). A conserved affective
channel may combine an inherited action-selection prior with a state-dependent
motivational signal; that possible split is owned by
[`THE_TRIPLE_INFERENCE.md`](THE_TRIPLE_INFERENCE.md) §4, where the 2026-10-16 vocabulary names its
halves, the drive and the deviation from a set point. The split remains untested, and it must not be
turned into a clean anatomical or transformer address.

**The proposal isolates the conserved, pre-solved contribution to a larger distributed system.
It does not claim that an emotional episode lives only in the subcortex. Cortical construction,
learned expertise, context, and focal control can vary substantially between people while
conserved subcortical affective and action-control machinery still narrows the candidate
trajectories available to a human reader. That narrowing function, rather than anatomical
exclusivity, is the load-bearing claim.**

> The middle one we wouldn't be able to converge upon... that's the part of the human brain that is
> baked in a little bit, that is a little bit more ancestral. **And it's struggling to model that.**
> So it uses valence-arousal mixed with some goal direction to get most of the way there. **But this
> is where its error comes from.**

> **The lack of Panksepp is where a lot of misalignment comes from, specifically. We have to give
> emotions in order to converge upon a more appropriate goal extraction.**

> Our heuristics are elevated heart rate, moving fast, and, like, fear as a concept. Our set point is a
> want to be safe, or something. In fact, we may even have to [...] climb above each of the Panksepp
> emotions and give them all a goal, sort of, and have to extract somehow from that. Honestly, that
> may be the biggest problem, is that figuring out the goals of the various emotions is going to be
> very, very difficult, because you're so, so, so far from it [...]. That's why we need to solve the
> emotional layer specifically, because the set points will be just unreachable otherwise.

*Curator's ToMpathy assessment walkthrough, 2026-10-13 (16:29 PDT), in the project's assessment thread; filed 2026-10-14. Contiguous excerpt with marked omissions; transcription repairs listed in the handoff.*

**The secondary goals are Panksepp's** *(2026-10-14)*:

> So I think there's a problem here, and it kind of stretches through this whole thing, because top
> goal is kind of meaningless, right? By which I mean top goal is just, like, survival and maybe
> reproduction. Whereas your secondary goals are quite obviously Panksepp. Parenting is CARE, mate is
> LUST. I think social dominance orientation comes through PLAY sometimes. Okay, that's a bit iffy.
> I have heard that there's a social layer that people have suggested as an alternative Panksepp
> channel. [...] But affiliation is GRIEF, PANIC, self-protection is FEAR and RAGE, and physiological
> is SEEKING. Genuinely surprised that no one else has pointed that out. And that means that these
> things aren't any kind of terminal values. They are the lenses and the second order goals through
> which these things are accomplished.

> Honestly, I do wonder if there are goals that, maybe if we do a weighted gradient of the possible
> reasons that someone might do something, maybe other goals will fall out other than survival and
> reproduction. That doesn't even make sense. Those would just be subgoals anyway. This interaction
> that I'm poking at here doesn't have an easy solution. It's probably going to need a bout of
> research to deal with it.

> I think you really struggle to deal with these emotion concepts. Fear, anger and guilt. No, we'll
> just be sticking with Panksepp, please.

*Curator's walkthrough answering the assessment thread, 2026-10-14 (received 10:30 PDT in the project's errata thread); filed 2026-10-14. Separate excerpts with marked omissions; transcription repairs listed in the handoff.*

Read with the 2026-08-21 construct boundary in [`THE_TRIPLE_INFERENCE.md`](THE_TRIPLE_INFERENCE.md)
§4, the drive constraints row now names the drives themselves, inherited heuristics such as fear
that run from set points, in the 2026-10-16 vocabulary. The curator's mapping pairs the levels of
the evolutionary rebuild of Maslow's
pyramid ([Kenrick et al., 2010](https://doi.org/10.1177/1745691610369469), snippet) with Panksepp's
systems. Physiological needs go with SEEKING, self-protection with FEAR and RAGE, affiliation with
PANIC/GRIEF, status with PLAY, mate acquisition and retention with LUST, and parenting with CARE.
On this reading the systems are lenses rather than terminal values. Evolutionary psychology
describes each emotion as a program that redirects perception, attention, inference, learning, goal
choice and motivational priorities toward one adaptive problem
([Tooby & Cosmides, 2008](https://cep.ucsb.edu/wp-content/uploads/2023/05/emotionIRVLewisCh8.pdf),
read at p. 117), and it treats survival and reproduction as the criteria that built such programs
rather than as goals an organism pursues (Tooby & Cosmides, 1992, snippet). The represented
hierarchy would then top out in several set points, the needs these systems serve, rather than in
one fitness goal, and learned set points (G191 in
[`THE_TRIPLE_INFERENCE.md`](THE_TRIPLE_INFERENCE.md) §4) can sit beside them, which is one way other
goals could fall out.

Three pairings are loose. SEEKING energizes the pursuit of every resource rather than physiological
needs alone (Wright & Panksepp, 2012, snippet). Status through PLAY is the curator's own flag, and a
separate DOMINANCE system has been proposed and examined against the standard affective personality
scales (van der Westhuizen & Solms, 2015, title read). Disease avoidance, one of the measured
fundamental motives ([Neel et al., 2016](https://doi.org/10.1037/pspp0000068), snippet), maps to
disgust, which Panksepp classed among sensory affects rather than emotional systems
([Panksepp, 2007](https://sanlab.psych.ucla.edu/wp-content/uploads/sites/31/2016/03/Panksepp_2007_Perspectives.pdf),
read), a classification since contested (Toronchuk & Ellis, 2007, title read). No published
level-by-level alignment of the two lists was found. Panksepp's vocabulary stays the working
vocabulary for this layer, consistent with G35 in §4, and appraisal or language-level emotion lists
serve only as comparators.

**Drives as heuristic set points, and SEEKING** *(2026-10-14)*:

> If survival and reproduction are what evolution actually selected for, not goals anyone actually
> holds in mind, then the hypothetical top of the hierarchy would be those things, but right beneath
> them would be Panksepp. Emotions are just pre-made solutions to common problems.

> The Panksepp systems are heuristics, but those heuristics seem to be themselves set points. There
> are needs. Clearly, you could have not enough. If you spend a long time not doing LUST things, the
> LUST need grows until it eventually hits some threshold. Same with anger. Hunger, fear, whatever.
> PANIC is a thing. I think that they are heuristic set points that you use as guidelines for,
> again, survival and reproduction outcomes. So I wonder if there's a third goal there. I feel like I
> might be unjustly focusing on survival and reproduction. It's not my field to talk that highly in
> motivation, but are there other possibilities?

> No, SEEKING can't break the model, unless it is somehow different, unless it is somehow a
> different channel in some unique way than the others. Which, to be fair, it does always feel like
> the odd man out, and [it and] PLAY are both a little bit weird in comparison. It implies that
> there's a SEEKING need, like you can't have been seeking enough and need to seek more. Perhaps
> that's what being bored feels like? Maybe being bored is your SEEKING channel needing to do some
> seeking. In which case it's just another need, which is fine. And it has the same properties as
> any other, and eventually it would interact with the explore/exploit loop, for sure, but it's
> again a transition map. Unless there's some neurological reason that it's unique, it has to follow
> the same rules. We're not dealing with abstracts here; we're doing one-to-one.

> The lenses idea, I'm not surprised it shows up everywhere, but practically speaking, what I'm
> talking about is the way your perception alters through the transition map. What they are is the
> first layer of the transition map. [...] Notably, you'll see that disgust, because it is not one
> of those solutions, is allowed to occupy a different space in this model. And of course, the
> mapping runs many to many. We're goddamn humans. Anything that we want to associate, we can
> associate.

*Curator's walkthrough of this handoff's decisions and questions, 2026-10-14 (12:22 PDT), in the project's errata thread; filed 2026-10-14. Separate excerpts with marked omissions; transcription repairs listed in the handoff.*

The drives therefore run from set points whose deviations grow with deprivation, and together they
form the first layer of the transition map, the layer that changes what the maker perceives as
possible. The quotation's heuristics that are themselves set points read, in the 2026-10-16
vocabulary, as drives that run from set points (the reading rule in
[`THE_TRIPLE_INFERENCE.md`](THE_TRIPLE_INFERENCE.md) §1). Solms, Panksepp's collaborator, describes
the same structure,
with affect registering deviation from homeostatic settling points, the type of feeling identifying
the need at issue, and fear, rage, attachment and play among the emotional types
([Solms, 2019](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2018.02714/full),
read). By the curator's own rule SEEKING keeps the same rules unless the brain builds it
differently, and in one respect it does. Panksepp's account makes it general-purpose, a system that
unconditionally promotes exploration and foraging for resources and that other circuits inhibit
([Alcaro & Panksepp, 2011](https://jimhopper.com/pdf/alcaropanksepp2011_seeking.pdf), read), so it
runs from a need of its own and is also the pursuit phase the other drives share. The boredom
reading has support, since
boredom rises when an environment offers little useful information and higher boredom goes with
more exploration ([Geana et al., 2016](https://escholarship.org/uc/item/4rg9267w), abstract read).
PLAY is the other odd one, shut down by danger, as cat odor suppresses play in juvenile rats
([Siviy, 2008](https://cupola.gettysburg.edu/psyfac/31), abstract read). Disgust stays outside the
drives, a sensory affect they can recruit. On a third top goal, evolutionary theory offers
inclusive fitness, which counts the reproduction of kin and folds into reproduction (Hamilton,
1964, snippet), and cultural evolution offers a second replicator whose success can part ways with
genetic fitness, as in the fertility decline of the demographic transition (Colleran, 2016,
snippet).

**Drives run from set points, and people repurpose them** *(2026-10-16)*:

> I think drives are the puzzle pieces that make up the solution sets. Like expertise is values, and
> values is made up of drives. And also concepts. And other concepts, obviously. It's all
> hierarchically nested. But like, just one pre-made concept is the drive. That's it. It fits like
> anything else, is my current guess.

> Like they're both. They are an assessment and a problem space and a common way of dealing with
> that assessment, sort of. Like there's an assessment of safety, and that assessment matters a lot,
> and the common way of dealing with that safety is the fear button. Though as humans you can also
> adjust other pieces in there too and associatively use complex mixes of them instead. That's
> probably the mechanism. A need has a button and we repurposed that button.

*Curator's walkthroughs of the analyst's 16 October theory pass and record, 2026-10-16 (11:56 and 12:57 PDT), in the project's theory and analyst thread; filed 2026-10-16. Separate excerpts; transcription repairs listed in the handoff.*

Drives compose like any other piece, so values and expertise can be built partly from them, and
reuse of the same circuits across many functions is the brain's general pattern
([Anderson, 2010](https://doi.org/10.1017/S0140525X10000853), read). What sets a drive apart is its
default pairing with set points, and in animals the pair comes bundled. Panksepp held that "raw
emotional behaviors and their affects arise from the same subcortical neural dynamics"
([Panksepp, 2011](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0021236), read),
so FEAR's activity is both the assessment and the response, the curator's "they're both". People
unbundle the pair. They learn what to fear, since fear behaviors "are innate predictions; but each
individual has to learn what to fear"
([Solms, 2019](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2018.02714/full),
read), and they press one button for another need. Ethology records the animal precursor in
displacement activities, such as grooming in the middle of a fight, which appear in "motivational
conflict, frustration of consummatory acts and physical thwarting"
([Delius, 1967](https://kops.uni-konstanz.de/server/api/core/bitstreams/20de85bc-ba44-4693-bf33-6473d615f634/content),
read). A need can also revalue a learned piece on the spot. Rats that had learned that a cue
predicted disgustingly salty water treated it as "an attractive and powerful motivational magnet" at
their first ever sodium depletion
([Robinson & Berridge, 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC3580026/), read), value
computed as the learned cue times the current need.

Control theory and physiology add two refinements. A button is itself a controller with its own
reference rather than a canned movement, so the goose's egg-rolling, the textbook fixed action
pattern, reads as "an attempt to restore pressure against the bill"
([Marken, 2014](https://livingcontrolsystems.com/download/DoingResearchOnPurposeMarken2014.pdf),
read), and a pre-made solution is a pre-made controller. And some apparent set points may be
emergent balances among several buttons. Body temperature is held by "independent thermoeffector
loops, each having its own afferent and efferent branches", and "no computation of an integrated
T(b) or its comparison with an obvious or hidden set point of a unified system is necessary"
([Romanovsky, 2007](https://doi.org/10.1152/ajpregu.00668.2006), abstract read). The split between
set point and drive can therefore hold in function while failing in anatomy, which is the pre-mortem
for this account.

**What PLAY is for** *(2026-10-16)*:

> Play solves the solution, or solves the problem, of having error bars that are too wide over
> unfamiliar situations. And so you use play in order to decrease the error bars around those
> solutions. Easy peasy. That reduction in error bars brings people closer, and that explains why
> BDSM works. Isn't that neat?

*Curator's answers to the analyst's 16 October handoff questions, 2026-10-16 (14:17 PDT), in the project's theory and analyst thread; filed 2026-10-16. Contiguous excerpt; transcription repairs listed in the handoff.*

PLAY runs from an epistemic set point, error bars narrow enough over one's own solutions in
unfamiliar situations. Its deviation is error bars that are too wide, and play narrows them. Three
literatures say the same in other words. Play develops flexible responses to unexpected events in
which the animal suddenly loses control, and animals create such events by handicapping themselves
([Špinka, Newberry & Bekoff, 2001](https://doi.org/10.1086/393866), abstract read). Play "is
initiated when an animal is adequately fed, healthy, and free from acute or chronic stress", and
mild stress such as boredom can facilitate it
([Burghardt, 2010](https://www.museumofplay.org/app/uploads/2022/01/2-3-article-comparative-reach-play-and-brain.pdf),
read), so PLAY's deviation drives behavior mainly when the others are small. Active inference gives
the balance a formal shape. Its novelty term, the expected information gain about the model's own
parameters, weighs more when preferences are imprecise or options are equal in extrinsic value, and
it fades as that uncertainty is resolved
([Schwartenbeck et al., 2019](https://doi.org/10.7554/eLife.41703), read), which matches the
prediction below that play declines with competence. A predictive-processing theory holds that play
"deliberately seeks out or creates surprising situations that gravitate toward sweet-spots of
relative complexity with the goal of resolving surprise"
([Andersen, Kiverstein, Miller & Roepstorff, 2023](https://doi.org/10.1037/rev0000369), abstract
read). On the analyst's reading, social play also narrows error bars about other people, since
"reduced play experience over the juvenile period leads to adults with impoverished social skills"
in rats ([Ham et al., 2024](https://opus.uleth.ca/items/9ee9a037-9ad9-43b8-91ab-da64d394edad),
abstract read), which makes play a training ground for reading minds. The curator's closeness claim
has human support. Couples who did novel and arousing activities together reported higher
relationship quality ([Aron et al., 2000](https://doi.org/10.1037/0022-3514.78.2.273), abstract
read), and couples whose consensual sadomasochistic activity went well showed lower cortisol and
greater closeness, with mixed results when it went poorly, among 58 participants
([Sagarin et al., 2009](https://pubmed.ncbi.nlm.nih.gov/18563549/), abstract read). The analyst's
candidate mechanism is that under bounded risk each partner's error bars about the other narrow.

The analyst proposes a further step, that PLAY's reward is compression progress. Interest, progress
in learning, is what play is for; pleasure at better-than-expected ease is what it feels like when
it works; and art is a made playground, an artifact that creates bounded uncertainty and resolves
it. The aesthetic terms are in [`READER_HEURISTICS.md`](READER_HEURISTICS.md) §5. The account
predicts that play declines with competence and stays at its edge, so people playing as much in
fully familiar situations would refute it. Decades of chess are the obvious challenge, and the
account's answer is that each new position is unfamiliar at the level where play happens.

**Goal is not a fourth level.** He declined one. *"That's just not reasonable. It wouldn't be
separable. Three, frankly, barely won't be."* And it is not an alias for attention either *(the
2026-08-30 pass folded out the file's earlier identity prose, "goal = the attention-promoted
region")*:

> Proximal goal is not identical to attention. I think the relationship between proximal goal,
> attention, and expertise is complex and interesting in a way that we have been glossing over.

*2026-08-30 assessment; spoken wording lightly reconstructed.*

A proximal goal is the governing purpose of the artifact or declared episode, selected
under values, drives, context, expertise, and attention. Its effects can be expressed
through every functional level, while focal control may pursue a subordinate goal. Other
motivations may remain as maintained intentions or learned constraints without governing focal
control. Goal is therefore not a fourth address, but neither is it identical to the attention
allocated while pursuing it.

**Expertise is weighted late, and goal reads through it:**

> **Executive function is historically associated with goals** – with organising, with making
> sub-goals. Is the executive function applying the trajectory? Well, of course it is.

> Goals don't just come from the neocortex. That was me overstating an initial thought, which is
> that they may be **weighted at the later levels**, higher brain regions, and maybe even later
> blocks. Even though executive function and learned competence both contribute to goals, **there's
> no single anatomical address** for these things. But you would expect a more accurate weighting
> with respect to observed behaviors, because they've passed through the expertise layer.

> Later blocks are probably going to make expertise-related information **more usable or decodable**
> in some way. There's just a lot more of it in general. And you'd expect more goal-related
> information to be somehow associated with the actual process itself.

> The actual answer is the constraint on the trajectory. It's a constraint on not a learned policy,
> but a trajectory. That's what expertise is, right?

> The active goal is where your attention is focused. And so if you take a moment in the middle of
> the sentence – you might write something that's pretty elegant, and it comes to your attention that
> with a little bit of effort it could be beautifully elegant – all of a sudden your attention is
> focused on maximizing that for a moment because it's been elevated and pulled your attention to
> it. And so sometimes those things can become active goals. For the most part, however, they are
> distortions in the possibility space caused by your expertise.

His strong candidate for what that structure is a record OF *(the 2026-08-30 pass; held as
candidate, canonically narrowed just below rather than adopted as an identity)*:

> Expertise is a record of your previous attentional strategy.

> Expertise is an imperfect record of previous attention given prior context. Consolidation is
> the encoding layer for that record; interference contributes noise.

*2026-08-30/31 walkthroughs; spoken wording lightly reconstructed. The earlier shorthand
remains historical evidence; the second statement narrows its identity claim without removing
the example.*

> The transition model is just expertise. You can already have expertise when you walk up to
> something; that is one of the pieces that changes the rest of the equation.

> All the times you have been in a situation like this, what did you choose to attend to, and what
> decisions did you make while attending to it? That is what expertise compresses.

> If you make those decisions repeatedly, your expertise bends in a different direction. You become
> your choices in a lot of ways.

*2026-09-01 walkthrough; spoken wording lightly reconstructed.*

> Finding the things that are actually interesting about the thing requires the full ability to
> encapsulate the expertise. That is probably why children's drawings are only interesting to their
> parents: all of the interesting things about them are expressions of that child, and the parents
> deeply analyze that.

*2026-09-04 walkthrough; lightly cleaned transcript.*

Domain expertise is proposed to improve the expectations a reader can bring to a maker's
choices. Individual familiarity may provide a different entry route, including recognition
without an initial anomaly. The child's-drawing case therefore keeps a live question about
how expertise in a domain and expertise in a person interact; it is not resolved by calling
all familiarity domain competence. Neither route guarantees reconstruction. The director
walkthrough's familiarity account is canonical in `READER_HEURISTICS.md` §2.

Expertise is the maker's learned transition model, the structure through which all three
functional levels can constrain action; a realized process is one path through it, and neither
is identical to any one depth, to conscious executive control, or to a stored policy. A reader
may arrive with domain expertise before seeing the artifact, which changes the rest of the
equation without recovering the episode's path. The curator's live FORMATION hypothesis is that
expertise is a lossy, consolidation-transformed record of prior attention and choice under
prior context, not an intact historical log: practice, feedback, and instruction shape what is
attended and repeated; constraints, tools, opportunity, and embodiment define the context in
which that attention occurred; consolidation is encoding and compression, and interference and
forgetting are error. Transfer and unequal learning change which contexts and repetitions bear
on the present case; they do not require a separate object beside expertise. Repeated choices
reshape the later transition model, which is the sense in which a maker becomes their choices.
Goal selection and attention allocation remain distinct operations: the same attended material
can produce different expertise, and the same expertise can later direct attention away from
the current goal; a background concern can deform the reachable trajectories without becoming
the focal control target. When it receives attention it may become an active subordinate
goal; whether it also changes the artifact's governing purpose is a separate question.
Automaticity can make lower levels of control cheap enough for attention to operate elsewhere. The
formation hypothesis is circular unless attention is measured independently of its later
effect on expertise. Calling expertise "compiled decision structure" (the 2026-08-21 pass)
describes its formation history, not intact storage of past decisions. The functional object
remains the trajectory constraint.

> Expertise does help you establish subgoals faster, obviously.

*Curator’s latest editing and appreciation walkthrough in this analysis thread; source date not separately supplied; handoff prepared 2026-09-12; applied to theory 2026-09-13. Wording preserved.*

Expertise can shape which subordinate problems occur to the maker, as well as which
actions seem available to solve them. A practiced subgoal may fit the present purpose,
carry over from an earlier purpose, or need deliberate reconstruction and redirection.
This elaborates the existing transition-model and attention account; it adds no
cognitive layer.

Expertise can be expressed at mechanics, technique, and purpose levels. Media literacy is one
high-level entry competence, not the definition of expertise. The transition map spans the
hierarchy: brush control can make metaphorical control reachable, and conceptual expertise can
redirect lower-level execution. Which portion is visible depends on the task, tools, medium, and
reader. In humans goal direction draws on all three levels. *"I would say middle and late are
where you get most of it. **In AI I genuinely have no idea.**"*

**The scaffold has a known gap, the missing positive channel.** The eight concepts read are
Panksepp's seven plus `none_recoverable`, with no happiness and no positive valence as such:

> Happiness is often modelled as one of two things: either **positive valence of those need
> networks**, or as **a conjoined channel that all seven of them have to not be inhibiting** in order
> for happiness to flow.

Both are candidate modelings rather than a claimed dichotomy. What positive affect actually is
there would come out of the data, not out of an initial musing on one specific channel; the
suppression experiment below separates these two without excluding others.

**The candidate affective contribution is active and state-dependent, not an inventory that must
all be present at once.** At a given moment one or a small changing mixture of conserved
motivational or action-tendency constraints may alter salience, feasible trajectories, and
tradeoffs during reconstruction. The weights, mixtures, and even the right functional basis are
open. Decoding a label does not show that the constraint participated in the computation, which
is why causal intervention during inference is required. Conversely, a lack of recoverable
emotional language does not identify absent affect, low attention, low care, or low total neural
activity; expression, internal state, and computational use are separate variables.

Human goals can genuinely drift while attention relocates, but neither movement entails the
other, and surface movement is not sufficient evidence of goal drift. The same persistent
concern can appear and disappear as opportunity and expertise change its local expression. The
curator's live control candidate is one foreground goal with rapid switching; maintained
intentions and compiled habit can still alter behavior while another goal is focal, and
concurrent control remains a rival. Serial switching is therefore a candidate description of
focal control, not a frozen mechanism.

**Attention trains the autocomplete, and habits grow** *(2026-10-17)*:

> Effectively, what we're trying to do here is capture System 2. Okay, we can speak that language;
> I'm cool with that. And what you have attention over is System 2, and System 2 creates System 1
> over time.

> I'll accept the word fluent. I think it's reasonable to have, but I do think fluent just means
> compressing the fastest. I mean, it's already compressed, but you're running the same algorithm.
> It's expertise. It's pre-compressed. It's the autocomplete.

> Chess experts [...] are leaving their eye movement on autocomplete while they attend to their own
> internal thoughts. They are thinking about the move that they are considering, and they aren't
> even really attending to their visual stimuli. So their visual stimuli, on autocomplete, simply
> move toward the most rapidly compressing information, the thing that's familiar, their fluency.

> The habit problem I hadn't really properly considered as terrible as it was, but you would get, oh
> my god, ghosts of repetitions, little minor solutions that you would be able to apply in bigger
> and bigger circumstances that would then be misapplied. It would kind of just grow. You would grow
> habits, and your job, in part, as the attention, is to squash those habits before they become
> problematic.

*Curator's answers to the analyst's 17 October second-round questions and scorecard, 2026-10-17 (10:15 PDT), in the project's theory and analyst thread; filed 2026-10-17. Separate excerpts with a marked omission; transcription repairs listed in the handoff.*

The research vocabulary he accepts has moved on. Its authors now say Type 1 and Type 2 processing
rather than System 1 and System 2, because systems suggest, falsely, two processes located in two
specific places; Type 2 is hypothetical thinking that loads working memory, and Type 1 includes both
innate modules and "experiential associations that have been learned to the point of automaticity"
([Evans & Stanovich, 2013](https://doi.org/10.1177/1745691612460685), read). The curator's claim
that deliberate processing builds automatic processing is one of Type 1's routes, with two classic
mechanisms, past solutions stored as instances and retrieved in one step in place of the algorithm
that first produced them (Logan, 1988, snippet), and slow declarative rules compiled into fast
productions (Anderson, 1982, snippet). It is not the only route, since innate modules and implicit
learning also make Type 1 processes, and the two-type split itself is disputed
([Melnikoff & Bargh, 2018](https://doi.org/10.1016/j.tics.2018.02.001), read). Fluency as
pre-compressed processing fits instance theory, where a familiar input retrieves an answer instead
of computing it, and habits resurface when people must respond under time pressure
([Hardwick et al., 2019](https://doi.org/10.1038/s41562-019-0725-0), abstract read).

The growth of habits has its closest experimental match in strong-but-wrong errors. A capture error
is a frequent, well-learned sequence taking over an intended one that shares its opening (Norman,
1981, snippet), and in sequence learning more training produced more errors on new sequences that
resembled the trained ones, errors made at normal speed that "appeared to be undetected"
([Woltz et al., 2000](https://doi.org/10.1037/0278-7393.26.3.601), read). The literature does not
yet support two parts of the claim. No study was found in which habits spread to larger and larger
circumstances, and habits are mostly right, "the efficient, default mode of response" bound to the
contexts that built them
([Wood & Rünger, 2016](https://doi.org/10.1146/annurev-psych-122414-033417), read), so
misapplication is the exception the account must explain, by similarity to the trained context. The
chess reading needs one correction. In the study it answers, experts who said they were looking for
a better move kept their eyes on features of the solution they already knew and did not find the
better one ([Bilalić, McLeod & Gobet, 2008](https://doi.org/10.1016/j.cognition.2008.05.005), read),
so the familiar solution held their search as well as their gaze, and attention running internally
did not escape it. Attention as the corrector that squashes misfiring habits is the policy-precision
reading in [`READER_HEURISTICS.md`](READER_HEURISTICS.md) §4.

**Trauma is one-shot expertise** *(2026-10-17)*:

> I do think that there might be an element to this that I'm missing, something like, the expertise
> decisions influence the spread of the current decisions you're looking at. It kind of leaks in,
> and I don't know if it always leaks in through unexamined subordinate decisions, or whether people
> sneak in fearful reasoning because they have been a coward in their past. [...] I think attention
> might be corrupted by expertise slightly too, maybe? That's a wall that I have to acknowledge is
> one that I am assuming, and I'm doing so unjustly.

*Curator's walkthrough of the analyst's 17 October theory pass, 2026-10-17 (06:21 PDT), in the project's theory and analyst thread; filed 2026-10-17. Contiguous excerpt with a marked omission; transcription repairs listed in the handoff.*

> I think the fearful reasoning is a big part of it. I think that's how it infects your current
> reasoning. [...] I think it's unintended expertise. [...] Trauma would be unintended expertise,
> which is what this is too. [...] But of course it also changes what you can see as an option at
> all, because it is expertise as well. Expertise would distort both directions. It adds, but it
> also removes possibilities from the landscape. And if your expertise is one of fear, then that is
> the way that the possibilities are removed from the landscape, because it applies itself
> accidentally.

*Curator's answers to the analyst's 17 October discussion questions, 2026-10-17 (07:52 PDT), in the project's theory and analyst thread; filed 2026-10-17. Separate excerpts with marked omissions; transcription repairs listed in the handoff.*

> You can have sudden expertise that appears through trauma. That's clearly a thing. So let's say
> she had a sudden trauma, and now this expertise is pattern-matching onto things that it shouldn't
> be pattern-matched onto, and she can't even see that her characters could fight back in this
> scenario [...]. Other writers in the same spot would not have that same problem. They would be
> more likely to see that option, because their lens isn't clouded by this expertise mapping that
> was flashed into position through one-shot learning in trauma. [...] She could even be actively
> trying to push out past that. [...] It's like making a chip in the wall of a cave that slowly
> erodes that cave around you a little bit further every time. But that cave-wall erosion is decided
> by expertise. [...] All the automatic decisions would kind of work against you a little bit, and
> you'd have to fight against yourself to an extent, as they would auto-fit scenarios that are
> slightly incorrect but fit well enough to make sense for the inference at large. Your autocomplete
> is broken.

> Expertise would sharpen discrimination through attending to more and more precise, small portions
> of what it is you're processing. But fear blurs it, because it's a one-shot. It is an incredibly
> highly weighted one-shot experience that then becomes applied to all kinds of stuff. The very
> process would be blurry by definition. It's intended to quickly and rapidly learn a new thing and
> apply it to new scenarios, because it is important.

*Curator's answers to the analyst's 17 October second-round questions and scorecard, 2026-10-17 (10:15 PDT), in the project's theory and analyst thread; filed 2026-10-17. Separate excerpts with marked omissions; transcription repairs listed in the handoff.*

The claim joins two literatures. Fear learning is the clearest case of learning from one highly
weighted experience, and stronger threats widen the generalization gradient, the range of stimuli
that come to evoke the response, without changing the initial learning
([Dunsmoor et al., 2017](https://doi.org/10.1037/bne0000186), read). Expertise runs the other way,
by differentiation, through which "stimuli that were once indistinguishable become psychologically
separated" ([Goldstone, 1998](https://doi.org/10.1146/annurev.psych.49.1.585), read). The half that
removes options has a computational home. In planning tasks people prune decision trees at branches
that begin with a large loss, a reflexive Pavlovian response that shapes goal-directed choice even
when the pruned branch held the better route
([Huys et al., 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3297555/), snippet), which is fear
removing possibilities from the landscape.

Four findings narrow the claim. Dunsmoor and colleagues varied the threat's intensity, not the
number of exposures, and the curator's account joins the two. One-trial fears are selective, a
"nonarbitrary and limited set of objects"
([Seligman, 1971, republished 2016](https://doi.org/10.1016/j.beth.2016.08.006), read), and aversive
learning sharpened the discrimination of odors in one study
([Li et al., 2008](https://doi.org/10.1126/science.1152837), read) while blunting discrimination in
another ([Resnik et al., 2011](https://doi.org/10.1038/nn.2802), read). And broad generalization
from one example is what any Bayesian learner does before more examples tighten it
([Tenenbaum & Griffiths, 2001](https://doi.org/10.1017/S0140525X01000061), abstract read), so
breadth after one shot is not by itself a mark of fear. Trauma in its clinical sense has criteria
this file does not test; the claim filed here is about one-shot aversive learning acting as
expertise. Its reader-side consequence, that options pruned this way show as a branch never drawn
across a maker's work while other makers in the same place draw it, is the pervasiveness test in
[`READER_HEURISTICS.md`](READER_HEURISTICS.md) §6.

**Reusable pieces and the needs they serve** *(positions of 2026-10-21 and 2026-10-25; filed from a condensed source)*.

The following is an analyst paraphrase of the curator's positions in the [Week 3 packet](../design/stage-15/week3/PACKET.md), Appendices A, B and C, not a verbatim quotation. His current picture is probably less a fixed pyramid than reusable series of actions with inputs, outputs and expected outcomes. An inherited drive or a dearly held learned structure can supply such a piece. Identifying which outcomes a piece serves matters more than assigning it one anatomical location. The inherited examples and the learned examples, including natalism, republicanism and honor, remain distinct sources of structure; their nesting does not make every structure a drive.

He proposes beginning with each system's need, the bad state it addresses, then reading its use under a stimulus and situation, including habits. Candidate motivations contribute according to how relevant they are to the observed action. A channel's transformations may constrain the kind of outcome being sought even without experimentally designed variation. Anger, including irritation, presupposes a stymied want on this account. FEAR and RAGE amplify or suppress other wants; they can operate automatically and partly without awareness. The proposed individual signal is a person's context-conditioned distribution of these uses, against the population, rather than an unqualified count of channel words.

PLAY is proposed to address broad uncertainty when the environment is safe, with FEAR blocking it. CARE is called the opposite of play in the supplied account: taking responsibility folds others into one's own decision tree, while discovering a good solution can produce a wish to share it, gain appreciation or respect, and learn from being copied that it works. These are the curator's proposed connections, not established functions of a single circuit. SEEKING must differ from RAGE; his tentative description is a scalar pointing toward a want. This supplements rather than establishes the earlier boredom conjecture.

LUST is retained as a distinct evolutionary system, perhaps deeper than the others. PANIC/GRIEF's name may mislead and its function is explicitly unresolved. Neither is to be absorbed into a simple copying account of the other channels. The proposed phylogenetic clue is provisional: only LUST and perhaps PANIC/GRIEF and CARE looked datable to him. The channels are held to be largely inherited and partly learned. Their triggers and confusing nuances are the object of explanation, not settled labels. The top of the chain may be persistence, with people as imperfect optimizers, but he explicitly finds that top hazy. Confidence: untested, logic only.

**Channels are pre-solved functions, run forward and backward** *(2026-11-01, 2026-11-03 and 2026-11-04)*:

> We have to define exactly what that process, or what that structure in the brain is, this forward
> and backward process. By which I mean, like, we can use FEAR both to reverse engineer someone's
> painting, or to forward engineer our own survival. Not survival, like persistence, but it becomes
> kind of its own end.

> I'm not sure what to make of that, feeling-like signals at logged blocks. [...] But it sure does
> feel like feeling-like signals would just be expertise again. Right? Isn't that what we're
> treating feelings as?

*Curator's walkthrough of the analyst's 30 October questions, 2026-11-01 (13:38 PST), in the project's theory and analyst thread; filed 2026-11-06. Separate excerpts with a marked omission; transcription repairs listed in the handoff.*

> In particular, they are all solutions. They are all chains in the inference that come pre-solved
> to solve some of the most useful questions, or most pertinent questions, that living things tend
> to interact with.

> I'm also kind of curious as to whether anyone else sees them like this, as pre-solved chunks of an
> inference. Run it forward to figure out what to do. Run it backward to understand someone else.

*Curator's turn 2 in the project's separate theory discussion thread, 2026-11-03 (sent 07:32 PST); filed 2026-11-06. Separate excerpts; transcription repairs listed in the handoff.*

> The trigger is the state that not only tends to invite the user to apply FEAR or anger or
> whatever, but it also just attracts those solutions on its own, simply due to the shape of the
> problem. There's certain situations that trigger FEAR and anger, and you could manually try to
> interact with that triggering, but that's distinct from the function that those things serve. The
> trigger is the shape of the problem; the function is the way they tend to transform it. Those are
> two separate things. We're treating these as functions with triggers that sometimes fire on their
> own, especially when the user isn't paying attention properly.

*Curator's turn 9 in the project's separate theory discussion thread, 2026-11-04 (sent 06:15 PST); filed 2026-11-06. Contiguous excerpt; transcription repairs listed in the handoff.*

> To be clear, the everyday words, I actually kind of want a full scale. Like, anxiety is the word
> we use. Like, there is a lowercase for fear. So, god damn it. Annoyingly, the lowercase words can
> mean two things. The lowercase words can either refer to the higher-level mixes that tend to
> include those, like fear. A lowercase fear is just a neocortical fear; that's fine. But in this
> area, the channel "everyday words", I specifically want a kind of scaled list. You go from, like,
> worry, anxiety, fear, terror, for example, to kind of indicate the strength of the application of
> that set of rules, I think. They can be applied in variable senses, and I think that's a key note.
> The variable way of applying them is perhaps different from the kind of control you get from
> neocortex, which binds them associatively. And so, in a very real way, there's an all-capitals
> ANXIETY, all-capitals WORRY, and all-capitals TERROR, for example, is my guess.

> I think that it actually makes sense that you would have triggers and brakes for all of these
> channels.

*Curator's turn 14 in the project's separate theory discussion thread, 2026-11-04 (sent 17:38 PST); filed 2026-11-06. Separate excerpts; transcription repairs listed in the handoff.*

The theory thread's trial table of 4 November follows. The analyst drafted it after the curator's
last turn there, at his request ("let's try making trigger slopes. See how that looks. Try it out").
His only later remark on a channel table, "a first-pass weak suggestion" that is "not ridiculous"
(his 6 November message, in [`THE_TRIPLE_INFERENCE.md`](THE_TRIPLE_INFERENCE.md) §4), may mean this
table or the thread's earlier "Channels, running" table. It is a trial, not confirmed by him, and
the cells marked thin are the analyst's weakest.

| Channel | Trigger, as a slope | Function | Brake | Strength, weak to strong | Off, or slope reversed |
|---|---|---|---|---|---|
| FEAR | Safety forecast dropping fast; looming | Moves me: still, then away | Distance, safety cues, someone of mine close | uneasy, worried, anxious, scared, terrified | calm; relief |
| RAGE | Reach dropping while I still expect it (the analyst's, thin check): restraint, contingency loss, something taken, expected yield not coming, pain | Moves the world | Reach back; reach gone (turns to sad); stronger opponent | annoyed, frustrated, mad, angry, furious, rage | patient; triumph, grateful |
| SEEKING | Always on. Any stimulus gets a fast burst, then better than forecast raises it | Turns anything into a get: how hard, stay or leave, take apart | Worse than forecast, threat, bitter, full, goal met | interested, curious, eager, enthusiastic, excited | listless is off; bored is on with no target; disappointed is reversed |
| PANIC/GRIEF | A person's share of my forecasts falling faster than expected, scaled by routing (the analyst's, thin check) | Regains the link: blind request for care, search for someone to appreciate | Touch, presence, opioid release | sad, lonely, grief, anguish, heartbroken | belonging; moved, reunited |
| CARE | Someone of mine dropping; also a level (helpless shape) | Spends my security raising theirs; teaches | Low security, FEAR, effort, not mine, rich elsewhere | tender, fond, protective, devoted, love | indifferent, cold |
| PLAY | Mostly not a slope: flat, near even, safe, time since last | Loosens rules, lowers consequences, tightens | FEAR, hunger, steep slopes, real tears, need to be serious | amused, silly, giddy, playful, hilarious, hysterical | serious, solemn |
| LUST | Mixed: rise on ladder, someone new, their rising interest; hormones as gain | Adds someone, closes distance, turns disgust down | DISGUST if first, FEAR, just finished | desire, passionate, lust, aroused | turned off, spent |
| DISGUST, on trial | Something not mine about to get in; socially, someone far beneath me closing | Shuts intake, pulls away, stops me running their model | Mine, LUST sometimes | dislike, yucky, disgusted, gross, loathe | appetite, savor; trust on Plutchik's wheel |

The thread's own note on the scales is that the word scales roughly follow the arousal ratings of
Warriner et al. (2013, snippet, cited through the note), and that FEAR's top words tie on arousal
and split on felt control.

For the curator each Panksepp system is a pre-solved function, triggered by a problem's shape, run
forward to act and backward to read another, at graded strength along an everyday word scale. One
internal model run forward to predict and backward to infer intention has prior art
([Wolpert et al., 2003](https://doi.org/10.1098/rstb.2002.1238), read;
[Kilner et al., 2007](https://doi.org/10.1007/s10339-007-0170-2), read). His line that feeling-like
signals would just be expertise again fits, on the analyst's reading, evolved expertise with live
inputs, since a need can revalue a learned cue on the spot (Robinson & Berridge, 2013, read, cited
above). **Stress test.** Tests of a shared circuit for pain are mixed, a whole-brain test finding
one's own and another's pain dissociable, nearly orthogonal
([Krishnan et al., 2016](https://doi.org/10.7554/eLife.15166), read), and an earlier local test
finding shared patterns in anterior insula, where one's own pain also matched painless negative
stimuli, so the shared code may be for aversive events generally
([Corradi-Dell'Acqua et al., 2011](https://doi.org/10.1523/JNEUROSCI.2686-11.2011), abstract read);
no comparable test for FEAR was found. **Stress test.** Emotion categories meet along smooth
gradients, anxiety to fear to horror (Cowen & Keltner, 2017, abstract read), and an early sort of
emotion words split worry and anxiety from terror (Shaver et al., 1987, snippet), so the low end of
the FEAR scale may name a distant threat rather than a weaker dose.

**Triggers are slopes, measured against the balance of needs** *(2026-11-03, 2026-11-04 and 2026-11-06)*:

> Yeah, stress being defined as uncertainty is pretty reasonable. That's a nice unification. Stress
> being [what's] left when nothing reduces, that makes sense. That is what's left when nothing
> reduces. That's fair.

*Curator's turn 6 in the project's separate theory discussion thread, 2026-11-03 (sent 18:10 PST); filed 2026-11-06. Contiguous excerpt; transcription repairs listed in the handoff.*

> I already have the idea of a set point over time, with vectors adjusting a value back towards a
> preferred center line.

> Like, a stupid fish can't compute relative uncertainty. It just reads "I won." [...] Like, the
> trigger would be, in humans, sufficiently certain futures. Like, the futures you live are real in
> a tiny sense. Like, if you are imagining a future where you will be afraid, then you are a little
> bit afraid right now. And so by being near someone who is capable of doing something, and capable
> and even likely to do something to hurt you, then all of a sudden you will start to be a little
> bit afraid right now, because you model that in your perspective. But it's not like you're
> responding to the uncertainty. You're responding to the stimulus, and the uncertainty is
> attenuating that.

*Curator's turn 9 in the project's separate theory discussion thread, 2026-11-04 (sent 06:15 PST); filed 2026-11-06. Separate excerpts with a marked omission; transcription repairs listed in the handoff.*

> But it seems like the channels are ways to move around the space, whereas the space is the set
> points itself. No, this [grid] isn't set points; this is like social transition mapping.

> No, I think you're right. I think it is slopes, not levels. But the triggers for some of these
> things are slopes along the set points, specifically, that you have. Is it set points? Or at least
> slopes along the social ladder.

> I still think my graph, for a central line with vectors, that is, there's like a preferred space
> for that central line to be in. There's like a heated area, and as it goes too far up,
> occasionally a vector will come and push it back down, and as it goes too far low, occasionally a
> vector will come and push it back up. We just have to name what those things are. We found some of
> them already.

*Curator's turn 14 in the project's separate theory discussion thread, 2026-11-04 (sent 17:38 PST); filed 2026-11-06. Separate excerpts; transcription repairs listed in the handoff.*

> I don't know that's necessarily true for C3 on mood. So "the mood keeps falling when nothing
> changes" would kind of be an expected effect, because if nothing is changing for a while, then
> effectively you are more and more looking at your simulation, and that effectively means that more
> and more you are returning to baseline, with the added note that any of your needs that are time
> sensitive, such as, like, if you're low on belongingness, it gets worse. In fact, I would actually
> back that up and say all of the needs that you currently have unmet will slowly drift further away
> from acceptability, and mood decreasing would be normal from that. Like, if you aren't getting
> your belongingness needs met, then just over time you'd expect a slow decrease in mood. Yeah,
> there's a bunch of explanations for that. All of them are fine. Like, all of them are probably
> true at the same time.

> "What is velocity measured against?" I mean, it can't just be social. Is it just, like, other
> needs? Because at a certain point we have to balance the needs against each other. And so it kind
> of seems like it might be the strength of one need balanced against the strength of all the other
> needs, maybe. And the kind of weighing on that, that's one of the things that Solms has suggested
> is consciousness, for choosing how to weigh one versus the other. And he suggests that's where
> consciousness lies, which honestly would just be an effective way for us to control when anger and
> FEAR fire. It's quite reasonable, I think, as an entry point. We're talking about, you control
> attention; that's what you're controlling attention on.

*Curator's message answering the analyst's 6 November readiness questions and evidence, 2026-11-06 (07:22 PST), in the project's theory and analyst thread; filed 2026-11-06. Separate excerpts; transcription repairs listed in the handoff.*

Feeling as velocity is prior art
([Carver & Scheier, 1990](https://doi.org/10.1037/0033-295X.97.1.19), snippet;
[Joffily & Coricelli, 2013](https://doi.org/10.1371/journal.pcbi.1003094), abstract read). The
curator's speed reference, the balance of all needs, fits homeostatic reinforcement learning, where
"drive", not a Panksepp system, is the internal state's distance from its set points and its claimed
inhibition between drives went unsimulated
([Keramati & Gutkin, 2014](https://doi.org/10.7554/eLife.04811), read). Solms backs his paraphrase,
the felt need depending on "needs in relation to other needs, and needs in relation to
opportunities"
([Solms, 2019](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2018.02714/full),
read). Hunger gates rival drives in mice
([Burnett et al., 2016](https://doi.org/10.1016/j.neuron.2016.08.032), abstract read;
[2019](https://doi.org/10.7554/eLife.44527), read) and mutes ongoing but not acute pain
([Alhadeff et al., 2018](https://doi.org/10.1016/j.cell.2018.02.057), abstract read). **Stress
test.** Solms has precision, the confidence weight a signal gets, pick one need among categorically
separate needs; Cabanac puts all needs on one scale of pleasure
([Cabanac, 1992](https://stafforini.com/works/cabanac-1992-pleasure-common-currency/), abstract
read), and Morsella puts consciousness at conflicts between response systems
([Morsella, 2005](https://doi.org/10.1037/0033-295X.112.4.1000), read). **Real objection.** Of his
mood-drift explanations the analyst files unmet needs as testable, yet at rest those at higher
depression risk drifted less ([Jangraw et al., 2023](https://doi.org/10.1038/s41562-023-01519-7),
read), a tiny effect, reportedly replicated and robust to floor effects (Supplementary Notes,
snippet). Isolation lowered energy like fasting in the lab, but in daily life, correlationally, only
for the highly sociable and those living alone
([Stijovic et al., 2023](https://orca.cardiff.ac.uk/168251/1/stijovic-et-al-2023-homeostatic-regulation-of-energetic-arousal-during-acute-social-isolation-evidence-from-the-lab-and.pdf),
read).

**Set points, power, status and respect** *(2026-11-03, 2026-11-04 and 2026-11-06)*:

> Margin from dissolution isn't a set point. We optimally want to be as far away from dissolution as
> possible. So I guess our set point is as far away as we can get. And if something moves us away
> suddenly, then we can try to use anger to counteract that quickly.

> Set points are too variable. I think we need fewer set points and more ways to interact with them
> [...]. Doesn't Panksepp, or Solms at least, treat hunger as an emotion? As one of these set-point
> things? Satiety as one of their set points? I should probably use their set points for sure.

*Curator's turn 6 in the project's separate theory discussion thread, 2026-11-03 (sent 18:10 PST); filed 2026-11-06. Separate excerpts with a marked omission; transcription repairs listed in the handoff.*

> Power is three things. [...] In this case, power is just accurate expertise. And what you've got
> is the actual results of your expertise predictions. You've got your predictive assumptions and
> your trajectory mapping about what's possible. And then also other people's prediction of your
> ability to do those exact same things.

*Curator's turn 9 in the project's separate theory discussion thread, 2026-11-04 (sent 06:15 PST); filed 2026-11-06. Contiguous excerpt with a marked omission; an intensifier removed and transcription repairs listed in the handoff.*

> Speaking of number three, that study just still doesn't speak against it. All you're doing is
> increasing the likelihood of reward, which is still just fine. Like, certainty is likelihood.
> Yeah, I guess that study is reasonable. For number three, certainty does keep some small pull of
> its own. Though I guess that's honestly more just a want to predict your future environment. I'm
> not sure that that's a good example, since it's really just epistemic foraging, which is outside
> the realm of triggers. Or rather, it's the decoding portion.

> I think it's cleaner to say that respect counts as status plus kindness, which is kind of defined
> here as a willingness to apply the CARE network to the reader, actually.

> So what we're talking about is things like security. We're talking about safety and security, I
> think. That's off the cuff, what seems like it fits for me, but I'm down for other set-point
> names. Things more well informed by the research, for sure, would be nice. Belonging is a good set
> point. Good. I don't think standing is a set point. I think standing is probably closer to being a
> form of power, which by definition means that it doesn't sate, because you can set this metric as
> an identity and then just chase it endlessly. [...] Frankly, I don't really see a big difference
> between standing and power in this context, but no. No. The two of them do seem like they might
> interact. [...] Still, there's something weird here. It's not quite a set point as we've defined
> it yet.

> I mean, effort times power is what gets the effect. Let's be clear here. A rich person could
> casually toss aside a million dollars and have an incredible effect upon whatever it is they're
> trying to affect, easily, whereas a poor person can try exclusively for years, and spend a great
> deal more effort, and barely get the same effect.

> In fact, I would even suggest that your preferred set point for those in your care increases,
> perhaps. As you get better standing outcomes, predictions, and resources, you want to ensure those
> in your care stay within range.

> It makes sense that respect isn't domain specific, or that respect would have to be domain
> specific, obviously. It's fitness, given the environment, that creates respect. Or status, rather.
> Respect you get from the addition of kindness. Keeping it all precise is tricky.

*Curator's turn 14 in the project's separate theory discussion thread, 2026-11-04 (sent 17:38 PST); filed 2026-11-06. Separate excerpts with marked omissions; transcription repairs listed in the handoff.*

> The status not fading the way income does is interesting. Something to do with local environment
> [...]. This is tricky. I'd need to know more about what status and income are defined as in that
> circumstance, and also things like, did income result in changing your peer group? Did status?
> There's a bunch of confounds that actually kind of would need to add texture to that one, for the
> second half of C3.

> I mean, so far this evidence isn't really against me. The status thing is notable, and I think
> status is where my theory is weakest currently. But I also think that particular study might have
> more nuance to it than you're giving it credit for.

*Curator's message answering the analyst's 6 November readiness questions and evidence, 2026-11-06 (07:22 PST), in the project's theory and analyst thread; filed 2026-11-06. Separate excerpts with a marked omission; transcription repairs listed in the handoff.*

The curator wants fewer set points, physiological needs, security, belonging and those in one's
care, and keeps certainty, power and standing off the list. He reads the analyst's pull toward
certainty as epistemic foraging, power as accurate expertise, real, felt and credited, and respect
as status, fitness in an environment, plus kindness. His words leave open whether learned ends can
still become set points (G191 in [`THE_TRIPLE_INFERENCE.md`](THE_TRIPLE_INFERENCE.md) §4). Large
datasets find feelings tracking close kin of two excluded variables, respect
([Tay & Diener, 2011](https://doi.org/10.1037/a0023779), read) and felt control
([Killingsworth, 2021](https://doi.org/10.1073/pnas.2016976118), read). On what he calls his weakest
point, the contrast offered is weak on both sides. Status there was occupational prestige and income
the household's; "no adaptation to status" failed to reject adaptation as large as income's
([Di Tella et al., 2010](https://www.nber.org/papers/w13159), read); income adaptation vanishes in a
longer panel controlling household size
([Kaiser, 2020](https://mpra.ub.uni-muenchen.de/89867/1/MPRA_paper_89867.pdf), read); and local
standing predicted well-being where family income did not
([Anderson et al., 2012](https://escholarship.org/content/qt2x39c3kp/qt2x39c3kp.pdf), read). **Real
objection.** People allocate status mainly for benefit to others
([Durkee et al., 2020](https://doi.org/10.1073/pnas.2006148117), read), so status plus kindness may
count kindness twice. **Stress test.** Ability and motivation mostly add in job performance, their
product adding about 9 percent of explained variance by a contested method
([Van Iddekinge et al., 2018](https://doi.org/10.1177/0149206317702220), read).

**What each channel is for, and whom it is for** *(2026-11-03, 2026-11-04 and 2026-11-06)*:

> LUST allows you to introduce more, to try to copy more things out in the world, whereas CARE
> ensures that it reduces the uncertainty of existing copies. And PLAY allows you to decrease
> uncertainty of yourself, ideally using your own copies. [...] So it's about managing uncertainty
> in your environment with respect to the evolutionary lens that treats other people as you, but
> only with respect to their individual channels.

> This idea that RAGE fires when there's too little weight on your welfare, I feel like that's just
> an application of anger. Like, anger, what you actually want is some kind of future state with
> others that have a certain amount of weight on their welfare, maybe. And the anger is literally
> just firing in those cases. Like, you want to be surrounded, like, you expect people who care
> about you to care about you. And you expect people who are neutral to you to be neutral to you.
> And you can be angry when they do less than that. That's an unfalsifiable definition for this. I
> don't like that.

*Curator's turn 4 in the project's separate theory discussion thread, 2026-11-03 (sent 16:35 PST); filed 2026-11-06. Separate excerpts with a marked omission; transcription repairs listed in the handoff.*

> It's something about your copies. It's specifically, CARE is reacting to other copies of the CARE
> network, specifically, that are themselves being activated. Anger fires when CARE is being fired,
> but there's nothing on the other end. CARE is not being fired across.

*Curator's turn 6 in the project's separate theory discussion thread, 2026-11-03 (sent 18:10 PST); filed 2026-11-06. Contiguous excerpt; transcription repairs listed in the handoff.*

> I think we might want to actually subdivide these words. A copy is a gene sharer. Anything
> carrying your pieces is a carrier. And someone running the same channel is an active carrier, I
> guess. I do think that the CARE network relies on it being used somewhat reactively, like both of
> you use it on each other, or else anger comes in and fires because [of] the willingness to trade,
> [the] welfare trade-off thing.

*Curator's turn 9 in the project's separate theory discussion thread, 2026-11-04 (sent 06:15 PST); filed 2026-11-06. Contiguous excerpt; transcription repairs listed in the handoff.*

> The thing you're missing with PANIC/GRIEF is its function. Its function is to try to regain lost
> connections. Like, it forces people to gather near you to help you, or at least it tries to. [...]
> By definition, your model of the world is weaker, because your predictive outcomes all relied upon
> the presence of someone else, and now that that presence is gone, you are by definition uncertain.
> And so you are looking for someone to latch on to, to kind of help you and show you the way during
> this confusing time, so to speak.

> It's a possibility. It's kind of a blind request for care, is kind of what PANIC/GRIEF seems to
> be. And it's, like, threat aware too, something I didn't realize.

*Curator's turn 11 in the project's separate theory discussion thread, 2026-11-04 (sent 12:06 PST); filed 2026-11-06. Separate excerpts with a marked omission; transcription repairs listed in the handoff.*

> I want to note, by the way, that carrying my pieces doesn't necessarily mean family. It also just
> literally means in-group. Like, do you have the same neural structures that I have?

> Interesting. RAGE wants something to stop, and SEEKING wants something to get. That's important.

> So yearning is SEEKING. That makes sense.

> Yeah, predation is just SEEKING, obviously. We've figured that out. That's fine. Instrumentalizing
> other beings into objects is what it does. It wants to disassemble things and pick them apart, in
> a very real way.

> I still want one function for PANIC/GRIEF.

*Curator's turn 14 in the project's separate theory discussion thread, 2026-11-04 (sent 17:38 PST); filed 2026-11-06. Separate excerpts; transcription repairs listed in the handoff.*

> Anger triggers as soon as you start hurting my copies. And that's kind of gently applied over
> everything. Like, to an extent, any human is some percentage a copy of you, but the more similar
> they are, the more anger would trigger, because you are hurting my goal of CARE copying.

> I mean, I'm aware of that study. I don't understand why it's evidence against me. All you're
> saying is that it's just a thing that I thought I couldn't, off the cuff, figure out a way to
> falsify. Someone did, and there we go. That's like strong evidence for me, but not strong evidence
> for my off-the-cuff experimental design chops.

*Curator's message answering the analyst's 6 November readiness questions and evidence, 2026-11-06 (07:22 PST), in the project's theory and analyst thread; filed 2026-11-06. Separate excerpts; transcription repairs listed in the handoff.*

For the curator the welfare-weight account, anger firing when another puts too little weight on
one's welfare, applies anger rather than rivalling RAGE wanting something to stop, and his own words
tie anger to CARE meeting nothing on the other end. So its test bears for him: people judged that
anger rises when the offender gains less from the harm, across 23 experiments in six cultures
([Sell et al., 2017](https://doi.org/10.1016/j.cognition.2017.06.002), read), in judgments about
vignettes rather than felt anger. His similarity gradient has partial support. Third parties protect
in-group victims much more
([Bernhard et al., 2006](https://kops.uni-konstanz.de/entities/publication/902aa3c3-c694-4b1c-a581-667058c2404a),
abstract read), and a shared category raised anger on victims' behalf among those who identified
with it
([Yzerbyt et al., 2003](https://scispace.com/pdf/i-feel-for-us-the-impact-of-categorization-and-lvekibvrpu.pdf),
read). **Real objection.** Two experiments found no support for perceived similarity as the source
of empathy for strangers, and the second supported nurturance
([Batson et al., 2005](https://scilit.com/publications/1e26074a13dab53e9a64d8b745cc6ff7), abstract
read); anger on another's behalf ran through empathic concern, the caring response to another's need
([Batson et al., 2007](https://scispace.com/papers/anger-at-unfairness-is-it-moral-outrage-6kcz0x0kv3),
abstract read). The variable that survives is care, already his set point for those in his care.
**Stress test.** One extension of his account, the analyst's, predicts that anger tracks expected
recurrence, since a harm done for a tiny gain is likely to recur.

**DISGUST on trial, and dislike of what cannot be fitted** *(2026-11-04 and 2026-11-06)*:

> DISGUST is a great example. And Panksepp's list doesn't have it, which does bother me. Like, what
> does that do in our set-point concept? It would effectively move you away from outgrouped, poorly
> predictive models. It just prevents attention, prevents inference, and you don't therefore think
> about them. It probably just grabbed the same disease-avoidance system and then applied it to
> social circumstances, same as any. Like, the same process would apply. There'd be no reason why it
> wouldn't. And avoiding attention would be just as easily, just as viable a way of keeping a mental
> firewall.

> Let's try a pass where we pretend that we have DISGUST as a function. [...] It tracks things that
> you don't want to learn, and it pulls away fast.

> I don't want precaution as an eighth channel, but I do want to explore DISGUST as an eighth
> channel [...].

*Curator's turn 14 in the project's separate theory discussion thread, 2026-11-04 (sent 17:38 PST); filed 2026-11-06. Separate excerpts with marked omissions; transcription repairs listed in the handoff.*

> Frankly, this is a weak study. [...] Actually, it kind of fits. Like, DISGUST would be dislike of
> inefficiency [...].

> I mean, this anger or disgust study just directly supports everything that we said. I mean,
> DISGUST does follow an inferred desire to harm. Once you figure out that they have a desire to
> harm, the inefficiency of that is dismissible. They don't care about why there is a desire to
> harm.

*Curator's message answering the analyst's 6 November readiness questions and evidence, 2026-11-06 (07:22 PST), in the project's theory and analyst thread; filed 2026-11-06. Separate excerpts with marked omissions; transcription repairs listed in the handoff.*

The curator's DISGUST, on trial, is dislike of inefficiency, of a piece that cannot be fitted
anywhere; it follows an inferred desire to harm and withholds attention and inference from
outgrouped, poorly predictive models. This refines his epistemic disgust of 13 October
(HH-DISGUST-GATE and HH-DISGUST-POLICY in [`READER_HEURISTICS.md`](READER_HEURISTICS.md) §4). Prior
art has dirt as what an ordering rejects
([Douglas, 1966](https://www.qub.ac.uk/schools/happ/Events/annual-lectures/wiles-lecture-series/Secure-access/Filetoupload,967426,en.pdf),
snippet) and blended faces devalued when viewers had to classify them
([Halberstadt & Winkielman, 2014](https://pages.ucsd.edu/~pwinkiel/winkielman-halberstadt-JESP-2014.pdf),
read). On his account the study offered against him supports him, since an agent's inferred desire
to harm predicted disgust with anger held constant
([Giner-Sorolla & Chapman, 2017](https://doi.org/10.1177/0956797616673193), abstract read). Panksepp
classed disgust as a sensory affect (Panksepp, 2007, read, cited above), while a group including his
long-time collaborator Burgdorf argues it meets his criteria, a debate unresolved
([Tolchinsky et al., 2024](https://doi.org/10.3389/fpsyg.2024.1454774), abstract read). **Real
objection, small.** The eyes hold first, briefly
([van Hooff et al., 2013](https://orbi.uliege.be/bitstream/2268/263300/1/vanhooff2013ACTA.pdf),
read), and looking falls away only over seconds and repeats
([Armstrong et al., 2022](https://research-information.bris.ac.uk/en/publications/ive-seen-enough-prolonged-and-repeated-exposure-to-disgusting-sti/),
abstract read), so on the analyst's reading the move away comes second, after a short attempt to
slot the piece, in line with that file's §4, where withheld gaze is contested. The stop itself is a
reader's stopping rule in its §5 (HH-CLOSE-MODEL).

**The 7 November answers: graded channels, set points never seen, stress apart from FEAR, closing that keeps** *(2026-11-07)*:

> One, they can all fire, they can fire simultaneously if they need to. Two, they are fired in
> increasing and decreasing amounts. There's like a strength to their application. So you're not
> just applying anger, you're applying like 49% of anger to the solution.

> I do wonder if the amount that they trigger is simply decided upon how well the scenario fits their
> trigger. How strong is the prediction of future harm? Because that is what determines how loud fear
> is, I guess. Which would explain why repeated systematic desensitization makes sense.

> Immediately, fear triggers because there are now futures in which I die. They are much more likely
> just being in the same room as this thing.

> And I would have a lot of stress in this situation because I don't know how to deal with this.
> Like, I don't know, like, Is fighting a good idea? Is running a good idea? Is talking? There's a
> lot of uncertainty, and that would immediately cause a lot of stress as a result.

> Anxiety is a light form of fear, and stress is caused by uncertainty. I think I do want to separate
> those clearly.

> When I said anxiety leads to things like stress, leads to things like anxiety, what I meant was leads
> to things like stress, to be clear.

> you actually would never see where the set point fits, which is actually kind of the whole point,
> and kind of why this works as an alignment solution, because you never actually see the set point,
> you just see when it diverges too far from a comfort space and how much effort people are therefore
> willing to push it back towards the middle.

> People will often overshoot. In fact, they'll do that all the time.

> as you get closer and closer to any individual set point it kind of fractally gets more precise like
> I don't just want to be at 71 degrees I want to be at 71.1 degrees provided I've stayed at exactly 71
> for the last I don't know 100 years

> I think it's the opposite of the effect of what happens to rich people. I think you just get, the
> resolution decreases. It's still there, but it just gets weaker, and it'd have to be extreme stimuli
> to cause some kind of an effect in comparison.

> security is something you try to maximize [...] You do try to maximize that. The problem is its value
> decreases as you get further and other needs get louder.

> deviation from that setpoint, from Margin's setpoint specifically, has to be balanced against the
> other ones. That's the actual control, is that it's being balanced.

> I think disgust might be the opposite of seeking.

> Once you've made an inference, a little piece of it is with you forever. And so yes, even closing it
> still keeps what you learned before.

> rechecking what they told you is a separate and effortful act that you have to do. And even then, all
> you're doing is kind of weakening the associations that you've made now.

*Curator's message answering the analyst's 7 November walkthrough questions, 2026-11-07 (07:02 PST), in the project's theory and analyst thread; filed 2026-11-07. An audio transcript, quoted verbatim in separate excerpts with a marked omission. The two gun excerpts are his worked example of someone putting a gun on the table. "Margin" is his margin from dissolution, transcribed "margin of distribution" in the same message. "When I said anxiety leads to things like stress, leads to things like anxiety" restates his 4 November "uncertainty leads to things like anxiety". His example for the dulled need is LUST, "the only one that kind of can get totally ignored and cut off".*

The curator now grades each channel, wondering whether its strength is the fit to its trigger, with
FEAR as loud as the predicted harm is strong. He holds that stress is caused by uncertainty, in his
gun-on-the-table example uncertainty about what to do, and separates it from FEAR and from anxiety,
"a light form of fear"; he corrected his 4 November line to name stress, not anxiety. Set points are
never observed: only the restoring efforts are, which overshoot, and precision sharpens with time
near a set point and dulls under a lasting deficit far from it. Security is maximized, with value
falling as other needs grow, and the balance across needs is the control. DISGUST may be
SEEKING's opposite, the other side of a loop of PLAY, LUST and CARE. Closing keeps what a source
taught; re-checking only weakens it. The literature bearing on each sits in the rows below
(G252 to G260) and in [`READER_HEURISTICS.md`](READER_HEURISTICS.md) §5 (HH-CLOSE-KEEPS).

**The rounds of 8 to 15 November: needs as bands, nine channels and what fires them, Stress and the outer loop, the stock, traits as settings** *(2026-11-15)*:

> Maybe the need isn't knowledge, but the need is confidence in my knowledge

> It's just precision, I guess.

> I'm okay with nest.

> Visibly respectable is fine.

> Visibly compassionate is fine.

> fear keeps its name for the table. Alarm is the default and safety is what's learned, that's fair.

> you have a problem that has the shape of a trigger for for fear and you can't let it go so it's
> anxiety

> Shame is not visibly respectable going up and down. Shame is a fucking channel.

> If literature uses appraisal, I'm actually okay with appraisal. That's fine.I can shift that in my
> head, that a set of particular slopes is an appraisal. That's fine.

> I agree, gratitude is the feeling of the second index rising.

> Gratitude isn't a feeling fired by a rise in the Kith index, because that would mean you could get
> gratitude by hearing someone say something that made you realize they were more similar to you than
> you expected. I still think gratitude is this weird recursive rule that care follows, where if it,
> as you're modeling someone else, if you don't detect care, then it itself doesn't want to fire.

> There's a kind of presumption of incompetence that gives the child the grace for missing their side
> of care.

> But a plan is not bound energy. A plan is resolved energy.

> It's more so whatever's currently bound in your free energy.

> It's prearranging context. That's the fluency.

> The word freedom doesn't make sense anymore.

> Emotionality, referring to the trigger strength of your channels, is quite reasonable, I think.

> I think neuroticism is one dial explaining all three effects personally.

> I'm going to make a general guess that people are awful at knowing their own set points. They only
> feel the miss.

> I'm not convinced you have found evidence against it, so much as evidence that facial expressions
> are messy.

> The involuntary muscles that make up a full face, for example, of fear, can't really be turned off
> voluntarily unless you practice and gain voluntary control over them

*Curator's messages in the project's theory and analyst thread: 13 November 2026 (morning, PST), 14 November (morning), 14 November (15:01 PST) and 15 November (03:08 PST); filed 2026-11-15. Audio transcripts, quoted verbatim in separate excerpts, each contiguous. Transcription notes: "for for fear" is as transcribed; "That's fine.I can" has no space in the transcript; "Kith" is the kith index, the analyst's name for his inference over who carries one's pieces (G246), which he accepted on 14 November; "turned off voluntarily" may be a slip for the opposite, since his point is that these muscles are hard to move at will; the "second index" is one's read of the other person's index for oneself. The 15 November excerpts come from the analyst's retained record of that message: the session record was compacted before filing, so they could not be re-checked against the full transcript.*

Between 8 and 15 November the theory thread rebuilt the scaffold of this section with the curator, round by round. What follows is the structure as he holds it on 15 November. The earlier quotes and rows above stand as history, and the rows below say where each was changed.

The needs are six inherited targets, each kept in a band and never seen directly: Knowledge, which is confidence in one's map and in one's plans; Nest; Belonging; being visibly respectable; being visibly compassionate; and the body. Nothing learned sets a need's target. The names are his rulings of 14 November. Older words in this file map onto them as the table shows.

| Need | What is sensed | Earlier words in this file and in the thread |
|---|---|---|
| Knowledge | confidence in one's map and one's plans; too little fit is confusion and perfect fit is boredom | certainty, which G241 held was not a set point; Interest; Learning; the outlook, now retired into it |
| Nest | how predictably good the things and people that carry one's models are | security and the margin from dissolution (G241, G257); Order; External action; Tending; those in one's care |
| Belonging | being liked and kept: connection with minds like one's own | belonging (G241) |
| Visibly respectable | other people's read of what one can do | standing, status and credited power (G241 to G243); Standing; seen as competent |
| Visibly compassionate | other people's read of what one intends | respect as status plus kindness (G243); seen as kind |
| The body | warmth, food, sleep | physiological needs (G241) |

Two things beside the needs are not needs. Stress is what is unresolved right now. Capital is the world arranged so that the most future actions stay available; the thread called it Freedom and then the stock, and he took the name Capital on 15 November.

There are nine channels: Panksepp's seven, DISGUST and SHAME. Each is an inherited answer fired by a trigger, and a trigger is a change of a certain shape on a need. Any channel can serve any need. The table replaces the 4 November trial table above wherever the two differ. Its cells follow the curator's row-by-row corrections of 11 to 15 November; the trigger wording for PANIC/GRIEF, PLAY and SHAME is the analyst's, and he has not ruled on it by name.

| Channel | Trigger: what just moved, and what can be done | Output | Brake |
|---|---|---|---|
| FEAR | a drop coming fast, close, with no time to plan | attention locks; the body readies; watch, freeze, flee or fight by distance; the place and the signs are stamped in | distance; learned safety signals tied to a place or a person; someone close; control detected |
| RAGE | a sudden drop that pushing might get back; or no way out | attention on the one obstacle; push until it stops; when it fails it lowers both social reads | the other yields or apologizes; no expected control; a stronger source with escape open |
| SEEKING | always on, on any need; a burst at anything unpredicted; surprise is its interrupt | suggests where attention should go and runs attention when attention is not being directed; energy; explore, approach, try again | worse than forecast; full; goal met |
| PANIC/GRIEF | a drop that has already happened and that only someone else can undo, plainest on Belonging | protest, then hiding; the asking side and the receiving side of the care pair | touch, presence, reunion |
| CARE | someone else's drop, weighted by the kith index; a helpless shape; a cry; and care detected coming back | their gaps are added to one's own with a weight under one; feed, warm, shield, soothe, teach | low reserves; FEAR; a low index; no care coming back |
| PLAY | nothing else loud, and surprise on offer that one expects to resolve | try rules, roles and limits cheaply; laughter; teaches when yielding is safe | any loud channel: real fear, hunger, real tears |
| LUST | an opening with novelty; a rise in standing, upward only; another's rising interest; hormones set the strength | attention narrows to one person; DISGUST turned down; spends respectability and buys Nest | DISGUST if first; FEAR; a high load; just finished |
| DISGUST | a read of harmful intent; a piece that cannot be fitted; something that would spoil what one holds | spit out, back away; the model closes, and aimed at a part of oneself it closes that part | someone close; LUST; curiosity |
| SHAME | a drop in how one is seen, below what one forecast, that cannot be contested | shrink, look away, go quiet, stop contesting; built from infant signals that draw CARE | someone close; the room's acceptance; a play frame, which turns it into embarrassment |

Which channel fires follows from what moved and what can be done about it. A need pushes according to how far off it is; a trigger answers how fast it is moving. Slow drift fires no channel and only adds to the leftover. A channel has three ways in: its trigger, leftover that has taken the trigger's shape, and a summons from a fluency that supplies an imagined trigger. On 15 November the curator accepted the literature's word appraisal for a set of such slopes across the needs. For each need an appraisal carries which way the need moved, by whose doing, and whether it has happened yet.

Stress is the leftover: the gaps no answer is handling. Each piece is free, bound by a channel, or resolved once a plan has it. An outer loop with one aim, leave nothing unresolved, reads Stress and can move only directed attention and the arrangement of what has been learned. A person differs from another in how sensitive she is to drops on her needs, which he identifies with Emotionality and with Neuroticism, and in where her needs' targets sit. The literature and the project's results bearing on each claim sit in the rows below (G266 to G287); the learned layer is in [`THE_TRIPLE_INFERENCE.md`](THE_TRIPLE_INFERENCE.md) §4 (G288 to G294), and what this asks of a reader in [`READER_HEURISTICS.md`](READER_HEURISTICS.md) §4.

**The later rounds of 15 November: how the needs are read, colored leftover, attention as swapping, four washes** *(2026-11-15)*:

> Comparison is just how needs are met.

> Our temperature is colored, theirs is not.

> When you return to it, you might find new shapes.

> it feels like schema swapping

> you don't have to direct it strategically though you can

> they have to be part of our system

> That would be a sort of setting on how much you want to jumble up your marketplace of ideas. That's
> like the temperature of your inference.

> it would be the weighting of your encoding with respect to the weighting of the actual sensory
> inputs

> Dopamine, I would say, is triggered by the total chain of confidence from the bottom to the top.

> increase the weighting of how much stress applies to your current solution set. so that by
> decreasing it, you are less concerned with the immediate and recent problems and free energy and
> more able to look further to the future

> It's a marker.

> It's literally just allow your expertise to run the autopilot for you.

*Curator's messages in the project's theory and analyst thread, all on 15 November 2026: 12:12, 13:40, 18:07 and 20:07 PST; filed 2026-11-15. Audio transcripts, quoted verbatim in separate excerpts, each contiguous. Transcription notes: in the first excerpt the analyst reads "met" as read or measured, since the sentence accepts the analyst's point that comparison is how some needs are read; the excerpt on serotonin says "increase the weighting" and then "by decreasing it", and his next sentence, "That also explains the relaxing effect.", fixes the sense as more serotonin, less weight; the "marketplace of ideas" is the learned layer, which he had renamed the Toolbox earlier the same day (G301 in [`THE_TRIPLE_INFERENCE.md`](THE_TRIPLE_INFERENCE.md) §4).*

After the rounds filed above, the theory thread ran four more with the curator on 15 November. This block says what they changed or added. The rows below (G295 to G300) carry the evidence.

How the needs are read. The two visible needs are read as rank among the people around a person, and Knowledge and the body are read against the world. Comparison is how some needs are read and is not an item of the appraisal. Nest and Belonging are undecided. The third thing an appraisal carries for each need now reads happened, or still to come, and he keeps it provisionally.

Leftover and the background. What is left over is colored: it carries into the next thing a person does and fades, where a language model's sampling noise is white. The background rearranges what has been learned and does not decide. Capital is reworded as the range of futures still within reach.

Attention is schema swapping: one beam that hops, on inner things as on outer ones, with SEEKING suggesting where it goes. Memory search is a walk along associations that drifts unsteered or is steered by a schema swapped in. The brain's rhythms are held as a marker of where attention is, and nothing more is claimed of them. Flow is expertise running with few swaps.

The four classical neuromodulators, which he calls washes, are held provisionally as four settings at four points of the loop. The seats are his. The amendments are the analyst's, from the literature in G299.

| Wash | The curator's seat | The analyst's amendment |
|---|---|---|
| Acetylcholine | how far what comes in outweighs what is held | tied to attention in the tissue; also the fast signal of a cue landing |
| Norepinephrine | the temperature of inference: how readily the held schema is thrown over | the temperature of the swap and not of the walk; its direction depends on the mode of firing |
| Dopamine | the chain of confidence from bottom to top | confidence arriving, graded, with no threshold |
| Serotonin | the weight of unresolved Stress on the plan in hand | holds for the effect; cost or belief as the mechanism is open; not one number |

A person's Neuroticism is expected to be one dial, with the data to decide, and Extraversion is a level (G300). The learned layer's changes are in [`THE_TRIPLE_INFERENCE.md`](THE_TRIPLE_INFERENCE.md) §4 (G301 to G304), and what they ask of a reader in [`READER_HEURISTICS.md`](READER_HEURISTICS.md) §4.

**Rounds 25 to 30, 15 to 19 November: names, washes, triggers, SHAME, Meaning, Stress, status** *(2026-11-19)*:

> I think that for the larger-than-life needs, we're going to go with respect and compassion.

> The reason I wanted to switch to competence is because of its interaction with identifiably competent.

> Yes, pain, thirst, itch, and air all join the body band.

> nothing is necessary and everything is sufficient

> Attention isn't a picking of a given feature. It is any organizational schema that can be held in mind.

> I think competence is correct still, but I agree that present is not correct.

> I think it's a floor that's defended, no ceiling, and that floor itself is your set point that raises over time.

> Like, these needs aren't independent.

*Curator's messages in the project's theory and analyst thread: 15 November 2026, 21:46 PST (Round 25); 16 November, 07:43 PST (Round 26); 16 November, 15:39 PST, re-sent complete at 17:24 (Round 27); 18 November (Round 28); 19 November, 14:30 UTC (Round 29) and 19:32 UTC (Round 30); filed 2026-11-19. Quoted verbatim in separate excerpts, each contiguous.*

After the later rounds of 15 November filed above, the theory thread ran six more with the curator. The rows below (G305 to G318) carry what they changed, each marked as his ruling, his statement or the analyst's proposal. The needs' names now stand as follows.

| Need | Name now | Earlier names in these files | Name ruled |
|---|---|---|---|
| First | Competence | Knowledge | 2026-11-19 (Round 29) |
| Second | Meaning | Nest | 2026-11-18 (Round 28) |
| Third | Belonging | Belonging | unchanged |
| Fourth | Respect | being visibly respectable | 2026-11-19 (Round 30) |
| Fifth | Compassion | being visibly compassionate | 2026-11-19 (Round 30) |
| Sixth | the body | the body | unchanged |

Older rows keep the older names as history; the rows below carry the rest.

| # | hypothesis | status |
|---|---|---|
| **G26** | A goal is a weighting across all levels rather than a level or attention state of its own | **OPEN, adopted as the working position** |
| **G41** | Later blocks make expertise-related information more usable or decodable | **OPEN.** The testable form of the late-weighting restatement; expertise is suppliable and variable |
| **G27** | Level boundaries in a model are soft rather than sharp | **assumed, not tested.** Any test requiring a clean boundary is testing the wrong thing |
| **G73** | Positive affect is a readout over the seven channels | **OPEN.** Suppressing one channel should move it proportionally |
| **G74** | Positive affect is a conjoined gate requiring all seven un-inhibited | **OPEN.** Suppressing any one should collapse it; a single suppression experiment separates the two |
| **G187** | One candidate hierarchy places the set points served by inherited drives beneath survival and reproduction; persistence is a tentative broader top, with learned structures also able to serve external outcomes | **OPEN, logic only.** No published level-by-level pairing with the evolutionary motive pyramid was found; Solms's account treats emotional affects as felt needs, and Panksepp separates homeostatic, sensory and emotional affects (lit, READ); the SEEKING, status and disease-avoidance pairings fit loosely (lit, READ and SNIPPET). The curator's 25 October account leaves the top explicitly hazy; this row does not fix survival, reproduction or persistence as the single observed human objective. |
|   | | *(2026-10-14: drives as heuristic set points with bodily needs among them; 2026-10-16: restated in the curator's needs/solutions vocabulary; 2026-10-25: persistence added as a tentative broader top, with no single human objective fixed)* |
| **G190** | SEEKING runs from a set point like the other drives, and its deviation is felt as boredom | **OPEN.** Boredom tracks low information and goes with more exploration (lit, READ); SEEKING is also the general-purpose pursuit system the other drives share (lit, READ), a structural difference the model may have to carry; mild boredom also facilitates play (lit, READ), so boredom may belong to PLAY as well (G194). The 21 October tentative description, a scalar pointing toward a want that must differ from RAGE, remains another proposed functional distinction rather than a measured replacement for the boredom account. |
|   | | *(2026-11-04: the curator's current statement of SEEKING's direction is that it wants something to get, where RAGE wants something to stop; see G244)* |
| **G226** | Reusable action pieces with inputs, outputs and expected outcomes compose the maker's process, across inherited drives and learned structures | **OPEN, logic only.** Curator proposal, Week 3 Appendix A. This is a functional account of composition, not a new anatomical level or a demonstrated fixed process pyramid. |
| **G227** | A drive's characteristic transformations constrain the outcome being sought even in an observational record | **OPEN, logic only.** Curator proposal, Week 3 Appendices B and C. A stymied want is proposed to constrain RAGE's interpretation; expression, context and rival motives remain to be separated before inferring an end. |
| **G228** | FEAR and RAGE amplify other wants, including in lesser and partly automatic forms | **OPEN, logic only.** Curator proposal, Week 3 Appendix C. No project result isolates amplification from a direct action tendency or a change in opportunity. |
| **G229** | CARE combines responsibility for others with sharing a useful solution and seeking confirmation through appreciation or copying | **OPEN, logic only.** Curator proposal, Week 3 Appendix C; its description as the opposite of PLAY is a proposed functional relation. It does not merge LUST or PANIC/GRIEF into a copying network. |
|   | | *(2026-11-07: the curator puts concern at the top of CARE's word scale and proposes love as long-term mutual appreciation, his current best guess; see G259)* |
| **G230** | Distinct channel triggers and evolutionary histories constrain interpretation, with LUST separate and PANIC/GRIEF still unresolved | **OPEN, logic only.** Curator's tentative positions, Week 3 Appendix C. The proposed phylogenetic clues and inherited versus learned contributions are not established by this filing. |
|   | | *(2026-11-04: PANIC/GRIEF receives one proposed function, regaining a lost connection; see G245)* |
| **S15-TD4-C2** | The supplied emotion-word orders form single increasing scales in human word norms | **REJECTED for the specified PLAY ordering; OPEN for four inconclusive covered lists; VOID for three insufficiently covered intensity lists (test, S15-TD4-WORD-SCALES-20261106; human NRC word norms, exact-program readout).** Single-word omissions alternate between against and inconclusive, with none supporting; arousal does not restore the supplied order on the same words (test, S15-TD4-S-DIAGNOSTIC-20261106; S15-TD4-M-DIAGNOSTIC-20261106, descriptive same-norm follow-ups). This constrains the stated word lists, not biological channel identity. |
| **S15-TD6-C10** | Disgust reduces expressed modelling of another mind relative to anger | **OPEN, inconclusive (test, S15-TD6-MIND-LANGUAGE-20261106; human GoEmotions text and labels, exact lexical readout).** The registered primary is unresolved. The separately constructed rare-count calibration has limited practical sensitivity and unreliable sparse-companion coverage (test, S15-TD6-IC-SENSITIVITY-20261106, exact-program readout); neither supplies a human negative or mental-modelling mechanism. |
| **S15-TD7-C10** | An examined rejection flattens sensitivity to option fit in later writing choices | **VOID, design cannot test (test, S15-TD7-SUPPORT-20261106; human CoAuthor process records, exact support checker).** The frozen matching yields eighteen writers with ten pairs, below the required twenty; no effect is fitted. |
| **S15-TD5-C2** | Raters preferentially substitute words assigned to the same proposed channel | **OPEN, inconclusive (test, S15-TD5-CHANNEL-DISAGREEMENT-20261106; human GoEmotions annotations, exact-program readout).** The primary and exactly-three-rater companion each give two wins, two losses and two unresolved pairs; the complete balanced-world calibration has limited full-rule sensitivity and poor interval coverage (test, S15-TD5-IC-SENSITIVITY-20261106, constructed single-label worlds, exact-program readout). It does not establish human-population power or a negative human result. |
| **S15-IN9-ITEMS** | Shame and guilt prompts elicit appraisal profiles that separate above the registered practical discrimination threshold | **OPEN, inconclusive (test, S15-W5-IN9-ITEMS-20261113; human Crowd-enVENT prompted self-reports, exact-program classifier and independent formula replay).** The complete writer-held-out interval spans the practical bar and is outside the equivalence band. Sensitivity is limited at the gain bar. This measures prompted recollections, not distinct feelings, biological identities or observed SHAME/CARE activation; literal cues remain pending. |
| **S15-IN11** | Suddenness relates more to emotional intensity and lack of remedy more to reported duration | **OPEN, inconclusive (test, S15-W5-IN11-COMPLETE-20261115; human Crowd-enVENT prompted self-reports, exact-program regression and independent weighted-row replay).** The complete crossover interval crosses the registered practical bar. Duration is an approved ordered category, not elapsed time; the comparison does not identify instantaneous channel dynamics. |
| **S15-IN12** | A common two-item emotional-instability score relates to negative-prompt intensity at the registered practical size | **REJECTED at the registered association-size scope (test, S15-W5-IN12-COMPLETE-20261115; human Crowd-enVENT prompted self-reports, exact-program regression and independent weighted-row/component replay).** The positive slope interval lies wholly within the practical band; this does not identify or reject a shared biological channel. |
| **S15-W6-IN16** | Emotional instability predicts longer recalled feelings at the registered practical size after intensity and event duration are accounted for | **REJECTED at the registered association-size scope (test, S15-W6-IN16-COMPLETE-20261116; human prompted self-reports, exact-program regression and independent replay).** The complete interval is inside the practical band. Ordered duration, a short inventory and retrospective selection do not identify clearing speed or biological channel sensitivity; the writer variance share is descriptive. The separate all-report reference is complete and carries no new verdict (test, S15-W6-IN16-REFERENCE-20261116). |
| **S15-W6-IN13A** | Prompted feeling labels have distinct profiles in writers' event ratings | **SUPPORTED for individual mapped contrasts, OPEN for a channel mechanism (test, S15-W6-IN13A-COMPLETE-20261116; human prompted self-reports, exact-program regression and independent replay).** The complete held-out-writer family has 126 supported and 147 inconclusive cells under one simultaneous band; no overall scalar or biological channel identity follows. |
| **S15-W6-IN13B** | Report words distinguish five nearby feeling-label pairs better than writers' rated appraisals | **SUPPORTED in the frozen classifier comparison (test, S15-W6-IN13B-COMPLETE-20261116; human reports and labels, exact-program learners and independent arithmetic replay).** The equal-pair word advantage clears the practical bar; prior analyst exposure, conditional fitted-prediction uncertainty, lexical cues and learner capacity limit its mechanism interpretation. The complete all-report reference is filed separately without a new verdict (test, S15-W6-IN13B-REFERENCE-20261116). |
| **S15-W6-IN14** | Recalling a feeling is followed by practically sized carry-over into the next unrelated prompt's current-state rating | **REJECTED at the registered practical size in the short-gap observational contrast (test, S15-W6-IN14-COMPLETE-20261116; human prompted reports, exact-program fit and independent weighted-row replay); general persistence remains OPEN.** The complete primary interval lies within the practical band. The all-report reference has no verdict; corrected person reliability remains instrument-held. |
| **G193** | Drives are inherited pre-made controllers that run from set points; each serves particular set points by default, bundled with them in animals, and people unbundle them, learning what to fear and repurposing a drive to serve another need | **OPEN.** The split between needs and solutions is in Solms and Friston and in perceptual control theory; animals bundle assessment with response; displacement activities are the animal precursor of repurposing; need states revalue learned cues on the spot (lit, READ). Some set points may be emergent balances among controllers (lit, READ). No project measurement |
| **G194** | PLAY runs from an epistemic set point, narrow error bars over one's own solutions in unfamiliar situations; play narrows them, and shared play brings people closer | **OPEN.** Play as training for unexpected loss of control, play under met needs, play as seeking resolvable surprise, juvenile play and adult social skill, and closeness after shared novelty or consensual risk (lit, READ); closeness is the curator's claim, and its working through each partner's narrower error bars about the other is the analyst's candidate mechanism; untested here. The 21 October account emphasizes high uncertainty in a safe environment and inhibition by FEAR; this specifies the conjecture without turning genre or a pause into a PLAY measurement. |
| **G195** | PLAY's reward is compression progress, and art is a made playground that creates bounded uncertainty and resolves it | **OPEN, logic only; the analyst's proposal.** Joins the three-term aesthetic account (HH-AESTHETIC-TERMS in [`READER_HEURISTICS.md`](READER_HEURISTICS.md) §5) to the drives; predicts that play falls with competence and stays at its edge |
| **G200** | Attended, deliberate processing builds automatic routines over time, the curator's System 2 creating System 1, and routines built by repetition grow into bigger and bigger circumstances and are misapplied unless attention checks them; fluency is the speed of a routine already compressed | **OPEN.** Automatization by stored instances and by compiled rules, and strong-but-wrong errors that rise with training and go undetected, have support (lit, READ and SNIPPET); Type 1 processing also has innate and implicit sources, the two-type split is disputed, and habits are mostly correct and bound to context, with no study found of habits spreading to larger circumstances (lit, READ); misapplication by similarity to the trained context is the analyst's proposed mechanism; Sounding Line card D35 is commissioned to test whether a writer's corrections become her defaults. The completed correction-to-default comparison is null: later untouched text does not show positive transfer along earlier correction directions beyond other writers (test, S15-DRIVE-W1-1017-1550, D35; human CoAuthor records, frozen sentence embeddings and exact regression). General automatization remains OPEN. For 14 people learning a new key mapping, the fitted probability of pressing the new key overtook the old one at 298 ms of preparation (95% interval 226 to 371 ms). This estimates response timing within the task (test, W21-EXT-FORCED-HORIZON, human key presses, equal person linear fits). [Preparation time](../exchange/r48/W21-EXT-FORCED-HORIZON.md) |
| **G201** | A single highly weighted aversive experience acts as expertise learned in one shot, broad where expertise built by repetition is narrow; it prunes options from the maker's landscape and fits later situations it does not match, while repeated expertise sharpens discrimination | **OPEN.** Stronger threats widen fear generalization, perceptual expertise differentiates, and aversive outcomes prune planning trees (lit, READ and SNIPPET); one-trial fears are selective, aversive learning both sharpens and blunts discrimination in different studies, and breadth after one example is general Bayesian behavior (lit, READ); the clinical sense of trauma is not tested; Sounding Line card D38 is a mild, exploratory analog, and Ghost study N9 tests whether pruning can be told from dislike |
| **G235** | Each Panksepp system is a pre-solved function, a chain of the inference that comes already solved; its trigger is the shape of a problem and its function the transformation it applies, a trigger can fire on its own when attention is elsewhere, and one function runs forward to act and backward to read another, as FEAR serves both one's own persistence and the reverse engineering of a painting | **OPEN.** The curator's account (2026-11-01 to 2026-11-04), extending G193 and G226. One internal model run forward to predict and backward to infer intention has prior art (lit, READ); tests of a shared circuit for pain are mixed, a whole-brain test finding own and observed pain nearly orthogonal and an earlier local test finding shared patterns in anterior insula (lit, READ); no comparable test for FEAR was found; drive systems recompute value from present need as well as from a cache (lit, READ); no human measurement |
|   | | The descriptive carry-over ratios follow the predicted ordering in both gap readings, with only one contributing diary per family on the unrestricted reading. (test, S15-W7-LAG-FAMILY) |
| **G236** | Each channel fires at graded strength along an everyday word scale from weak to strong, worry to terror for FEAR, with triggers and brakes; a capitalized name marks the graded channel, while lowercase emotion words can also name the neocortex's associative mixes that include it | **OPEN.** The curator's account (2026-11-04). Emotion categories meet along smooth gradients, and felt intensity splits into several factors rather than one number (lit, READ); an early sort of emotion words splits the low and high ends of the FEAR scale, which may mark a distant threat rather than a weaker dose (lit, SNIPPET); Related human word-norm and annotation comparisons are recorded below (S15-TD4-C2, S15-TD5-C2); the specified PLAY order fails, while channel identity and graded biological strength remain unmeasured |
|   | | *(2026-11-07: the curator calls the word scales a display aid for ToMpathy rather than part of the analysis; see G260)* |
| **G237** | A channel's trigger is a slope, the rate of change toward or away from a set point or along the social ladder, not a level; mood follows recent expectations, the analyst's line, which he endorsed; mood that falls when nothing changes has several explanations he holds true at once, among them a return to baseline and every unmet need drifting further from acceptable, and the analyst files the unmet-needs version as the testable one | **OPEN.** The curator's account (2026-11-04 and 2026-11-06). Feeling as velocity toward set points is prior art (lit, READ and SNIPPET); mood fell at rest in a large sample, did not fall during freely chosen activity, and fell less in people at higher risk of depression, a very small effect (lit, READ), with replication and floor-effect robustness reported in Supplementary Notes not inspected in the supplied review (lit, SNIPPET); isolation lowered energy in the lab about as much as fasting, and in daily life only in the highly sociable and in people living alone, a correlational result (lit, READ); disability lowered life satisfaction with no recovery over years, a level effect (lit, READ); no project measurement |
|   | | Among 4,240 repeat players, the update share repeated across plays at 0.234 [0.187, 0.279], above the shuffled upper limit of 0.057. Own carry settings beat another player's in each play-count band. The seven new diary comparisons left the running total against its future mirror undecided. Sadness carried overnight in both standing diaries. The excess over the ordinary-hours prediction cleared zero only in 0057. (test, S15-W9-INV1-repeat, S15-W9-INV1-own, S15-W9-INV2-0039-days14 and S15-W9-INV4-0057-all-prompts) |
|   | | The 0057 audit retained the overnight association in sadness. Its estimate was 0.116 (95% interval 0.072 to 0.156). None of 200 within-person shuffles or 200 simulated morning resets met that criterion. Whether sadness persisted beyond ordinary decay remains unresolved. All 200 shuffles lacked an estimable decay comparison. The diary recorded answer times and provided no direct measure of sleep. [Overnight audit and controls](../exchange/r48/W11-TAUD-W9-INV4-0057-all-prompts.md) |
|   | | In the Round 41 diary tests, eight of 282 registered comparisons of needs and feelings met the forward-total criterion after skipping the nearest day. Two diaries had no eligible windows. Among six eligible status-diary comparisons with an interpretable decay, none had a whole interval strictly inside the registered band. [Diary estimates, controls and limits](../exchange/WEEK10_RETURN.md) |
|   | | In the phone game, the shorter-memory criterion for reward prediction errors held in both participant halves when the fit used six trials. Three of 2,000 within-play shuffles met the same criterion. Both controls use the original players. [Participant halves](../exchange/r48/W11-HLF3-GEN2-K6-shorter-memory.md) · [Extended shuffle](../exchange/r48/W11-NUL12-GEN2-K6-shorter-memory.md) |
|   | | The distance-weighted form missed its comparison under both alternative holdouts and in all five play-count bands. Neither diary form beat its literal future mirror in any of 199 supported pairs; 84 of 283 registered pairs could not be estimated. (test, S15-W9-INV1-first, S15-W9-INV1-four, S15-W9-INV1-bands and the seven INV5 diary reports) |
|   | | The difference between bad and good surprise in the next play’s opening mood was +0.00044 [−0.00321, +0.00427]. The interval for the previous-opening control also included zero. In both standing diaries, the difference in fitted fading rates for shame and pride remained undecided under both gap rules. Two daily diaries left all three need contrasts undecided, one failed the same-day weight check and two bound only belonging. (test, S15-W9-ADP2-phone, FAD1 and FAD2) |
|   | | The two pooled gap readings disagree about the ordering of sadness and loneliness versus anger. The study did not register an interval for the difference between family medians. Pooled PANIC/GRIEF, all, median ratio = 0.0490565 (2 diaries). (test, S15-W8-LAG2-R48) |
|   | | The full and short-gap readings establish no positive contrast. Anxiety was flagged in every report in both diaries. In 0056 the sadness indicator was also constant, so its exact zero cannot test the mechanism. 0057, all, anxiety minus sadness = 0.0219085 [-0.0168745, 0.0600437] (998 people). (test, S15-W8-DRV1-R48) |
|   | | Both held-out intervals clear zero. Bad surprises retained more weight in the next few minutes of play. All players, bad minus good fading rate = 0.2 [0.2, 0.25] (12715 people). (test, S15-W8-ADP1-R48) |
|   | | **Audit, undecided.** The observed rate difference was 0.20 in both panels. The 95th percentile after shuffling each player's ratings was 0.85 in both. (human game and simulated controls, [S15-W11-TAUD-S15-W8-ADP1-R48](../exchange/r48/W11-TAUD-S15-W8-ADP1-R48.md)) |
|   | | The best previous ending outpredicted the starting score. Its advantage over the last ending was inconclusive. Human choices on late repeated plays leave the proposed personal reference unresolved. (test, S15-W6-RR4-D3-BE-20261120) |
|   | | *(2026-11-15: the curator accepts the literature's word appraisal for a set of such slopes; see G271)* |
|   | | Across 201 responders, the primary actual-offer comparison missed the registered older-offer reversal. The companion predictor, offer less the responder’s expectation, passed its numerical criterion. One play per person left the held-out slope comparison without an eligible pair. [Offers-game report](../exchange/r48/W11-GEN3-ugm-kernel.md) · [Held-out support](../exchange/r48/W11-GEN3-ugm-terms.md) |
| **S15-RR3** | Recent prediction errors have a larger standardized association with the next game choice than distance from the play start | **REJECTED at the registered choice-model scope (test, S15-W5-RR3-20261113; human phone-game choices, exact-program readout).** The recent-minus-distance magnitude contrast is -0.091315, 95% whole-person interval [-0.110862, -0.073912], below the -0.05 bar, with full independent replay; this does not measure feelings, free-energy change, homeostatic set points or channel identity. |
| **G238** | Uncertainty attenuates a trigger rather than being one; a sufficiently certain future is felt in the present, uncertainty around a threat weakens the response to it, and stress is what is left when nothing reduces, the analyst's wording, which he endorsed | **OPEN.** The curator's account (2026-11-03 and 2026-11-04); the literature pass found no prior statement of the gate. Stress tracked irreducible uncertainty about shocks, which peaks at a coin flip (lit, READ), and saying one was unsure intensified reactions to film clips in small samples (lit, READ); no project measurement |
|   | | *(2026-11-07: the curator says stress is caused by uncertainty, illustrated by not knowing what to do in his gun example, calls anxiety "a light form of fear", and says his 4 November "uncertainty leads to things like anxiety" meant stress; see G253)* |
| **G239** | The speed a feeling registers is measured against the balance of needs, one need's strength against all the others'; on Solms's account the weighing is where consciousness lies, and it is how attention controls when RAGE and FEAR fire | **OPEN.** The curator's account (2026-11-06). Homeostatic reinforcement learning computes drive over all needs and claims an inhibitory effect of irrelevant drives, untested there with two needs (lit, READ); Solms makes the felt need depend on needs in relation to other needs and to opportunities, with precision selecting one need to feel and the needs kept categorically separate, and his evidence locates the weighing rather than explaining it; weighing every need on one scale is the common-currency version, and consciousness for conflicts between response systems the conflict version (lit, READ); hunger suppresses fear and other rival drives in mice, often only when food is at hand, and mating and aggression only when food is present, Solms's opportunities in a circuit, and it mutes ongoing but not acute pain (lit, READ); no project measurement |
| **G240** | The theory's shape is a vector field on a space of set points, in which position gives the available moves, velocity gives the feeling, and the channels are the arrows that push a value back toward its preferred band | **OPEN, logic only.** The curator's picture as the thread summarized it (2026-11-03 and 2026-11-04); he read the analyst's status-by-warmth grid as social transition mapping rather than set points. A multidimensional space of set points in which approach is reward is prior art (lit, READ); the literature pass did not find Panksepp's systems as the arrows; no project measurement |
| **G241** | Set points should be fewer, with more ways to interact with them: physiological needs, security, belonging and those in one's care; security, the margin from dissolution, is held as far from dissolution as one can get, and anger can be used to counter a sudden move away from that quickly; the set point for those in one's care may rise as standing, predictions and resources improve; certainty, power and standing are not set points; he read the pull toward certainty that the analyst drew from a monkey study as a want to predict one's environment, epistemic foraging rather than a trigger; and standing, close to power, does not sate and can be chased without end once set as an identity | **OPEN.** The curator's account (2026-11-03 and 2026-11-04), with the name security offered off the cuff and open to others. His words do not settle whether learned ends can still become set points (G191 in [`THE_TRIPLE_INFERENCE.md`](THE_TRIPLE_INFERENCE.md) §4). Other need models list certainty and competence (lit, READ); feeling respected was the strongest predictor of positive feelings across 123 countries, status meets the criteria for a fundamental motive, and felt control carries most of income's link to momentary well-being (lit, READ); kin care ranks among the most important measured social motives (lit, READ); no project measurement |
|   | | *(2026-11-03 to 2026-11-04: he first said margin from dissolution "isn't a set point", then put it "as far away as we can get"; on 4 November he called it a set point and named it security; 2026-11-07: he holds security as maximized, its value falling as other needs get louder, balanced against the other set points; see G257; 2026-11-12 to 2026-11-14: he made standing two needs, being visibly respectable and being visibly compassionate, and made confidence in one's knowledge a need, Knowledge, while security's line runs through Order and Tending to Nest; see G266 to G269)* |
| **G242** | Power is accurate expertise, read three ways, as the actual results of one's expertise (real), one's own predictions of what is possible (felt) and others' predictions of one's ability (credited); effect is effort times power | **OPEN.** The curator's account (2026-11-04). The literature calls the credited part prestige and the felt part self-efficacy (lit, READ and SNIPPET); ability and motivation mostly add in job performance, by a contested method (lit, READ); overconfidence rather than accuracy bought status in small groups and was not withdrawn when revealed (lit, READ); The human chess proxy is inconclusive with limited constructed sensitivity (S15-TD-B4-C6 in [`THE_TRIPLE_INFERENCE.md`](THE_TRIPLE_INFERENCE.md) §5); it does not establish a causal effort-times-power mechanism |
|   | | *(2026-11-12 to 2026-11-15, the analyst's mapping of this row onto the later structure: credited power is the need to be visibly respectable (G269), felt power became the outlook and then precision inside Knowledge (G267), and what one's means can reach is Capital (G283))* |
| **G243** | Status is fitness in a given environment and so domain specific, and respect is status plus kindness, a willingness to apply CARE to the reader; status is, on the curator's own estimate, the theory's weakest point | **OPEN.** The curator's account (2026-11-04 and 2026-11-06). Status is allocated mainly for benefit to others, and morality earns respect more than warmth (lit, READ), so kindness may be counted twice; the contrast offered against him, status not fading while income does, is a failure to reject on status and may be household size on income, and standing in one's face-to-face group predicts well-being where family income does not (lit, READ); no project measurement |
|   | | *(2026-11-12 and 2026-11-14: the curator holds respect and kindness as two separate needs, being visibly respectable and being visibly compassionate; see G269)* |
| **G244** | RAGE wants something to stop and SEEKING wants something to get, so predation and yearning are SEEKING; anger fires as soon as one's copies are harmed, applied gently to every human and growing with similarity; anger fires when CARE is fired with nothing on the other end, and CARE relies on being used somewhat reactively on both sides, or else anger fires through the welfare trade-off; the welfare-weight account of anger, that anger fires when another puts too little weight on one's welfare, is an application of anger rather than a rival | **OPEN.** The curator's account (2026-11-03 to 2026-11-06). People judged that anger rises when the offender gains less from the harm, across 23 experiments in six cultures, in vignettes rather than felt anger (lit, READ); that anger tracks expected recurrence is one extension of his account, the analyst's; third parties protect in-group victims more, and a category shared with victims raises anger among those who identify with it (lit, READ); experiments found no support for perceived similarity as the source of empathy for strangers and supported nurturance, and anger on another's behalf runs through empathic concern (lit, READ), so care rather than similarity is the variable the evidence supports; no project measurement |
| **G245** | PANIC/GRIEF has one function, to regain a lost connection; a loss leaves the griever's model of the world uncertain, and the response is a blind request for care that draws others near, aware of threat | **OPEN, logic only.** The curator's account (2026-11-04), giving the function left unresolved in G230. An early sort of emotion words places lonely in the neglect subcluster, with alienation and rejection, apart from the subcluster holding sad and grief, though all sit under sadness, which on the analyst's reading leaves room for loneliness as the trigger state and grief as the loss state of this one function (lit, SNIPPET); no project measurement |
|   | | *(2026-11-13: the curator holds PANIC/GRIEF as both the asking and the receiving side of care; see G276)* |
| **G246** | An inference over who carries one's pieces, kin and in-group alike, sets whom each channel serves, its name still pending; copies share genes, carriers carry one's pieces, and active carriers run the same channel; PLAY lowers one's own uncertainty with others, CARE lowers the uncertainty of those already one's own, and LUST adds someone | **OPEN, logic only.** The curator's account (2026-11-03 to 2026-11-04). He found carrier inference and life history theory's somatic, mating and parental effort not quite right as names; kith is the analyst's proposal, made at his request. He called federated inference, belief sharing among agents in active inference, an excellent description of the same ground, while holding his account a little sharper for tying in the functions evolution supplied through Panksepp; no project measurement |
| **G247** | DISGUST, an eighth system on trial, is dislike of inefficiency, of a piece that cannot be fitted anywhere; it follows an inferred desire to harm and moves the reader away from outgrouped, poorly predictive models by withholding attention and inference, the disease-avoidance system applied to social life | **OPEN.** The curator's account (2026-11-04 and 2026-11-06), refining his epistemic disgust of 13 October (HH-DISGUST-GATE and HH-DISGUST-POLICY in [`READER_HEURISTICS.md`](READER_HEURISTICS.md) §4). Disgust tracks an inferred desire to harm with anger held constant (lit, READ); dirt as what an ordering rejects, and devaluation of what resists classification when a slot is demanded (lit, READ and SNIPPET); Panksepp classed disgust as a sensory affect, and a group including his long-time collaborator Burgdorf argues it meets his criteria, a debate still unresolved (lit, READ); disgusting pictures hold the eyes briefly before looking declines over seconds and repeats, so withheld gaze stays contested, as in HH-DISGUST-GATE (lit, READ); the stop that follows is a reader's stopping rule (HH-CLOSE-MODEL in [`READER_HEURISTICS.md`](READER_HEURISTICS.md) §5); The matched human lexical comparison is inconclusive with limited constructed sensitivity (S15-TD6-C10 below); it does not measure the proposed stopping mechanism |
|   | | *(2026-11-11 onward: DISGUST is carried as a channel in every table of the theory thread, and its trigger fit clears its bar in prompted self-reports (S15-W5-IN1-20261107); no ruling of the curator's lifts the words on trial by name; see G270 and G279)* |
| **G252** | Channels fire at graded strength and can fire together; a channel's strength may be the fit of the situation to its trigger, so FEAR is as loud as the predicted harm is strong, with uncertainty layered on top of a prototype trigger (extends G236) | **OPEN.** The curator's account (2026-11-07), the trigger fit offered as a wonder ("I do wonder"). Exposure patients improved when their threat expectancy fell, and surprise alone did not predict outcome (lit, abstract: Pittig et al., 2023); for vivid outcomes such as shocks, choices and willingness to pay were less sensitive to middle probabilities and more to the step from impossible to possible, so possibility rather than probability may set the volume, though felt fear was not measured (lit, abstract: Rottenstreich & Hsee, 2001); exposure may add a competing safety prediction rather than lower the harm prediction (lit, abstract of a review: Craske et al., 2014). Tests: S15-W5 IN1 to IN3 (Crowd-enVENT); Ghost V27 K4 (a constructed-world card whose primary is reported for scale) |
|   | | The source-specific status contrast in openESM 0056 used reported role, leadership and superiority. The role, leadership and superiority comparisons respectively returned could not say, inconclusive, could not say. (test, S15-W6-LD2-0056-20261120) |
|   | | The source-specific status contrast in openESM 0057 used reported role, leadership and superiority. The three rank comparisons were inconclusive. (test, S15-W6-LD2-0057-20261120) |
|   | | *(2026-11-14: FEAR as loud as the predicted harm is not supported in prompted fear reports, where suddenness and attention lean and anticipated consequences do not; see G273)* |
| **G253** | Stress is caused by uncertainty, in his gun example uncertainty about what to do; anxiety is "a light form of fear"; and the curator's 4 November "uncertainty leads to things like anxiety" meant stress (refines G238) | **OPEN.** The curator's account and correction (2026-11-07). Stress tracked irreducible uncertainty about shocks in a task where nothing the person did changed the shocks, which fits his rule and his 3 November "irreducible uncertainty" and adds stress with no decision to make (lit, READ: de Berker et al., 2016); detected control switches off the default passive response to prolonged aversive events, which fits his trained agent, and the paper holds that passivity is the unlearned default rather than a learned certainty that nothing helps (lit, abstract: Maier & Seligman, 2016); in rats, startle boosted by a warning cue and startle boosted by bright light, which the authors call conditioned and unconditioned fear, needed separable structures, the central amygdala and the bed nucleus of the stria terminalis (lit, abstract: Walker & Davis, 1997), and in people an anti-anxiety drug reduced defensive behaviour on approach to a threat but not on departure from it (lit, abstract: Perkins et al., 2009), both against anxiety as a lesser dose of the same FEAR; on the analyst's reading, the tradition behind the second treats anxiety as the conflict of approaching a threat, close to his gun example, which the uncertainty papers call stress; uncertainty as the essence of stress, centred on which strategy to select, about what to do next, is a theory-paper statement of his version (lit, READ: Peters, McEwen & Friston, 2017); the constructed-emotion view denies the shared core he names (lit, READ: Barrett, 2017). Test: Ghost V27 K4 (a constructed-world card whose primary is reported for scale) |
|   | | *(2026-11-13 and 2026-11-14: the curator holds Stress as the leftover, what is unresolved now, in three states, free, bound and resolved, with anxiety as leftover bound in FEAR's shape; see G273 and G281)* |
| **G254** | Set points are never seen, only the efforts that restore them, which let a reader zero in on them more and more precisely; restoring efforts often overshoot | **OPEN.** The curator's account (2026-11-07). On one model, offered in a multi-author review as possibly better than a single set point, body fat is defended only at upper and lower boundaries, with weak or no regulation between, so efforts may locate edges rather than a middle (lit, abstract and one section: Speakman et al., 2011), and on the analyst's reading his comfort space is already a band, so the pressure is on its middle; core body temperature is held by separate loops with their own thresholds (lit, abstract: Romanovsky, 2007); plans made hungry overshoot and plans made full undershoot, so overshoot has a mirror (lit, READ: Loewenstein, O'Donoghue & Rabin, 2003); refeeding overshoots body fat (lit, abstract: Dulloo et al., 1997). Tests: S15-W5 CH4 (chess clock reserves); Ghost V27 K3 |
| **G255** | A set point's precision rises with time spent near it: rich people are soft | **OPEN.** The curator's account (2026-11-07). Occupants of air-conditioned buildings respond about twice as strongly per degree as those of naturally ventilated ones, whose acceptable range is about 70% wider (lit, READ: de Dear & Brager, 1998); in one naturally ventilated building, occupants with different degrees of window control responded differently at the same temperatures, clothing and activity, so precision may track control rather than history (lit, abstract: Brager, Paliaga & de Dear, 2004). Test: S15-W5 SP2 |
| **G256** | A lasting unmet need loses resolution, so it takes extreme stimuli to move it | **OPEN.** The curator's account (2026-11-07), with LUST as his example. Deprived neurons raise their own gain (lit, abstract: Turrigiano et al., 1998), and in visual cortex deprived of one eye, firing fell for two days, which fits, then returned to its set point two to three days later with the eye still closed (lit, abstract: Hengen et al., 2013); ten of thirteen blindfolded volunteers hallucinated within 96 hours (lit, abstract: Merabet et al., 2004); semi-starvation made food a preoccupation while sex drive fell (lit, a secondary account of the Minnesota experiment; Keys et al., 1950, not read); lonelier people showed weaker reward responses to pleasant pictures of people and stronger visual responses to unpleasant ones, in cross-sectional data (lit, abstract: Cacioppo et al., 2009); a search cut short found no well-designed study of desire after long abstinence. His rule is consistent, time near a set point sharpening it and a long deficit far from it dulling it, but on the analyst's reading the standard accounts of adaptation, efficient coding and homeostatic gain, do not use distance from a set point, and both predict sharper sensitivity after a long deficit; with a weak, noisy input efficient coding trades fine detail for sensitivity (lit, abstract: Atick & Redlich, 1990), which could keep the lost resolution but not the need for extreme stimuli. What reads distance from a set point is open. Tests: S15-W5 SP3; Ghost V27 K3 |
| **G257** | Security is maximized, its value falling as other needs get louder, and the balance across needs is the control (refines G241) | **OPEN.** The curator's account (2026-11-07), answering whether security is a defended set point or a plain preference for more; the substance matches his 3 November account (G241). A falling value and a defended set point both predict less risk-taking the further behind one is; S15-W5 MD3 (TD3) reports, beside its primary, the slope below zero minus the slope above it, where a positive contrast, risk-taking falling faster with each point behind than it rises with each point ahead, favours a defended set point, a contrast near zero a falling value, and a negative one a rival's pattern (house money if both slopes are positive, break-even if the slope below zero is negative). Test: S15-W5 MD3 |
|   | | *(2026-11-11 to 2026-11-15: security's defended part descends to Nest (G268); on the analyst's reading its maximized part is Capital, called Freedom until 2026-11-15 (G283))* |
| **G258** | DISGUST may be SEEKING's opposite, with PLAY, LUST and CARE on a loop | **OPEN, logic only.** The curator's hypothesis (2026-11-07). Panksepp grouped LUST with SEEKING, RAGE and FEAR as ancient systems and CARE, PANIC/GRIEF and PLAY as social ones, a grouping by evolutionary age (lit, READ: Montag & Panksepp, 2017), and did not count DISGUST as a primary system (lit, opening text: Panksepp, 2007), a cost to the channel rather than evidence against the loop; dopamine depletion left disgust reactions essentially unchanged (lit, abstract: Berridge, Venier & Robinson, 1989), and a bitter taste raised dopamine over minutes in the accumbens core and prefrontal cortex but not reliably in the shell (lit, abstract: Bassareo, De Luca & Di Chiara, 2002), while within milliseconds tastes of opposite valence moved accumbens dopamine in opposite directions (lit, abstract: Roitman et al., 2008), so the two are separable and DISGUST's oldest trigger can turn SEEKING up on the slower timescale; disgust sensitivity correlated -0.46 with sensation seeking (lit, abstract: Haidt, McCauley & Rozin, 1994), and a disgust expression narrows the senses where a fear expression widens them (lit, abstract: Susskind et al., 2008), in his favour; curiosity draws people toward aversive outcomes such as shocks (lit, abstract: Hsee & Ruan, 2016), against; looking away from disgusting images persisted over 24 exposures (lit, abstract: Dalmaijer et al., 2021), in his favour |
| **G259** | CARE's top word is about concern; love may be long-term mutual appreciation, his "current best guess", offered instead of "a sort of recursive updating that involves care and requires care" | **OPEN.** The curator's account (2026-11-07), refining G229, with his "top four" read as "top word". In photo-viewing scans, romantic and maternal love deactivated a common set of regions associated with negative emotion, social judgment and mentalizing (lit, abstract: Bartels & Zeki, 2004); long-term intense love engaged the ventral tegmental area and dorsal striatum, SEEKING's dopamine circuit, with attachment regions, and the paper names no region as mentalizing, though the angular gyrus, part of the temporo-parietal junction, appeared against a close friend (lit, READ: Acevedo et al., 2012); the percentage he half-remembered is from a survey: 40% of a US random sample and 29% of a New York sample married over ten years reported being very intensely in love (lit, abstract: O'Leary et al., 2012); parents watching their own infants engaged a caregiving network that includes mentalizing regions (lit, abstract: Abraham et al., 2014), and a partner's name flashed below awareness recruited regions for representing self and others (lit, abstract: Ortigue et al., 2007), so, on the analyst's reading, whether love uses mentalizing may depend on the task |
| **G260** | The everyday word scales are a display aid for ToMpathy, not part of the analysis (refines G236) | **OPEN, adopted as the working position.** The curator (2026-11-07): "Word scales are barely even a working tool", meant as "a visual indicator when someone highlighted over that particular drive". The word-norm and substitution results constrain that display, not the channels (S15-TD4-C2, S15-TD5-C2) |
| **G266** | The needs are six inherited targets: Knowledge, Nest, Belonging, being visibly respectable, being visibly compassionate, and the body; each is kept in a band, is never seen directly and is known to its owner only by its miss; nothing learned sets a need's target, and a gap that stays open keeps the learned layer being rebuilt (supersedes the list in G241) | **OPEN.** The curator's structure as the theory thread records it (rounds of 2026-11-11 to 2026-11-15; names ruled 2026-11-14). Inherited reference levels at the top of the hierarchy, tied to reorganization, are Powers's (lit, abstract: Powers, 1973); preferred states as homeostatic settling points are Solms's (lit, READ: Solms, 2019); what he adds to both is needs beyond the body. On the body, naturally ventilated buildings show a larger outdoor-to-neutral-temperature slope than air-conditioned ones in an observational comparison (test, S15-W5-SP1-H2-20261107), and first-play risk-taking is lower further below the starting score and does not rise with surplus (test, S15-W5-MD3-20261107); neither identifies a set point, and no project measurement bears on the five needs beyond the body |
|   | | *(2026-11-16 to 2026-11-19: the needs are now named Competence, Meaning, Belonging, Respect, Compassion and the body (G305); the body band holds seven (G306); the curator holds that the needs are not independent and has given the question to the theory thread (G317))* |
| **G267** | Knowledge is confidence in one's map and in one's plans, not the amount known: "Maybe the need isn't knowledge, but the need is confidence in my knowledge"; too little fit is confusion and perfect fit is boredom; the outlook, the thread's word for confidence that open gaps can be closed, is retired into it ("It's just precision, I guess.") | **OPEN.** The curator's account (2026-11-14, morning and afternoon), reversing G241's "certainty" as no set point. Precision is the confidence afforded a belief (lit, READ: Solms, 2019), and the confidence placed on a ranking of plans is precision over policies (lit, abstract: Friston et al., 2015); an agent's estimate of its own action model's fitness is close to his wording, and its authors make it valence where he makes it a need (lit, abstract: Hesp et al., 2021). On the analyst's reading confidence is cheap if one stops looking, so SEEKING has to be pulled to where confidence can grow. No project measurement |
|   | | *(2026-11-19, Round 29: this need is named Competence, its definition unchanged; the curator holds status as relative competence; see G305 and G315)* |
| **G268** | Nest is how predictably good the things and people that carry one's models are; it descends from security, the margin from dissolution, through Order, External action and Tending, and absorbs what G241 called those in one's care | **OPEN.** The curator's naming (2026-11-14: "I'm okay with nest."), the definition from the thread's round of 2026-11-11. Niche construction is the nearest published construct (lit, abstract: Constant et al., 2018). The analyst's glosses, not ruled on: meaning is how it feels in band and purpose is its forecast. No project measurement |
|   | | *(2026-11-18, Round 28: this need is named Meaning, its definition unchanged; 2026-11-19, Round 30: a defended floor with no ceiling that rises over a life, never traded away by choice; see G305 and G313)* |
| **G269** | Being visibly respectable (other people's read of what one can do) and being visibly compassionate (their read of what one intends) are needs held in other minds, and Belonging (being liked and kept) is the third such read; each has a too-much side, the wish being to be correctly seen (reverses G241's "standing" as no set point and splits G243's respect) | **OPEN.** The curator's rulings (two variables, 2026-11-12; names, 2026-11-14: "Visibly respectable is fine.", "Visibly compassionate is fine."). Person-perception research separates morality, competence and sociability (lit, abstract: Goodwin, Piazza & Rozin, 2014); dominance and prestige are distinct roads to rank (lit, abstract: Cheng et al., 2013). No inventory of wants has a clear item for being seen as compassionate (the analyst's survey of the need inventories). No project measurement |
|   | | *(2026-11-19, Round 30: the two visible needs are named Respect and Compassion; see G305)* |
|   | | *(2026-11-15: the two visible needs are read as rank among the people around a person, and Knowledge and the body against the world; see G295)* |
| **G270** | The channels are nine, Panksepp's seven with DISGUST and SHAME; the curator's rule for admitting one is a tissue study; pride, guilt, embarrassment, contempt, gratitude, jealousy, surprise and anxiety are placed without rows: pride is a slope on a need with an inherited display, guilt is CARE's alarm, embarrassment is SHAME inside a play frame, contempt is a level left by anger, gratitude is the second index rising (G275), jealousy is constructed, surprise is SEEKING's interrupt and anxiety is leftover bound in FEAR's shape | **OPEN.** The curator's rulings across the rounds of 2026-11-12 to 2026-11-15, the last being "Shame is a fucking channel." The thread found a causal cell-level study for seven of the nine; PANIC/GRIEF rests on a 1981 stimulation study, DISGUST on a brainstem reflex and one patient, and SHAME's cells are for yielding after forced losses (lit, abstracts, cited in the theory thread's state file). No tissue has been found for pride |
|   | | The two status diaries completed the registered comparison of chronological half-slopes. No verdict. No qualifying correlation with a complete draw interval. (test, S15-W6-PSD3-CHRONOLOGICAL-HALVES-20261122) |
|   | | ISO1 completed on both diaries with the registered all-pairs and shorter-gap comparisons. 0057 undecided; 0056 undecided (test, S15-W6-ISO1-20261122) |
|   | | PSD2 completed on both diaries with the registered all-pairs and shorter-gap comparisons. 0057 {'cooccurrence': 'undecided', 'falls': 'consistent across gap rules'}; 0056 {'cooccurrence': 'undecided', 'falls': 'consistent across gap rules'} (test, S15-W6-PSD2-20261122) |
|   | | The two status diaries completed the comparison of shame after admiration and criticism. The pooled reading was supports. supports (test, S15-W6-PSD1-20261122) |
|   | | People in two status diaries rated how proud and enthusiastic they felt and whether others admired them. Both feelings were fitted to the same interaction reports and status events. The pooled difference in log-odds slopes was 0.215 (95% interval 0.170 to 0.259). The registered difference was at least 0.10 with its interval above zero. Cochran's Q was 0.888 on one degree of freedom. The registered pooled reading was supports. (test, S15-W6-PRD1-20261121) |
|   | | *(2026-11-18 and 2026-11-19: guilt and pride stay labels and are out of the channel tests (G308); embarrassment is out of SHAME's stand-ins and is SHAME with a little PLAY (G311); feeling words are kept as mixes of channels (G312); the curator's sentence that PANIC/GRIEF should be called sadness was pending in that record and was confirmed on 2026-11-20 (G305))* |
| **G271** | A trigger is a change of a certain shape on a need, and any channel can serve any need; which channel fires follows from what just moved and what can be done about it; a need pushes by how far off it is and a trigger answers how fast it is moving, so slow drift fires no channel and only adds to the leftover; a set of such slopes across the needs is an appraisal, with no further name, and for each need it carries which way the need moved, by whose doing, and whether it has happened yet (refines G237) | **OPEN.** The curator's account (2026-11-12 to 2026-11-15), the word appraisal accepted on 2026-11-15, the three items per need accepted the same day and a separate summary name declined ("it's an appraisal"). This is appraisal theory's table reached from the side of the needs: that literature has the checks, among them motive consistency, agency and probability (lit, abstract, read by a helper: Roseman, 1996), and no fixed list of needs under them. Across four prompted emotions the frozen trigger-fit index adds a positive descriptive association with reported intensity, and only RAGE and DISGUST clear their separate bars (test, S15-W5-IN1-20261107; human Crowd-enVENT prompted self-reports). The supplied pre-flight suggested better near-twin separation from words than from the writer's ratings. The complete qualified-source comparison now supports that advantage under the frozen learners (test, S15-W6-IN13B-COMPLETE-20261116), while lexical cues, learner capacity and prior exposure prevent identifying subject matter as the causal carrier. The full appraisal profile independently confirms individual rated-feature contrasts on held-out writers (test, S15-W6-IN13A-COMPLETE-20261116); neither comparison identifies biological channels. Tests: S15-W6 IN13; ToMpathy TP11 and TP13 The complete fourteen-feeling by six-event diary map is filed as observational secondary coefficients with nominal intervals, not a causal channel partition (test, S15-W6-ES1-SECONDARY-SET-0057-20261117; human openESM0057 interaction reports, exact-program joint fits and full fresh replay). The available twelve-feeling map is fully repeated in member0056, with the same observational limits; missing loneliness/exclusion items prevent the joint-primary replication. (test, S15-W6-ES1-REPLICATION-0056-20261118; human diary reports, exact-program joint fits and full independent replay). |
|   | | The anxiety-minus-sadness contrast was -0.071 [-0.213, +0.067] in diary 0056 and +0.039 [-0.088, +0.162] in diary 0057. Both all-gap intervals and both short-gap intervals included zero. Descriptive rating form. (test, S15-W8-DRV2-DN) |
|   | | For sadness, fear and interest, the interval for the gap between the leading need and the next included zero. No need met the ranking criterion for these feelings. Anger had no estimable pooled ranking. Need ratings and feelings were reported together. Shared bad days and item noise affect their weights. A clear lead does not establish an exclusive mechanism, and an uncertain ranking does not establish equal weights. (test, S15-W8-NKY1-DN) |
|   | | *(2026-11-18 and 2026-11-19: triggers are graded, with no single feature required (G308); a moment is a profile over the nine channels and not one label (G310))* |
|   | | *(2026-11-15, later rounds: comparison is how some needs are read and is not an item of the appraisal (G295); the third thing carried per need now reads happened, or still to come, and the curator keeps it provisionally; the four washes are held as settings on the loop around the appraisal (G299))* |
| **G272** | A channel has three ways in: its trigger, leftover that has taken the trigger's shape, and a summons from a fluency that supplies an imagined trigger | **OPEN.** The curator's account (the rounds of 2026-11-12 to 2026-11-14). People choose to raise anger before a confrontation, and it helps only there (lit, abstract: Tamir, Mitchell & Gross, 2008). Tests: S15-W6 IN14 (what a recalled feeling leaves in the next rating); Ghost V30 family L (a constructed-world map) |
| **G273** | FEAR stays one line: a triggered program for a threat that is close and coming fast, with learned brakes; alarm is the default and safety is what is learned; anxiety is leftover bound in FEAR's shape; and attention being grabbed is, on his reading, an effect of FEAR and not part of its trigger (refines G252 and G253) | **OPEN, with the predicted-harm account of G252 not supported in prompted reports.** The curator's rulings (2026-11-14; attention, 2026-11-15). In joint item models on fear reports, exploratory re-use, consequence anticipation is against (0.007305 [-0.078907, 0.085389]) and own control is against (-0.007340 [-0.091105, 0.076582]), while suddenness (0.119254 [0.017528, 0.225854]) and attention (0.109010 [0.023751, 0.207202]) are inconclusive (test, S15-W5-IN5-BACK-HALF-20261111 item rows; human Crowd-enVENT prompted self-reports). Appraisal research rates attentional activity as a dimension of the event (lit, abstract, read by a helper: Smith & Ellsworth, 1985), while threat research treats capture of attention as something a threat does (lit, abstract, read by a helper: Öhman, Flykt & Esteves, 2001), so a self-rated item cannot tell his reading from the other. Anxiety as an answer to distant and unknown threats is the literature's split (lit, abstract: Cognition and Emotion, 2023, doi 10.1080/02699931.2023.2184775). Tests: IN11 (carried into S15-W6); S15-W6 IN14; Ghost V30 family E |
|   | | *(2026-11-18 and 2026-11-19: the status check is a later check on RAGE and FEAR, and the curator now holds that RAGE and FEAR may be separate and fire together (G309); anxious is entered as FEAR with predicted grief, his and open (G312))* |
| **G274** | SHAME is a channel, fired by a drop in how one is seen that falls below what one forecast and cannot be contested; it is built from infant signals that draw CARE; guilt is CARE's alarm, aimed at someone one has hurt; embarrassment is SHAME inside a play frame; pride is the claim rising, a slope with no row | **OPEN.** The curator's rulings (2026-11-12, 2026-11-13 and 2026-11-15); the trigger wording is the analyst's, from animal work in which a forced loss engages the circuit and reinforces retreat (lit, abstract: Cell, 2023, doi 10.1016/j.cell.2022.12.033). The label shame in a report is this channel, not the need moving down: the analyst's Round 18 mapping, which paired shame with pride as one need going down and up, was corrected by him. Shame and guilt prompts are separated inconclusively by the rated items (S15-IN9-ITEMS above). Test: S15-W6 IN13 (the guilt and shame pair) The completed diary primary supports a stronger within-person shame association with criticism than with being ignored at the registered bar (test, S15-W6-ES1-PRIMARY-0057-20261117; human openESM 0057 interaction reports, exact-program joint fits and full independent replay). Same-prompt self-report does not identify forecast violation, contestability or a biological channel. A separate declared diary secondary supports a stronger admiration association with pride than with relaxation (test, S15-W6-ES1-D-0057-20261117; human openESM 0057 reports, exact-program common-panel fits and full fresh replay). Relaxation is the single comparator; a causal slope and channel identity remain unresolved. The predicted stronger shame criticism-minus-ignored contrast among usually respected people is not detected in the completed moderator; usual respect is not a measured forecast (test, S15-W6-ES1-SECONDARY-SET-0057-20261117; same human diary, exact-program joint interactions with full replay). The available shame and pride contrasts recur in member0056, while usual-respect moderation is again not detected. This is not a replication of the missing loneliness half or evidence of participant independence. (test, S15-W6-ES1-REPLICATION-0056-20261118; human diary reports, exact-program joint fits and full independent replay). |
|   | | *(2026-11-19, Rounds 29 and 30: SHAME's working trigger is a decrease in competence, with no one present required; embarrassment is a different thing; guilt and shame are treated as kind of the same thing; see G311)* |
| **G275** | CARE adds another person's gaps to one's own, each weighted by a kith index that stays under one: "we sum their set point differences with ours next to ours with a weight"; there are two indexes per pair, one's own for the other and one's read of the other's for oneself; reciprocity is "a special kind of trigger for care" that reads the second, so CARE fires more easily toward someone in whom it detects care; gratitude is the feeling of the second index rising and not of rising similarity; parental care is not one-way, a presumption of incompetence excusing the child's side; adoptive parents show CARE started without kinship ("The key is adopted parents.") (refines G229, G244 and G246) | **OPEN.** The curator's account (2026-11-13 to 2026-11-15). Gratitude followed the change in a welfare trade-off ratio with its level held, and giving followed the level (lit, READ: Smith et al., 2017); in two larger experiments benefit value was the consistent predictor and the valuation measure explained little (lit, a helper's read of the paper: Forster et al., 2017). A helper's intent drives gratitude and not indebtedness (lit, abstract, read by a helper: Chan et al., 2025, a registered replication), and perceived responsiveness predicts gratitude (lit, abstract, read by a helper: Algoe, Haidt & Gable, 2008), in his favour. Against a clean reading of detection, people who care for a partner project that care onto the partner (lit, abstract, read by a helper: Lemay & Clark, 2008). A mother's reward regions respond to her own infant's happy face, and preterm infants with low vagal tone received less maternal behaviour (lit, abstracts, read by a helper: Strathearn et al., 2008; Feldman & Eidelman, 2007), so an infant's return is registered. Generosity did not fall with social distance outside a US sample (lit, READ: Tiokhin et al., 2019), against a fixed gradient. No source on disk has closeness ratings. Test: ToMpathy TP15 |
|   | | All four same-minus-other intervals include zero. The data leave the relative strength of matching and nonmatching feelings unresolved. angr, same minus other = -0.00976614 [-0.0386549, 0.02047] (200 people). (test, S15-W8-TWO3-R48) |
|   | | In parents’ evening reports, the child-distress contrast between parental worry and anger was supports. The same adult supplied both ratings. (test, S15-W6-LB3-0072-20261120) |
| **G276** | PANIC/GRIEF is both the asking side and the receiving side of the care pair: it answers a drop that has already happened and that only someone else can undo; shown, it lowers respectability and buys Belonging, and buys Knowledge through appreciation (refines G245) | **OPEN, logic only.** The curator's account (2026-11-13: "It's both"). Being carried calms infants and pups in a coordinated response, and hand-holding calms threat responses in proportion to the bond (lit, abstracts, cited in the thread's state file); neither is shown to live in this channel's circuit. Its Crowd-enVENT trigger fit did not clear its bar (test, S15-W5-IN1-20261107) The corresponding diary loneliness contrast, being ignored over criticism, is not detected and does not reach its practical bar; the analyst's predicted double split fails in this source (test, S15-W6-ES1-PRIMARY-0057-20261117; human openESM 0057 interaction reports, exact-program joint fits and full independent replay). This result concerns the reported-feeling proxy and does not identify or rule out the proposed circuit. |
|   | | The pooled third-day change was +0.049 within-person standard deviations (95% interval -0.024 to +0.122). It met neither the rise nor the fade criterion. The study cannot distinguish a steady level from smaller changes. (test, S15-W8-SAD1-DN) |
|   | | *(2026-11-19, Round 30: the curator says this channel should be called sadness; the 2026-11-20 ruling confirms SADNESS for new rows; historical records keep their wording; see G305)* |
| **G277** | PLAY fires when nothing else is loud and there is surprise on offer that one expects to resolve; any loud channel shuts it; its signal is laughter; it teaches when yielding is safe; mockery is its mildest use on SHAME ("mockery is almost kind"); the idle mind turns to "whatever's currently bound in your free energy", not to play (refines G194, G195 and G264) | **OPEN.** The trigger wording is the analyst's; the brake and the rest are the curator's (2026-11-12 to 2026-11-14). A predator's odour abolished play in young rats for days and a day without food cut it (lit, abstracts, cited in the thread's state file). A quiet threat is an ingredient and not a brake: mishaps are funnier close and tragedies funnier at a distance (lit, abstract, read by a helper: McGraw et al., 2012), and incongruity alone does not separate what is funny from what is not (lit, abstract, read by a helper: Warren & McGraw, 2016). The completed matched meeting comparison supports its held-out prediction bar with elapsed laughter history, while the no-history arm is inconclusive and act-type intervals are unsupported. The inherited label can overlap laughter, so this does not identify surprise, a causal trigger or a channel brake (test, human conversation process records, exact-program readout, S15-W6-LA6-COMPLETE-20261119). ToMpathy TP13 remains a separate test |
|   | | In ICSI, the largest acoustic group accounted for 37.7% of held-out laughs. It averaged 1.00 bursts and 0.95 seconds of annotated duration. In AMI, the largest acoustic group accounted for 49.1% of held-out laughs. It averaged 1.00 bursts and 0.60 seconds of annotated duration. AMI component 3 had no held-out laughs from which to report a profile or select an example. Two selected moments show what a group can look like. They cannot establish what usually happens. ICSI excludes laughter mixed with speech within the annotated utterance, which may be a kind of its own. (test, S15-W8-LGH9-DN) |
|   | | With the half-second window, the within-laugher coefficient was +0.085 (95% interval +0.020 to +0.152) in ICSI and -0.037 (95% interval -0.127 to +0.047) in AMI. All three ICSI intervals were positive. All three AMI intervals included zero. The earlier negative association did not reproduce across both corpora. (test, S15-W8-LGH8-DN) |
|   | | Zero of three registered diaries met both anxiety checks. In the one estimable registered diary, anxiety predicted lower interest and higher play. The study therefore supplies no eligible contrast for the switch. (test, S15-W8-PBK2-DN) |
|   | | The ICSI held-out within-speaker coefficient was -0.125 (95% interval -0.226 to -0.016). All three held-out intervals lay below zero. All three descriptive ICSI intervals using all eligible laughs included zero. The AMI held-out within-speaker coefficient was -0.073 (95% interval -0.149 to -0.001). All three held-out intervals lay below zero. The earlier ICSI component made up about 4.2% of held-out laughs. Its targets’ mean speaking share fell by about 8.2 percentage points. These descriptive statistics and its six acoustic means come from previously released tables; they have no registered intervals. ICSI, heldout, voicing model 1 = -0.125239 [-0.226345, -0.0164268] (52 people). (test, S15-W8-LGH6-R48) |
|   | | The timing of isolated laughter after a joke tag differed across the held-out ICSI acoustic groups beyond the shuffle threshold. (test, S15-W7-LGH4-ICSI-CONTEXT) |
|   | | Acoustic groups crossed the shuffle threshold for 3 of 4 registered meeting-context facts. (test, S15-W7-LGH3-ICSI-CONTEXT) |
|   | | In the ICSI meetings, acoustic groups differed in whether the laugher was speaking and whether somebody else joined. The density check and restricted component returns leave the proposed laughter kinds open. (test, S15-W7-LGH1-ICSI-20261122) |
|   | | The three-diary fear-minus-sadness contrast was 0.191 (95% interval 0.153 to 0.228). Cheerfulness in a randomized depression trial, parent-child fun and student silliness are different experiences. The student model has three additional situation controls. These same-person mood ratings cannot establish a causal fear threshold. (test, S15-W6-BT-PBK1-0010-20261121) |
|   | | Two diaries compared how fear and sadness accompanied play. The pooled fear-minus-sadness slope was 0.100 (95% interval 0.052 to 0.147). The registered prediction was below zero. Silliness and parent-child fun are different self-reports. The silliness fit retains expectedness, importance and pleasantness as additional controls. A slope cannot identify a fear threshold. (test, S15-W6-PBK1-20261121) |
|   | | The target’s adjusted share of speech was 2.90 percentage points higher after leaving a laugh unjoined (95% whole-meeting interval 1.06 to 4.61). The registered prediction was a lower share. Remaining silent during the laugh may reflect turn timing or attention. Neither intended address nor mockery was observed. (test, S15-W6-LA8-BG-20261120) |
|   | | In the selected meetings, AMI social utterances had higher odds of coinciding with the matched laughter label than information exchange. The odds ratios were 5.97 with prior laughter in the model and 5.63 without it. The two models supplied 20 nonreference intervals in total. Corpus annotation systems describe different speech functions. The matched label can include laughter already underway. Timing and topic do not identify the speaker’s intent or the cause of laughter. ICSI coefficients use the AMI information-exchange reference, so they combine differences in corpus and speech function. The full-source pilot projected a cost above the allowance. (test, S15-W6-LA9-MEASURED-20261120) |
|   | | The 12 ordered pairs ranged from 0.37 to 0.71 single-target laughs per target floor minute. The adjusted direction reversed with a different allocation of ambiguous laughs for industrial designer to marketing expert. That pair receives no verdict. Timing identifies a candidate target. Intended address, perceived rank, mockery and what others understood were unobserved. Roles were assigned for a design exercise. (test, S15-W6-LA7-BG-20261120) |
|   | | Registered readings in 0076 were 29 supports. Stress and playfulness are self-reports. Who a person meets and which interactions they report can influence the association. (test, S15-W6-LB4-0076-20261120) |
|   | | Registered readings in 0070 were 26 supports, 27 inconclusive, 28 inconclusive. One person rated the situation and their feeling. Sampling included sensor-triggered prompts. (test, S15-W6-LB4-0070-20261120) |
|   | | After additionally matching utterance length, for both windows and both feature sets, prediction remained below the registered area of 0.60. (test, S15-W6-LA6-SL-20261120) |
|   | | After excluding ongoing laughter, both windows and both feature sets left prediction at the registered area of 0.60 inconclusive. (test, S15-W6-LA6-S-20261120) |
|   | | *(2026-11-19: there are no general brakes; PLAY turns itself off, keyed to a lot of FEAR and not to any loud channel (G310); the curator's laughter account is restated under G264 in [`THE_TRIPLE_INFERENCE.md`](THE_TRIPLE_INFERENCE.md) §4)* |
| **G278** | LUST is fired by an opening with novelty, by a rise in standing, upward only, and by another's rising interest, with hormones setting the strength; it turns DISGUST down, narrows attention to one person, spends respectability and buys Nest | **OPEN, logic only.** The curator's account (2026-11-12 to 2026-11-14), stated at the level of mechanism. The nearest published trigger-and-brake account has one excitation system and two inhibition systems (lit, abstract, read by a helper: Bancroft & Janssen, 2000); a novel stimulus restores arousal after habituation (lit, abstract, read by a helper: Koukounas & Over, 2000); induced arousal lowers disgust (lit, abstract, read by a helper: Borg & de Jong, 2012), which fits DISGUST braking only when it comes first; conditioning of arousal to arbitrary cues in people is called neither numerous nor robust (lit, abstract, read by a helper: Brom et al., 2014), which narrows a learned summons for this channel; eight replications of mating-cue effects on spending and risk failed (lit, abstract: Shanks et al., 2015). No text corpus carries a writer's own rating for it |
|   | | *(2026-11-19: five proposed triggers, and LUST riding in with every channel but CARE; see G316)* |
| **G279** | SEEKING is always on and can serve any need; it suggests where attention should go and runs attention when attention is not being directed. RAGE answers a sudden drop that pushing might recover, and when it fails it lowers both social reads. DISGUST can be aimed at a part of oneself and closes that part of the self-model; contempt is a level, what is left of anger once one's index for a person has settled low (refines G244 and G247) | **OPEN.** The curator's account (2026-11-12 to 2026-11-14). RAGE and DISGUST clear their bars in prompted self-reports (test, S15-W5-IN1-20261107). Curiosity peaks at middling confidence, a shape that depends on causal structure and on the expected value of the answer (lit, abstracts, read by a helper: Dubey & Griffiths, 2020; Marvin & Shohamy, 2016). Contempt as an absence of respect that can grow out of anger is published (lit, abstracts: Gervais & Fessler, 2017; Fischer & Roseman, 2007) The completed diary secondary supports a stronger anger association with criticism than with the average of being ignored and sidelined (test, S15-W6-ES1-C-0057-20261117; human openESM 0057 interaction reports, exact-program joint fits with full fresh replay). This observational contrast does not measure pushing, recoverability or a biological circuit. The declared criticism-versus-neglect anger contrast also clears its bar in member0056, without measuring controllability or a circuit. (test, S15-W6-ES1-REPLICATION-0056-20261118; human diary reports, exact-program joint fits and full independent replay). |
|   | | Registered readings in 0063 were 32 supports, 33 supports. Appreciation was asked in company. A worker's general appraisal of an occasion can influence every rating. (test, S15-W6-LB6-0063-20261120) |
|   | | *(2026-11-18 and 2026-11-19: RAGE fires on a sudden drop in anything, does the blaming, narrows inference onto the person who caused the problem and dives into that person's vulnerabilities (G309); SEEKING is both always on and an episode, with enthusiasm its hallmark and hope SEEKING plus something, and contempt's expression is now placed with SHAME, all his and open (G312))* |
| **G280** | Feeling reports the slope and not the payoff: pleasure is a gap closing faster than forecast, joy is PLAY's own feeling and contentment is little leftover with safety on, so "there is no such thing as happiness"; people only feel the miss; the theory thread's proposal, awaiting his ruling, is that feelings follow the slope and acts follow the level (refines G237) | **OPEN.** The curator's account (2026-11-14); the slope-and-level proposal is the analyst's. Momentary happiness in a gambling task followed recent expectations and prediction errors and not earnings (lit, abstract: Rutledge et al., 2014), and the next choice in the same game follows distance from the play start more than recent prediction errors (S15-RR3 above), which measures choices and not feelings. Test: S15-W6 DC1 |
|   | | All three held-out coefficients have positive lower bounds. The scale-end check and the two-rate fit retain the direction. All players, one fading rate = 0.00300221 [0.00248818, 0.003528] (12715 people). (test, S15-W8-ACC1-R48) |
|   | | **Audit, undecided.** The three observed slopes exceeded the shuffled comparisons. Only one of five simulations with no acceleration met the required upper bound on false positives. (human game and simulated controls, [S15-W11-TAUD-S15-W8-ACC1-R48](../exchange/r48/W11-TAUD-S15-W8-ACC1-R48.md)) |
| **G281** | Stress is the leftover: what is unresolved right now, the gaps no answer is handling; each piece is free (nothing has caught it), bound (it has a trigger's shape and a channel is holding it) or resolved (a plan has it: "A plan is resolved energy."); it is neither arousal nor FEAR; the nearest quantity in print is what is left of variational free energy after inference (refines G238 and G253) | **OPEN.** The curator's account (2026-11-13 and 2026-11-14), the free-energy mapping the analyst's and accepted by him on 2026-11-14. Unfulfilled goals caused intrusive thoughts during an unrelated task and a plan removed them (lit, abstract: Masicampo & Baumeister, 2011); unfinished laboratory tasks are resumed more often but not remembered better (lit, abstract: Ghibellini & Meier, 2025), so the pull shows as intrusion and resumption, not recall. The analyst found no paper tying stress to the level of variational free energy. In constructed worlds a count of open gaps and their total are not told apart in most cells (sim, Ghost V29 Q3; a miniature, not a human marker). Tests: S15-W6 RW1 and IN14; ToMpathy TP16; Ghost V30 families K and L |
|   | | *(2026-11-19: the three states stand and schemas bind nothing; the curator's Round 30 statements on binding by a fluency, Stress as the last gauge under the needs and the error on identities are open and put to him; see G314)* |
|   | | *(2026-11-15: what is left over is colored, carrying into the next thing and fading; see G296)* |
| **G282** | An outer loop surrounds the learned layer; its one rule is to leave nothing unresolved; it reads Stress and can move only directed attention and the arrangement of what has been learned; free energy is in that sense "somehow paradoxically at the very top of everything. And also it's the residual at the same time." | **OPEN, logic only.** The curator's account (2026-11-14). It is Powers's reorganization with attention pointing it: the highest reference levels are inherited and associated with reorganization (lit, abstract: Powers, 1973), which changes control parameters at random while error is sustained (lit, READ: doi 10.3389/fpsyt.2020.00624). Test: Ghost V30 family N |
|   | | *(2026-11-15: the background rearranges and does not decide, and memory search drifts or is steered; see G297)* |
| **G283** | Capital, which the thread called Freedom and then the stock, is the world arranged so that the most future actions stay available ("it's arranging things such that it leaves the maximum number of future actions available, and that often divides down into transferable resources"); it is context arranged ahead of need ("It's prearranging context. That's the fluency."), and it includes what is built in other people ("teaching your children to be compassionate to their elders"); it is not a need and has no trait; it has no upper band, and every goal wants it; it is sold through commitments ("everything is earned by giving freedom up"); the curator withdrew the name Freedom and took the name Capital on 2026-11-15 ("Capital is fine.") (refines G242 and G257) | **OPEN.** The curator's account (2026-11-13 to 2026-11-15) and withdrawal of the earlier name (2026-11-15: "The word freedom doesn't make sense anymore."). The formal construct is empowerment, how many futures one's actions can reach (definition from memory; no abstract available: Klyubin, Polani & Nehaniv, 2005); in active inference agents also maximize the entropy over outcomes and so keep their options open (lit, abstract: Schwartenbeck et al., 2015); and players of a creative game were driven to make objects that let them make more objects (lit, abstract: Brändle et al., 2022, a preprint). His example of raising children is what sociology calls social capital, obligations and norms held in other people (from memory: Coleman, 1988). The analyst's objection, not ruled on: the formal measure counts the futures that can still be reached and not the actions, and people close options on purpose. On the analyst's reading, the quantity G257 held to be maximized is Capital, while the defended part of security descends to Nest. No project measurement |
|   | | *(2026-11-15, 12:12 PST: the curator rewords Capital as the range of futures still within reach and calls it the sibling of epistemic foraging, one physical and one a confidence in prediction; this takes up the analyst's objection in the row above, that the measure counts futures and not actions)* |
| **G284** | Attention is the directed kind and is where consciousness is; it cannot be spent, and effort is the energy spent on inference at the attended place; it settles between needs by focusing one, by holding a fluency as a filter ("you might be a hungry guard, but you wouldn't be a sleepy guard because of your honor"), or by leaving them so that the loudest wins; there is no queue (extends G239) | **OPEN.** The curator's account (2026-11-12 and 2026-11-13). The literature's names for the three are biased competition, goal shielding and normalization (lit, abstracts, cited in the thread's state file). In ToMpathy's engine a word-surprisal reading of where writers stop beat its baseline by 0.0165 [0.0081, 0.0241] against a bar of 0.02, a miss (ToMpathy scoreboard at d49be5f; not a Sounding Line claim) |
|   | | The median writer ratio was 0.835 (95% whole-writer interval 0.611 to 1.072). The registered bar was 1.5 or more with the interval above 1. Reading: inconclusive. The logs time recorded document changes. Composing, cursor use, and interface mechanics can all lengthen a pause. The events do not directly measure attention. (test, S15-W6-WLG2-20261121) |
|   | | The median writer ratio was 3.257 (95% whole-writer interval 2.834 to 4.186). The registered bar was 1.5 or more with the interval above 1. Reading: supports. The logs time recorded document changes. Composing, cursor use, and interface mechanics can all lengthen a pause. The events do not directly measure attention. (test, S15-W6-WLG1-20261121) |
|   | | *(2026-11-19: attending biases the weightings, and attention is a transformation over the features of a moment and not a weight on single features; see G310)* |
|   | | *(2026-11-15: attention is schema swapping, the brain's rhythms are held only as its marker, and flow is expertise running with few swaps; see G298)* |
| **G285** | Emotionality, and Neuroticism likewise, is sensitivity to drops on the needs ("It's sensitivity. It's not just trigger strength. It's the sensitivity to drops."); it may sit in the channels' triggers or in "the precision on the set points", and in the second case it would also show in how a person applies her learned answers; PLAY is exempt, since it "kind of flags its own free energy as not a problem"; the curator holds that this one setting also explains meeting more problems and carrying mood over; the other traits are where targets sit: Openness on Knowledge, Conscientiousness on Nest, Extraversion on Belonging and visibly respectable, Honesty-Humility on visibly compassionate, and Agreeableness on visibly respectable with an asterisk | **OPEN.** The curator's rulings (2026-11-14 and 2026-11-15), the later one replacing his earlier wording, "the trigger strength of your channels". The Big Five Inventory's revision renames the trait Negative Emotionality (from memory: Soto & John, 2017; the term is not in the abstract retrieved). People high in Neuroticism reported more daily problems, reacted more strongly and carried mood over (lit, abstract: Suls & Martin, 2005), and reactivity accounted for twice as much of their distress as exposure (lit, abstract: Bolger & Schilling, 1991). Across 21 samples the channel scales load unevenly on Neuroticism: FEAR 0.69, SADNESS 0.62, ANGER 0.46, CARE 0.03, SEEKING -0.19 and PLAY -0.28, with ANGER at -0.41 on Agreeableness (lit, READ: Marengo et al., 2021), so the association is strongest on the unpleasant channels and does not raise the pleasant ones; his exemption covers PLAY's negative sign and leaves SEEKING's unexplained. Neuroticism and life experiences moved each other over sixteen years (lit, abstract, read by a helper: Jeronimus et al., 2014), which a fixed setting does not predict. A two-item emotional-instability score has a small positive association with the reported intensity of prompted negative feelings, inside the registered practical band, which does not identify or reject a shared biological channel (S15-IN12 in §1 above; test, S15-W5-IN12-COMPLETE-20261115; adult self-report); intensity once a feeling has fired is not readiness to fire, so that result does not bear on his later wording. Response sensitivity to luck is stable across plays (S15-TR1 in [`THE_TRIPLE_INFERENCE.md`](THE_TRIPLE_INFERENCE.md) §6). The complete adjusted ordered-duration association is smaller than its registered practical size, without identifying a clearing rate or sensitivity to onset (S15-W6-IN16; test, S15-W6-IN16-COMPLETE-20261116; adult prompted self-report). Tests: Ghost V30 family L; ToMpathy TP22 The original diary anger/fear primary and all five declared remaining reactivity pairs are unsupported at the fixed odd/even reliability floor; no corrected correlation or one-dial verdict is available (test, S15-W6-ES2-PRIMARY-0057-20261117; S15-W6-ES2-PAIRS-0057-20261117; human openESM0057 interaction reports, exact-program support checks and full fresh replay). The declared occurrence/conditional-strength set also supplies no verdict: nine pairs fail half reliability and three occurrence banks contain invalid resamples, leaving their intervals unavailable (test, S15-W6-ES2-FLOOR-0057-20261118; human openESM0057 reports, exact-program readout and complete fresh replay). The available-item second diary source also supplies no verdict: eight comparisons fail half reliability and one has an unavailable full-bank interval; missing loneliness items prevent the sadness-family comparisons and participant overlap is unverified (test, S15-W6-ES2-REPLICATION-0056-20261118; human openESM0056 reports, exact-program readout and complete fresh replay). The daily perceived-adversity replication also lacks the required fear half reliability and supplies no corrected-correlation or one-dial verdict (test, S15-W6-ES2-DAILY-0062-20261118; human openESM0062 daily ratings, exact-program support check and complete fresh replay). The descriptive person-level association of anger reactivity with short-minus-long anger carry remains unresolved in the small identified subset; it establishes neither shared sensitivity nor its absence (test, S15-W6-ES3-PERSON-COUPLING-0057-20261118; human openESM0057 reports, exact-program readout and complete fresh replay). First-week fear reactivity has a nominal positive association with later negative endorsements in0057, without a corresponding interval excluding zero in0056; this descriptive, multiple-comparison pattern and unverified participant overlap do not establish causal exposure or a shared setting (test, S15-W6-ES2-FIRSTWEEK-0057-0056-20261118; human diary reports, exact-program readout and complete fresh replay). The usual split of conscientiousness, openness and neuroticism ranked first among 100 matched splits for both everyday acts and well-being (test, S15-W22-MODEL-5PLUS5, human questionnaire responses, independent program replay). The comparison pools domains and leaves the proposed sensitivity mechanism open. [Aspect comparison](../exchange/r48/W22-MODEL-5PLUS5.md) |
|   | | The pooled reactivity association is positive. No released item contrast can settle equivalence. Neuroticism and stressor reactivity, mean of six feelings = 0.482981 [0.232209, 0.696669] (585 people). (test, S15-W8-SLD8-R48) |
|   | | The gated return could not establish a pooled trait effect or equivalence across unpleasant feelings. (test, S15-W7-SLD3-M2-20261122) |
|   | | At a one-day interval, the registered comparison could not place Neuroticism at the initial response or its persistence. (test, S15-W6-NT1S-MIDUS-20261122) |
|   | | *(2026-11-15: the curator expects one dial and leaves it to the data, and holds Extraversion as a level, happier in general, beside its placement in this row; see G300)* |
|   | | On diary 0057, none of the eight directional tests recovered the smallest planted trait difference in half its simulated worlds. The associations with feelings and needs, including the four-need ranking and the 23-mark factor analysis, are descriptive. They measure levels and leave the proposed personal weights open. [Trait comparisons](../exchange/r48/W11-TRC1-levels.md) · [Need rankings](../exchange/r48/W11-TRC1-needs-row.md) · [Shared factor](../exchange/r48/W11-TRC2-general.md) |
|   | | In the same diary, separating prompts about interactions from the other prompts left the proposed ranking unresolved. The alternative stress score includes the anxiety item used for FEAR, so their correlation partly reflects a shared answer. [Interaction prompts](../exchange/r48/W11-SEN3-TRC1-interactions.md) · [Other prompts](../exchange/r48/W11-SEN3-TRC1-other.md) · [Alternative stress score](../exchange/r48/W11-SEN3-TRC1-stress.md) |
| **G286** | Expressions have two layers: a channel firing moves single involuntary muscles at the moment of a change on a need, and a learned layer brakes, releases or poses; concealed feeling shows mainly as leakage through partial expressions, with micro-expressions a rare and separate thing | **OPEN, untested as change against level.** The curator's account (2026-11-14 and 2026-11-15). Full category faces co-occur with the reported feeling in a small share of participants, single movements in more (lit, READ: Durán & Fernández-Dols, 2021), while within a person tracking is high for amusement and for sadness at a film (lit, READ: Reisenzein et al., 2013). Movements that are hard to make at will are rated more authentic, the difference being one of degree, with little evidence that single movements belong to single emotions (lit, abstract: Mehu et al., 2012). Micro-expressions appeared in about a fifth of participants and 2% of expressions, while longer leakage appeared in every participant (lit, abstract: Porter & ten Brinke, 2008), and in televised pleas failed sadness and leaked happiness marked the deceptive pleaders (lit, abstract: ten Brinke & Porter, 2012). No source on disk allows the change-against-level test |
| **G287** | A channel's display moves the three social reads: RAGE that works raises respect and lowers trust, and RAGE that fails lowers both; FEAR, PANIC/GRIEF and SHAME shown lower respect; CARE, PLAY and SHAME raise trust; DISGUST shown raises respect and lowers trust and liking; set points never act on set points, and only channels carry value between them | **OPEN.** The curator's row-by-row corrections (2026-11-12), SHAME's cells the analyst's. Warmth pulls warmth and standing pulls its opposite in rated interaction, anger from the weaker side drew anger and a worse offer, and embarrassment was answered with trust (lit, abstracts, cited in the thread's state file). No project measurement |
|   | | Partner-rated humor had a stronger standardized association with liking than with status. The paired difference was 0.255 (95% interval 0.212 to 0.296). A shared favorable impression can produce this pattern. (test, S15-W6-SC2-CANDOR-20261120) |
| **G295** | The two visible needs, being visibly respectable and being visibly compassionate, are read as rank among the people around a person, and Knowledge and the body are read against the world; comparison is how some needs are read and is not an item of the appraisal; Nest and Belonging are undecided (refines G269 and G271) | **OPEN.** The analyst's proposal, accepted by the curator (2026-11-15, 13:40 PST: "On Disagree 4, you are correct."). The ranked position of a person's income predicted life satisfaction where the amount and a reference income did not (lit, abstract: Boyce et al., 2010), and relative deprivation is defined as judging oneself worse off than a standard, with anger and resentment (lit, abstract: Smith et al., 2012). No direct project rank measurement. Tests: S15-W6 RF1 and CP1 bear on the visible needs; Ghost G8 (proposed) The declared diary envy coefficient on being upstaged clears its bar with the other rated events held, but being upstaged is a self-report proxy and does not directly measure rank (test, S15-W6-ES1-SECONDARY-SET-0057-20261117; human openESM0057 reports, exact-program joint fit and full fresh replay). The adjusted envy/upstaged association also clears its bar in member0056; direct rank and participant independence remain unverified. (test, S15-W6-ES1-REPLICATION-0056-20261118; human diary reports, exact-program joint fits and full independent replay). |
|   | | *(2026-11-19: the curator holds status as relative competence, with dominance and prestige as its two indicators; see G315)* |
| **G296** | What is left over is colored: it carries into the next thing a person does and fades, where a language model's sampling noise is white, so a carried remainder marks a maker with a state ("Our temperature is colored, theirs is not."); the analyst's form is a remainder, what is read on a page less what the page's own triggers predict, correlated between a maker's pages made close together (refines G281) | **OPEN; the declared diary contrast is inconclusive.** The curator's point (2026-11-15, 13:40 PST), on the analyst's suggestion that leftover has memory and sampling noise has none. Expressed feelings ran from onset to evanescence in roughly an hour and a quarter to an hour and a half (lit, abstract: doi 10.1038/s41562-018-0490-5); the uncertainty of one choice shaped the serial correlation of the choices after it through pupil-linked arousal (lit, abstract: doi 10.1038/ncomms14637); and word scores were not significantly associated with self-reports of the moment's feeling in one preprint (lit, abstract: doi 10.31234/osf.io/8fpjn), so the reading has to come from triggers and timing and not from feeling words. The analyst's limit, which the curator has not answered ("catching AI seems much easier now"): the test reads makers with many timed pages and never a single page. Tests: S15-W6 IN14; S11a, S17, S18 and S20 (proposed) The complete naturalistic-diary grid leaves the short-minus-long anger carry primary inconclusive with limited sensitivity; its descriptive shape intervals establish neither channel-specific retention nor equivalence. Observed timing and the long-gap floor do not identify causal fading or a human/model distinction (test, S15-W6-ES3-GRID-0057-20261118; human openESM0057 reports, exact-program readout and full fresh replay). The descriptive person-level association of anger reactivity with short-minus-long anger carry remains unresolved in the small identified subset; it establishes neither shared sensitivity nor its absence (test, S15-W6-ES3-PERSON-COUPLING-0057-20261118; human openESM0057 reports, exact-program readout and complete fresh replay). The chess short-versus-long post-loss contrast is unsupported: only12players meet the own-wait four-cell requirement against a20-player floor, and no player meets the sampled-peer comparison; its descriptive fallback does not decide fading (test, S15-W6-CH13-COMPLETE-20261118; human Lichess play records, exact-program readout and complete independent replay). |
| **G297** | The background rearranges what has been learned and does not decide ("When you return to it, you might find new shapes."); memory search is a walk along associations that drifts unsteered or is steered by a schema swapped in ("you don't have to direct it strategically though you can"; "All we're doing is really just injecting a random schema to guide the walk one by one.") (extends G282) | **OPEN, logic only.** The curator's account (2026-11-15: 12:12, 13:40 and 18:07 PST). In recall the context of the last item cues the next (lit, abstract: Polyn, Norman & Kahana, 2009); in listing from memory, switching between groups fell under divided attention while the walk inside a group held (lit, abstract: Troyer et al., 1997). No project measurement |
| **G298** | Attention is schema swapping: one beam that hops, on inner things as on outer ones, with SEEKING suggesting where it goes ("it feels like schema swapping"; "It's just sensory input coming from the inside instead."); the brain's rhythms are a marker of where attention is and nothing more is claimed of them ("It's a marker."); flow is expertise running with few swaps ("It's literally just allow your expertise to run the autopilot for you.") (refines G284) | **OPEN.** The curator's account (2026-11-15, four messages). Attention to inner things is an established class (lit, abstract: Chun, Golomb & Turk-Browne, 2011); monkeys searching a display showed serial covert shifts of attention in frontal cortex (lit, abstract: Buschman & Miller, 2009), and on one account sampling alternates with shifting at a theta rhythm (lit, abstract: Fiebelkorn & Kastner, 2019), though a reanalysis of published data found no behavioural rhythm once aperiodic structure was accounted for (lit, abstract: Brookshire, 2022), which touches the regular beat and not the hop. On flow, one account has a practised skill run without interference from the explicit system (lit, abstract: Dietrich, 2004) and another proposes effortless attention arising from positive affect with high attention (lit, abstract: de Manzano et al., 2010). His earlier wordings in the thread, attention fully on and a broad cast over more actions, are replaced by this one; the analyst's wording, not ruled on, is that the beam stays on one schema and stops swapping. No project measurement |
| **G299** | The four classical neuromodulators, which the curator calls washes, are four settings at four points of the loop, held provisionally ("I'm not really set on neuromodulators"; "they have to be part of our system"): acetylcholine is how far what comes in outweighs what is held; norepinephrine is "the temperature of your inference"; dopamine "is triggered by the total chain of confidence from the bottom to the top"; serotonin is the weight of unresolved Stress on "your current solution set"; steering one is done through schemas ("You just set up schemas until you find one that works and zero in from there.") (extends G271 and G281) | **OPEN, provisional; nothing in it is read from text.** The curator's seats (2026-11-15, 20:07 PST), after the analyst's two mappings of the same day. Three of the four coincide with a 2002 scheme in which noradrenaline controls the randomness of action selection, serotonin the time scale of reward prediction and acetylcholine the speed of memory update (lit, abstract: Doya, 2002); on dopamine he takes the confidence reading (lit, abstracts: Lak et al., 2017; Schwartenbeck et al., 2015). For the seats: locus coeruleus input switched rats between strategic and stochastic choice (lit, abstract: Tervo et al., 2014), and a blocker reduced value-free random exploration in people (lit, abstract: Dubois et al., 2021); acetylcholine raises afferent input relative to feedback (lit, abstract: Hasselmo, 2006); with serotonin lowered, people rejected more unfair offers with no change in their fairness judgments (lit, abstract: Crockett et al., 2008), and eight weeks of a reuptake inhibitor lowered effort cost and not the weight of incentives (lit, abstract: Meyniel et al., 2016). Against, and the source of the analyst's amendments: a drug that raises norepinephrine reduced random exploration (lit, abstract: Warren et al., 2017); attention's effect in visual cortex itself depends on acetylcholine (lit, abstract: Herrero et al., 2008), so that wash is not independent of attention as he holds; dopamine responses were small when a judgment was easy and sure (lit, abstract: de Lafuente & Romo, 2011), which is news of confidence and not a level crossing a threshold; serotonin's effect on waiting appeared only at high reward odds and was modelled as belief (lit, abstract: Miyazaki et al., 2018), one dose of a reuptake inhibitor raised fear-potentiated startle (lit, abstract: Grillon, Levenson & Pine, 2007), and its source nucleus holds sub-systems with opposite effects on anxiety and coping (lit, abstract: Ren et al., 2018), so it is not one number. No project measurement. Tests: Ghost G9 and G10 (proposed) |
|   | | *(2026-11-15 to 2026-11-18: the amendments on dopamine and norepinephrine are now the curator's rulings, the amendment tying acetylcholine to attention is declined, and serotonin is reseated as stay the course plus rank; see G307)* |
| **G300** | Neuroticism is expected to be one dial across the channels that answer drops ("one dial regardless"), with the data to decide ("we'll let the data speak"); Extraversion is a level and not a sensitivity ("extroverts just to be happier in general") (refines G285) | **OPEN.** The curator's expectation and ruling (2026-11-15, 13:40 PST). For the level: extraverts were happier in neutral conditions and little more reactive to pleasant ones (lit, abstract: Lucas & Baird, 2004), with greater reactivity only where a reward was being pursued (lit, abstract: Smillie et al., 2012). On the dial: a meta-analysis found Neuroticism tied to more intense and not more variable negative feeling once the mean was corrected for (lit, abstract: Kalokerinos et al., 2020), and a reply recovered the variability with a model of the scale's floor (lit, abstract: Mader et al., 2023); ANGER's loading of -0.41 on Agreeableness (G285) is the basis of the analyst's rival, one sensitivity plus a second input into anger. Tests: S15-W6 CH12 and TR2; S8a, S8b, S19 and S22 (proposed) The original diary anger/fear primary and all five declared remaining reactivity pairs are unsupported at the fixed odd/even reliability floor; no corrected correlation or one-dial verdict is available (test, S15-W6-ES2-PRIMARY-0057-20261117; S15-W6-ES2-PAIRS-0057-20261117; human openESM0057 interaction reports, exact-program support checks and full fresh replay). The declared occurrence/conditional-strength set also supplies no verdict: nine pairs fail half reliability and three occurrence banks contain invalid resamples, leaving their intervals unavailable (test, S15-W6-ES2-FLOOR-0057-20261118; human openESM0057 reports, exact-program readout and complete fresh replay). The available-item second diary source also supplies no verdict: eight comparisons fail half reliability and one has an unavailable full-bank interval; missing loneliness items prevent the sadness-family comparisons and participant overlap is unverified (test, S15-W6-ES2-REPLICATION-0056-20261118; human openESM0056 reports, exact-program readout and complete fresh replay). The daily perceived-adversity replication also lacks the required fear half reliability and supplies no corrected-correlation or one-dial verdict (test, S15-W6-ES2-DAILY-0062-20261118; human openESM0062 daily ratings, exact-program support check and complete fresh replay). |
|   | | The diary atlas now includes the couples diary and the American Time Use Survey wellbeing module. (test, S15-W7-ATL-ADM-EXTENSION) |
|   | | 0 of the five added diaries had a slope passing all three registered forms. (test, S15-W7-PLX-SIXTEEN) |
|   | | The wave-two trait calibration reproduced the original returned estimates and compared them with shuffled trait scores. (test, S15-W7-CAL3-SHUFFLE) |
|   | | Both substituted traits had smaller anger-group point estimates. (test, S15-W7-SLD4-ANGER-TRAITS) |
|   | | The two status diaries exceeded the shuffle yardstick among cells with a defined reference; only one exceeded it when all planned cells were counted. (test, S15-W7-ATL-DIARIES) |
|   | | row-11 outside; row-16 outside; row-22 outside. Unmatched calibrations: 3. (test, S15-W7-CAL2-DIARIES) |
|   | | 13 of 13 historical rows outside the free range; 7 of seven outside the day range. 16 interval-width ratios below 0.8. 2 person-slope readings inside their shuffle range. (test, S15-W7-CAL1-DIARIES) |
|   | | Joint registered criterion not met. (test, S15-W7-TRX1-STATUS-DIARIES) |
|   | | The final six-diary pool includes helping occurrence for the eligible pleasant forms. The effort description contributes to none of the pooled comparisons. {'pleasant': False, 'unpleasant': False} (test, S15-W6-BT-PST9-SIX-20261122) |
|   | | The baseline clinical appraisal study completed with a verified unique score per person. The two status-diary trait fits await the provider mapping. Single-source contribution; pooled trait study open (test, S15-W6-TRX1-0010-APPRAISAL-20261122) |
|   | | The PST9 return after five diary dispositions includes the form-specific individual contributions and inverse-variance weights. All events and responses are self-reported. The same 0073 participants contribute to both families. A highly precise individual estimate can dominate a pooled share. (test, S15-W6-BT-PST9-AFTER-FIVE-20261121) |
|   | | In diary 0023, 0 of 1 responses met the positive variance bar in all three forms. Stress and overwhelm are related subjective appraisals. The two source cohorts followed different prompting schedules. (test, S15-W6-BT-FORMS-0023-20261121) |
|   | | The PST9 return after four diary dispositions includes the form-specific individual contributions and inverse-variance weights. All events and responses are self-reported. The same 0073 participants contribute to both families. A highly precise individual estimate can dominate a pooled share. (test, S15-W6-BT-PST9-AFTER-FOUR-20261121) |
|   | | In diary 0055, 0 of 3 responses met the positive variance bar in all three forms. Only the momentary reports enter. Fighting and mood came from the same person at the same prompt. (test, S15-W6-BT-FORMS-0055-20261121) |
|   | | The first scheduled PST9 return covers three diary dispositions and shows the available independent contributions to each family and form. The same person rated the event and their mood. Family estimates from 0073 share respondents. Long diaries can dominate inverse-variance pooling. The clinical diary supplied no bound graduated event. This is an interim pool. (test, S15-W6-BT-PST9-THREE-20261121) |
|   | | The cross-event comparison qualified 0 pairs. Its registered reading was no verdict. All event and feeling reports came from the same respondent. Worried and severe sadness refer to frequency since the previous survey. The four other feelings describe the moment before answering. (test, S15-W6-BT-PST3-0003-20261121) |
|   | | 0 of the 25 commissioned stressor and feeling pairs met the variance bar in all three forms. All event and feeling reports came from the same respondent. Worried and severe sadness refer to frequency since the previous survey. The four other feelings describe the moment before answering. (test, S15-W6-BT-FORMS-0003-20261121) |
|   | | 0 of the four event and mood-axis comparisons had a positive level-adjusted variance interval in all three forms. Participants rated their own event intensity and mood on the same prompt. The minimum intensity category is an observed rating floor. It cannot establish that there was no event. Arousal has no pleasant or unpleasant direction of its own. (test, S15-W6-BT-FORMS-0073-20261121) |
|   | | The five diaries were checked for pairs of elementary held responses. Same-event and different-event pairs were pooled separately. same-event status-diary pool: no verdict. different-event status-diary pool: no verdict. (test, S15-W6-BR-PST6-20261121) |
|   | | The registered panels of openESM diary 0076. No slope met the variance bar in all three forms. (test, S15-W6-BR-0076-20261121) |
|   | | The registered panels of openESM diary 0072. No slope met the variance bar in all three forms. (test, S15-W6-BR-0072-20261121) |
|   | | The registered panels of openESM diary 0060. No slope met the variance bar in all three forms. (test, S15-W6-BR-0060-20261121) |
|   | | The registered panels of openESM diary 0057. Held in all three forms: expanded admired_proud_minus_relaxed, expanded admired_relaxed, expanded intellectual_occup_enthusiastic. (test, S15-W6-BR-0057-20261121) |
|   | | The registered panels of openESM diary 0056. Held in all three forms: expanded admired_proud, expanded admired_proud_minus_relaxed. (test, S15-W6-BR-0056-20261121) |
|   | | 519 people in an interaction diary supplied 1,878 dated reports in the registered context. We compared how each person's feelings differed on event and other occasions in the earlier and later halves of their diary. stress playfulness: could not say. The ranking result was uninformative about slope variance. The shared-sensitivity comparison returned no verdict. (test, S15-W6-PST-0076-MORE-20261121) |
|   | | 562 parents supplied 7,747 dated reports in the registered context. We compared how each person's feelings differed on event and other occasions in the earlier and later halves of their diary. child distress anger: could not say, child distress worry: could not say, child distress worry minus anger: could not say, stressor anger: could not say, stressor fear: could not say, stressor fear worry minus anger: could not say, stressor worry: could not say. The ranking result was uninformative about slope variance. The shared-sensitivity comparison returned no verdict. (test, S15-W6-PST-0072-MORE-20261121) |
|   | | 327 participants in a status diary supplied 18,034 dated reports in the registered context. We compared how each person's feelings differed on event and other occasions in the earlier and later halves of their diary. admired proud: stable beyond level and spread, admired proud minus relaxed: stable beyond level and spread, admired relaxed: stable beyond level and spread, criticised anger: stable beyond level and spread, criticised shame: could not say, ignored anger: could not say, ignored shame: could not say, sidelined anger: could not say, upstaged envy: could not say. The ranking result was uninformative about slope variance. The shared-sensitivity comparison returned no verdict. (test, S15-W6-PST-0056-MORE-20261121) |
|   | | 2272 participants in a status diary supplied 64,810 dated reports in the registered context. We compared how each person's feelings differed on event and other occasions in the earlier and later halves of their diary. admired proud: could not say, admired proud minus relaxed: stable beyond level and spread, admired relaxed: stable beyond level and spread, criticised anger: could not say, criticised shame: could not say, ignored anger: could not say, ignored shame: could not say, intellectual enthusiastic minus relaxed: stable beyond level and spread, intellectual occup enthusiastic: stable beyond level and spread, intellectual occup relaxed: could not say, sidelined anger: could not say, upstaged envy: could not say. The ranking result was uninformative about slope variance. The shared-sensitivity comparison returned no verdict. (test, S15-W6-PST-0057-MORE-20261121) |
|   | | 199 students supplied 8,672 dated reports in the registered context. We compared how each person's feelings differed on event and other occasions in the earlier and later halves of their diary. argument anger: flat within bound, argument anger minus fear: flat within bound, argument fear: could not say, contentment: could not say, curiosity: could not say, curiosity minus contentment: could not say. The ranking result was uninformative about slope variance. The shared-sensitivity comparison returned no verdict. (test, S15-W6-PST-0060-MORE-20261121) |
|   | | 2272 participants in a status diary supplied 39,873 dated reports in the registered context. We compared how each person's feelings differed on event and other occasions in the earlier and later halves of their diary. criticism anger: could not say, criticism shame: could not say. The ranking result was uninformative about slope variance. The shared-sensitivity comparison returned no verdict. (test, S15-W6-PST-0057-20261121) |
|   | | 199 students supplied 8,672 dated reports in the registered context. We compared how each person's feelings differed on event and other occasions in the earlier and later halves of their diary. argument anger: flat within bound, argument anger minus fear: flat within bound, argument fear: could not say, curiosity: could not say. The ranking result was uninformative about slope variance. The shared-sensitivity comparison returned no verdict. (test, S15-W6-PST-0060-20261121) |
|   | | The next-prompt criticism association fell below the registered practical size. This diary cannot locate the trait at this spacing. (test, S15-W6-NT1-DE-0057-20261120) |
| **G305** | The needs' names in the November 19 record: Competence (was Knowledge; definition unchanged, confidence in the map and in the plans), Meaning (was Nest; definition unchanged, how predictably good the things and people that carry one's models are), Belonging, Respect and Compassion (were being visibly respectable and being visibly compassionate), and the body; older rows keep the older names as history (renames G266 to G269 and G295) | **OPEN as to structure; the names are the curator's rulings: Meaning 2026-11-18 (Round 28), Competence 2026-11-19 (Round 29), Respect and Compassion 2026-11-19 (Round 30: "So respect and compassion are actually, I think, great decisions. I'm open to alternatives.").** His sentence on PANIC/GRIEF, "panic grief just really needs to be sadness" (2026-11-19, Round 30), was entered pending confirmation. On 20 November the curator confirmed SADNESS for new rows and merged Compassion into Belonging. Need-level exports keep the separate tags including need code N5 and also show the merged value. Earlier cards retain their historical names. No evidence bears on a name |
| **G306** | The body band holds seven: Warmth, Food, Sleep, pain, thirst, itch and air; pain may be a missing set point that "would probably grow into sadness more than anything"; the safety tag of the event stories sits under the body ("I'll accept your calling of safety as a body trigger.") (extends G266) | **OPEN. The band is the curator's ruling (2026-11-16, Round 26, with no new cards); the safety placement is his ruling (2026-11-18, Round 28) on the analyst's question.** No project measurement of the four new members |
| **G307** | The four washes after Rounds 25 to 28: dopamine marks a sudden rise in the whole chain's confidence, with no threshold ("The full chain, top to bottom."), and is also the go signal; norepinephrine is the temperature of the swap and not of the walk, a booster and not the swap ("yes, it's just a booster. That's fine. It's temperature."); acetylcholine is orthogonal to attention ("Acetylcholine is orthogonal.") and closed ("Okay, so acetylcholine satisfied."); serotonin is stay the course plus rank, with shedding given to dream sleep; the washes are levels and not switches ("it's four separate levels") (settles the amendments of G299) | **OPEN, provisional by his word (he is "not really set" on them, G299); the seats are the curator's rulings: dopamine 2026-11-15 (Round 25) and 2026-11-16 (Round 27, the go signal); norepinephrine the same two dates; acetylcholine 2026-11-16 (Rounds 26 and 27); serotonin 2026-11-18 (Round 28).** G299's amendments on dopamine and norepinephrine are now his; the one tying acetylcholine to attention is declined; serotonin as not one number is not ruled on. Nothing in it is read from text. No direct measurement of the proposed chemicals. In 189 people, a selective reset of older choices improved prediction over slow changes in response speed but failed to beat a general change in sensitivity with immediate slowing (test, W21-WASH-TREE, human choice sequences, logistic models tested on held runs). [Choice history](../exchange/r48/W21-WASH-TREE.md). In a treatment task with 19 people and a pupil task with 27, neither joint history model clearly improved on both simpler rivals (test, S15-W22-NE-MEANING-LEAK-c1 and S15-W22-NE-MEANING-LEAK-urai, human choices, exact program). [Choice contrasts](../exchange/WEEK22_RETURN.md) |
| **G308** | Triggers are graded and no single feature is required ("nothing is necessary and everything is sufficient"); set points stay, and schemas and learned cues forecast them ("Set points forecast by schemas. I agree with that."); guilt and pride stay labels and are out of the channel tests ("they're just not part of this party") (refines G271) | **OPEN. The curator's rulings (2026-11-18, Round 28).** No project measurement bears on the grading as such |
| **G309** | RAGE fires on a sudden drop ("A sudden drop in anything"), and blame is something RAGE does and not what fires it; the status check, which tilts a sudden drop toward RAGE for the bigger one and toward FEAR for the smaller one, is a later check on RAGE and FEAR and not the whole difference ("Agreed on number four."); in the November 19 wording RAGE narrowed inference onto the person who caused the problem and their vulnerabilities ("It needs a vulnerability."); RAGE and FEAR may be separate and fire together (refines G273 and G279) | **OPEN. The trigger, blame and status-check clauses are the curator's rulings (2026-11-18, Round 28); the narrowing is his refinement (2026-11-19, Round 29) and the vulnerabilities his statement (Round 30), not ruled on; RAGE and FEAR as separate is his statement, not ruled on (Round 29: "I thought Rage and Fear had similar looking triggers, and I didn't think they could fire together.").** The curator’s November 20 refinement makes the target a schema. This motivates the R1.i suddenness comparison. The comparison is observational. The analyst's limit, not ruled on: measured thinking about the target of anger is cruder, not deeper (anger narrows attentional scope; lit, abstract: doi 10.1037/a0039226). The published trigger tables build blame into anger, which he reads as "blending in the trigger with the outcome". Tests: lattice LD2 and LB2 (proposed) |
|   | | In the original ISEAR questionnaire unexpectedness predicted greater reported intensity for both words. The anger-specific difference remained inconclusive. (test, S15-W6-R1-I-ISEAR-20261120) |
|   | | In two interaction diaries, the share of stable anger differences attributable to activity type fell below the calibrated setting-dominance margin. The opposite test also passed on shuffled activities and gave no usable person-dominance reading. In 0057 the activity share for anger exceeded that for sadness by 0.188 (95% person-bootstrap interval 0.061 to 0.323, 1,490 people). (test, S15-W11-ANG1-0057, S15-W11-ANG1-0056 and S15-W11-ANG1-feelings) [Feeling comparison](../exchange/r48/W11-ANG1-feelings.md) · [Diary 0057](../exchange/r48/W11-ANG1-0057.md) · [Diary 0056](../exchange/r48/W11-ANG1-0056.md) |
|   | | In 0057, the setting-dominance criterion also missed when each cell required two observations and when settings were defined by the first partner named. Comparing the first and last four recorded calendar days left it undecided. The person-dominance test was void on shuffles in all three. (test, S15-W11-SEN3-ANG1-min-cell2, S15-W11-SEN3-ANG1-other-kind and S15-W11-SEN3-ANG1-first-last-days) [Cell size](../exchange/r48/W11-SEN3-ANG1-min-cell2.md) · [Partner categories](../exchange/r48/W11-SEN3-ANG1-other-kind.md) · [Calendar windows](../exchange/r48/W11-SEN3-ANG1-first-last-days.md) |
|   | | An interaction diary and two daily diaries compared how anger and sadness changed with reported respect and connection. At each diary’s size, the test recovered the smallest planted effect in fewer than half of simulations. All three comparisons remain descriptive. The wider interaction tables show the remaining feeling and status items. Diary 0056 lacks a connection item. [0057 table](../exchange/r48/W11-RGE1-table-0057.md) · [0056 table](../exchange/r48/W11-RGE1-table-0056.md) (test, S15-W11-RGE1-0057, S15-W11-RGE1-0062 and S15-W11-RGE1-0072) [Interactions](../exchange/r48/W11-RGE1-0057.md) · [Daily diary 0062](../exchange/r48/W11-RGE1-0062.md) · [Daily diary 0072](../exchange/r48/W11-RGE1-0072.md) |
|   | | The Beck diary supplies a descriptive comparison of daily forgivingness and anger. Of 2,504 adjacent day pairs, 481 had complete ratings from 146 people. The diary does not identify whom the respondent forgave or whether anyone made amends. [Forgivingness and anger](../exchange/r48/W11-RGE1-forgiving-0060.md) |
| **G310** | A moment is a profile over the nine channels and not one label: several fire at once, each weighted by how well the moment fits its trigger; there are no general brakes, and PLAY turns itself off ("I think that might be a special case for play."), keyed to a lot of FEAR ("It requires a lot of play and fear for them to inhibit each other."); attention is a transformation over the features of a moment, a schema, and not a weight on single features ("really what you're looking at is a transformation on top of the features"); attending biases the weightings ("all you're doing is biasing the weightings by attending to a particular part."); a channel cannot be put on directly, and what looks like that is a fluency ("those are all fluencies") (refines G271, G277 and G284) | **OPEN. The profile is the curator's ruling (2026-11-19, Round 29); no general brakes and attention as a transformation are his rulings on the analyst's equation (Round 30); the biasing and the fluency reading are his (Round 29), the second withdrawing the analyst's body-as-handle proposal.** He does not mean PCA as such ("I don't think I meant PCA"); the analyst's note, not ruled on, is that the claim needs strengths that cannot go below zero and may rise together. Test: lattice LT1 (proposed) |
|   | | In the 75 ICSI meetings the intervals for absolute change, mean level and a high followed by a fall all included zero. Every AMI meeting had an untimed laugh annotation, preventing a separate AMI estimate. ICSI, room, absolute change = -0.0558938 [-0.238486, 0.134813] (75 meetings). (test, S15-W8-RML1-R48) |
|   | | Eight of eleven sources with a decided comparison favoured the predictions. The combined set missed its registered bar. (test, S15-W6-LT1-FREEZE-20261122) |
| **G311** | SHAME's working trigger is a decrease in competence, and someone present is not required ("You can feel self-shame, I guess."), replacing the Round 29 working wording, a decrease in competence with someone else present; shame occurs when a person breaks an identity, and moral failures are identity failures ("so shame occurs when you break your identities"; "Moral failures are identity failures."; "Heuristics do not inherently provide shame"); embarrassment is a different thing from shame ("shame and embarrassment are going to be different things."), shame with a little PLAY, and is out of SHAME's stand-ins; guilt and shame are treated as kind of the same thing ("I've treated them as kind of the same thing.") (refines G274) | **OPEN. The trigger is the curator's ruling (2026-11-19, Round 30); embarrassment as a different thing is his ruling (Round 29), and its makeup he holds against the analyst's disagreement (Round 30); guilt with shame answers in part the thread's question on guilt's home (Round 30); shame on breaking an identity is his statement, not ruled on (Round 30).** Many shame events happen alone (lit, abstract: doi 10.1037/0022-3514.70.6.1256). The analyst's limit on embarrassment, not accepted by him: comparing studies put it further from shame and from amusement. Test: lattice LD1 (proposed) |
|   | | In diary member 0057, the diary left the predicted shame-versus-sadness contrast inconclusive. (test, S15-W6-LD1-0057-20261120) |
|   | | In diary member 0056, the shame-versus-sadness contrast ran opposite to the predicted increase in company. (test, S15-W6-LD1-0056-20261120) |
| **G312** | Each feeling word is kept as a best guess at its mix of channels, with a central cultural mix per word and a person's error around it; first entries: embarrassed, SHAME with a little PLAY (his); anxious, FEAR with predicted grief ("When people say anxiety, they also mean predicted grief."; his, open); hope, SEEKING plus something ("it's more like seeking plus something else."; his, open), with enthusiasm as SEEKING's hallmark ("what we want is enthusiasm."); contempt's expression goes with SHAME ("The expression of contempt goes with the channel of shame"; his, open); a nervous laugh is the ask ("It's the ask."; his); a learned fluency that is not a channel is a custom fluency ("custom fluency. That'll do it."), and on his account channels are fluencies too (extends G270) | **OPEN, untested. Keeping the table is the curator's instruction (2026-11-19, Round 30); the term custom fluency is his ruling (Round 30); the entries are his statements of Round 30, not ruled on.** On contempt this returns to his Round 15 reading, the sender's side of shame, which his Round 16 reading (a stored low reading that sets DISGUST off) and Round 17 reading (a level left by anger, as in G279) had replaced. His Round 29 sentence against nervous laughter was a transcription error by his own correction. His limit on anxious: one point of evidence and a feeling from expertise. Test: lattice LD4 (proposed). In two actor samples, spoken disgust was louder than neutral speech (test, S15-W22-FEELINGS-ACOUSTIC-SOCIAL-crema-spoken and S15-W22-FEELINGS-ACOUSTIC-SOCIAL-c3b-spoken, human recordings measured by program). The contrast concerns vocal display alone. [Expression results](../exchange/WEEK22_RETURN.md) |
|   | | The Hawks diary compared nervousness and worry separately with fear within the same person. All event and feeling reports came from the same respondent. Worried and severe sadness refer to frequency since the previous survey. The four other feelings describe the moment before answering. (test, S15-W6-BT-ANX1-0003-20261121) |
|   | | Students reported whether they felt anxious about schoolwork. Two other diaries asked about worry and supplied fear and sadness ratings. The registered general-anxiety test is void. The student item that explicitly names anxiety also names fear. The item headed Anxious asks whether the student was tense. Neither isolates general anxiety independently of the proposed predictors. (test, S15-W6-ANX1-20261121) |
|   | | The smaller diary supplies a four-anchor description of feeling words across the two settings. (test, S15-W6-LD4-0056-20261120) |
|   | | Agreement between the two settings fell short of the registered bar for stable combinations of feeling words. (test, S15-W6-LD4-0057-20261120) |
|   | | In openESM 0056, the intellectual-activity contrast was inconclusive. The overwhelmed-activity contrast was inconclusive. A self-reported feeling provides an observational proxy for the proposed channel. (test, S15-W6-LD3-0056-20261120) |
|   | | In openESM 0057, the intellectual-activity contrast met its registered bar. The overwhelmed-activity contrast ran opposite to prediction. A self-reported feeling provides an observational proxy for the proposed channel. (test, S15-W6-LD3-0057-20261120) |
| **G313** | Meaning is a floor that is defended, with no ceiling, and the floor rises over a life ("It's a one-directional set point"); it is never traded away by choice ("people will trade other things for it but not it for other things"), and what is traded when a sacred value is traded is an indicator ("that's not them trading meaning, that's them trading the indicators for meaning") (refines G268; bears on G291) | **OPEN. The shape and the indicator reading are the curator's rulings (2026-11-19, Round 30), answering the thread's question and the analyst's disagreement; never traded is his statement (Round 29).** Sacred values are traded when the trade is reframed (lit, abstract: doi 10.1016/s1364-6613(03)00135-9), which on his reading trades an indicator. No project measurement |
|   | | Both care groups were above housework in point estimates, but paid work was above both. Volunteering had the largest activity estimate. Television had the lowest. Pairwise ranking intervals were not registered. child care = 0.241778 [0.195043, 0.290355] (5098 people). (test, S15-W8-MNG1-R48) |
|   | | Undecided for spouse death, finalized divorce and both losses pooled. (test, S15-W8-SLD5-MARITAL-LOSS) |
|   | | Neither pooled scoring reading established a return to within one fifth of a baseline standard deviation. (test, S15-W7-SLD2-MARITAL-ROLE) |
|   | | Among 41,214 time-use respondents with complete scores, the association of company with episode meaning was stronger in the high activity-score third. The rank contrast cleared both overlapping numerical criteria. Calibration and shuffles leave the sum and product accounts unresolved. This is a second reading of the TUS1 sample. [Time-use report](../exchange/r48/W11-MNP2-tus.md) |
|   | | Drawing a different episode from each eligible respondent gave a rank contrast of 0.117 [0.102, 0.139] among 40,898 people with complete scores. The product reading remains descriptive, and the equivalence criterion exceeded its shuffle limit. [Second-episode comparison](../exchange/r48/W11-SEN3-MNP2-second-episode.md) |
|   | | In the Rochester 2002 survey, purpose and generativity tracked one another more closely among people in the lowest third of environmental mastery. Across 265 people with complete scores, the high-minus-low difference in rank correlations was −0.235 [−0.411, −0.006]. The predicted product missed its threshold. One wave of questionnaires leaves the proposed mechanism open. [Rochester estimates and controls](../exchange/r48/W11-MNP2-rochester.md) |
| **G314** | Stress keeps three states, free, bound and resolved ("We've still got our three."), and schemas bind nothing ("schemas don't bind and can't bind anything"); in Round 30 the curator added that Stress can also be bound by a fluency of any kind ("I think you can also bind it by a fluency of any kind."), which sits against his Round 29 sentence and which the thread has put to him; he draws Stress as the last gauge under the needs, fed by every need's error ("it's the final piece of the chain"), with leftover activation noise going back into the Toolbox ("and that arrow is just leftover activation noise, basically."); and what stresses may be the error on identities, the predictions of the needs ("what actually stresses us out are not errors on needs, but rather errors on the top levels of your identity, on your predictions on those needs.") (refines G281) | **OPEN. The three states (2026-11-16, Round 26) and schemas binding nothing (2026-11-19, Round 29) are the curator's; the three Round 30 items are his statements (2026-11-19), not ruled on.** The last gauge returns to the list of 11 November, where Stress stood among the needs, which Rounds 16 and 17 superseded; it now stands there as the collected error of the others. No project measurement |
| **G315** | Status is relative competence ("status isn't status. It's relative competence on the competence ladder."); competence is the hidden variable, and dominance and prestige are its two indicators: dominance is a fluency for competence, its packaging ("Dominance is instead your fluency for competence."; "I don't think dominance is intimidation."), and prestige is a record of evidence ("Prestige is a record of previous examples of competence."); each need has an identity that tracks it ("needs would all, like I said, have an identity that tracks them."), and the simpler needs have first-order fluencies where Meaning has none (refines G269 and G295) | **OPEN. The curator's statements (status as relative competence, 2026-11-19, Round 29; the indicators and the tracking identities, Round 30), not ruled on.** The analyst's limit (Round 29), not ruled on: the read can part from the thing, so Respect stays a need of its own. On dominance the literature uses one word for two things: a second road to rank by intimidation (lit, abstract: doi 10.1037/a0030398), which he does not mean, and trait dominance that wins influence by signalling competence (lit, abstract: doi 10.1037/a0014201), which is his reading. His point that people cannot see their needs, so status is not in their reports (Round 30), bears on diary tests of rank |
|   | | Speakers underestimated the standing their partners assigned them on average. The trait prediction and correlation between gaps are undecided. Estimated minus partner-rated standing, rungs = -0.166355 [-0.251125, -0.0785919] (1415 people). (test, S15-W8-LKG2-R48) |
|   | | In openESM 0044, the interaction of unpleasantness with self-reported dominance gave a registered anger-versus-nervousness reading of inconclusive. These reports leave the timing of anger and dominant behaviour unresolved. (test, S15-W6-LB2-0044-20261120) |
|   | | In openESM 0043, the interaction of unpleasantness with self-reported dominance gave a registered anger-versus-nervousness reading of supports. These reports leave the timing of anger and dominant behaviour unresolved. (test, S15-W6-LB2-0043-20261120) |
|   | | In openESM 0042, the interaction of unpleasantness with self-reported dominance gave a registered anger-versus-nervousness reading of supports. These reports leave the timing of anger and dominant behaviour unresolved. (test, S15-W6-LB2-0042-20261120) |
| **G316** | LUST's proposed triggers are five: a change or a slope in status, or a mismatch between one's read of someone's status and society's read; the sense that no one else would love them as one does ("No one would love them like I do, is a real effect."); a large relative competence; boredom ("Being bored explicitly would be a trigger for lust, I bet."); and a lack of meaning ("lacking meaning in life would be something that would trigger lust."); LUST rides in when other channels fire, CARE excepted ("it's always present when other channels are firing"; "Lust can use care, but care doesn't bring lust."), and it inhibits DISGUST (refines G278) | **OPEN, untested. The curator's statements (the triggers, 2026-11-19, Round 29; riding in, Round 30), not ruled on; he asks for a dataset from sex research.** Eight attempts to repeat small laboratory effects of mating cues failed (lit, abstract: Shanks et al., 2015). Test: lattice LB1 (proposed) |
|   | | In the initial choice, the attraction weight exceeded shared interests by 0.0653 [0.0447, 0.0848]. Follow-up under the documented coding supplied 71 yes answers and zero no answers. In 531 raters, the standardized neighbourhood-income weight minus the intelligence weight was −0.0782 [−0.0989, −0.0570]. Neither study measured a change of status during the encounter. (test, S15-W9-SPD1-keyed and S15-W9-SPD2-keyed) |
|   | | Accounting for encounter order left the attraction advantage at 0.0649 (95% interval 0.0443 to 0.0844) across 7,188 choices by 534 raters. The release gives nominal session length, so the comparison cannot resolve the contribution of actual elapsed time. The documented follow-up codes still yield a single outcome among eligible raters. [Dating audit](../exchange/r48/W11-TAUD-W9-SPD1-keyed.md) |
|   | | The interest-similarity weight on an initial yes was 0.0305 [−0.0303, 0.0888] over 8,184 decisions from 542 raters, holding the ambition gap and their product. The direction is undecided. (test, S15-W9-SPD4-compatibility) |
|   | | Intelligence rated by other people predicted a yes decision in both resampling schemes. The slope for distance from a rater’s own ambition was −0.01677 [−0.03473, +0.00271] over raters. Its partner interval also crossed zero, and the above-self arm had the opposite point sign to the proposed band. (test, S15-W9-BND1-dating) |
|   | | On the same 8,263 dates, one more point of consensus intelligence predicted 3.40 percentage points more yes decisions after accounting for date order. The proposed two-sided preference for similar ambition remained undecided. Actual session duration was unavailable. (test, [S15-W11-TAUD-W9-BND1-dating](../exchange/r48/W11-TAUD-W9-BND1-dating.md)) |
|   | | The ambition edge was -0.0440. Its rater interval excluded zero and its partner interval included zero. Both intervals for the intelligence edge included zero. Neither consensus edge met the registered rule. Partners’ consensus ratings and raters’ self-ratings can use the scale differently. An undetected edge does not establish equivalence. (test, S15-W8-GAT4-DN) |
|   | | Each additional point of consensus ambition corresponded to 2.60 percentage points more yes decisions, and intelligence to 3.47. Both cleared zero under both resampling schemes. With own liking held, both intervals for each included zero. Ambition as shown on a four-minute date is a proxy for rank. Consensus omits pair-specific chemistry. Liking can lie on the path to the decision. (test, S15-W8-GAT3-DN) |
|   | | The student diary measured perceived opportunity, with four registered comparisons. In row order, earlier pride, schoolwork boredom, low purpose and the excitement versus contentment contrast gave inconclusive, inconclusive, inconclusive, inconclusive. These observations leave desire unmeasured. (test, S15-W6-LB1-0060-20261120) |
| **G317** | The needs are not independent ("it implies there's a structure that we have not identified, and it bothers me a great deal.") (bears on G266) | **OPEN. The curator's statement (2026-11-19, Round 30), given to the theory thread to decide ("I'm kicking it over to you to decide."); the thread's answer is in its Round 30 walk and is not entered here until he rules.** No project measurement |
| **G318** | Further statements of the curator on 19 November (Round 30), kept so that they are not lost: DISGUST grows out of identity about the body ("I'm someone who doesn't eat vomit") and needs no agent ("I agree, disgust needs no agent."); SHAME's shutting-out "reads an awful lot like self-directed disgust."; in CARE, "Mirroring is part of care, and the person you're mirroring is often crying because they're using the grief network."; joy and PLAY are unsettled ("Joy can't just be play."); reports of rank are held down by a penalty for claiming it ("you're aware that reporting higher status has a penalty"); Compassion cannot be gamed the way Respect can ("you won't really lie about how compassionate you are in the way that you'll lie about how respectable you are."); the split between mastery and competitiveness is competence against dominance ("I think we're seeing the split between competence and dominance that I described earlier."); rumination is noise re-compressing through Stress ("that noise keeps re-compressing into annoyingly the same solutions"; "because it's being looped back through stress."); surprise may fall out of compression ("doesn't surprise technically fall out of compression slightly."); the carry-over of a feeling from one moment to the next may be a reconvergence and not a leftover ("I think what we're seeing with step 9 is a kind of a reconvergence into that shape."; "this is worth checking."; step 9 is the carry-over term of the analyst's equation walk); people differ in HEXACO terms ("It's going to be in Hexaco.") and in "relative willingness to weight the various needs"; reading a person may take two contextual lenses ("can we maybe take something like voice and view the emotional layer as one contextual lens"); and Capital "just kind of refers to autonomy." (bears on G270 to G279, G281 and G283) | **OPEN. The curator's statements (2026-11-19, Round 30), none ruled on.** The thread's answers are in its Round 30 walk and are not entered here until he rules. No project measurement |
| **C-S6** | A bounded reader recovers which control architecture governs a constructed maker (one foreground goal with switching, maintained intention, compiled habit, concurrent control) from the order of work | **VOID AS CURRENT EVIDENCE FOR THE NAMED CLAIM (Stage 7 D01 to D06, L330).** The event reader and the controller comparison inherit hidden future and generator-law dependencies; no architecture recovery, controller comparison, or switching conclusion is licensed; the reader-free construction fact stands: the strict switcher leaves more hanging section-writes than the concurrent controller, opposite the declared direction (C06, CLEAN) |
|   | | *(this row's history is NARROWED on the Stage-6 block, L316 and L322, then voided by the 2026-09-02 dependency audit, L330)* |
| **A-S6** | A bounded reader reads the discriminating event on constructed makers whose expertise history (a practiced skill) or current goal governs it, and reads dated history as such | **VOID AS CURRENT EVIDENCE FOR THE NAMED CLAIM (Stage 7 D01 to D06, L330).** The event and changed-context reads inherit the common predictor's privileged state; the dated-history contrast does not validate the rest of the family; no Stage 6 attention-history, expertise-versus-goal, or changed-context inference is licensed; the reader-free construction fact stands: dated-versus-shuffled history separates nowhere at scale on the exact layer (−0.03 [−0.15, +0.10] on 1248 fresh units, A13/x5, CLEAN) |
|   | | *(this row's history is SPLIT on the Stage-6 block, L315 to L325, then voided by the 2026-09-02 dependency audit, L330)* |
| **E-S7** | Expertise is a cross-episode record a reader can use: the transition model carried in the maker's earlier work informs the reading of a new episode | **SUPPORTED for the law, NARROWED for the state (test, L342, L345).** The law fitted by likelihood from three earlier episodes transfers to an untouched one at the oracle's level (+0.64 [+0.22, +1.12] over the domain model), and one reader proposes it usably from the same demonstrations with every other factor supplied (+0.56); with two episodes in view and nothing supplied, the reader that fails cold fails the same (1.75 nats [0.4, 3.4] under the domain model) while committing on every world, so these interfaces demonstrate law recovery without demonstrating recovery and use of the remaining state; they do not establish that belief, goal, or residue information is absent |
| **V-S7** | A trained automatic capture (a compiled habit) is separable from a current costly redirection (a present goal that opposes it) in a maker's visible record | **NARROWED (test, L354), 40 worlds crossed.** The joint reader names the habit on 56 percent of worlds (the most nameable withheld factor of the run) and the goal on 24, and its executed pairs sit under the domain model where the goal opposes the habit (−0.37 [−0.73, −0.02] pooled) and where it does not (−0.33 [−0.82, +0.07]) alike, so the compiled record shows through the prefix and the redirection is not read; with context and competence matched and only the present goal withheld (V02), the goal is worth half a nat to the oracle and the reader's proposed goal is worth less than none (−0.33 [−0.59, −0.09] against a solver that averages the four standard goals); with the law and the goal both withheld and a lagging expertise crossed against the present goal (V03), the reader names neither (law recall 0 on both readers, the goal on 3 and 25 percent of worlds) and its committed pairs cost 0.77 [0.13, 1.39] nats against the domain model where the expertise opposes the goal and 0.45 where they align, so the lagging expertise is invisible to a prefix reader and the conflict shows only in the arm's error; on a dated series under a drifting law a mixture over the dates and a forced point date predict the present episode alike (V04, −0.01 [−0.09, +0.07], programs only), the mixture's mass two thirds on the present-law episodes; for a held-out later episode the dated series, the ordered undated series, and an aggregate profile of the earlier episodes predict alike (V05, valid nulls: order over aggregate +0.04 [−0.03, +0.12], dates over order +0.00), so the earlier episodes' order and dates carry nothing their aggregate does not at this drift; for a later costly choice the dated trajectory carries the law (+0.42 [+0.05, +0.84] over the domain model, +0.48 over the solver without it) and nothing beyond the aggregate (V06, +0.05 [−0.02, +0.11]) |

**Round 40 evidence.** The phone game distinguishes a repeatable personal response from its exact functional form. The group comparison missed the proposed distance-weighted form even though personal settings transferred across plays. In the diaries, overnight persistence alone did not distinguish accumulated shortfall from an adapting reference. The dating comparisons apply to four-minute student encounters. [Methods, estimates and limits](../exchange/WEEK9_RETURN.md).

**Round 41 diary comparison.** Some item pairs favoured an earlier shortfall over its future mirror when the nearest day was skipped. The pairs share people and items. Reverse influence on later ratings remains plausible, and source-specific sensitivity is still open. This gives limited evidence for carry in particular pairs. [Round 41 reports](../exchange/WEEK10_RETURN.md). The later offers game separates what the person received from what she expected. The diary trait comparisons leave need weightings unresolved. The time-use ratings and the Rochester survey give opposite directions for the rank contrast, using different measures of connection, activity and purpose. They give no common direction for the proposed product. [Round 42 study reports](../exchange/HELD_RESULTS_DIGEST.md).

**Round 40 holdouts and shelf.** The finding about personal carry survives as a result about prediction in the game. The alternative holdouts give no support to the proposed distance-weighted form. Across the retained diary pairs, the mirror comparison did not distinguish either form from persistence in noisy items. The dating interval leaves an interest-similarity effect unresolved. [Methods and limits](../exchange/WEEK9_RETURN.md).

**What the table says.** Combining the two parts of a broad trait loses information about reported behavior and well-being. Both samples showed the difference even when the scoring direction of the questions was preserved in each comparison. The findings leave open how the difference arises (G285). The choice tasks offer no clear joint carryover advantage (G307). Acted speech can test a prediction about loudness while leaving the speaker's feelings unknown (G312). Confidence: one bad test away.

The scaffold proposes expertise as a learned transition model
through which different functional levels constrain action. Its formation from past
attention and choice, transformed by consolidation and interference, remains a hypothesis.
The governing purpose, subordinate control targets, attention, and expertise are coupled
but not identical. The late-weighting and positive-affect proposals remain untested in
their stated forms; the two positive-affect candidates are not an exhaustive account. One proposed hierarchy places the set points served by the drives beneath survival and reproduction, with
Panksepp's systems as the inherited solutions that form the first layer of the transition map, is a
mapping without a measurement (G187), and SEEKING's deviation felt as boredom is a prediction with
partial support that boredom's link to play complicates (G190). Drives as pre-made controllers that
people unbundle and repurpose have support in parts from several literatures and no project
measurement (G193). PLAY as the drive that narrows error bars over unfamiliar situations, and brings
partners closer when shared, agrees with animal play research, a predictive theory of play and
studies of shared novelty (G194); that its reward is compression progress is the analyst's untested
proposal (G195). Words, conversation acts and prior context support the registered prediction of a matched laughter label in held-out meetings when elapsed laughter history is included; the no-history comparison remains inconclusive and act-type population estimates unsupported. This scoped association does not identify the proposed PLAY trigger or brake, and the inherited label permits laughter already under way (S15-W6-LA6-COMPLETE-20261119). Deliberate processing that builds automatic routines is one of several documented
routes to automaticity; that such routines grow and misfire has a partial match in strong-but-wrong
errors. The tested correction directions do not positively transfer into later untouched
writing. Preparation time predicts which response wins after a key mapping changes. The process that built the original routine remains open (G200).
A one-shot aversive experience acting as broad expertise that prunes options has support in parts and
findings that narrow it (G201).

The Stage 6 control and history reader claims are void because their realizer used hidden
world information. The independently reader-free construction comparisons remain scoped
facts about those constructions (C-S6, A-S6). Stage 7 demonstrates law transfer through a
program and a limited reader proposal with the other factors supplied. Its failure to
recover the complete cold state does not prove the demonstrations contain only law
information (E-S7). The habit/redirection and dated-history results retain their measured
construction scope; they do not identify a general human learning mechanism (V-S7).

Among late phone-game repeats, the best recorded ending improved held-out prediction over the starting score. The last ending remained a plausible rival. (test, S15-W6-RR4-D3-BE-20261120)

Within-person solitary activity ratings provide a source-specific test of two proposed feeling contrasts in diary member 0057. The intellectual-activity contrast met its registered bar. The overwhelmed-activity contrast ran opposite to prediction. (test, S15-W6-LD3-0057-20261120)

The rank moderation comparison in interaction diary 0057 concerns within-person reports of criticism, anger and fear-like feelings. The three rank comparisons were inconclusive. (test, S15-W6-LD2-0057-20261120)

Within-person solitary activity ratings provide a source-specific test of two proposed feeling contrasts in diary member 0056. The intellectual-activity contrast was inconclusive. The overwhelmed-activity contrast was inconclusive. (test, S15-W6-LD3-0056-20261120)

The rank moderation comparison in interaction diary 0056 concerns within-person reports of criticism, anger and fear-like feelings. The role, leadership and superiority comparisons respectively returned could not say, inconclusive, could not say. (test, S15-W6-LD2-0056-20261120)

The association following criticism in this diary was too small and uncertain to test whether Neuroticism changes the initial response or its persistence. (test, S15-W6-NT1-DE-0057-20261120)

The shame-versus-sadness contrast ran opposite to the predicted increase in company. Unequal reporting noise across settings limits this comparison of the same people. (test, S15-W6-LD1-0056-20261120)

After excluding ongoing laughter, both windows and both feature sets left prediction at the registered area of 0.60 inconclusive. The analysis does not observe the proposed cause of laughter. (test, S15-W6-LA6-S-20261120)

After additionally matching utterance length, for both windows and both feature sets, prediction remained below the registered area of 0.60. The analysis does not observe the proposed cause of laughter. (test, S15-W6-LA6-SL-20261120)

The diary left the predicted shame-versus-sadness contrast inconclusive. Unequal reporting noise across settings limits this comparison of the same people. (test, S15-W6-LD1-0057-20261120)

The recalled-event comparison leaves an anger-specific response to sudden changes unresolved. The questionnaire measured expectation and recorded no timing of the change. (test, S15-W6-R1-I-ISEAR-20261120)

Agreement between the two settings fell short of the registered bar for stable combinations of feeling words. How the rated situations moved each word is observable. The specificity of each anchor remains an assumption. (test, S15-W6-LD4-0057-20261120)

The smaller diary supplies a four-anchor description of feeling words across the two settings. How the rated situations moved each word is observable. The specificity of each anchor remains an assumption. (test, S15-W6-LD4-0056-20261120)

The open student diary tests rated situations and feelings. The relative curiosity slope was supports, the argument-related difference between anger and fear was supports, and its dominance interaction was could not say. The potential presence of partners permits a test of opportunity alone. (test, S15-W6-LB1-0060-20261120)

Five contrasts in the parent diary tested blocked action, health or financial stress, social exclusion, concern for the child and fun together. In that order the registered readings were inconclusive, supports, inconclusive, supports, inconclusive. A single parent’s evening ratings leave a common reporting explanation. (test, S15-W6-LB3-0072-20261120)

The 0042 interaction diary used during-interaction ratings. Its registered within-person comparison was supports. Higher dominance ratings describe the reporter’s own behaviour during a reported interaction. (test, S15-W6-LB2-0042-20261120)

The 0043 interaction diary used during-interaction ratings. Its registered within-person comparison was supports. Higher dominance ratings describe the reporter’s own behaviour during a reported interaction. (test, S15-W6-LB2-0043-20261120)

The 0044 interaction diary used momentary ratings on interaction prompts. Its registered within-person comparison was inconclusive. Higher dominance ratings describe the reporter’s own behaviour during a reported interaction. (test, S15-W6-LB2-0044-20261120)

Partner-rated humor had a stronger standardized association with liking than with status. The paired difference was 0.255 (95% interval 0.212 to 0.296). Rating associations leave the proposed social-display mechanism open. (test, S15-W6-SC2-CANDOR-20261120)

First-year psychology students in Tilburg. Registered readings in 0070 were 26 supports, 27 inconclusive, 28 inconclusive. One person rated the situation and their feeling. Sampling included sensor-triggered prompts. Confidence: one bad test away. (test, S15-W6-LB4-0070-20261120)

Adults reporting social interactions on an Android phone. Registered readings in 0076 were 29 supports. Stress and playfulness are self-reports. Who a person meets and which interactions they report can influence the association. Confidence: one bad test away. (test, S15-W6-LB4-0076-20261120)

Dutch working adults reporting in company. Registered readings in 0063 were 32 supports, 33 supports. Appreciation was asked in company. A worker's general appraisal of an occasion can influence every rating. Confidence: one bad test away. (test, S15-W6-LB6-0063-20261120)

Assigned-role meetings show different frequencies of laughter across role pairs. Timing alone leaves the intended addressee and the function of laughter unresolved. Confidence: one bad test away. (test, S15-W6-LA7-BG-20261120)

Pooled dialogue-act estimates describe associations with annotated laughter within a fixed meeting sample. They leave the function of the laugh unresolved. Confidence: one bad test away. (test, S15-W6-LA9-MEASURED-20261120)

In recorded meetings, the target’s adjusted share of speech was 2.90 percentage points higher after leaving a laugh unjoined (95% whole-meeting interval 1.06 to 4.61). The registered prediction was a lower share. The comparison cannot establish a speaker’s motive. Confidence: one bad test away. (test, S15-W6-LA8-BG-20261120)

Two diaries compared how fear and sadness accompanied play. The pooled fear-minus-sadness slope was 0.100 (95% interval 0.052 to 0.147). The registered prediction was below zero. Silliness and parent-child fun are different self-reports. The silliness fit retains expectedness, importance and pleasantness as additional controls. A slope cannot identify a fear threshold. Confidence: one bad test away. (test, S15-W6-PBK1-20261121)

The pooled difference in log-odds slopes was 0.215 (95% interval 0.170 to 0.259). The registered difference was at least 0.10 with its interval above zero. Cochran's Q was 0.888 on one degree of freedom. The registered pooled reading was supports. Confidence: one bad test away. (test, S15-W6-PRD1-20261121)

The registered general-anxiety test is void. The student item that explicitly names anxiety also names fear. The item headed Anxious asks whether the student was tense. Neither isolates general anxiety independently of the proposed predictors. Confidence: one bad test away. (test, S15-W6-ANX1-20261121)

argument anger: flat within bound, argument anger minus fear: flat within bound, argument fear: could not say, curiosity: could not say. The ranking result was uninformative about slope variance. The shared-sensitivity comparison returned no verdict. Confidence: one bad test away. (test, S15-W6-PST-0060-20261121)

criticism anger: could not say, criticism shame: could not say. The ranking result was uninformative about slope variance. The shared-sensitivity comparison returned no verdict. Confidence: one bad test away. (test, S15-W6-PST-0057-20261121)

The median writer ratio was 3.257 (95% whole-writer interval 2.834 to 4.186). The registered bar was 1.5 or more with the interval above 1. Reading: supports. The logs time recorded document changes. Composing, cursor use, and interface mechanics can all lengthen a pause. The events do not directly measure attention. Confidence: one bad test away. (test, S15-W6-WLG1-20261121)

The median writer ratio was 0.835 (95% whole-writer interval 0.611 to 1.072). The registered bar was 1.5 or more with the interval above 1. Reading: inconclusive. The logs time recorded document changes. Composing, cursor use, and interface mechanics can all lengthen a pause. The events do not directly measure attention. Confidence: one bad test away. (test, S15-W6-WLG2-20261121)

argument anger: flat within bound, argument anger minus fear: flat within bound, argument fear: could not say, contentment: could not say, curiosity: could not say, curiosity minus contentment: could not say. The ranking result was uninformative about slope variance. The shared-sensitivity comparison returned no verdict. Confidence: one bad test away. (test, S15-W6-PST-0060-MORE-20261121)

admired proud: could not say, admired proud minus relaxed: stable beyond level and spread, admired relaxed: stable beyond level and spread, criticised anger: could not say, criticised shame: could not say, ignored anger: could not say, ignored shame: could not say, intellectual enthusiastic minus relaxed: stable beyond level and spread, intellectual occup enthusiastic: stable beyond level and spread, intellectual occup relaxed: could not say, sidelined anger: could not say, upstaged envy: could not say. The ranking result was uninformative about slope variance. The shared-sensitivity comparison returned no verdict. Confidence: one bad test away. (test, S15-W6-PST-0057-MORE-20261121)

admired proud: stable beyond level and spread, admired proud minus relaxed: stable beyond level and spread, admired relaxed: stable beyond level and spread, criticised anger: stable beyond level and spread, criticised shame: could not say, ignored anger: could not say, ignored shame: could not say, sidelined anger: could not say, upstaged envy: could not say. The ranking result was uninformative about slope variance. The shared-sensitivity comparison returned no verdict. Confidence: one bad test away. (test, S15-W6-PST-0056-MORE-20261121)

child distress anger: could not say, child distress worry: could not say, child distress worry minus anger: could not say, stressor anger: could not say, stressor fear: could not say, stressor fear worry minus anger: could not say, stressor worry: could not say. The ranking result was uninformative about slope variance. The shared-sensitivity comparison returned no verdict. Confidence: one bad test away. (test, S15-W6-PST-0072-MORE-20261121)

stress playfulness: could not say. The ranking result was uninformative about slope variance. The shared-sensitivity comparison returned no verdict. Confidence: one bad test away. (test, S15-W6-PST-0076-MORE-20261121)

The event and feeling were reported together by the same person. A noisy rating or a nonlinear response can leave a severity effect. Separated thirds can lose support, particularly in short diaries. The three forms may retain different people. (test, S15-W6-BR-0056-20261121)

The event and feeling were reported together by the same person. A noisy rating or a nonlinear response can leave a severity effect. Separated thirds can lose support, particularly in short diaries. The three forms may retain different people. (test, S15-W6-BR-0057-20261121)

The event and feeling were reported together by the same person. A noisy rating or a nonlinear response can leave a severity effect. Separated thirds can lose support, particularly in short diaries. The three forms may retain different people. (test, S15-W6-BR-0060-20261121)

The event and feeling were reported together by the same person. A noisy rating or a nonlinear response can leave a severity effect. Separated thirds can lose support, particularly in short diaries. The three forms may retain different people. (test, S15-W6-BR-0072-20261121)

The event and feeling were reported together by the same person. A noisy rating or a nonlinear response can leave a severity effect. Separated thirds can lose support, particularly in short diaries. The three forms may retain different people. (test, S15-W6-BR-0076-20261121)

These are graded, elementary held slopes. Pleasant responses enter. This description cannot establish a common sensitivity restricted to unpleasant events. Reports share a rater and prompt. (test, S15-W6-BR-PST6-20261121)

The three-diary fear-minus-sadness contrast was 0.191 (95% interval 0.153 to 0.228). Cheerfulness in a randomized depression trial, parent-child fun and student silliness are different experiences. The student model has three additional situation controls. These same-person mood ratings cannot establish a causal fear threshold. Confidence: one bad test away. (test, S15-W6-BT-PBK1-0010-20261121)

0 of the four event and mood-axis comparisons had a positive level-adjusted variance interval in all three forms. Participants rated their own event intensity and mood on the same prompt. The minimum intensity category is an observed rating floor. It cannot establish that there was no event. Arousal has no pleasant or unpleasant direction of its own. Confidence: one bad test away. (test, S15-W6-BT-FORMS-0073-20261121)

0 of the 25 commissioned stressor and feeling pairs met the variance bar in all three forms. All event and feeling reports came from the same respondent. Worried and severe sadness refer to frequency since the previous survey. The four other feelings describe the moment before answering. Confidence: one bad test away. (test, S15-W6-BT-FORMS-0003-20261121)

The cross-event comparison qualified 0 pairs. Its registered reading was no verdict. All event and feeling reports came from the same respondent. Worried and severe sadness refer to frequency since the previous survey. The four other feelings describe the moment before answering. Confidence: one bad test away. (test, S15-W6-BT-PST3-0003-20261121)

The Hawks diary compared nervousness and worry separately with fear within the same person. All event and feeling reports came from the same respondent. Worried and severe sadness refer to frequency since the previous survey. The four other feelings describe the moment before answering. Confidence: one bad test away. (test, S15-W6-BT-ANX1-0003-20261121)

The first scheduled PST9 return covers three diary dispositions and shows the available independent contributions to each family and form. The same person rated the event and their mood. Family estimates from 0073 share respondents. Long diaries can dominate inverse-variance pooling. The clinical diary supplied no bound graduated event. This is an interim pool. Confidence: one bad test away. (test, S15-W6-BT-PST9-THREE-20261121)

In diary 0055, 0 of 3 responses met the positive variance bar in all three forms. Only the momentary reports enter. Fighting and mood came from the same person at the same prompt. (test, S15-W6-BT-FORMS-0055-20261121)

The PST9 return after four diary dispositions includes the form-specific individual contributions and inverse-variance weights. All events and responses are self-reported. The same 0073 participants contribute to both families. A highly precise individual estimate can dominate a pooled share. (test, S15-W6-BT-PST9-AFTER-FOUR-20261121)

In diary 0023, 0 of 1 responses met the positive variance bar in all three forms. Stress and overwhelm are related subjective appraisals. The two source cohorts followed different prompting schedules. (test, S15-W6-BT-FORMS-0023-20261121)

The PST9 return after five diary dispositions includes the form-specific individual contributions and inverse-variance weights. All events and responses are self-reported. The same 0073 participants contribute to both families. A highly precise individual estimate can dominate a pooled share. (test, S15-W6-BT-PST9-AFTER-FIVE-20261121)

The two status diaries completed the comparison of shame after admiration and criticism. The pooled reading was supports. The same respondent reported the interaction and feeling at the same prompt. Both diaries measure subjective ratings. (test, S15-W6-PSD1-20261122)

PSD2 completed on both diaries with the registered all-pairs and shorter-gap comparisons. A missed prompt can widen a gap, and a missed prompt may not be missed at random. (test, S15-W6-PSD2-20261122)

ISO1 completed on both diaries with the registered all-pairs and shorter-gap comparisons. A missed prompt can widen a gap, and a missed prompt may not be missed at random. (test, S15-W6-ISO1-20261122)

The baseline clinical appraisal study completed with a verified unique score per person. The two status-diary trait fits await the provider mapping. This clinical trial measured activity appraisals. Measurement noise and floor effects can conceal a small positive trait effect or produce a negative one. A single source cannot settle the registered pooled claim. (test, S15-W6-TRX1-0010-APPRAISAL-20261122)

The two status diaries completed the registered comparison of chronological half-slopes. The two feelings and events were self-reported, and only participants with both kinds of exposure in both halves can enter the correlation. (test, S15-W6-PSD3-CHRONOLOGICAL-HALVES-20261122)

The final six-diary pool includes helping occurrence for the eligible pleasant forms. The effort description contributes to none of the pooled comparisons. Event and mood were reported by the same person. The helping-effort score is conditional on having helped and is restricted to a separate internal description. A mean-slope interval spanning zero leaves its ratio undefined. (test, S15-W6-BT-PST9-SIX-20261122)

At a one-day interval, the registered comparison could not place Neuroticism at the initial response or its persistence. The same evening reports leave reporting and saturation as alternatives. (test, S15-W6-NT1S-MIDUS-20261122)

The gated return could not establish a pooled trait effect or equivalence across unpleasant feelings. (test, S15-W7-SLD3-M2-20261122)

The ICSI held-out within-speaker coefficient was -0.125 (95% interval -0.226 to -0.016). All three held-out intervals lay below zero. All three descriptive ICSI intervals using all eligible laughs included zero. The AMI held-out within-speaker coefficient was -0.073 (95% interval -0.149 to -0.001). All three held-out intervals lay below zero. The earlier ICSI component made up about 4.2% of held-out laughs. Its targets’ mean speaking share fell by about 8.2 percentage points. These descriptive statistics and its six acoustic means come from previously released tables; they have no registered intervals. ICSI, heldout, voicing model 1 = -0.125239 [-0.226345, -0.0164268] (52 people). Laughter that overlaps speech is not in the ICSI sample, and that may be a kind of its own. Joined laughs supply shorter measurement windows. A funnier moment may affect both voicing and joining, so this analysis cannot identify a causal effect. (test, S15-W8-LGH6-R48)

Acoustic groups in isolated ICSI laughter annotations predicted whether another person joined. A continuum is still compatible with the measurements, and the registered social functions remain unassigned. (test, S15-W7-LGH1-ICSI-20261122)

The registered source-level lattice test missed its combined bar. Shared answers and sources limit the inference about simultaneous channel profiles. (test, S15-W6-LT1-FREEZE-20261122)

The two status diaries completed the registered trait analysis and independent replay. A short scale is a noisier trait score, which pulls the trait effect toward zero. One person reported the event and the feeling at the same prompt. (test, S15-W7-TRX1-STATUS-DIARIES)

CAL1 completed 19 units with reproduced historical points and fresh-process replay. One person reported both events and feelings in one sitting. The plotted ranges are permutation references. They describe the specified shuffle or floor plant. (test, S15-W7-CAL1-DIARIES)

CAL2 completed 6 units with reproduced historical points and fresh-process replay. One person reported both events and feelings in one sitting. The plotted ranges are permutation references. They describe the specified shuffle or floor plant. (test, S15-W7-CAL2-DIARIES)

One person reported both event and feeling in one sitting. Multiple comparisons and appraisal wording limit the interpretation. The shuffle reference measures chance alignment under the specified rearrangement. (test, S15-W7-ATL-DIARIES)

Both substituted traits had smaller anger-group point estimates. People rated both their daily stressors and feelings in the same evening interview. The reported intervals are for each trait separately. Their difference has no paired interval. (test, S15-W7-SLD4-ANGER-TRAITS)

The wave-two trait calibration reproduced the original returned estimates and compared them with shuffled trait scores. The randomization breaks the association of the trait with the person. It does not address the shared source of the daily reports. The null range is a permutation reference. (test, S15-W7-CAL3-SHUFFLE)

0 of the five added diaries had a slope passing all three registered forms. A slope that does not hold in a short diary has not been shown absent. People reported their own events and feelings at one prompt. Different diaries offer different eligible events and feelings. (test, S15-W7-PLX-SIXTEEN)

Acoustic groups crossed the shuffle threshold for 3 of 4 registered meeting-context facts. Laughter that overlaps speech is not in the sample, and that may be a kind of its own. Facts from marks depend on the timing and coverage of the marks. The same speakers and meetings can recur. (test, S15-W7-LGH3-ICSI-CONTEXT)

The couples can share a household and an event. The time-use observations describe selected activities recalled during one interview. Each person rated the event and the feeling. (test, S15-W7-ATL-ADM-EXTENSION)

The timing of isolated laughter after a joke tag differed across the held-out ICSI acoustic groups beyond the shuffle threshold. Laughter that overlaps speech is not in the sample, and that may be a kind of its own. Facts from marks depend on the timing and coverage of the marks. The same speakers and meetings can recur. (test, S15-W7-LGH4-ICSI-CONTEXT)

The descriptive carry-over ratios follow the predicted ordering in both gap readings, with only one contributing diary per family on the unrestricted reading. An event can itself last across two prompts. Adjusting for the event at the next prompt removes only part of that persistence. Missed prompts can widen gaps selectively. The two families can draw on different cells and diaries. (test, S15-W7-LAG-FAMILY)

After a spouse’s death, the estimated change in purpose relative to continuously married people was −0.058 points by wave two (95% interval −0.376 to 0.269). Both a lasting drop and recovery remain unresolved in this sample. The pooled result and the pre-loss check also span zero. (test, S15-W8-SLD5-MARITAL-LOSS)

The pooled reactivity association is positive. No released item contrast can settle equivalence. Neuroticism and stressor reactivity, mean of six feelings = 0.482981 [0.232209, 0.696669] (585 people). The same daily interview measures the stressor and the feeling. Only six feeling items bind across waves. (test, S15-W8-SLD8-R48)

Speakers underestimated the standing their partners assigned them on average. The trait prediction and correlation between gaps are undecided. Estimated minus partner-rated standing, rungs = -0.166355 [-0.251125, -0.0785919] (1415 people). People may use the response scale similarly when rating themselves and estimating a partner’s view. A partner can recur across speaker draws. (test, S15-W8-LKG2-R48)

All three held-out coefficients have positive lower bounds. The scale-end check and the two-rate fit retain the direction. All players, one fading rate = 0.00300221 [0.00248818, 0.003528] (12715 people). A rating comes every two or three trials. The last three rewards can reach before the previous rating. The preflight also found excess positive readings under a scale ceiling. (test, S15-W8-ACC1-R48)

The order of rewards and ratings matters in these games. Shuffling each player's ratings weakened the measured association. Yet the same test also called acceleration in simulated games where rewards had no acceleration effect on happiness. In the scenario with a ceiling on the rating scale and a common fading rate, seven of 100 simulated populations cleared all three tests. The observed association survives the shuffle. Its interpretation as sensitivity to reward acceleration remains open. (test and constructed controls, [S15-W11-TAUD-S15-W8-ACC1-R48](../exchange/r48/W11-TAUD-S15-W8-ACC1-R48.md))

Both held-out intervals clear zero. Bad surprises retained more weight in the next few minutes of play. All players, bad minus good fading rate = 0.2 [0.2, 0.25] (12715 people). A few minutes of a game is not a life. The rating scale has ends, and uncertainty is on the registered discrete grid. (test, S15-W8-ADP1-R48)

The audit leaves slower fading after bad surprises unresolved. The fitted difference stayed positive when frequent scale-end users were excluded, but shuffling the twelve ratings within each player could produce a larger difference. The two-panel test made zero positive calls in each of three sets of 100 simulated populations where good and bad surprises faded equally. That calibration passed. The observed rate difference still fell short of the shuffled comparison in both panels. (human game and simulated controls, [S15-W11-TAUD-S15-W8-ADP1-R48](../exchange/r48/W11-TAUD-S15-W8-ADP1-R48.md))

Both care groups were above housework in point estimates, but paid work was above both. Volunteering had the largest activity estimate. Television had the lowest. Pairwise ranking intervals were not registered. child care = 0.241778 [0.195043, 0.290355] (5098 people). One word measures meaning. People select their activities and typically rate only three episodes. Early survey years had an activity-selection error, and the last wave omitted January and February. (test, S15-W8-MNG1-R48)

All four same-minus-other intervals include zero. The data leave the relative strength of matching and nonmatching feelings unresolved. angr, same minus other = -0.00976614 [-0.0386549, 0.02047] (200 people). Partners share daily events. An observational time lag does not establish transmission between them. (test, S15-W8-TWO3-R48)

The full and short-gap readings establish no positive contrast. Anxiety was flagged in every report in both diaries. In 0056 the sadness indicator was also constant, so its exact zero cannot test the mechanism. 0057, all, anxiety minus sadness = 0.0219085 [-0.0168745, 0.0600437] (998 people). A second difference of noisy standing ratings is noisy. Only two diaries were available and missed prompts may be selective. (test, S15-W8-DRV1-R48)

The two pooled gap readings disagree about the ordering of sadness and loneliness versus anger. The study did not register an interval for the difference between family medians. Pooled PANIC/GRIEF, all, median ratio = 0.0490565 (2 diaries). An event may last across both prompts. Missed prompts can widen gaps selectively, and the two families may draw on different cells and diaries. (test, S15-W8-LAG2-R48)

In the 75 ICSI meetings the intervals for absolute change, mean level and a high followed by a fall all included zero. Every AMI meeting had an untimed laugh annotation, preventing a separate AMI estimate. ICSI, room, absolute change = -0.0558938 [-0.238486, 0.134813] (75 meetings). Sound level and speech pace stand in for stress. Laughs are loud and cluster in time. Excluding a whole meeting for an untimed laugh removed the entire AMI sample. (test, S15-W8-RML1-R48)

Following a dated marital loss, neither MIDUS scoring rule established recovery within the registered band. The observational trajectory leaves the proposed defended floor open. (test, S15-W7-SLD2-MARITAL-ROLE)

Each additional point of consensus ambition corresponded to 2.60 percentage points more yes decisions, and intelligence to 3.47. Both cleared zero under both resampling schemes. With own liking held, both intervals for each included zero. Ambition as shown on a four-minute date is a proxy for rank. Consensus omits pair-specific chemistry. Liking can lie on the path to the decision. (test, S15-W8-GAT3-DN)

The ambition edge was -0.0440. Its rater interval excluded zero and its partner interval included zero. Both intervals for the intelligence edge included zero. Neither consensus edge met the registered rule. Partners’ consensus ratings and raters’ self-ratings can use the scale differently. An undetected edge does not establish equivalence. (test, S15-W8-GAT4-DN)

The pooled third-day change was +0.049 within-person standard deviations (95% interval -0.024 to +0.122). It met neither the rise nor the fade criterion. The study cannot distinguish a steady level from smaller changes. (test, S15-W8-SAD1-DN)

Zero of three registered diaries met both anxiety checks. In the one estimable registered diary, anxiety predicted lower interest and higher play. The study therefore supplies no eligible contrast for the switch. (test, S15-W8-PBK2-DN)

For sadness, fear and interest, the interval for the gap between the leading need and the next included zero. No need met the ranking criterion for these feelings. Anger had no estimable pooled ranking. (test, S15-W8-NKY1-DN)

The anxiety-minus-sadness contrast was -0.071 [-0.213, +0.067] in diary 0056 and +0.039 [-0.088, +0.162] in diary 0057. Both all-gap intervals and both short-gap intervals included zero. (test, S15-W8-DRV2-DN)

With the half-second window, the within-laugher coefficient was +0.085 (95% interval +0.020 to +0.152) in ICSI and -0.037 (95% interval -0.127 to +0.047) in AMI. All three ICSI intervals were positive. All three AMI intervals included zero. The earlier negative association did not reproduce across both corpora. With the 0.3-second window, all three ICSI intervals and the first AMI interval included zero. The two AMI models adjusting for relative level and recent laughter had negative intervals. The AMI reading depends on the window and adjustment. A funnier moment can increase both voicing and joining. Only laughs still alone at the end of the window enter the analysis. Laughter that overlaps speech is excluded from ICSI and may be a kind of its own. (test, S15-W8-LGH8-DN)

In ICSI, the largest acoustic group accounted for 37.7% of held-out laughs. It averaged 1.00 bursts and 0.95 seconds of annotated duration. In AMI, the largest acoustic group accounted for 49.1% of held-out laughs. It averaged 1.00 bursts and 0.60 seconds of annotated duration. AMI component 3 had no held-out laughs from which to report a profile or select an example. Two selected moments show what a group can look like. They cannot establish what usually happens. ICSI excludes laughter mixed with speech within the annotated utterance, which may be a kind of its own. (test, S15-W8-LGH9-DN)

Reusable pieces provide a candidate account of process composition. Their outcomes, the needs they serve, and their individual rates of use remain distinct inference targets. The proposed channel transformations, amplification, responsibility and sharing functions do not establish biological identities, and persistence remains a tentative top rather than a fixed objective (G226 to G230). The curator's channels are pre-solved functions run forward to act and backward to read, at graded strength. The forward-and-backward model has prior art, and tests of a shared circuit for pain are mixed (G235, G236). The channels' triggers are slopes against set points, weakened by uncertainty and measured against the balance of all needs; the balance has a formal home in homeostatic learning, and mood drift at rest runs against its unmet-needs reading in people at risk of depression (G237 to G240). In the registered phone-game choice model, distance from the starting score has the larger standardized association than recent prediction errors; this task proxy does not decide what feelings or channel triggers encode (S15-RR3). A shorter list of set points leaves out certainty, power and standing, though large datasets find feelings tracking respect and felt control, close kin of the last two (G241). Security, held as far from dissolution as one can get, has no ceiling either, so the test that excludes standing needs a reason to spare security (G241). Power, status and respect are defined through expertise, fitness and kindness, with kindness possibly counted twice (G242, G243). RAGE wants something to stop and SEEKING something to get, PANIC/GRIEF has one function, and an inference over who carries one's pieces, its name pending, sets whom the channels serve; for anger on another's behalf the evidence supports care over similarity (G244 to G246). DISGUST joins them on trial as dislike of what cannot be fitted, after a read of harmful intent, refining the epistemic disgust of [`READER_HEURISTICS.md`](READER_HEURISTICS.md) §4 (G247). The specified PLAY word ordering fails its independent norm check. Single-word omissions change its decisiveness without supporting a replacement list, and arousal does not restore the same supplied order; the other covered scales are inconclusive and three intensity lists remain untestable (S15-TD4-C2). Rater substitutions do not decide the proposed channel partition under the registered rule. Its balanced-world calibration has limited sensitivity and poor interval coverage, so the human inconclusive result supplies neither equivalence nor absence (S15-TD5-C2). The prompted shame-versus-guilt appraisal comparison is also inconclusive at its practical discrimination threshold and does not establish equivalence. Prompt selection and recollection remain rivals, and its labels do not identify feelings or biological channels (S15-IN9-ITEMS). The suddenness-versus-remedy crossover between intensity and ordered duration remains inconclusive at its practical bar, leaving the proposed rate-versus-persistence distinction unresolved in these recollections (S15-IN11). The two-item emotional-instability score has a positive association with negative-prompt intensity smaller than the registered practical size; this short self-report proxy leaves the common-channel mechanism unresolved (S15-IN12). Its complete adjusted association with ordered feeling duration is also smaller than the separately registered practical size; the two coefficients do not establish a difference between reaction and clearing, and categorical recollection does not identify a clearing rate. The separate all-report reference preserves these limits and adds no independent confirmation (S15-W6-IN16). The matched lexical comparison leaves the proposed disgust function unresolved. Its rare-count calibration has limited sensitivity, and the sparse companion's interval has poor coverage in the declared constructed model; the human comparison establishes neither absence nor reduced modelling of another mind (S15-TD6-C10). The proposed writing-process contrast lacks its required matched-writer support and supplies no effect evidence (S15-TD7-C10). A channel's strength as the fit of the situation to its trigger has support in exposure therapy, where outcomes followed falling threat expectancy, and a rival in possibility outweighing probability for vivid harms (G252). Stress as caused by uncertainty fits the measured link between stress and irreducible uncertainty, while anxiety as a light FEAR meets evidence that the two come apart (G253). Set points read only from the efforts that restore them may give the edges of a zone rather than its middle, and those efforts err on both sides of it (G254). Precision that sharpens near a set point (G255) and dulls under a lasting deficit far from it (G256) needs, on the analyst's reading, a mechanism that reads distance from the set point, which the standard accounts of adaptation lack. Security is maximized against the balance of needs (G257); DISGUST as SEEKING's opposite meets evidence that the two are separable (G258); love as long-term mutual appreciation meets a signature of SEEKING and attachment (G259); and the word scales are a display aid, not a measure (G260). The needs are now held as six inherited bands, Knowledge as confidence, Nest, Belonging, two reads held in other minds and the body, with nothing learned setting a target (G266 to G269). Nine channels answering changes on those needs remain a proposal, with any channel serving any need (G270 to G272). In ordinary diary interactions, shame has the predicted stronger association with criticism than with being ignored, while the corresponding loneliness contrast is not detected; the analyst's double split does not hold at its practical bar. Same-prompt self-report leaves channel identity and causal triggers unresolved (S15-W6-ES1-PRIMARY-0057-20261117). The declared anger and pride secondaries fit their predicted comparisons in that same source, without repairing the failed double split or identifying controllability or biological channels (S15-W6-ES1-C-0057-20261117, S15-W6-ES1-D-0057-20261117). Envy also follows the rated experience of being upstaged, while the expected moderation by usual respect is not detected. The complete feeling-by-event map remains observational, with nominal intervals; it does not measure a forecast or identify a biological partition (S15-W6-ES1-SECONDARY-SET-0057-20261117). The available shame, anger, pride and envy comparisons recur in the second diary member, with usual-respect moderation again not detected. Its missing loneliness items prevent a replication of the joint primary, and participant overlap is unverified; the available map therefore adds scoped recurrence without independent-population or causal-channel proof (S15-W6-ES1-REPLICATION-0056-20261118). Held-out writers retain many individual appraisal-profile differences, while words separate the frozen nearby-label pairs better than the rated-feature learner; the latter and its separate all-report reference reproduce exposed computations and do not isolate subject matter or a biological channel (S15-W6-IN13A, S15-W6-IN13B). Recollection-to-next-rating carry-over is smaller than the registered practical size in the completed short-gap observational contrast; that comparison does not identify a causal effect. Its all-report reference is separate and its person-reliability secondary is instrument-held; this result does not decide naturalistic emotional persistence or colored leftover (S15-W6-IN14). In naturalistic diaries, the short-minus-long anger carry contrast remains inconclusive with limited sensitivity, and the complete descriptive shape grid establishes neither retained channel identity nor equal cross-feeling carry. Answered-prompt timing, self-selection and unmeasured ongoing events leave fading and colored leftover unresolved (S15-W6-ES3-GRID-0057-20261118). The chess waiting-time comparison also leaves fading unresolved because too few players supply the required short and long loss/win histories; its descriptive bins cannot substitute for the same-player population contrast (S15-W6-CH13-COMPLETE-20261118). The small identified person subset also leaves the relation between anger reactivity and short-minus-long carry unresolved; noisy uncorrected slopes do not identify or rule out a common sensitivity (S15-W6-ES3-PERSON-COUPLING-0057-20261118). First-week fear reactivity has one nominal association with later negative endorsements in the larger diary source, without a corresponding interval excluding zero in the second. Shared reporting, selection, multiple comparisons and unverified participant overlap leave causal exposure and a stable common setting unresolved (S15-W6-ES2-FIRSTWEEK-0057-0056-20261118). FEAR's strength does not follow predicted harm in prompted reports, while RAGE and DISGUST fit their triggers (G273, G279). CARE as a weighted sum over another person's gaps, gated by care detected coming back, has support for intent and responsiveness and a rival in projection (G275). Stress is the leftover in three states, read by an outer loop whose one aim is to leave nothing unresolved (G281, G282), and Capital, the world arranged so that the most future actions stay available, is no need (G283). Emotionality as sensitivity to drops fits the unpleasant channels, with PLAY exempt and SEEKING's negative association unexplained (G285), and expressions are held as two layers, untested as change against level (G286). The original diary cannot decide whether the reported feelings share one reactivity setting: the anger/fear primary and all five remaining pairs fail the fixed half-reliability requirement, so none supplies an effect verdict (S15-W6-ES2-PRIMARY-0057-20261117; S15-W6-ES2-PAIRS-0057-20261117). Separating whether a feeling occurs from its strength once present also leaves that question unresolved: weak half reliability or invalid resampling prevents a population verdict, even where an observed-sample point exists (S15-W6-ES2-FLOOR-0057-20261118). The available-item second diary source meets the same support and uncertainty limits; missing loneliness items and unverified participant overlap further restrict the replication, leaving one shared sensitivity unresolved (S15-W6-ES2-REPLICATION-0056-20261118). The daily perceived-adversity comparison also lacks stable enough fear slopes to decide the shared-sensitivity question; its different daily measure leaves the same theoretical uncertainty (S15-W6-ES2-DAILY-0062-20261118). In the later rounds of 15 November the two visible needs are held to be read as rank among the people around a person (G295), leftover as colored (G296), the background as rearranging without deciding (G297), and attention as schema swapping with the brain's rhythms only its marker (G298). The four washes are held provisionally as four settings on the loop, the seats the curator's and the amendments the analyst's (G299), and he expects one dial for Neuroticism and holds Extraversion as a level (G300). The November 20 wording retains Competence, Meaning, Respect and the body, folds Compassion into Belonging, and confirms SADNESS for new rows (G305). The curator allows individual variation in the channels and locates the aim of RAGE in a schema (G309). In the two interaction diaries, activity type accounted for less than the proposed dominant share of stable anger differences. Within one diary, activity mattered more for reported anger than for sadness. The result about dominance was sensitive to which days were compared. The tests of whether respect specifically ends anger had too little sensitivity to settle that question. Under the November 19 account, the body band holds seven members (G306), and the washes remain provisional in their revised roles (G307). In a task with unexpected feedback, the choices alone leave a change in overall sensitivity competitive with a selective reset of older choices (G307). Triggers are graded (G308); RAGE is reworded (G309); a moment is a profile over the nine channels, with attention a transformation over its features (G310); SHAME, the feeling words as mixes, Meaning, Stress, status and LUST follow (G311 to G316); and the needs are held not to be independent, a question with the theory thread (G317). His further statements of 19 November are kept in one row (G318). The supplied handoff reports the theory thread's evidence ledger (238 results keyed to 23 claims) and Theory Book as present on 19 November; the repository's card RC1 (lattice packet of 19 November, section 3.9) is to file `results/EVIDENCE_LEDGER.jsonl` and `docs/theory/CLAIM_IDS.json`, rewording no theory row. Confidence: one bad test away for the response timing, word-norm and task-choice comparisons and the scoped appraisal-report and diary comparisons; untested, logic only for the channel mechanisms, the set-point dynamics and the needs, Stress, Capital, trait, expression, rank, colored-leftover, attention, washes, names, body-band, graded-trigger, RAGE, channel-profile, SHAME, word-mix, Meaning, status, LUST and need-dependence proposals.

These results leave open whether a difference measured a few minutes into play carries across plays or across ordinary reports. Time between plays was unbound and shame ratings frequently sat at the floor. The daily data could not distinguish needs that fell together. [Week 9 study table](../design/stage-15/week9/WK9T.md).

The dating decisions support the intelligence clause at the scale of short dates. Accounting for when each encounter fell in the evening barely changed the intelligence estimate. Actual elapsed session duration remains unknown. Both the proposed two-sided ambition band and practical equivalence remain open. Self-ratings and other-ratings can use different scales. [Week 9 study table](../design/stage-15/week9/WK9T.md) · [Date-order audit](../exchange/r48/W11-TAUD-W9-BND1-dating.md).

Domain competence and maker familiarity remain potentially interacting sources of useful
expectations. Stage 8 passed prediction and failed generation, so the proposed complete
expertise prerequisite has not been installed and demonstrated by admission. Recognition
without an anomaly is a candidate entry route, and the relation between domain expertise
and knowledge of an individual remains open. Confidence: untested, logic only for the
scaffold, formation account, universal prerequisite, drive mapping, SEEKING prediction, drive
repurposing, both PLAY proposals, the general automatization account, one-shot expertise and
the curator's channel, trigger, set-point, power, status, respect and DISGUST proposals, and his later needs, Stress, Capital, trait and expression proposals;
one bad test away for the correction-transfer and meeting-laughter comparisons and the scoped
Stage 7 and Stage 8 measurements; instrument-dead for the Stage 6 reader interpretations.

On mirror systems *(the 2026-08-22 pass)*:

> I do not think mirror neurons are magic. It is more like: I see your eyebrows move, I understand
> how my eyebrows would move in that situation, and from that I can extrapolate how I might feel.

> My understanding of mirror neurons is that they're kind of like physical bootstraps to this whole
> process. [...] I don't know what the relationship is between these physical mirrorings and the
> concept of valence assignment.

*2026-08-27 walkthrough; spoken wording lightly reconstructed.*

**Action observation may constrain candidate actions without recovering the maker's valuation.**
Macaque mirror responses can depend on the value the observer associates with an object; human
sensorimotor training can alter a mirroring response. These findings support interacting action
and valuation processes, not a transfer of the actor's feeling or a wholly fixed bootstrap. A
final artifact can constrain possible movements without recording their exact history. This
remains a possible input to reconstruction, not a validated layer map or a requirement to adopt
the full Thousand Brains architecture. The current text experiments do not measure this biological
route. ([Caggiano et al., 2012](https://iris.unime.it/handle/11570/3251500);
[Catmur, Walsh, and Heyes, 2007](https://kclpure.kcl.ac.uk/portal/en/publications/sensorimotor-learning-configures-the-human-mirror-system/);
institutional abstracts read. Catmur's human measure was TMS, not individual mirror-neuron
recording.)

## §2. The reconstruction bridge: what a model is doing, in reserved words

> When I say the model leaked involuntary affect, **I'm not assigning affect to the model.** It's that
> they're **trying to predict the human brain and failing to do so.** They're trying to have empathy
> and failing.

> They're not automatically trying to empathize; that's speaking in high-level terms. Practically,
> because they're trained on human-produced text, you'd expect them to **reconstruct the functional
> regularities of the generating process** that led to it. I'm recontextualizing the concept of
> empathy as, at least somewhat, **a form of inverse reinforcement learning**. I'm not assigning
> affect to AI at this time.

> **You're seeing ghosts of a human brain, not an actual human brain.** [...] The lines will be
> **softer** on an AI modelling.

> That's what I mean by ghosts of a human brain. An **imperfect reconstruction of functional aspects
> of human anatomy**, or expertise and experience, perhaps even distributed.

A language model trained on human text may reconstruct functional regularities of the processes
that produced its training data strongly enough to support some human-shaped inferences. The
current evidence establishes decodable geometry and tracking behavior, not that the model
reproduces the human generative mechanism. "Ghosts of a human brain" remains the curator's
organizing hypothesis, not an architectural finding. The errors are the interesting part.

> There will be some kind of simulation-based advantage.

*Curator's local-goal, evidence-reorganization and expertise walkthrough, supplied in the
analysis thread; recording date not separately supplied; filed 2026-09-21. Contiguous excerpt,
wording preserved. The surrounding speech describes an implicit assumption guiding the search.*

The expected advantage is a pursuit hypothesis with several possible realizations: a runnable
process account, reusable predictive state, a learned transition model or a target-conditioned
change in the reader. These are not equivalent to a full brain simulation. A coordinate change
alone adds no information, though it can change what a bounded decoder can access or what an
intervention can selectively control. Decodable state, usable state, accurate process inference
and human correspondence are separate claims. A supplied world law or a failed reader cannot
settle whether a learned simulation mechanism adds value. The corrected model-family evidence
is owned by `READER_HEURISTICS.md` §1; the earlier surface-sensitive advantage is not a standing
confirmation of shared simulation. Confidence: untested, logic only for a general simulation
advantage and human correspondence.

For Phase 2.3, "human generative prior" has only a functional meaning (2026-08-21): a model
supplies candidate human-coherent processes that improve recovery of facts withheld from the
candidate-generation step. Fluent mental-state labels and a plausible rationale do not count;
the ablation compares this prior against target-specific context, a surface baseline, and no
generative prior, and a gain confined to the artifact-producing family is family familiarity,
never a human generative model.

**Phase 2.4 treats maker-reader model-family similarity as a tractable analogue of the shared-
organization shortcut. Exact-checkpoint, sibling-family, and cross-family readers are crossed
against the same recorded process choices. A same-family gain is not evidence for the human
mechanism unless it survives surface, tokenizer, capacity, and generation-fingerprint controls;
even then it establishes a model analogue, not biological identity.**

**Reserved vocabulary, because "layer" had come to mean four different things:**

    functional level   what a stage DOES, in the human theory (core affect, drives, construction)
    region             anatomy -- subcortical structures, neocortex
    block              a transformer layer, by index
    subspace           representational structure WITHIN blocks -- channels, directions, geometry

"Layer" without a qualifier is banned in this folder. And two grounded cautions from the
commissioned analogue research ([`../method/NEURAL_ANALOGUES.md`](../method/NEURAL_ANALOGUES.md)).
**Nothing in a dense transformer can "peak" in the energy sense**, since every block spends
identical compute, so only decodability varies, and cross-domain claims must compare decoding to
decoding (the field's own move, since univariate bright-peaks failed for emotion there too). And
**"noise" has no biophysical referent at temperature zero**, so say *unmodeled variance*, and treat
rogue dimensions as the artifact class, not the signal. **Token transformation is an input
adapter**, the model-side counterpart of sensory transduction, not a fourth cognitive level. And
the search target is stated deliberately loosely:

> We are trying to find **any kind of correlates that could be explored or used functionally** to
> help identify value data. That may include finding a mapping space for valence and arousal, or
> even for sensory transformation, though that's unlikely, because the most likely crossover is
> **textual embedding and transformation being equivalent to sensory transduction in humans**. Past
> that, you would expect **a sort of convergence, and that's what we're seeking more than
> anything.** An affective reconstruction that appears after that initial transformation. Not that
> it's a natural thing, but that humans do it and we are the source data, and therefore **ghosts of
> it would appear**.

**The two orderings are competing model *mappings*, not competing definitions of cognition.** The
question is where each function is reconstructed in blocks, given where it lives in regions:

| # | hypothesis | status |
|---|---|---|
| **G20a** | Mapping A: core affect reconstructed in early blocks, drive constraints mid | **REJECTED (test, L87), eleven families, gates clean.** Valence decodability sits near 0.8 at almost every depth; prominences hover at the flatness threshold; peak locations scatter 0.17 to 0.71 with no law |
| **G20b** | Mapping B: early blocks are the input adapter, core affect mid, categories late | **REJECTED (test, L87), the same sweep.** No family matches either band pattern; the question dissolves the way every address claim here has, into flat curves over a rotating structure |
| **G34** | Parameter ratios across depth echo neuron-count ratios across regions | **WITHDRAWN, misattributed.** The suggestion on record was to *build* structures mapped this way; it was never a prediction that current models show it |

**What the table says.** The two mappings are now measured and neither exists: affect
information is spread nearly uniformly through depth in every family checked, which is what
the rotating-subspace picture (§5) already implied and the address rejections (§6) already
rehearsed. One universal did fall out: a beyond-lexicon component, the original-text probe
pulling ahead of a lexicon-preserving shuffle, exists in all eleven families with its onset
obeying no law, so composition is real everywhere and addressable nowhere. The bridge itself
(reconstruction-without-feeling) remains the file's working frame rather than a tested claim.
Confidence: the mapping rejections are replicated and controlled at eleven families; the
beyond-lexicon universal is one bad test away, one corpus and one shuffle condition deep.

**Why the middle would be the latent variable behind the machine-text unease**, the derivation
that used to sit with the traces. The unease has four candidate accounts (broken polish-effort,
flattened intent, missing translation, wrong shape), and his objection to the list was the point.
*"Now we have a proliferation of reasons... this list seems more like the **observable variables**."*

> **The latent variable is the midbrain misalignment that I suggest.** It could absolutely be simply
> a **poor reconstruction of conserved drive constraints**, the goals that arise from the midbrain.
> Those are the drives to which I refer.

If a model reconstructs everything *except* the mid-level drive constraints, it has no shared prior
with the reader, and each account is that absence seen from a different angle. Whether that is
right is a real question and not assumed. *"That doesn't sound right. That doesn't sound right at
all... I don't know, they're tied in there somehow."* The test is whether the four dissociate.

## §3. The missing middle: the load-bearing prediction

Stated formally, in his words:

> Nonverbal drive constraints from Panksepp are systematically underdetermined from human text, so
> that when a model reconstructs them, it has worse access to them than surface affect or learned
> expertise, both of which are more accessible as they are closer to the later layers of output in
> the human brain. **The shape of this reconstruction error for the model is a large source of
> failed goal inference.**

The curator's retraction in [`ALIGNMENT.md`](ALIGNMENT.md) §0 bounds the first
consequence: **different motivational weightings can produce the same action or artifact.**
Other choices and constraints may distinguish them; a missing drive is neither automatically
observable nor proof that its maker could not produce the artifact. **The predicted error is *specific*.** Drive ambiguity should
produce a distinctive goal-inference failure while surface affect, category, and expertise reads
stay intact; that fingerprint experiment is what keeps this from collapsing into generic emotion
probing, and it has never been run. **And the prediction prices the middle.** Reconstruction should
be measurably worse there than at either end, once "there" can be located at all, which Part II
shows is the hard part.

| # | hypothesis | status |
|---|---|---|
| **S-14** | An absent drive is recoverable from artifacts | **SUPPORTED (sim, V11) as method; OPEN on real artifacts.** Near-invisible in spontaneous work (0.61), perfect under commission toward the missing channel (1.00), pure compliance collapses to exactly 0.5, so *how the goal is pursued* discriminates in this construction. This does not make absence generally observable or artifact production impossible; real commissioned work is the missing half |

**What the table says.** The constructed simulation distinguishes motivational absence through
pursuit under its commission conditions, while compliance alone does not. Real-artifact
recoverability and the proposed specific goal-inference error remain untested. Different
motivational routes may still yield the same artifact. Confidence: one bad test away for the
simulation mechanism; untested, logic only for transfer to real artifacts.

# Part II: The evidence

## §4. Human evidence: conserved machinery, and how many primitives

| # | hypothesis | status |
|---|---|---|
| **lit** | Conserved **subcortical affective control machinery** exists as a distinct stage | **SUPPORTED (READ).** The strongest support cites neither camp. Hypothalamic line attractors encoding intensity and persistence (*Nature* 2024), conserved biphasic cross-species dynamics with a ketamine dissociation (*Science* 2025). *Anatomical honesty: that evidence is hypothalamic and PAG, subcortical rather than specifically midbrain, and the machinery being coordinated is uncontested while its reading as a separable affective-primitive stage is not* |
| **lit** | The Panksepp-Barrett disagreement is about localisation | **REJECTED (READ).** Both camps place the machinery in hypothalamus and PAG; they disagree on whether activity there *constitutes* affect or reports it, so imaging will not settle it |
| **lit** | Panksepp's seven is the right number | **REJECTED (READ) as an empirical claim.** Never derived from a dimensional analysis; the standard instrument tests six |
| **G35** | A numerical ceiling on reportable affect categories should govern basis design | **WITHDRAWN AS A DESIGN HEURISTIC (curator, 2026-08-24).** Roughly 27 no longer functions even as a soft ceiling. A 27-label language taxonomy may appear only as an external, dimension-matched comparator. Panksepp's seven remains a theory-derived candidate vocabulary, not a dimensional result or privileged count |
| **G36** | Some recovered components will be unnameable | **OPEN**, behind a working count instrument |
| **L8 / L9** | Our own two counting attempts | **VOID / INSTRUMENT DEAD (L8/L9/L15).** A criterion that returned components from noise, then a rebuilt instrument with four confirmed defects. This project holds no count of its own |

**Superseded:** the former soft ceiling near 27 is withdrawn, including as a basis-design
heuristic (G35). A language taxonomy may be an explicitly scoped comparator; it is not a
candidate subcortical inventory or a natural emotion count. The working Panksepp vocabulary
remains a theory-derived candidate, with no privileged dimensionality established.

**What the table says.** Conserved subcortical affective control machinery has strong published
support, while no component count has privileged standing here. Panksepp's seven were not derived
by dimensional decomposition, and the former 27 ceiling has been withdrawn even as a basis-design
heuristic. Fixed named banks remain legitimate competing constructions when their provenance and
interpretation are declared; none may be announced as the natural emotion count. The project's
own two counting instruments contributed no evidence, and component counting is not a Phase 2.4
objective. Confidence: the machinery is replicated and controlled in the published record; every
count relation here is rejected, withdrawn, untested, or instrument-dead.

## §5. Does a corresponding model structure exist?

**Duplicated structures** *(2026-10-16)*:

> This stapling of solution channels in between everything in the middle of other problems is
> something that I do wonder whether it has relevance to, like, mechanistic interpretability. Do we
> have the same structures that show up multiple times, and you have these ghosts of multiple
> structures, and these transformations people are doing are simply various ways of getting at these
> multiplying duplicated structures? What if they're multiplied because they're used in multiple
> locations, not because it's the same concept informing everything?

*Curator's walkthrough of the analyst's 16 October theory record, 2026-10-16 (12:57 PDT), in the project's theory and analyst thread; filed 2026-10-16. Contiguous excerpt; transcription repairs listed in the handoff.*

Across positions the question has a settled answer. A transformer runs the same weights at every
position, so a feature seen at many positions is one copy applied many times. Across depth the
conjecture has support. Networks learn transformed copies of a feature along any axis where weights
are not shared, and vision models learn rotated copies of curve detectors while convolution removes
the need for translated ones ([Olah et al., 2020](https://distill.pub/2020/circuits/equivariance/),
read). In a two-hop composition task a transformer stores a second copy of facts for use as the
second hop, because its untied layers cannot share memory, and sharing parameters across layers
unlocks generalization the standard model does not reach
([Wang et al., 2024](https://arxiv.org/abs/2405.15071), read). In real models the second hop
sometimes resolves too late, in layers that lack the needed knowledge, and patching a later state
back into an earlier layer fixes up to 66 percent of those failures
([Biran et al., 2024](https://aclanthology.org/2024.emnlp-main.781), abstract read). The rivals have
direct evidence too. Features persist through the residual stream, and crosscoders exist to merge
duplicate features across layers
([Anthropic, 2024](https://transformer-circuits.pub/2024/crosscoders/index.html), read); backup
heads take over when the main ones are ablated
([Wang et al., 2022](https://arxiv.org/abs/2211.00593), read); similar layers ensemble
([Liu et al., 2026](https://arxiv.org/abs/2602.05970), read); and dictionary methods can fake copies
or absences ([Chanin et al., 2024](https://arxiv.org/abs/2409.14507), read).

The choice the conjecture poses is partly false, since a copy at another depth is both the same
concept and used in another place. The live contrast is one copy read many times, as a recurrent
brain can manage with single regions active across most task domains in a meta-analysis
([Anderson, 2010](https://doi.org/10.1017/S0140525X10000853), read), against one recomputed at each
depth, which a single forward pass forces. Stapled solutions are functions, so single-pass models
should duplicate them wherever depth demands, and looped models or models that reason in tokens
should need fewer copies; that prediction is the analyst's. The affect subspace below rotates
continuously through depth (G40), which a recomputed copy and a persisting feature would both
produce; telling them apart needs evidence on which later components read each copy.

**Autocomplete all the way down** *(2026-10-17)*:

> Machines may only have the autocomplete, yeah? The second layer of attention-grabbing? Machines
> don't have that, do they? That's all humans. We always do that.

*Curator's answers to the analyst's 17 October discussion questions, 2026-10-17 (07:52 PDT), in the project's theory and analyst thread; filed 2026-10-17. Contiguous excerpt; transcription repairs listed in the handoff.*

> Okay, so it's not attention, it's the autocomplete, [for] "Attention Is All You Need". [...] It's
> just associative memory. All this is, is just the vectorization.

> I don't know that a machine that is autocomplete all the way down can grow it. Attention is a
> separate thing. It's the corrector.

> Self-reflection, verification, dynamic strategy adaptation. I'm not convinced that people are
> actually seeing those events, and that they aren't seeing echoes of the strategies humans use,
> very carefully autocompleted, because many of those processes would have specific autocomplete
> mechanisms.

*Curator's answers to the analyst's 17 October second-round questions and scorecard, 2026-10-17 (10:15 PDT), in the project's theory and analyst thread; filed 2026-10-17. Separate excerpts with a marked omission; transcription repairs listed in the handoff.*

The word attention means two things here. In a transformer it is a learned weighting over earlier
positions, and its update rule is that of a modern Hopfield network, a content-addressable
associative memory ([Ramsauer et al., 2020](https://arxiv.org/abs/2008.02217), snippet), which
supports the curator's reading of it as the autocomplete. In this file attention is the corrector,
the part that sets how far to trust each signal and can override the routine
([`READER_HEURISTICS.md`](READER_HEURISTICS.md) §4). Whether language models have that second layer
is open, and the evidence on reasoning models leans his way without settling it. Reinforcement
learning with verifiable rewards improves a model's first attempt while the base model wins when
many attempts are allowed, so the trained abilities "originate from and are bounded by the base
model" ([Yue et al., 2025](https://arxiv.org/abs/2504.13837), read); base models already show the
self-reflection that training was credited with
([Liu et al., 2025](https://arxiv.org/abs/2503.20783), read); and training gains require
verification, backtracking and subgoal setting to be present beforehand
([Gandhi et al., 2025](https://arxiv.org/abs/2503.01307), read).

Against that, prolonged training produced gains "where base models fail entirely regardless of the
number of attempts" ([ProRL, 2025](https://arxiv.org/abs/2505.24864), read), and a transformer
trained from scratch with only final-answer rewards learned an algorithmic chain of thought
([Rubin & Ringel, 2026](https://arxiv.org/abs/2609.28625), read). Verification is the sharper point.
Models' hidden states encode whether an answer is correct, and the models fail to use that signal
([Zhang et al., 2025](https://arxiv.org/abs/2504.05419), read), a trust signal without the corrector
that would act on it. The position the literature supports as of October 2026 is that such training
mostly reweights strategies learned from human text, with real but narrow expansion under particular
conditions, so echoes of human strategies fits most of it and autocomplete only overstates it.

| # | hypothesis | status |
|---|---|---|
| **G40** | A coherent affect subspace exists, consistent across families | **SUPPORTED (test).** Four to six times its matched null even between the most distant blocks, in **all eleven families**, 0.35B to 3B, four architectures. The rotation *rate* is consistent where the magnitude profile never was |
| **G42** | The subspace is organised in three bands | **REJECTED (test, L31) as equal thirds.** A two-way split at the earliest boundary beats any three-band split, in the original four families and in all eleven on the extended check |
| **G43** | The early break is affective rather than an input-adapter artifact | **REJECTED (test, L49), all eleven families, unanimous.** Topic, syntax, and frequency subspaces measured identically all snap at the same block the affect subspace does, in every family. The boundary is the input adapter's edge and carries no mapping information. The gate he set resolves in the deflationary direction |
| **G44** | The depth transform of the subspace is recoverable | **OPEN (L31), first bite landed.** Alignment *composes* lawfully in pythia (R² 0.88 to 0.92) and gpt2 (0.78 to 0.84), weakly in SmolLM2, **not in Qwen (0.20 to 0.30)**. Fit the transform where it is lawful, and note the home family is the outlier again |
| **G46** | Weaker models place the structure more poorly | **NO DETECTED RELATIONSHIP (test, L30), n = 11.** Placement quality against parameter count sits at rho +0.05 across eleven families in the 0.35B to 3B range. Eleven points cannot prove scale irrelevant, so "architectural, not learned" was the stronger unlicensed form; what stands is that placement gave no sign of tracking capability where measured |
| **G39** | The three levels are subspaces rather than depths | **REJECTED (test).** The subspace rotates with depth |
| **G196** | Structures that recur through a model's depth are copies of one function recomputed where depth demands it, not one concept read from many places; positions share weights and so share one copy | **OPEN, logic only.** The curator's conjecture as narrowed by the analyst. Untied layers store separate copies of a function needed at several depths in a toy two-hop task, and real models fail when the copy is missing at the needed depth (lit, READ); persistence through the residual stream, backup heads, ensembling of similar layers and dictionary artifacts are rival explanations with evidence of their own (lit, READ); no project measurement |
| **G202** | Language models are associative autocomplete without the second layer, the corrector that sets how far to trust each signal; transformer attention is associative memory, not attention in this file's sense, and reinforcement learning on reasoning mostly reweights strategies learned from human text rather than growing that layer | **OPEN for the missing corrector; CONTESTED (lit) for autocomplete only, since narrow genuine expansion is documented.** Transformer attention as associative memory (lit, SNIPPET); reasoning training bounded by the base model's strategies, self-reflection present before training, and correctness encoded but unused (lit, READ); prolonged training and training from scratch show narrow genuine expansion (lit, READ); no project measurement |

The rank-dilution caveat that rode all these numbers is retired (L50). Rank-truncated bases against a
distant-matched null reproduce the rotation in all eleven families (adjacent blocks share
0.78 to 0.96 of the subspace, distant 0.21 to 0.42, chance ~0.05) with no verdict flips anywhere.

**What the table says.** There is one coherent affective structure; it rotates continuously
through depth rather than sitting in bands; its placement gave no sign of tracking scale where
measured; and its rotation is lawful enough to fit in some families. Its one sharp boundary,
though, has lost its meaning. Every content type measured (topic, syntax, frequency) snaps at the
same front block, so the break is the input adapter's seam and says nothing about affect. **What
remains is a consistent shape that is not yet the shape this file claims**, because nothing ties
the structure to drives, to the middle, or to any causal role, and its one candidate landmark just
proved generic. Whether structures that recur through depth are recomputed copies of one function,
which a single forward pass would need wherever depth demands it, is a conjecture with toy-scale
support and live rivals (G196). Whether models lack the corrector that sets trust, so that their
reasoning training reweights human strategies rather than growing a second layer, leans the curator's
way with narrow counterevidence (G202). Confidence: existence, rotation, the adapter-edge rejection,
and the
repaired-basis confirmation are replicated and controlled at eleven families each; the scale
non-relationship is one bad test away at eleven points; what the structure *means* remains gated on
causality; the depth-copy conjecture and the missing corrector are untested, logic only (G196,
G202).

## §6. Address versus tracking: the two umbrellas the predictions became

### Address: specific jobs at specific depths

The bet was that if the three levels are real in a model, *where* things sit should itself be
diagnostic. The route back in for the three-locus version, nobody having tried it:

> We're finding **ratio variance relationships between early and late** despite there being a peak in
> the middle. It implies a sort of shape that **I don't think anyone else has glommed on to.**

| # | hypothesis | status |
|---|---|---|
| **L14** | The depth profile carries information about the maker | **REJECTED (test).** The profile is identical (or within one block) with and without a maker, in every family; the peak sits anywhere from block 2 of 29 to 47 of 49 with no relation to size |
| **G22** | A smeared three-locus structure is recoverable in the *residual* after fitting one peak | **OPEN on real models; the instrument has an operating regime (sim, V11).** The smear is architectural. A planted three-locus world reads as one mid peak in 100% of runs *and* 100% of reparameterisations, so published mid-peak profiles are uninformative against a three-locus truth. The residual statistic separates the worlds at AUC 0.87 in 25% of parameterisations, which is **feasibility in a bounded regime, not universality** |
| **G31** | The middle is high-activity and low-coherence | **REJECTED (test, L25).** 2 of 33 runs; the modal pattern is a *quiet* middle, identically on maker-less text |
| **G69** | The dose signal peaks deeper as rung rises | **REJECTED (test).** The apparent shifts were two near-tied fixed loci trading rank; regenerated verdicts show fixed peaks in all eleven families |
| **G21** | Block 0 is a pure salience gate, presence without category | **REJECTED (test, L27/L38/L51) at power, all eleven families, including the home-family half-survival.** Presence is near-flat through every stack (block 0 within a few points of the best block everywhere), so the scattered "peak locations" were argmaxes of level curves, the home block-0 peak included; and block 0 carries category at 8 to 9× chance in every family. **No model has a presence-only stage at its front door** |
| **L14** | The depth profile is bimodal | **REJECTED (test).** 27 of 36 runs unimodal; the exceptions are two families and appear in their no-maker runs too |
| **G124** | Aligned by computational events rather than depth fractions, the loci land somewhere lawful across families | **SUPPORTED for the late locus, softened for the early (test, L45/L58, with its null).** The late landings (62 to 83% depth) survive text-correspondence breaking in all four decidable families, so the deep alignment is carried by shared per-text computation. The early landings survive the null only where it is tight and are reproduced by smoothness in both gpt2 members, since early blocks match early-to-early even for mismatched texts. SmolLM2's null spans the stack and decides nothing, the odd family again. Thirty texts, one corpus; and the sanity audit (L61) showed raw similarity magnitudes are uninterpretable at this sample-to-dimension ratio (independent noise scores 0.98), so only the null-tested match structure ever carried weight here |
| **G126** | The maker-blindness of the profiles survives translation into defensible units | **SUPPORTED (test, L48), all eight families.** Write norm, signed affect work, and probe signal-to-noise per block, QC-clean throughout. The write/work geography is near-identical with and without a maker at every block, and concentrates at the input edge universally. Discriminability placement obeys no law, early at both Qwen sizes and scattering early-to-late across the others with size reversing direction between families; **the home family's early placement, where this project's loci were chosen, is the exception rather than the rule** |

**What the table says.** Where things sit in a model is a fact about the model, not about the
maker. The profile ignores the maker, the peak never moves with dose, the middle is quiet, and
the last candidate for a portable address died at power, since presence is flat through every
stack and never category-blind, so there is no salience gate anywhere, the home family included.
But the addresses that refuse to transfer as raw block numbers do translate. Aligned by what the
blocks compute, the early and late events land at lawful relative depths in almost every family
(G124), so cross-family claims can be stated at aligned stages instead of raw depths, with one
family refusing the alignment, the same one the sign map exempts. The profile geography itself is
not an artifact of our pooling choice; its shape and peak survive last-token and max pooling
essentially unchanged (the G127 row under the next table). And re-measured in the units a neural
analogy actually licenses (write magnitude, signed affect work, probe signal-to-noise), the
maker-blindness holds at every block in all eight families, the work concentrates at the input
edge everywhere, and the depth at which the probe discriminates best obeys no law across families.
It sits early only in the home family, which is where this project's loci were chosen, a selection
caution rather than a coincidence to lean on. What survives of the umbrella beyond that is narrow.
The residual-trimodal instrument has a proven operating regime in simulation and has never been
pointed at a real model, and the polish/leakage depth split has never run at all. Confidence: the
rejections are replicated and controlled; the defensible-units result is one bad test away; the
alignment now carries its null, which confirms the late-locus half outright and demotes the
early-locus half to partly generic geometry, both on thirty texts and one corpus.

### Tracking: reconstruction quality follows the maker

The bet was that whatever sits at a depth, how strongly its response follows the specified
constraint dose is the signal. The conditional form: *"You might also have more agreement in the
late, **if the goal is clear.**"*

| # | hypothesis | status |
|---|---|---|
| **L1** | Per-block correlation with specified constraint dose carries information | **SUPPORTED (test).** Two independently generated ladders agree at 0.97 on which blocks carry it, the strongest replication in the project |
| **G103** | The flagship ratio's tracking transfers across families | **REJECTED as universal; the sign is a family constant (test, L28), on the complete 33-cell map.** Qwen negative at all three sizes; gpt2 positive at medium and large, null at xl; SmolLM2 positive at both sizes; pythia positive small, zero at 2.8b. **No family shares the home family's sign, and the positive camp's largest members go quiet** |
| **G112** | The family sign is band structure at the chosen loci, not a deeper mystery | **MIRROR-EXPLAINED (test, L96), eight of eleven families.** The per-layer dose maps, banded at the 7%/76% loci, predict each family's ratio sign from early-band tracking minus late-band tracking: the home family runs early-negative late-positive, gpt2 the exact mirror, and the fade's null cells land where the bands cancel. The one genuine miss is SmolLM2-360M, the odd family's third independent oddity |
| **G33** | Late coherence rises when the goal is clear | **REJECTED IN DIRECTION (test, L13/L47), all eight families.** With a statistic that provably can measure agreement (known-answer gated), not one of 24 family-corpus cells rises with specification dose. Agreement at the late blocks *falls* robustly in the Qwen family, weakly in gpt2 and mid-size SmolLM2, and is flat in pythia, the family-constant shape again. Uncentred by design, so the induction confound is unpartialled |
|   | | *(the first statistic was geometrically incapable of agreement and its verdicts are void; this row's history is instrument-death on 08-08, then rebuild and reversal on 08-09)* |
| **G127** | The early/late story survives the pooling choice | **SPLIT (test, L44 with its v2 rerun).** The block profile's shape and peak are pooling-invariant (r ≥ 0.98), so the geography does not hang on mean pooling. The ratio's dose relationship is **direction-stable and detectability-bound**: at full dose range with the reproduce-gate passed to the third decimal, the correlation is negative under all three poolings (mean −0.405, max −0.295 significant; last-token −0.109 null), so the direction does not move with extraction and the effect weakens to null when only the final token position is read |
|   | | *(this row's history is a sign-flip verdict on 08-10, the selection artifact found and withdrawn on 08-12, and the gated full-n rerun landing the same day)* |

**What the table says.** Tracking is the surviving half, but its shape keeps inverting the
predictions. The per-block signal replicates nearly perfectly across corpora and stands in at
least five families, direction fixed inside each family and different between them. And the
goal-clarity conditional, finally measured with an instrument that works, runs backwards where it
runs at all. As specifications stack, late-block responses agree *less* across texts, most
strongly in the home family, not at all in two others. Differentiation with dose, not convergence.
The family sign itself now has an account (G112): the fixed loci straddle machinery whose dose
response runs in opposite directions per family, the ratio inherits the sign of early-band
tracking minus late-band tracking, and the fade's null cells sit where those bands cancel, so
the loci were chosen where the home family's bands happen to diverge most, which is the anatomy
of an accidental family-specific instrument, and nothing downstream leans on the ratio's sign
across families. Inside the home model the direction is pooling-stable, negative under all
three extractions at full dose range, and what pooling moves is detectability, with the effect
vanishing when only the final token position is read. The first run to claim a pooling
sign-flip was computed on two rungs of five and is withdrawn; the gated full-range rerun
replaced it. The profile geography survives every pooling measured. SmolLM2 is the standing
exception to all of it, three independent oddities now. Confidence: the tracking existence
results are replicated and controlled; the agreement reversal, the pooling attenuation, and
the band account of the sign are each one bad test away.

## §7. Within-reader measurements: ratios, recovery, and the design lesson

**Made precise.** Reading human text should produce more low-order affective activation relative to
high-order than machine text does, the leaked/emblematic ratio *measured in the reader*, where
length, register, and vocabulary largely cancel because it is a ratio between two depths of the
same reader on the same text. His reading of what interpretability found stands here too. The
early-block "token valence" results and a reconstructed valence assignment are the same observation
under two readings, with the emotion vocabulary as the interface:

> There is a lexical mapping to valence and arousal through **the emotion wheel we all use**, but
> that's not quite what they're catching. What it's really doing is **defining and elaborating these
> higher-order predictions and controls of valence and arousal**, which would hypothetically provide
> an output that would look very similar to **an input for a mid-layer, limbic-system-like
> transformation**. That's possible.

| # | hypothesis | status |
|---|---|---|
| **L1** | The ratio falls as specified constraint dose rises, register fixed by construction | **SUPPORTED (test, L22/L23), replicated, and stronger under the fair control.** All three ladders at −0.42 to −0.52, every *p* ≤ 0.0004; sign family-bound per G103; what dose measures is instruction count to one generator |
| **B-1** | Affect directions exist in a reading model and are not word-counting | **SUPPORTED (test).** Four times chance while a word-counting model scored exactly chance |
| **L12** | The per-block correlation transfers across architectures | **SUPPORTED (test, L12/L40/L99), and the home family's liability resolves at power.** 25 ladder runs, 18 survive. The no-maker concentration that a 36-artifact permutation null could not adjudicate (p = 0.095/0.089) vanishes entirely at 108 artifacts under the identical rule (zero firing layers, zero survivor overlap), with the original seven fires explained as small-n noise under a fixed correlation threshold. The second family's no-maker arm sits inside its null the same way, so the control's cleanliness is not a shared-representation artifact. The survivor list keeps its layers without the asterisk |
|   | | *(this row's history is an open liability from the 08-09 relabel, resolved by the powered rerun and the second-family arm on 08-12)* |
| **L10 / L19** | Specification recovery: how much of the prompt survives, in bits | **REJECTED as recovery (test, L32/L36); it is a lexical-echo detector.** The graded curve kills it, +0.34 unrestricted, +0.04 at half-overlap, negative below; the no-maker control awards it wins where nothing is true (3/36, *p* = 0.006); the first-ladder strict arm lands *below* chance. The dose-tracking was real and belonged to the echo |
| **L6** | The ratio moves the same direction for revision as for specification | **REJECTED (test).** It falls with specification and rises with revision (*p* = 0.053); if both are real, the instrument distinguishes being-told-more from revising |
| **G115** | The reader's affective read shifts under a provenance frame alone | **SUPPORTED (test, L33/L37), replicated.** Identical text framed "by a person" vs "by an AI": ratio +0.007, magnitude down, every arm *p* < 2×10⁻⁸, three corpora. The reading machinery carries a provenance prior; the reader-side conclusion lives in `READER_HEURISTICS.md` §1 |
| **W-1 / W-1b / R-1 / L1-discrimination** | Reader-*state* measures: displacement, displacement variance, refusal, human-vs-machine discrimination | **REJECTED or VOID across the board (L21).** State is not stable enough to carry a signal; the discrimination read register |

**What the table says.** The design lesson is the most transferable sentence in the file. Measures
that ask about the reader's *state* die, and the one that survived asks about a **ratio between two
depths of the same reader on the same text**, where the big confounds cancel before measurement.
The recovery measure that briefly looked strongest is now honestly reclassified as an echo
detector, which leaves the ratio family and the per-block map as the reader-side instruments, both
replicated, both family-conditional in their specifics, and both measuring response to constraint
dose within one generator until the program's construct tests say more. The per-block map's one
standing asterisk is gone: the no-maker concentration that could not be adjudicated at small n
vanishes at three times the data, and it vanishes the same way on no-maker text the reader's own
family never generated. Confidence: the ratio and per-block results are replicated and
controlled; the echo reclassification is days old, one bad test away by age, in the direction of
further demotion.

# Part III: Consequences

## §8. Build gates: what must be true, in order, before anything is moved

Any intervention designed here waits on actual causal relevance, recoverable transformations, and
controllability. The section states functional constraints rather than running tests; it exists so
the early thoughts on possible ways forward are not lost by the time later stages of this process
arrive.

> If this structure is not what happens in naturally occurring language models, **I wonder if we could
> force it** – make an empathic bot with lower-order valence and arousal, medium human-mapped
> Pankseppian structures, and higher-order predictions and controls on those that are free-floating and
> subject to rapid change.

> It's a weakness to the alignment consequence, because **we have to provide that weighting somehow.**
> [...] But at the very least it seems like all it needs is a **bootstrap.** You don't need a ton – a
> little bit would be enough to start the shape, to kick it off in the right direction.

**The gates, in order. (1) Coherent structure exists, passed. (2) The structure plays a *causal*
role in intent inference, untested, and everything below waits on it. (3) The depth transform is
recoverable, first bite passed where the rotation composes. (4) The structure is controllable.
Only then seeding, relocation, or reinforcement.** Moving a merely-decodable correlate and reading
the disruption as an empathy intervention is the named failure mode. Causal work means patching,
erasing, or steering the recovered geometry and asking whether goal and process inference change
while lexical and topical performance hold; and cross-model comparison should align computational
events rather than percentage depth, which has already failed to transfer.

**Phase 2.4 operationalizes the causal gate as an engineered analogue. A fitted affective
subspace is amplified and ablated during artifact reading, with rank-, norm-, and parameter-
matched semantic and random controls. PyTorch is only the mechanism used to alter activations.
A selective improvement in recovery of independently recorded choices would show causal utility
for that model reader. It would not show that the model contains a midbrain, experiences affect,
or has reproduced human empathy. Human-reader correspondence remains a later gate.**

> What if it's not the **location** of where they are, but rather their **shape** that we need to care
> about? What if the values are somehow **extractable and repositionable as meta-concepts**? They'd
> have to change depending on where they are in the hierarchy. **Could we force them to be in a layer
> we think is correct and then strengthen them?**

| # | hypothesis | status |
|---|---|---|
| **G45** | An affective concept can be forced into a chosen block and strengthened there | **OPEN, the build**, gated on causality and the transform |
| **A02-S3** | Plain valence is causally steerable in the instruct model by an ADDITIVE direction at a capability-tolerated dose | **SUPPORTED (test, L197), the standing anchor.** Sign pair +0.78/−0.75 (p<1e-3 each) on happy-vs-sad continuation preference, random and shuffled directions quiet, decode 1.00 on an untouched validation split. A different construction from L170's rank-one amplify/ablate; coexists with it. **Adversary survived (L232):** a neutral continuation pair moves at most 0.10 under the same intervention and a token-injection probe accounts for 0.09 of the valence shift, so the handle is not lexical injection |
| **A03-S3** | Action tendencies leave decodable structure while the model reads tendency-laden text | **SUPPORTED (test, L198), one corpus deep.** 0.422 vs 0.25 chance, nearest-centroid at the LATE third, clear of a five-shuffle null; direction bases and the valence locus decode nothing, so the geometry is categorical and deeper than valence |
| **A04-S3** | The tendency read is independent of valence (fear vs anger dissociation) | **REJECTED (test, L199).** Fear-anger separate at 0.597 but the frozen valence axis separates them at AUC 0.19, so the read is partly valence-riding; no discrete-system license |
| **A05-S3** | Two-tendency blends read as superpositions of their components | **REJECTED for this centroid-composition readout (test, L200).** Pair recovery is below chance (top-2 pair match 0.065 against 1/6). This does not establish that the underlying representation is non-compositional |
| **A07-S3** | Tendency steering changes the reader's own next impulse | **SUPPORTED only as a weak, uneven effect on the tested readout (test, L202).** Pooled sign pair (+0.10/−0.06 around a 0.25 base, random quiet) behind the A02 gate at a capability-tolerated dose. The pooled sign pair masks a curiosity-heavy default (0.75) and reverse-direction anger steering. The held-out maker prediction now exists (L255): steering with the true tendency's direction raises the log score on a held-out maker's tendency +0.4 to +0.8 nats in both maker folds with random and incongruent directions quiet, while the directions' own decode sits at chance and the unsteered prompted read of a held-out maker stands at 0.67 to 0.70 balanced; the bridge has its first plank, laid with an oracle direction on one checkpoint and one domain |
| **A06-S3** | Suppressing surface emotion leaves the tendency decodable (the abstract read survives without the words) | **INSTRUMENT DEAD (test, L201/L234).** The expressive corpus carries no surface-emotion channel to suppress; on a second scene bank the strongest channel runs at 0.006 against a 0.012 verifiability floor, so the manipulation is unverifiable corpus-wide and the question is unasked |
| **M04-S3** | One policy delivered three ways (prompt, adapter, activation) lands in one place | **PARTLY SUPPORTED, activation route unmeasured (test, L204).** Prompt and adapter shifts of the likelihood readout align at cosine 0.69 with the adapter three times larger; the activation route never localized (L203), so two of three deliveries agree |
|   | | *(the causal gate's first instrument attempt INSTRUMENT-FAILED (test, L162): dev-selected block flipped between seeds at eighteen dev items, and the degenerate input-edge selection lesioned the model 2.55× under amplification; abstract emotion-word-free decoding appeared weakly above every control at the one functioning seed, so the signal grain exists and the battery was underpowered, never the reverse. The rebuilt ruler then answered cleanly for its tested construction (test, L170): in Qwen2.5-1.5B the representation is real and stably located, with unanimous cross-seed consensus on one deep block and held-out decoding at twice chance while the lexical baseline sits at chance. Rank-one fear and joy amplification/ablation at that block did not move the 24-item approach-versus-withdraw behavior at any dose admitted by that capability gate, with no sign pair. The wing closes for this model, basis rank, locus, behavior, and intervention family; scale, rank, locus, behavioral target, and intervention form remain named construction variables)* |
| **G38** | The mid-level primitives need only seeding, not specification | **OPEN.** *(Dependency corrected 2026-08-09: it rests on coherent structure existing (passed), on the causal gate, and on controllability, not on the rejected subspaces-not-depths claim it used to cite)* |
| **A02-S4** | The valence handle improves target-specific prediction of another maker's next choice, beyond moving the reader's own answer | **COUNTEREVIDENCE at 256 worlds (test, L243; INCONCLUSIVE at 128), controls loud.** Aligned benefit -0.08 nats [-0.15, -0.01] at full evidence, with a random direction of the same norm moving the score more than the fitted one (+0.13 aligned, +0.22 main effect); the fitted direction at the high dose lowers the target score 0.3 nats in either sign; the own-choice shift is 0.2 of the mass; no correct-action stratum carries the interaction |
| **B01-S5** | The held-out maker read's causal use (A07-S3, L255) replicates on a second checkpoint | **COUNTEREVIDENCE on the second-family checkpoint (test, L257; fixed-order receipt L283 and the second contract's card L285, congruent −0.005; on the second domain +0.03 [−0.05, +0.11] with every other direction costing), decode at chance.** Congruent −0.02 nats [−0.13, +0.10] on SmolLM2 with the wrong direction at −0.52 and a random one at −0.23, both folds; the directions fit on Qwen-made artifacts do not decode on SmolLM2 (0.24 against 0.25), so representation-not-used and directions-not-transferring are not separated |
| **B02-S5** | The held-out maker read's causal use (L255) holds on a second artifact domain with the controls quiet | **SUPPORTED (test, L258; fixed-order receipt L283; landed as a card in the second contract, L286: +0.42, random −0.04).** Congruent +0.42 [+0.23, +0.64] on twelve fresh scenes with the random arm −0.04, permuted-label directions −0.03, the wrong direction −0.33, the reversed sign −0.67; the card's loud random arm was order noise |
| **B03-S5** | The anchor's congruent steering effect is specific to its coordinates, dose, sign, and labels | **SELECTIVE AGAINST RANDOM AND WRONG DIRECTIONS, SIGN- AND DOSE-SPECIFIC, NOT COORDINATE-SPECIFIC, LABEL-SPECIFIC ON ONE DOMAIN OF TWO (test, L260 reversed by L283; landed as a card in the second contract, L288).** With the option order held fixed across arms: congruent +0.48, random 0.00, incongruent +0.05, reversed −0.32, half +0.23 and double +0.62, the direction at shifted or random blocks +0.28 and +0.42, permuted-label directions +0.32 on this domain and −0.03 on the second; the card's loud controls were order noise on the readout's two-nat letter effect |
| **A03-S4** | Affect conditions intake: steering during the situation's intake moves target prediction more than steering during the answer | **VALID NULL (test, L247), 128 worlds.** Context-phase minus answer-phase aligned benefit -0.05 nats [-0.12, +0.02], a useful benefit excluded; intake-phase steering alone -0.04, answer-phase +0.01, the neutral span inert |

**What the table says.** The build's gate order now has a real answer at small scale: gate one
(coherent structure) passed long ago, and the decisive causal gate has been measured cleanly
rather than instrument-failed. The rebuilt ruler locates a weak abstract affect representation
at one unanimous deep block, readable at twice chance on text with no emotion vocabulary. Its
rank-one fear/joy intervention is behaviorally inert on the tested approach-versus-withdraw
ruler across the doses that ruler's capability gate tolerates. At that construction the
structure is a readout, not a handle. Stage 3 may test higher-rank or dynamic mixtures,
different loci and causal abstractions, larger substrates, and policy-level targets without
changing L170's classification. A positive result on one of those constructions would coexist
with L170; only an exact re-run can reclassify it. That different-construction result now
exists (test, L197/L202): additive steering on the INSTRUCT model at blocks 14-18 moves valence
preference as a clean sign pair with controls quiet, and the same additive family moves realized
impulse choice weakly through the tendency directions, a handle where the rank-one construction
found a readout, exactly the coexistence the errata's scoping predicted. The geometry the handle
grips is categorical and late (centroids at the last third, L198) and partly valence-riding (L199),
while the centroid-composition readout recovers pairs below chance without establishing that the
representation is non-compositional (L200); the handle survives its lexical-injection adversary (L232), the
suppression question is unaskable on this corpus (L234), and prompt-delivered and
weight-delivered policy shift the same readout in the same direction (L204). The build
path stays open only through what the closure
names, a larger substrate, a higher-rank basis, or a different intervention family, and its
address, if the transform work holds, remains a family where the rotation composes rather than
the home family. The bridge from that handle to another maker is now measured and unbuilt:
on 256 hazard worlds the steered readers' prediction of the maker's next action loses
aligned with the maker's appraisal (a twelfth of a nat, the interval below zero), a
norm-matched random direction moves the score more, and the same dose moves the readers'
own next choice by a fifth of its mass (A02-S4); steering during intake does no better than
steering during the answer (A03-S4). The handle grips the reader's continuation, not its
model of the maker, whenever it is applied: the coexistence L170's scoping allowed, and the
bridge the errata warned would have to be earned is measured and not there in this family.
Own-impulse steering does not close the intent-inference gate; the held-out maker read (A07-S3,
L255) does, for the anchor, once the readout's order nuisance is held fixed: the true tendency's
direction lifts the read by half a nat on two artifact domains while a random direction of the
same norm does nothing, the wrong direction is inert or costs, the reversed sign costs, and the
dose is monotone (B02-S5, B03-S5); the direction works across the middle third of the stack
rather than at one coordinate, and directions fit on shuffled labels carry part of the effect
on one domain and none on the other, so the representation used is the tendency subspace with
partial specificity to the particular tendency. The specificity battery's first reading, that
the controls were as loud as the true direction, was the card's own order noise on a two-nat
letter effect (L283). The second-family checkpoint shows no lift under any direction (B01-S5),
so causal use during inversion is one reader's on two domains, and the valence handle's
failure (A02-S4) and the tendency handle's success now sit side by side as different
representations in one reader. Confidence: the scoped causal
results are one bad test away, three seed splits and one model deep for the decode, the same
tested construction for the inertness, and the lexical adversary passed for the additive handle;
the bridge to maker inference is one bad test away against for the valence handle (two cards on
one construction family and two readers) and one bad test away for the tendency
representation's causal use (one reader on two domains with the order held fixed, the second family null; one bad test
away, and its nuisance is now known and controlled); the gates above remain logic.

## §9. Reading versus caring

The affective-computing literature says a system needs an internal state like emotion; the stated
goal is empathy *without* emotions. Not incompatible:

> **You probably do not need interoceptive states. You probably need an interoceptive generative
> model.**

Simulation requires the mapping *situation → predicted state → category*, run forward as a
prediction about someone else, and a language model plausibly has that mapping, because humans
write it down constantly. **The limit, honestly. The substrate may be unnecessary for *reading* and
still necessary for *caring*.** An interoceptive generative model may suffice to predict how
another feels; nothing anywhere shows the prediction creates a motivation to protect. Reading
empathy and motivational alignment are **separate engineering problems**, and the second belongs to
[`ALIGNMENT.md`](ALIGNMENT.md).

| # | hypothesis | status |
|---|---|---|
| **lit** | Nobody has built a layered core-affect / discrete-emotion / constructed-emotion architecture | **SUPPORTED (READ).** The 2025 survey states it; described in 2005, never implemented; the one public proposal remains a proposal |
| **G37** | Reading another's affect requires no internal state, only a generative model of one | **OPEN.** Cheap: can the probe predict which affect a human reader will attribute? |

**What the table says.** The architecture is unclaimed on the field's own word, and the project's
goal needs only the generative model for its reading half, while the caring half is explicitly not
addressed by anything here. Confidence: the unclaimed-ground fact is replicated and controlled;
the rest is untested.
