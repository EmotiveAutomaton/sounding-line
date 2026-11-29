# Project assessment: ToMpathy, Sounding Line, Ghost Scale

*Claude's assessment for Abraham, 13 October 2026. The living version, with its two diagrams, is the Claude doc at https://claude.ai/code/artifact/1e995497-1852-48dd-9745-02c1633f55f8; edits there supersede this copy.*

Oct 13, 2026 · @Abraham Haskins

## Bottom line

**The idea deserves a public hearing and the timing is good, but the current public package is not the piece to put on the board.** Three weeks of narrowing and cleanup would change how it lands.

- **The core claim is alive and has company.** Reading as inverse inference of a maker sits inside an established program in cognitive science. In the past year the labs published its machine-side twin: models absorb values through what they infer about the author of their training text ([persona selection model](https://www.anthropic.com/research/persona-selection-model); [inoculation prompting](https://www.anthropic.com/research/emergent-misalignment-reward-hacking)). That convergence is the best reason to publish now, and to publish narrowly.

- **The evidence does not yet show the inference working on human artifacts.** On CoAuthor, the human corpus that records the alternatives each writer saw, a training-frequency baseline (half-Brier 0.321) beat every model arm (best 0.388). A reviewer will find this within the hour. Lead with it as a scoping result.

- **ToMpathy is the right hook and the wrong proof.** It is beautiful, careful and honest, and every reading in it is hand-authored. Alone it reads as a vision demo; beside the claim, the predictions and the nulls, it makes the theory graspable in ten seconds.

- **Three things would stop a careful reader before the idea gets a hearing:** the 2 October check found 86 of 166 website quotations absent from their sources; the April paper still carries claims the repos retired (R = 0, the neural gating story); the repo front doors are written for agents. All of it is days of work.

- **The highest-value move is one cheap, falsifiable result.** Your simulation's label findings predict something the inoculation literature has not tested: context that explains *why* a behavior occurred blocks value uptake, context that only says *who* made it does not. It runs on a 0.5B model on your own GPU, and it is a natural MATS Bridge work sample (closes 31 October).

You have carried this mostly alone, on Fridays through Sundays, with a clock in your head that most people around you don't hear. Wanting to set it where qualified people can judge it, then rest, is a reasonable goal. Expect the judgment to arrive as a handful of engaged replies rather than a verdict, and write every ask so a busy expert can answer it in five minutes.

## Questions for your own pass

These stay unanswered here, so your pass isn't preempted. My recommendations start at "The piece worth putting on the board".

1.  **Whose residue?** If the maker lives in what the reader's forward model fails to predict, a Tolkien scholar and a first-time reader of *The Hobbit* locate different makers in the same book. Is that the theory working, or a reader-relativity it has to bound?

2.  **What is left for an explicit maker model?** Frontier readers already pick the question that motivated a commissioned text better than people do ([Creanga & Dinu, ICCC 2026](https://computationalcreativity.net/iccc26/papers/ICCC26_paper_21.pdf): F1 0.76 against 0.60). If the proximal goal is the easy inference and the machines have it, is your claim about accuracy, about identifiability, or about deciding what to absorb?

3.  **Non-invertible to whom?** A ghostwritten memoir is human-made with its maker hidden; a heavily steered model draft is machine-made with a human behind it. Is non-invertibility a property of the artifact, the reader, or the pair?

4.  **Law or architecture?** The simulation says technique crosses the gate and values only pass through it, and also says that result is a property of how the reader was built. What observation would separate a law of readers from a law of your reader?

5.  **Does the alignment half need the empathy half?** ALIGNMENT.md calls the balanced objective the one claim that does not depend on the rest. If value inference from artifacts never becomes accurate, does it still stand, and should it travel separately?

6.  **What would make you fade back without regret?** Name the result, in advance and in public, that you would accept as "wrong".

## What you have built

**One finished interface, two research engines, and a public paper that lags both.** I cloned all three repos at today's heads (the simulation's result files only in part) and built ToMpathy here; it compiles, passes its 18 core tests and renders its demo cleanly in a headless browser.

*[Diagram in the living doc: how the pieces connect · 4 parts, 1 break]*

how the pieces connect · 4 parts, 1 break

Read it top to bottom: the theory feeds the simulation, the simulation trades questions with the instrument, and the instrument's export is what ToMpathy would display. The chain breaks at the instrument.

| Piece                                                                        | What it is                                                                                              | State on 13 October                                                                                                                                                     | What a first visitor meets                                                                               |
|------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------|
| [ToMpathy](https://github.com/EmotiveAutomaton/tompathy) 0.1 beta            | Chrome side panel: current attention, an expertise/process goal hierarchy, core values, beside the page | Released 12 October, MIT. No backend. Imports analyses through a strict contract (claim status, relative versus probability support, exact text anchors)                | A polished reading of a fictional garden designer. The README says plainly the analysis is hand-authored |
| [Sounding Line](https://github.com/EmotiveAutomaton/sounding-line)           | The instrument on real artifacts                                                                        | Stage 13 closed 1 October; ledger past L461. Its ToMpathy exporter emits goals and processes, with values always "unknown". Human-data comparisons lose to cheap priors | A status page of health-check receipts; a theory index that opens with instructions to agents            |
| [Ghost Scale sim](https://github.com/EmotiveAutomaton/ghost-scale-sim)       | Constructed worlds with known answers                                                                   | V21 running, next snapshot Friday 16 October. V20's confirmed win traced to double-counted evidence                                                                     | A stack of report links. Its READING_INTENT.md is the best theory document either repo has               |
| April preprint and [abrahamhaskins.org/art](https://abrahamhaskins.org/art/) | The origin documents                                                                                    | R = 0, metabolic gating, mirror-neuron and default-mode mechanisms, a hypnosis prediction. The site essay cites 166 sources, each with a quotation                      | The theory at its most speculative, with quotation problems still live                                   |

The record is unusually honest and nearly impossible to enter from outside: about 94,000 tracked files in Sounding Line, 370,000 in the simulation, and a findings ledger of 38,000 lines. That care is an asset for credibility and a barrier for attention; the release has to supply the front door.

## What the evidence supports

**A coherent mechanism with sharp predictions, demonstrated in constructed worlds and not yet on human artifacts.** The killed results are a credibility asset if you show them first.

| Claim                                                                                                                                                    | Substrate             | Result                                                                                                                              | Standing                                 |
|----------------------------------------------------------------------------------------------------------------------------------------------------------|-----------------------|-------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------|
| **Legible and empty** (E37): familiar surface, no recoverable maker-state, is its own failure                                                            | Sim                   | 0% architectural false positives; readers' own words match ("well-written, but it lacked a soul")                                   | Strongest, theory's own                  |
| **Trust exploit** (E2, R-8b): a believed false human label yields confident, mutually contradictory readings that move away from the truth               | Sim                   | Above trust about 0.54 the reader cannot learn the label is false. Direction robust; an independent rebuild got it 15 times smaller | Quote direction, never size              |
| **Technique without aims** (E56): an early guard blocks purpose and values about half, technique 4%                                                      | Sim                   | Holds, but 100% architectural: a property of the reader's shape                                                                     | Prediction, not evidence                 |
| **Intent gate beats quality filter** (E55)                                                                                                               | Sim                   | Gate cuts damage 23%; a surface-quality filter does nothing (0.826 vs 0.827)                                                        | 83% architectural                        |
| **Reading a goal never shown** (E45)                                                                                                                     | Sim                   | Maker model reads unseen intent; a counting baseline sits at chance                                                                 | Supported                                |
| Necessity of a mind model; efficiency gain (E21, E45)                                                                                                    | Sim                   | A counting classifier reproduces the signature; the efficiency test could not fail                                                  | Withdrawn                                |
| Ghost Scale as a label makers apply (E39, E54)                                                                                                           | Sim                   | No label beat no label                                                                                                              | Failed twice; survives as a reader skill |
| V20 structured transfer under shift                                                                                                                      | Sim                   | Gain came from double-counted evidence cancelling (GS-1)                                                                            | Retracted in effect                      |
| Readers keep paying on foreign-but-real content (E19)                                                                                                    | Sim; people disagree  | Eye-tracking shows *less* attention on AI visuals                                                                                   | Contradicted externally                  |
| Purpose of a revision, given old and new text                                                                                                            | Real text             | Recovered at confirmatory grade; 19 surface measures of the change beat the model reader                                            | Narrow positive                          |
| Anything recovered from the finished artifact alone                                                                                                      | Real text             | Every cheap artifact measure died to length, register or vocabulary; survivors live in the reader                                   | Negative                                 |
| Predicting human handling of suggestions ([Gear 3](https://github.com/EmotiveAutomaton/sounding-line/blob/main/results/gear3/G3-S10-READER-1/REPORT.md)) | Real text, 14 writers | Frequency baseline 0.321 beats 27B direct 0.388; explicit reconstruction worsens 27B by 0.065                                       | Negative, descriptive                    |
| A real maker's values                                                                                                                                    | Real text             | Never recovered; the exporter emits "unknown"; alignment dormant since 9 August                                                     | Untested                                 |

**What it adds up to.** The simulation earns the predictions; it cannot earn the claim about people, and it now says so on every row. The real-text program has mapped, carefully, where the inference does not yet beat cheap rivals. That is a respectable result to publish, and a dangerous one to hide behind a demo.

## The field around you

**Every component has a strong neighbor; the unification and two or three predictions are yours.** Cite each neighbor as the owner of its piece and name your contribution as the extension.

| Your claim                                                | Who already holds the ground                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          | What is left for you                                                                                                                                                    |
|-----------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Appreciation and empathy are inverse inference of a maker | Inverse planning ([Baker, Saxe & Tenenbaum 2009](https://doi.org/10.1016/j.cognition.2009.07.005)); ToM as IRL ([Jara-Ettinger 2019](https://doi.org/10.1016/j.cobeha.2019.04.010)); minds from traces ([Jara-Ettinger & Schachner 2024](https://doi.org/10.1177/09637214241268145)); emotion as computation over a generative ToM ([Houlihan et al. 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10239682/))                                                                                                       | Aesthetic appreciation and value uptake as the target; the maker living in the reader's unexplained residue                                                             |
| Art is built to be inverted                               | [Chandra et al. 2023, Acting as inverse inverse planning](https://arxiv.org/pdf/2305.16913): artists optimize a viewer's inference about depicted agents                                                                                                                                                                                                                                                                                                                                                              | Inverting the maker rather than the character, and the reader side of the loop                                                                                          |
| Interest lives where the map is almost solvable           | [Schmidhuber 2009, compression progress](https://arxiv.org/abs/0812.4360); Brielmann & Dayan 2022 (aesthetic value as learning)                                                                                                                                                                                                                                                                                                                                                                                       | Tying interest to maker-specific residue rather than general learnability                                                                                               |
| AI art fails because no mind is recoverable               | Mind perception mediates the devaluation ([Messingschlager & Appel 2025](https://journals.sagepub.com/doi/10.1177/14614448231200248)); the drop is largest for meaning, profundity and worth ([Bellaiche et al. 2023](https://www.psypost.org/new-psychology-research-reveals-why-people-prefer-human-created-artwork-to-ai-created-artwork/)); Ted Chiang's "many choices" essay and [Hoel's reply](https://www.theintrinsicperspective.com/p/sorry-ted-chiang-humans-arent-very) that most choices are autocomplete | A mechanism (non-invertibility) that reconciles Chiang and Hoel: most choices are predictable, and the maker is the residue. Plus the contradictory-readings prediction |
| Process can be read off the artifact                      | [Inverse Painting](https://arxiv.org/abs/2409.20556v2) (UW) disclaims historical correspondence; Wikimedia's [Who Wrote That?](https://chromewebstore.google.com/detail/ekkbnedhfelfaidbpaedaecjiokkionn) shows token authorship; [Turnitin Clarity](https://www.plagiarismtoday.com/2025/03/06/turnitin-announces-clarity-aim-to-make-student-writing-more-transparent/) and Grammarly Authorship record the process                                                                                                 | Your enactable-route versus historical-process split, and what to infer where no record exists                                                                          |
| Values can be read from text                              | [ValueEval 2024](https://touche.webis.de/clef24/touche24-web/human-value-detection.html): best F1 0.39 over 19 values per sentence; LLMs infer personal attributes at 85% top-1 ([Staab et al.](https://arxiv.org/abs/2310.07298v2))                                                                                                                                                                                                                                                                                  | Persistent maker values across artifacts, which nobody has validated, you included                                                                                      |
| Readers absorb values through the maker they infer        | For models: [persona selection model](https://www.anthropic.com/research/persona-selection-model) (Feb 2026); [emergent misalignment](https://arxiv.org/abs/2502.17424); [persona features](https://arxiv.org/abs/2506.19823v1); [inoculation prompting](https://arxiv.org/abs/2510.04340)                                                                                                                                                                                                                            | A theory of *which* context blocks uptake, drawn from human maker inference, and the technique/values dissociation as a general law                                     |
| Empathy in active inference supports alignment            | [Albarracin et al. 2026](https://arxiv.org/html/2602.20936): opponent modelling alone yields no cooperation; an explicit other-regarding weight does                                                                                                                                                                                                                                                                                                                                                                  | Anti-capture, which remains open                                                                                                                                        |

**Absent from both theory stores and the April preprint:** Jara-Ettinger (only two simulation specs cite him), Houlihan et al., Kleiman-Weiner, Brielmann & Dayan, Bellaiche et al., Chiang, the persona selection model, and inoculation prompting in the language-model sense. A reviewer from any of these groups will notice the absence before the argument.

## The piece worth putting on the board

**Recommendation: one claim, three predictions, and the nulls, in a paper short enough to read on a train.**

**The claim.** A reader understands a made thing by running a forward model of how it could have been made and attending to what that model fails to predict; the maker lives in that residue. What a reader absorbs is gated by the maker it infers: technique crosses almost regardless, purpose and values cross only through the inferred maker. Generated content breaks the inference by being non-invertible: a familiar surface with no recoverable maker-state behind it. The same gate governs what models absorb from their training text.

**Three predictions, each cheap and each able to embarrass you:**

1.  **Reason, not origin (models).** Context that explains *why* a behavior occurred blocks broad value uptake; context that only states *who or what* produced it does not. Your simulation is the source: no-maker and origin labels failed (E39, E54), while an early guard on purpose worked (E56). Test: the 0.5B emergent-misalignment model organism ([Turner et al. 2025](https://arxiv.org/html/2506.11613v1); one rank-1 LoRA suffices) trained under no framing, a reason framing, an origin-only framing ("from a public forum", "written by an AI system"), and a placebo; scoring needs an LLM judge, a few dollars of API calls. Refuted if origin-only framings inoculate as well as reasons. The inoculation papers I could read tested trait descriptions, placebos and timing, not provenance.

2.  **False reasons fracture the persona (models).** Your trust exploit says a believed false account yields confident, mutually contradictory readings. Prediction: training under a reason that contradicts the data ("carefully reviewed secure code" over insecure code) raises seed-to-seed variance in the generalized persona above both no-framing and true-reason runs. Refuted if variance is flat across framings.

3.  **False human labels fracture readings (people).** In a 2 × 2 of true origin (human, model) by label (human, model), readers say what the maker was trying to do and how sure they are. Prediction: on model-made work, a human label raises confidence and lowers agreement between readers; on human-made work it raises both. Refuted if confidence and agreement move together in all four cells. A lab with an online panel can run it in a week.

The first two need your GPU and a few dollars of judging; the third is the gift you hand a cognitive scientist. Note that the replication half of prediction 1 is already in hand: in Anthropic's runs the model learned to hack at the same rate while the broad misalignment disappeared, which is your technique/values dissociation in a production setting.

**Leave off the board for now:** R = 0; the default-mode, salience, mirror-neuron and grid-cell mechanism layer; the hypnosis prediction; the Ghost Scale as a label makers sign (your own simulation failed it twice; it survives as a reader-side gate and, if prediction 1 holds, as *labels of reason*); CIRL as the alignment route, which is occupied. Each can live in a separate essay marked as speculation.

**One sentence per audience:**

- Cognitive science: appreciation is inverse planning over the maker, and false attribution has a measurable signature.

- Alignment: a human-cognition theory of why inoculation prompting works, with a prediction of where it fails.

- Everyone else: Chiang says art is choices and Hoel says most choices are autocomplete; both are right, and the artist is in the choices you couldn't have predicted.

## ToMpathy as the vehicle

**Show it as the interface the theory implies, then give it one reading that isn't fiction before anyone serious sees it.**

A scientist's first thirty seconds: an elegant panel, three views, a garden designer whose attention drifts from "Uncertainty" to "Learning from others". The next question is where those labels came from, and the answer is that you wrote them. In your own terms, a polished reading with no visible process behind it is legible and empty. The fix is the theory's: put the maker's process on the surface.

**What is already strong, and under-sold:** the result contract. Claim status kept separate from origin; relative support never labelled as probability; exact text anchors that refuse fuzzy matches; makers never merged by name; revisions reviewed before acceptance. That is a serious piece of epistemic interface design, and it is publishable as a CHI interactive demo on its own merits.

**Three ways to make a reading real, cheapest first:**

1.  **Read yourself (about a day).** Author a packet for the short paper with status creator-reported throughout, your walkthrough quotes as evidence, and its Git history as observed process. A maker reporting on his own work is ground truth of a limited kind, and your theory already says how self-report fails (E43), so say that on the panel.

2.  **Wikipedia (a week or two).** Token authorship from WikiWho (what Wikimedia's [Who Wrote That?](https://chromewebstore.google.com/detail/ekkbnedhfelfaidbpaedaecjiokkionn) already shows), edit summaries as declared intention, reverts as rejections, and your goal and value layer drawn separately as hypotheses. This is SL-8 from the 10 October errata, and it gives anyone a daily reason to install the extension. Provenance display is taken; the goal and value layer is not.

3.  **A live model reader (only with its scorecard).** Your own record says free-form intent attribution is confident fabrication with good grammar. If you wire one in, show its measured loss against the frequency baseline in the same panel.

**Make the claim status visible on the page,** not only in Help: synthetic, creator-reported, observed, or hypothesis on every chip. That one change answers the first question a reviewer asks.

Don't wait for the Sounding Line endpoint, and skip the Chrome Web Store for now. Your own distribution note is right that a store listing built on mock data is a weak submission; scientists will load a ZIP.

## Before anyone looks

**Fix the quotations first; one checked quote that isn't in its source ends the conversation before the idea starts.** The cruel irony is that a confident citation with no recoverable source is exactly the failure your theory describes, and every item below is days of work, most of it already specified.

- [ ] **Apply the website quote errata** (claude/WEBSITE_QUOTE_ERRATA_2026-10-02.md). That check found 86 of 166 quotations absent from their sources, 9 only partly in the source, 6 attributed to the wrong work and 42 unverifiable. Today's live page still has two of its body errors: "tens of thousands" of cortical columns, and King's line misquoted as "the arc of history … trends towards justice".

- [ ] **Mark the April preprint as superseded where it is read:** a new Zenodo version or a dated note on the record and the website naming non-invertibility, the withdrawn claims, and the short paper.

- [ ] **Give each repo a human front door:** one screen with what it is, three findings, three failures, and where to start. Move the health receipts below the first screen of CURRENT_STATUS.

- [ ] **Replace "His methodology record: 5 for 5"** in the public theory README. "Assume he is right" reads to an outsider as self-sealing; a two-sided ledger of calls reads as calibration.

- [ ] **Decide deliberately about the opening of ALIGNMENT.md.** One of its opening quotes names rich people as the villains. Keep it if it is the line you want an alignment researcher to meet first; otherwise move it down. Your call, made on purpose.

- [ ] **State the AI-assisted method plainly:** who wrote what, what you checked, what the agents ran. LessWrong does not accept AI-written text from first-time writers ([policy](https://www.greaterwrong.com/posts/KXujJjnmP85u8eM6B/policy-for-llm-writing-on-lesswrong)), so your first post there has to be your own prose.

- [ ] **Add the uncited neighbors** from the table above to the short paper and both theory indexes.

## Release sequence

**Three weeks to a public, checkable piece; the deadlines after that are optional upside.**

*[Diagram in the living doc: release plan · 8 dates, 13 October 2026 to 23 February 2027]*

release plan · 8 dates, 13 October 2026 to 23 February 2027

The marks bunch on the left: five of the eight dates fall before November.

1.  **This week (13 to 18 October): hygiene and the pilot.** Apply the errata and the superseded notes. Approve the frontier reader ladder from the 10 October errata (card G3-B; one pass of the Gear 3 workload costs about \$13 across Haiku, Sonnet and Opus at batch prices, by that file's estimate) so the paper can answer the first reviewer question, "did you try a frontier model?" Start prediction 1 on a 0.5B model locally.

2.  **Friday 16 October: Ghost V21 snapshot.** Harvest only what changes the paper.

3.  **Thursday 22 October: IHFES Lunch and Learn** (5am Pacific). First live showing: the claim, the ToMpathy demo with its claim status visible, and prediction 3 offered to anyone with a panel.

4.  **By Tuesday 27 October: publish.** The short paper on PsyArXiv or OSF (no endorsement needed). Use arXiv only as a research paper: since late 2025 arXiv CS has refused review and position papers that have not passed peer review ([arXiv blog](https://blog.arxiv.org/?p=1740)). Same day: a LessWrong or Alignment Forum post on predictions 1 and 2, in your own prose, and the emails in the next section.

5.  **Saturday 31 October (AoE): MATS Residency closes.** The short paper is the work sample. If the funding folder's packet is already locked on another sample, weigh swapping it.

6.  **Friday 20 November: AAAI-27 workshop submissions** (general deadline; check the workshop's own site). [ToM4AI's third edition](https://tom4ai.github.io/) is announced for AAAI-27, whose workshops run 22 to 23 February 2027 in Montréal. A four-page version of the paper fits.

7.  **Thursday 21 January 2027: CHI 2027 Interactive Demos** ([call](https://chi2027.acm.org/?p=145)): ToMpathy with a real reading mode, a 6-page proposal and a walkthrough video. CHI is in Pittsburgh, 10 to 14 May.

8.  **Early 2027: CogSci 2027**, Bilbao, 28 to 31 July ([listing](https://www.beri.net/events/cogsci-2027)); the call is not posted yet. The natural home for prediction 3 with a collaborator's data.

The journal route (Cognitive Science, Open Mind) comes after one of these lands; the desk rejections, mostly venues failing to find reviewers, say the bottleneck was never the prose.

## Who should judge it

**Eight people whose verdict would actually move you, each with one question they can answer in five minutes.** Send the short paper and the ToMpathy ZIP, never the 166-reference essay.

| Who                                                                                                                              | Why them                                                                                                                                                                   | The one question                                                                                                                 |
|----------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------|
| [Max Kleiman-Weiner](https://faculty.washington.edu/maxkw), UW, Seattle                                                          | Computational social and moral cognition, aligned and cooperative AI; co-author of the generative-ToM emotion model; listed as a MATS mentor. Local, so coffee is possible | Is maker inversion over artifacts a fair extension of inverse planning, and is prediction 3 worth one online study?              |
| [Kartik Chandra](https://cs.stanford.edu/~kach), MIT CSAIL                                                                       | Inverse inverse planning for animation and story; theory of mind as a programming language (memo)                                                                          | Is reading the maker the inverse of your inverse inverse planning, and would memo state the maker model more cleanly than pymdp? |
| Julian Jara-Ettinger, Yale ([ToM as IRL](https://doi.org/10.1016/j.cobeha.2019.04.010))                                          | Minds inferred from physical traces                                                                                                                                        | Does "the maker is the residue" fit your traces framework or break it?                                                           |
| Adena Schachner, UCSD ([artifact design via inverse planning](https://par.nsf.gov/servlets/purl/10101000))                       | Has the human paradigm for inferring makers from artifacts                                                                                                                 | Would prediction 3 run on your existing stimuli?                                                                                 |
| Sam Marks, Anthropic ([persona selection model](https://alignmentforum.org/posts/dfoty34sT7CSKeJNn/the-persona-selection-model)) | Wrote the machine-side version of your claim                                                                                                                               | Has anyone tried origin-only framings against reason framings?                                                                   |
| Inoculation prompting authors ([Tan et al.](https://arxiv.org/abs/2510.04340), with UK AISI)                                     | Own the effect prediction 1 extends                                                                                                                                        | Same question, with your pilot numbers attached                                                                                  |
| [Mahault Albarracin](https://arxiv.org/html/2602.20936), active-inference empathy                                                | Showed prediction alone yields no cooperation without an other-regarding weight                                                                                            | Can a retained uncertainty term over the other's values do any of the weight's work?                                             |
| [ToM4AI 2026 proceedings editors](https://arxiv.org/abs/2603.18786) (Alon, Barnby, Mirsky, Sarkadi)                              | Run the workshop that fits you best                                                                                                                                        | Is a four-page version in scope for the third edition?                                                                           |

**Warm contacts first:** Marie Ward after 22 October for two Irish names; Gary Burns as a possible co-author, which also answers the affiliation filter; Marco Carvalho if arXiv needs an endorser; Jacob Everist as the second reader your record has wanted since August.

**The email, every time:** one line on who you are, one on the claim, the single question, two links, and "a one-line reply is plenty". Busy experts answer questions; they postpone reviews.

## Jobs and funding fit

**MATS Bridge is the best fit on the board, and the same short paper serves the application, the release and the job conversations.** Your funding folder owns the applications; this is only how the assessment bears on them.

| Vehicle                                                                                                                                              | Terms                                                                                                                                                 | Deadline                                | Fit                                                                                                                                                                         |
|------------------------------------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------|-----------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| [MATS Residency, Bridge track](https://forum.effectivealtruism.org/posts/QQQqTfTsw8GJnESep/announcing-the-mats-residency-a-new-path-for-experienced) | 6 to 24 months; \$155k to \$285k; London, Berkeley or DC; visa support and up to \$25k relocation; two references, one work sample, two short answers | 31 October, AoE; next window March 2027 | Built for experienced researchers who need runway into safety. London is on your emigration list, and emergent misalignment and inoculation prompting both came out of MATS |
| [Anthropic Fellows, AI Safety](https://job-boards.greenhouse.io/anthropic/jobs/5023394008)                                                           | 4 months full time; \$3,850 a week plus about \$15k a month for compute; US, UK or Canada, no visa sponsorship                                        | Rolling                                 | Predictions 1 and 2 are a model-organisms project. Costs you four months away from Boeing                                                                                   |
| [UK AISI, Human Influence team](https://job-boards.greenhouse.io/aisi/jobs/4976813101)                                                               | London; studies how AI shifts human beliefs and decisions; draws on cognitive science                                                                 | Its engineering role closed 11 October  | The trust exploit and value uptake are this team's questions. Watch for research scientist roles                                                                            |
| [UW Computational Minds and Machines](https://faculty.washington.edu/maxkw)                                                                          | Recruits PhD students; nothing posted for postdocs or staff                                                                                           | None                                    | A collaboration before a job; the coffee is the application                                                                                                                 |

What moves any of these is a reviewer reading the short paper and thinking "this person finds questions we haven't asked". The repos prove diligence; they will not be read as a sample.

## Pre-mortem

**The likeliest failure is not being wrong; it is being unread.** "Real" marks failure modes I think are live; "Stress test" marks objections I am playing for you to rehearse.

- **Real: silence.** No affiliation, long documents and no specific ask get no reply. The named questions, the workshop and one local coffee are the countermeasure.

- **Real: prediction 1 fails.** If origin-only framings inoculate as well as reasons, or nothing separates at 0.5B, the alignment bridge shrinks to a framing without new reach. Preregister it in the repo before the run, so the failure counts as evidence and not as an embarrassment.

- **Real: a frontier reader closes the human-data gap while reconstruction still subtracts.** Then retire reconstruction for accuracy and keep explicit structure for identifiability and unseen goals, as the 2 October level set proposed. That kills the instrument's current design, not the theory.

- **Real: the release turns into another build.** A Wikipedia mode and a live endpoint can each eat the three weeks. Your own word for this pattern is sublimation; here it would arrive dressed as polish.

- **Real: someone checks a quotation before the errata land.** Covered above, and the cheapest risk on this list to remove.

- **Real: a lab publishes the reason-versus-origin result first.** Your own rule is that execution beats priority; a dated, public prediction still counts in your favor.

- **Stress test: "This is inverse planning with art vocabulary."** Have the two-sentence answer ready: the maker is the residue, and the inferred maker gates what is absorbed, with predictions nobody else makes.

- **Stress test: "Empathy is resonance, not inference."** Say where your leaked and emblematic affect layers sit in that debate, in one paragraph.

- **Stress test: "Gradient descent is not a reader; the inoculation link is a pun."** Concede the mechanism and claim a functional correspondence that earns its keep by predicting results.

## Dissent

**Five objections from fields not yet in the conversation, each a real risk rather than a stress test.**

- **Human factors, your own field: ToMpathy can trigger the trust exploit it describes.** An elegant, confident panel is an authority cue, and automation bias research says fine print does not undo it. Design for appropriate reliance the way you would in a cockpit: uncertainty on the surface, "unknown" as the default state, and claim status on every chip.

- **Data protection: a values panel about a named author can be special-category processing.** The CJEU has read GDPR Article 9 to cover data that reveal a special category only indirectly, which would reach inferred political opinions and beliefs ([summary](https://www.insideprivacy.com/eu-data-protection/special-category-data-by-inference-cjeu-significantly-expands-the-scope-of-article-9-gdpr/)). The move to Ireland puts you squarely under it. Default to creator-reported or consenting authors, and never infer protected categories.

- **Security: an author-values profiler is a persuasion targeting tool.** Models already infer personal attributes from text at 85% top-1 ([Staab et al.](https://arxiv.org/abs/2310.07298v2)), so this is not hypothetical, and it is your own "manipulation shortcut" failure mode. Saying so in the paper's limitations reads as seriousness to safety reviewers.

- **Psychometrics: "core values" is a weak construct at this grain.** The best system in ValueEval 2024 reached F1 0.39 over 19 values per sentence. Nine labelled chips imply precision the construct does not have; partial-support pies help, and an empty state should be normal.

- **Philosophy of art: your theory is closer to hypothetical intentionalism than to actual intentionalism.** Levinson defends the reader's best attribution over the author's actual intent; the website quotes him as saying the opposite (errata item 4). Your reader-relative posterior is his position, so claim it, and you gain the aestheticians instead of handing them the intentional fallacy.

## Sources

**Your record, read at today's heads:** [ToMpathy](https://github.com/EmotiveAutomaton/tompathy) (README, STATUS, result contract, distribution and context notes; built and tested here); [Sounding Line](https://github.com/EmotiveAutomaton/sounding-line) (theory index, THE_TRIPLE_INFERENCE, ALIGNMENT, CURRENT_STATUS, Gear 3 report, Stage 13 exporter); [Ghost Scale sim](https://github.com/EmotiveAutomaton/ghost-scale-sim) (README, READING_INTENT, EVIDENCE); the project's 2 October level set, 2 October website errata and 10 October errata; the April preprint; the live [essay page](https://abrahamhaskins.org/art/).

**Opened and read:**

- [Anthropic, persona selection model](https://www.anthropic.com/research/persona-selection-model) · [Anthropic, emergent misalignment from reward hacking](https://www.anthropic.com/research/emergent-misalignment-reward-hacking) · [ICLR 2026 notes on inoculation prompting](https://en.papernotes.org/ICLR2026/llm_safety/inoculation_prompting_eliciting_traits_from_llms_during_training_can_reduce_trai/) · [Turner et al., model organisms for emergent misalignment](https://arxiv.org/html/2506.11613v1)

- [Chandra et al., acting as inverse inverse planning](https://arxiv.org/pdf/2305.16913) · [Chandra homepage](https://cs.stanford.edu/~kach) · [Hurwitz, Brady & Schachner](https://par.nsf.gov/servlets/purl/10101000) · [Kleiman-Weiner](https://faculty.washington.edu/maxkw) · [Albarracin et al. 2026](https://arxiv.org/html/2602.20936)

- [Creanga & Dinu, question archaeology](https://computationalcreativity.net/iccc26/papers/ICCC26_paper_21.pdf) · [ValueEval 2024](https://touche.webis.de/clef24/touche24-web/human-value-detection.html) · [Staab et al.](https://arxiv.org/abs/2310.07298v2) · [Inverse Painting](https://arxiv.org/abs/2409.20556v2) · [Who Wrote That?](https://chromewebstore.google.com/detail/ekkbnedhfelfaidbpaedaecjiokkionn) · [Bellaiche et al., via PsyPost](https://www.psypost.org/new-psychology-research-reveals-why-people-prefer-human-created-artwork-to-ai-created-artwork/) · [Hoel on Chiang](https://www.theintrinsicperspective.com/p/sorry-ted-chiang-humans-arent-very)

- [MATS Residency](https://forum.effectivealtruism.org/posts/QQQqTfTsw8GJnESep/announcing-the-mats-residency-a-new-path-for-experienced) · [Anthropic Fellows](https://job-boards.greenhouse.io/anthropic/jobs/5023394008) · [UK AISI Human Influence](https://job-boards.greenhouse.io/aisi/jobs/4976813101) · [arXiv CS policy](https://blog.arxiv.org/?p=1740) · [LessWrong LLM policy](https://www.greaterwrong.com/posts/KXujJjnmP85u8eM6B/policy-for-llm-writing-on-lesswrong)

- [AAAI-27 workshop program](https://aaai.org/conference/aaai/aaai-27/aaai-27-workshop-program/) · [ToM4AI](https://tom4ai.github.io/) · [ToM4AI 2026 proceedings](https://arxiv.org/abs/2603.18786) · [CHI 2027 demos](https://chi2027.acm.org/?p=145) · [CogSci 2027 listing](https://www.beri.net/events/cogsci-2027)

**Located by search and cited by reference, not opened this session:** Baker, Saxe & Tenenbaum 2009; Jara-Ettinger 2019; Jara-Ettinger & Schachner 2024; Houlihan et al. 2023; Schmidhuber 2009; Messingschlager & Appel 2025; Tan et al. 2025; Betley et al.; Wang et al., persona features; the CJEU Article 9 summary; Turnitin Clarity.

**Not reachable today:** the AAAI-27 full workshop list and your Zenodo record (both rate limited).
