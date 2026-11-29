# Stage 7, Pass B: the reconstructed model, the research around it, and the shape of Stage 8

**Prepared 2026-09-04 from your walkthrough of the third Pass A.** Format follows the operating loop §7.3 and §17.2. Voice is marked throughout: *curator* is your walkthrough (lightly cleaned transcript where quoted), *record* is the repository, *analyst* is mine, *literature* is fetched or known at the level stated. Nothing here is ratified until you say so; the coding-agent context file follows on your word.

---

## 1. Your model, in its strongest coherent form

**Reading is running your own forward model.** The reader's core operation is "how would I do this?": simulate making the thing with your own expertise, hold that simulation against what is actually there, and attend to the differences. That is the whole engine; understanding the maker is a helper that sharpens the simulation, and the three inferences may be three views of it rather than three operations (your own open question, kept open).

**Expertise is the ability to recreate.** You have expertise in something when you could make large portions of it yourself. A description of expertise is not expertise; practice is not proof of it either, only a correlate. A description of the maker does something else and something useful: it fixes context (the maker was poor; it was 1850), and context reweights everything downstream.

**The maker's share is small by nature, and it lives in the divergences.** Process, context, and constraints, the standard process, the shared default language a medium expects, explain most of any artifact, and expertise is the largest inference because it maps that whole space and makes the edge cases sensible. The maker's own share is the proximal goal, the attention paid to it, and the record of earlier proximal goals that diverged from the standard process. That share can be grown by working in artful media, where artfulness is the concentration of decisions a medium admits: a free diary carries a lot of maker, a sonnet less, a painting or a solo about average. The person-extraction yields little, but that little is what attenuates trust and uptake.

**Attention goes to the differences, and the adjustment is local becoming.** Where your simulation and the artifact disagree, you adjust your own expertise map, and that adjustment makes you more like the maker, in this space and adjacent ones, immediately and over time through your later decisions. Empathy at its limit is impersonation, but only at the limit and only for the topic at hand; the reader keeps control over where it attends and how fast it moves.

**The goal is the easiest thing to recover, and you do not need to be in the room.** People recover a maker's goal by imagining what the thing could be used for in the maker's context and expanding from there, the way an archaeologist starts from a handle; it leans on shared humanity (shared needs) and it works from outside. Books get written about what a director was doing in a scene; the estimate sharpens and never closes. A reader that finds the goal hardest is not running the human inference. Being in the room adds the context and the face, which is a window onto internal state, not the alternatives.

**What the person persistently wants is the hardest thing, and it takes many artifacts.** A piano student plays in Chopin's style long before they see what Chopin was after; the understanding arrives slowly, with surprise, across many encounters. One artifact gives bits and pieces.

**Reading keeps several makers alive and builds a case.** You compare convergent explanations of all the irregularities at once. Small inconsistencies accumulate until a single linchpin closes the case (a self-contradicting author citing at the end the person she spent the book dismissing). Wrong-and-sure is the projection failure: the default is how you would have done it, and adjusting to how they would have done it is manual work you do to decide whether to trust and take up. Uptake begins immediately at the interesting points; the wrong sense of a maker raises a wall of epistemic disgust.

**There are two kinds of knowing.** The dancer knows in her legs; the outfielder runs to the ball without being able to point to where it will land. Words are a separate knowing that serves teaching and transfer, and experts are often poor coaches. What the instrument should use to realize is a substrate question, not a theory question.

**Prediction tests expertise first; the residue is where the maker is.** Predicting the next move mostly checks whether you have the expertise. What remains is the maker's specific decisions, recoverable only with a flawless mapping, which no one has. The reader explains what it can as expected behavior, then notices what defies expectation and demands an explanation. Interesting is the name for a part of the map you can almost figure out, a weakly constrained region of the inference, which is why mistakes are almost always interesting. The tribute band knows something: the words carry a distribution over reasons; what it lacks is context.

**The finished artifact carries the change of hand, weakly.** "Who made this part" is a question about the artifact, and Sounding Line reads artifacts, not records. The text carries very little of the change and detecting it is the work of a full human brain with expertise and all the context it can get; everyone in a workshop or on a set is running recreations of everyone else, which is what alignment to a director's vision is, and a student of years continues the master best. Seeing the effect without question needs multiple artifacts from the same creator and a powerful model, and person-recreation in general is a power problem.

**The proximal goal is stable within an artifact.** What moves within an artifact are subordinate goals; a proximal-goal change midway is rare, and the famous pivots come from other people (Lish was as much the creator of those stories as Carver). Scoring only at pivots is a study artifact.

**Resources.** No human studies. Corpora with pre-made human input are the way around that barrier (ArgRewrite is a record of readers guessing at a maker's intentions, which is interesting in itself). A few tens of dollars on a frontier model to learn whether the boundary is a small-model boundary: yes, nervously, provided the test construction reflects the current space rather than something that does not matter.

---

## 2. What changed against the Pass A framing

**Material corrections (yours).**
- The reader is the realizer. My "reader proposes, program realizes" split is a substrate architecture, not the theory's account of reading. A reader that cannot make is not yet a reader, so "can it use a supplied notebook" was the wrong first gate; "can it make large portions of this" is the first gate.
- The goal is easiest, generally and from outside, by the affordance route. My "in the room" hypothesis is rejected. The readers' failure on goal says our inference is not the human one.
- Copyist against critic is not a human distinction; it was an artifact of the substrate. Reading is making plus difference-finding plus explanation.
- Pivots are the wrong unit. The proximal goal holds across an artifact; subordinate goals move; the big pivots are collaborators.
- The record is not the reading object. The change of hand is in the artifact, weakly; Sounding Line reads artifacts, and records stay ground truth.
- Prediction is not merely a floor and not the whole test: it is the expertise test, and the maker is in the residue it leaves.

**Terminology (yours).** "Union rules" reads as subordinate preferences. Genre knowledge is expertise. The standard process is the shared default language a medium expects. Artful means dense in admitted decisions. Interesting means almost solvable.

**Kept from Pass A.** Several makers alive as part of reading; wrong-and-sure as the projection failure; empathy at the limit as impersonation, with your locality and control caveats; the maker's share small by nature.

**Analyst additions (mine, to be treated with suspicion).**
- Your mechanism has a name in three literatures, and the names are worth knowing because the tests in those literatures are reusable: analysis by synthesis in vision, predictive coding of observed action in neuroscience, and intuitive archaeology in developmental cognitive science (§3). Your terms stay the working terms.
- "The maker's share is the divergence from the standard process" is directly scoreable: weight a reader's gains at the events where the standard process assigns the true move low probability. That is scoring in the tail, which is not scoring at pivots; it is where your own definition puts the maker.
- "Expertise is the ability to recreate" is directly gateable: a reader has expertise in a world family when its own generated processes score well under the standard process and its own forward model predicts the next move at or above the domain model. That gate replaces the supplied-state gate.
- "Interesting is what the reader can almost solve" is directly measurable as the alignment between where a reader's forward model is surprised and where the oracle's maker-specific state actually diverges from the standard process.

**Still unresolved (yours, kept open).** Whether the three inferences are three operations. Whether handing readers the dimensions is wrong (your lean) or whether expertise supplies them, biased by the reader's own history. Whether a child's drawing has a large maker share (today) or none to admire (your essay); the tension is in your own record and it matters for which worlds carry a large maker term. Whether the person-recreation effect in a finished artifact is reachable at any power we can afford.

---

## 3. The research: where your model sits, and who else is working the same ground

Levels: *paper* means fetched and read in the body, *abstract* means the abstract only, *known* means not fetched this pass.

### 3.1 Your mechanism, under three other names

- **Analysis by synthesis** ([Yuille and Kersten 2006](https://www.cs.jhu.edu/~ayuille/pubs/ucla/A203_ayuille_TICS2007.pdf), paper): perception as inference over generative models, where bottom-up cues propose and top-down synthesis "accepted, or rejected, by direct comparison with the image." Their own caveat: strong bottom-up proposals may finish before top-down validation begins. That caveat is your "you start uptaking immediately when you find things interesting."
- **Predictive coding of observed action** ([Kilner, Friston and Frith 2007](https://www.fil.ion.ucl.ac.uk/~karl/Predictive%20coding%20an%20account%20of%20the%20mirror%20neuron%20system.pdf), paper): the observer's own forward model of action is run in reverse, "the most likely cause of an observed action can be inferred by minimizing the prediction error at all levels of the cortical hierarchy," from intention down to kinematics, with context supplying the priors that resolve the inverse problem (the wave that is hailing a taxi or swatting a wasp). This is your forward model, your difference-attention, your "the face lines up the mirror neurons," and your "a description fixes context," in one paper.
- **Intuitive archaeology** ([Hurwitz, Brady and Schachner 2019](https://par.nsf.gov/servlets/purl/10101000), paper; [Pesowski, Quy, Lee and Schachner](https://par.nsf.gov/servlets/purl/10174908), paper): inverse planning over artifact design, with the maker's goals, what materials were available, and what would function, as the three terms; adults and children aged four to nine judge whether a tool was copied by reasoning about the alternatives the maker had, not by surface similarity. Availability and functional constraints are your subjective action set and your context; their "was it copied" is our "which of several makers." This is the closest active human-subjects program to Sounding Line's claims, and it is small, formal, and preregistered.
- **The teleological stance** ([Gergely and Csibra 2003](https://www.cell.com/trends/cognitive-sciences/abstract/S1364-6613(03)00128-1), abstract known): one-year-olds interpret actions as goal-directed through a rationality principle relating action, goal, and situational constraints, before any mental-state attribution. This is the developmental warrant for "the goal is easiest, and it does not require being in the room." It is also a warning: what infants recover is the goal of an action given constraints, which is the affordance-shaped goal you described, not a preference among move types.
- **Aesthetic reception as creation reversed** ([Tinio 2013](https://digitalcommons.montclair.edu/cgi/viewcontent.cgi?article=1063&context=educ-fdns-facpubs), abstract): "the early stages of aesthetic processing correspond to the final stages of art-making; conversely, the late stages of aesthetic processing correspond to the initial stages of art-making." Your "the maker runs the triple inference in reverse" has a published mirror, theoretical only.
- **Perceived intention changes evaluation** ([Jucker, Barrett and Wlodarski 2014](https://journals.sagepub.com/doi/10.2190/EM.32.2.c), abstract): what people take to be art, and good art, moves with what they believe the artist intended and invested. Support for "the person-extraction attenuates uptake," on the evaluation side.
- **Two kinds of knowing** ([McBeath, Shaffer and Kaiser 1995](https://www.science.org/doi/10.1126/science.7725104), known): outfielders keep the ball's image on a straight optical path and cannot say where it will land; your example, in the primary source.

### 3.2 The parts of your model the literature pushes on

- **Reading changes the reader, but weakly.** The meta-analysis of fiction reading and social cognition ([Dodell-Feder and Tamir 2018](https://psnlab.princeton.edu/sites/g/files/toruqf641/files/documents/dodell-feder%26tamir%20jepg-2018.pdf), paper) finds a small effect, Hedges' g 0.15 to 0.16 across 14 studies and about 3,500 people, robust to publication-bias checks. The famous single-session claim ([Kidd and Castano 2013](https://journals.sagepub.com/doi/abs/10.1177/1948550618775410) and its replications, known) is contested. So "local becoming" has a base in the record, and it is small; anything Stage 8 measures as uptake should expect small.
- **Process recovery from a finished painting is being built, and its builders disclaim history.** [Timecraft](https://arxiv.org/abs/2001.01026) (Zhao et al., CVPR 2020, abstract) synthesizes time lapses from one finished painting and says outright "there are often many possible ways to create a given painting; our goal is to learn to capture this rich range of possibilities." [Inverse Painting](https://arxiv.org/html/2409.20556v2) (Chen, Wang, Curless, Kemelmacher-Shlizerman, Seitz, SIGGRAPH Asia 2024, paper) trains on 294 real painting videos and states the videos "should not be treated as accurate reconstructions of any specific painting's creation" but as "plausible reconstructions, in capturing rules that many painters employ." That is the reader-enactable route, built, with the historical-correspondence claim declined. It is the vision field's version of the standard process, and it has no maker term at all.
- **The one-shot precedent for process-from-artifact** ([Lake, Salakhutdinov and Tenenbaum 2015](https://www.science.org/doi/10.1126/science.aab3050), abstract): concepts as programs of strokes inferred from a single static character, human-level one-shot classification, and generated examples people cannot tell from human ones. The inverse of a making process from its artifact is solved there for a small, well-bounded family, which is the same bounded-family move as the identifiability section.
- **Prediction is not coherence** (in the earlier file: Vafa et al.). Your refinement, that prediction tests expertise and the maker is in the residue, is consistent with it and sharper.

### 3.3 Similar projects we might be missing

- **Schachner's lab (UCSD)**: intuitive archaeology, copying versus invention from artifacts, and children inferring a maker's knowledge from a static image. Human subjects, small, formal. The nearest sibling program on the human side.
- **Seitz's group (UW) and Zhao (MIT)**: process reconstruction from finished paintings, trained on real time lapses. The nearest sibling on the artifact-to-process side, with the disclaimer we should quote.
- **The neurosymbolic theory-of-mind programs** (in the record: the LAIP, ThoughtTracing, AutoToM, LIRAS lineage; and MMToM-QA's BIP-ALM, where a fine-tuned small model is the forward model and Bayes runs outside). The nearest sibling on the machine side, and the one that already made the move your walkthrough implies: give the reader the forward model by training, not by description.
- **Prospective edit prediction on real records at scale**: [NewsEdits 2.0](https://arxiv.org/html/2411.18811) (Spangher, Huang, Cho, May 2024, paper) has eleven professional editors label 9,200 sentence revisions into 20 intention types, silver-labels four million, and poses the prospective task, predict which sentences will change from the old version alone, with published numbers (58 macro-F1 overall, 74 precision on a high-confidence subset). A ready ceiling for the real-record ruler, and a corpus of professional readers' intention labels.
- **Attribution by vision-language models** ([Fu et al. 2025](https://arxiv.org/html/2508.01408v1), paper): six models on about 40,000 paintings, "limited capabilities" at attribution and at spotting generated imitations. Adjacent, negative, and not about intention.

No project I found does what Sounding Line does: hold the maker as a latent with goal, beliefs, expertise, and a subjective action set, and score a reader's reconstruction prospectively behind an evidence boundary. The pieces exist in three fields; the assembly does not.

### 3.4 Corpora with pre-made human input (your route around human studies)

| corpus | what the human input is | what it could stand in for | catch |
|---|---|---|---|
| ArgRewrite (in hand) | trained annotators' guesses at a student's revision purposes. | readers' inferences of subordinate goals from the delta. | as you said, readers guessing; no maker statement. |
| [Genius](https://www.cs.cornell.edu/~arb/papers/expertise-dynamics-genius-ICWSM-2021.pdf) (Lim and Benson 2021, paper; [dataset](https://www.cs.cornell.edu/~arb/data/genius-expertise/)) | 322,613 crowd annotations explaining lyric lines, and, on the platform though not in that dataset, verified artist annotations. | reader inferences and maker statements on the same lines, a human bridge with no recruitment. | lyrics licensing; verified annotations must be fetched under the fetch discipline; crowd quality is U-shaped by tenure. |
| [NewsEdits 2.0](https://arxiv.org/html/2411.18811) (paper) | professional editors' intention labels on revisions, with a prospective task and baselines. | a real record with a published ruler and ceiling. | news, not art; intentions are annotator-inferred. |
| [arXivEdits](https://arxiv.org/html/2210.15067v2) (Jiang and Xu 2022, paper) and IteraTeR (Du et al. 2022, known) | annotator intention labels on scientific and general revisions (arXivEdits: 1,000 sentence pairs, kappa 0.67). | small, clean intention ground truth on real revisions. | annotator-inferred; small. |
| [Woolf Online](https://woolfonline.com/) and the genetic editions | drafts and typescripts of To the Lighthouse with scholarly commentary. | a "student of years" reading a maker across drafts. | one maker; editorial commentary is reader inference. |
| commit histories (e.g. [CommitSuite](https://arxiv.org/html/2605.02256), known) | makers' own one-line statements of intention per change, at scale. | maker-stated proximal goals attached to concrete changes. | code, not art; the theory says everything is an artifact, and this is the largest corpus of stated intentions anywhere. |
| ScholaWrite and CoAuthor (in hand) | the writer's own process labels; suggestion decisions. | maker-stated subordinate goals; uptake. | already measured; marginals dominate. |

The pairing Genius offers, a crowd's guess and the maker's own statement on the same line, is the only one that gives both sides of the bridge without recruiting anyone. It is also the one with the worst licensing and the messiest readers.

---

## 4. Where I still disagree, narrowly

**Real objection, partly conceded.** You said that if a reader finds the goal hardest, its inference is not the human one. I agree about the readers, and I add that the construction's goal is not the kind of goal humans find easy. In the Stage 7 worlds the goal was a preference ordering over move types (revise before check); the goal humans recover first is what the artifact is for, an affordance-shaped object, which is what the teleological and intuitive-archaeology work measures. Stage 8's goal variable has to be a purpose the artifact could serve, or the goal rung tests the wrong thing again.

**Real objection, standing.** "The text carries the hand change, weakly, and detecting it is a power issue." I agree it is unresolved and that Stage 7's artifact-only cells were absence of a detector rather than evidence of absence. I do not think more worlds with the same readers will show it: the readers have no forward model to be surprised, so more data gives them more of nothing. Power here means a reader with expertise plus several artifacts from one maker, which is the Stage 8 accumulation gate below, not a rerun.

**Stress test (not my view).** If empathy at the limit is impersonation, and the instrument installs expertise by training, what keeps the reader's distance, the distance epistemic disgust needs? Your answer in the walkthrough was control over attention. That makes attention allocation a measured object in Stage 8, not a free parameter, and it argues against installing anything but the standard process by training: the maker's goals and residue must be learned at the differences, where the log can show them being learned.

**Stress test (not my view).** Context in these readers did nothing a right or wrong frame did not also do (Stage 4's cards). Under your model that is expected: a description fixes context by reweighting a forward model, and a reader without a forward model has nothing to reweight. It is also a prediction: once a reader passes the expertise gate, a true context should start helping and a false one should start costing. If that does not happen, the forward model the reader has is not the kind context can reweight.

---

## 5. Pursuit and warrant, after the walkthrough

| cluster | pursuit | warrant |
|---|---|---|
| reading as forward simulation with difference-attention (your core) | OPENED: it is now a construction (expertise gate, then difference and explanation gates), with three literatures' tests to reuse. | untested on any reader; the human literature supports it as an analogue at the action level, not yet for artifacts. |
| the maker's share as divergence from the standard process | OPENED: scoreable in the tail; the artful-media gradient is a construction variable. | untested; the thin oracle gap in Stage 7 is the first measurement of the share's size in one family. |
| goal as affordance-shaped purpose | OPENED: a construction change with developmental warrant. | Stage 7's goal results do not bear on it (wrong object). |
| local becoming and uptake | PROMISING with a small expected effect (the meta-analysis). | the transmission null in the record (L01 to L05) stands; a content-bearing version is untested. |
| several makers and case-building | PROMISING: the cumulative-case structure is a new ruler shape (irregularities accumulate, one linchpin closes). | the readers do not do it at this scale (X14 fired). |
| artifact-borne change of hand | STALLED until a reader has expertise and a maker has several artifacts. | the record result stands as a program result; the artifact claim is a claim. |
| corpora with human input | OPENED (Genius pairing; NewsEdits ceiling; genetic editions). | none fetched under the discipline yet. |

---

## 6. Stage 8, at theory level: the skeleton I would write into the context file

**Spine.** Can a reader that can make, read? Four gates in order, each one a sentence from your walkthrough made into a ruler.

1. **The expertise gate (can it make).** A reader is admitted for a world family only if it can recreate large portions of its processes: its own generated logs score well under the standard process, and its own forward model predicts the next move at or above the domain model, with nothing supplied. This replaces the supplied-notebook gate. Readers: small models trained on the standard process of the family (installed expertise, nothing maker-specific), and one frontier reader with thinking, probed cheaply on the same gate to learn whether the boundary is a small-model boundary. A reader that fails here is not tested further, and that is the honest reading of Stage 7's readers.
2. **The difference gate (does it look in the right places).** Given a maker's artifact, the reader's own surprise should land where the maker's state actually diverges from the standard process (the oracle knows where). This is the interest ruler: alignment between where the reader is surprised and where the maker is. Mistakes and unexplained order are the predicted hot spots.
3. **The explanation gate (goal first, affordance-shaped).** At the differences, the reader proposes what the artifact or section is for, executes that through its own forward model, and must improve prediction on the rest of the artifact and on the changed-context choice. Goal is a purpose the artifact could serve, not a move-type preference. Several candidates must stay alive until evidence closes them, and the log records when they close.
4. **The accumulation gate (many artifacts, one maker).** Across several artifacts by one maker, the reader's model of that maker's divergences should converge (the law, the residue, the equivalence class narrowing) and predict a new artifact's divergences. Persistent wants are scored only as "the record of earlier proximal goals"; values and alignment stay dormant.

**Construction changes.** Worlds with a larger maker share (diary-like tasks: fewer required sections, more choice, more admitted decisions), goal as purpose, several artifacts per maker, a per-event stop ruler, and drift the present law does not swallow. Scoring in the tail as the headline contrast beside the whole-artifact contrast. Attention allocation logged as a first-class output.

**The frontier probe.** One reader, thinking on, about sixty to a hundred worlds, gates 1 to 3, no tools; reasoning trace kept as the explanation and the answer as the realization. Tens of dollars. It answers one question: is the Stage 7 boundary a small-model boundary. It does not become a reader arm unless it passes gate 1 like everyone else.

**The corpus track (no humans).** Under the fetch discipline: Genius verified-plus-crowd pairs on a licensed subset; NewsEdits 2.0 as a ceiling for any real-record ruler; the genetic editions as a one-maker, many-drafts reading; commit histories as a stated-intention corpus if we accept the domain. ArgRewrite stays the reader-guess corpus in hand.

**Rules.** Continue automatically while a gate passes; promote to a frozen confirmation only after gate 3 on untouched lineages; one repair per gate; close the family when a gate fails after repair; return to you when a result changes what a goal or expertise is.

**Not in Stage 8.** Human recruitment. Records as the reading object. Pivot-only scoring. Values. Alignment.

---

## 7. Five questions to ratify before the context file (theory layer; book examples)

1. **The expertise gate.** Suppose we admit as a reader only something that could write a passable chapter in the world's genre on its own, the way a good editor can draft the paragraph she is asking the author to fix. Is "could recreate large portions of it" the right bar for a reader, or is it too high, admitting only near-makers and excluding the close reader who cannot write but reads well? Decides: gate 1's threshold and whether a non-writing critic is a legitimate reader type.
2. **The goal as purpose.** A scholar reading Middlemarch's manuscript revisions asks "what is this chapter for" before "which moves did she prefer." Is the proximal goal in the theory an artifact-level purpose (what the section is for, what the reader should come away with), or is it also a way-of-working preference (revise before check), and if both, which one is "easiest"? Decides: how the goal variable is built and what the goal rung scores.
3. **Scoring in the tail.** If the maker lives in the divergences from the standard process, then the ruler should weight a reader's gains where the standard process is surprised, and treat its gains elsewhere as expertise. Is that the correct reading of "the maker's share," or does it throw away the maker's fingerprint in the ordinary moves (the way a novelist is in every sentence, not only in the odd ones)? Decides: whether tail scoring is the headline or a secondary contrast.
4. **Becoming, and distance.** A translator who lives inside an author for two years can predict her sentences and sometimes cannot judge her anymore. If the instrument installs the standard process by training and learns the maker only at the differences, is that the right place to keep the reader's distance, and should attention allocation be a measured output the way a translator's marginal notes are? Decides: what gets installed by training, what must be learned in the log, and whether attention is scored.
5. **Money, cheaply.** Yes to a few tens of dollars on one frontier reader, on the same gates as everyone else, with the trace kept. Is the question it must answer "is the boundary a small-model boundary" and nothing else, so that a pass does not become a reader arm by default? Decides: the probe's construction and what a pass licenses.

---

## 8. Your meta questions, answered plainly

**Is this a good way to engage with the study?** Yes, for three reasons that are structural rather than pleasant. The audit makes the negatives believable, so a positive that survives it is worth more than the Stage 6 kind that did not. The two-pass split keeps your search separate from mine, and this round shows why it matters: my Pass A framing had the realizer in the wrong place and the goal in the wrong object, and your walkthrough corrected both before anything was built. And the verbal pass is a search trace, which is richer than any answer list; the corrections in this file came from your objections, not your assents. Two risks. The register drift you caught (substrate blended into theory questions) is mine to hold, and the guard is that a question about the instrument never gets asked of you. And the "search for something that does not matter" risk is real and is exactly what §7 above is for: the test construction gets ratified at the level of a sentence you can read, before a runner exists.

**The self-protective part.** It is reasonable, and it is also the correct scientific order: an instrument that can only produce believable negatives is the only instrument whose positives are worth having. What the record says about the cost is that every void was found by a gate the run carried, so the losses were caught early and cheaply, even when they hurt.

**Inferring your goals.** I infer them from the record and the transcript, and the record is what makes it work at all; where the record is silent I will be wrong in predictable ways: I import the field's framing, I turn your exploratory ambiguity into commitments, and I blend the substrate into the theory. The protocol's guard is the voice labels above; read the analyst additions with suspicion and the material corrections as yours.

**The register.** Theory layer, book examples first and varied, the instrument kept out of the questions, and the questions tied to a decision. Noted for every round after this one.

---

**Pointers.** The earlier files hold the ledgers and the trace of one unit (`Stage7_PassA_2026-09-04.md`), the plain "where we are" and the eleven questions (`Stage7_PassA_v3_2026-09-04.md`), and the first draft's literature table (`Stage7_TheoryPass_Questions_2026-09-04.md`). Sources fetched this pass are linked inline with the level read.
