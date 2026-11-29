# Publishable findings: what they are, what they mean, why they matter

*Claude's audit for Abraham, 20 October 2026, before the IHFES talk. Repos read at today's heads: Sounding Line `1ee3683ac`, Ghost Scale Sim `c84a41b9e`, ToMpathy `main` plus its engine and testbed branches. Results are described in plain words; record identifiers appear only in the lookup lines. The Tier 1 numbers were checked against their primary result files this morning, and each finding was checked against the literature. One of eight sweeps (Ghost versions 1 to 12) was still running when this was last updated; if it changes anything, this file gets a dated addendum.*

## The count

- **Nine findings are publishable** after the checks you'd run anyway. They make **five papers**; one is workshop-grade and one is a theory paper.
- **Fourteen more** become publishable if one decisive run comes out the right way; several are weaker than their record entries suggest, and the Tier 2 section says why.
- **One hidden data problem** matters more than any single finding: CoAuthor's logged "which suggestion was picked" field is wrong in about 20% of accepted menus, and it was corrected for Stage 15 but not Stage 14 (see corrections).
- **ToMpathy** is a demo paper in its own right, not a finding.
- Most of the nine are about limits and measurement: where AI readers fail to model people, what about a person actually shows in writing logs, where the field's own benchmarks mislead, and what passive records can never reveal. **None of them shows the engine reading a real person's values.**

## How the count was made

- **Read:** every non-infrastructure entry in Sounding Line's findings archive (about 650 of 1,542; the other 892 are operations, replay and accounting records), the Stage 14 and 15 result files and the Gear 3 reports; Ghost's findings register, audits and version reports; ToMpathy's engine branch. Eight parallel readers swept the archive; I re-checked every number in Tier 1 against its primary file.
- **Publishable** means it would clear peer review at a named, appropriate venue after the write-up and the checks you'd run anyway (another seed, a standard permutation test, a second reader). A finding counts once however many entries it took.
- **Negative results count** when they answer a question a literature is actively asking.
- **Tier 2** means a real follow-up run stands between the result and a paper, and that run could change the answer.
- **Not counted:** results the record itself invalidated, voided or withdrew; constructed-world results a reviewer would read as the planted mechanism coming back out; effects that re-find something already published.

---

## The nine

### 1. Language models don't forecast a writer's choices about AI suggestions better than base rates, and they project their own habits

**In one line.** Give a strong open model a writer's history and ask what she'll do with the next AI suggestion: it does worse than simply counting how often writers accept, edit, dismiss or ignore, and its mistakes are its own habits.

**What was found.**
- The corpus is CoAuthor: 61 writers composed stories and essays with GPT-3 suggestions on request, and every keystroke and suggestion menu was logged ([Lee, Liang & Yang, CHI 2022](https://arxiv.org/abs/2201.06796)).
- Qwen3.5 27B forecast 234 later decisions by 31 writers, given no history, same-session history, the writer's own earlier sessions, or another writer's history.
- With her own earlier sessions in view, its probability error was higher than **population frequency's by 0.078**, her **personal frequency's by 0.081** and a simple **partial-pooling model's by 0.094**. All three survive correction across eleven planned comparisons (adjusted p = 0.001). When prompts are resampled as well as writers, the population comparison's interval touches zero; the other two hold.
- **Her own history helped it no more than a stranger's** (difference 0.002, p = 0.94).
- **The earlier stages pointed the same way, descriptively:** a training-frequency prior beat every model arm in each of the three earlier stages that tested it, and in 27 of 30 ScholaWrite cells. Those runs had too few independent writer groups for population intervals, so Stage 14 carries the claim and the earlier stages show it isn't a one-off.
- **The error has a shape.** With no history, the model put **43% of its probability on "edit"; writers edited 22% of the time.** It never once named "dismiss" as the likeliest outcome; **writers dismissed 23%.** Recalibrating its probabilities and combining them with a fitted behavioural model added nothing useful: none of eight calibrated combinations reached the declared margin, and every interval's upper bound fell below it. That behavioural model, fitted on all 16,855 CoAuthor decisions, itself beats population frequency by only 0.024.

**What it means.** The model isn't reading the writer. It answers from its own idea of what one does with a suggestion, and treats her history as text to continue rather than evidence about a particular person. Where the person's own signal is weak (finding 2), the model's action prior fills the gap. In your vocabulary, it's projection at the top entry point: the reader assumes the maker shares its policies.

**Why it matters.**
- **Simulated users are being adopted faster than they're being checked.** Language models are now used as stand-ins for users' acceptance decisions in co-writing research ([MindCopilot, 2026](https://arxiv.org/pdf/2605.23535)) and to simulate people more broadly; interview-based agents come close to people's own test-retest consistency on survey answers ([Park et al., 2024](https://arxiv.org/abs/2411.10109v1)). Survey attitudes aren't task behaviour. This is a controlled case, at the level of single decisions in a real task, where the stand-in loses to a base rate and the reason is visible.
- **The bias runs in the dangerous direction.** A simulated user that over-predicts engagement and never predicts rejection makes any AI feature look more welcome than it is. A team testing an assistant on simulated users would overestimate uptake.
- **Human factors already has the frame.** Reliance on automation has dispositional, situational and learned layers ([Hoff & Bashir, 2015](https://journals.sagepub.com/doi/10.1177/0018720814547570)). A language-model twin of an operator, fed that operator's history, doesn't recover the dispositional layer; it substitutes its own.
- **For the theory,** it's the cleanest real-data instance of what the theory predicts for a reader that can't invert a maker: it reads itself.

**What it would take.**
- **Rebuild the histories with corrected suggestion text.** CoAuthor's logged selection index names the wrong suggestion in about 20% of accepted menus (see the corrections section), and the histories shown to the model took accepted text from that field. The handling labels being forecast are correct, and the no-history arm loses to the base rates too, so the headline stands; the own-versus-stranger comparison is the part to rerun.
- **One frontier model as a ceiling check.** If it closes the gap, the claim narrows to "a strong open model", which still publishes.
- **State the contamination risk.** CoAuthor has been public since 2022, which should favour the model, so the negative is conservative.

**Where it fits.** One paper with findings 2 and 3: CHI late-breaking work, CSCW, or the *International Journal of Human-Computer Studies*.

*Lookup: `results/gear3/G3-S14-MAKER-1/MODAL_MAIN_REPORT.md` and `MODAL_MAIN_RESULTS.json` (class marginals, arm R27.H0); Gear 3 Round 1 report; L385, L389, L390.*

### 2. Handling AI suggestions is a small, stable trait

**In one line.** Writers do have a consistent lean toward accepting or editing, but it explains about a tenth of what decides any one choice.

**What was found.**
- Beyond what the prompt explains, the **share of variance belonging to the writer is 0.09 for accepting** (interval 0.03 to 0.14) **and 0.11 for editing** (0.03 to 0.16). Shuffled controls sit at zero.
- At that size, a reliable estimate (0.8) of one writer's lean needs about **39 decisions for accepting, 32 for editing and 51 for the combined pattern.**

**What it means.** Most of what decides a single accept or dismiss is the moment: the suggestion, the sentence, the state of the draft. The person adds a small, steady bias. That's the ceiling under finding 1: there's little person-specific signal in any one decision, and what there is, a frequency count already captures.

**Why it matters.**
- **It sizes dispositional reliance for generative AI.** Human factors has long argued that reliance has a stable personal component; this is its size for writing assistants, small but real. The design consequence is that the situation (what's offered, when, and how) moves behaviour far more than who the user is.
- **It gives a cold-start number.** Personalising suggestion behaviour before about 40 to 50 of a person's decisions fits noise; population defaults should win until then.
- **It reframes the nulls.** The models in finding 1 aren't missing a rich person hiding in the data; the data carry a lean and little else. That's your "the human is weakly identified in choices", with a number on it.

**What it would take.** Check the projected record counts against an empirical learning curve on held-out writers, since the projection assumes exchangeable decisions.

*Lookup: `results/phase_2_4_stage_15/DRIVE/V3.md`.*

### 3. How you use AI suggestions identifies you; how you type identifies you almost perfectly

**In one line.** Among 45 writers, the pattern of accepting and rejecting suggestions picks out the right person at seven times chance; typing rhythm does it 98% of the time.

**What was found.** Each writer's sessions were split in half by date, and each half was matched against the other halves of all 45 writers (chance 2.2%):
- handling rates (accept, edit, dismiss, ignore): **16%**;
- final length relative to the prompt: 20%;
- revision habits: 31%;
- typed words and punctuation: 47%;
- logged typing rhythm: **98%**.

Fake-writer controls (sessions reassigned at random) stayed near chance, 0.7% to 3.4%, though their spread drifted enough to trip the record's bias flag. Handling rates are among the most consistent features across halves (split-half reliability 0.81), which is how a weak lean still fingerprints.

Rhythm and word habits re-find keystroke biometrics and classic stylometry; they're in the paper as calibration. The handling channel is the new part. This analysis already used the corrected selection labels.

**What it means.** Identifying someone and predicting their next choice are different problems. Identification needs a profile that's consistent across many decisions; prediction needs signal in each one. The lean in finding 2 is too weak for the second and strong enough for the first. More broadly, the writer is far more visible in how she produces text than in what she chooses.

**Why it matters.**
- **Privacy, which this audience will hear first.** Writing assistants now sit inside word processors, email and learning platforms, and they log exactly these signals. The UK regulator's guidance names "the way someone types" as possible biometric data, and biometric data used to recognise a specific person is special category data ([ICO](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/guidance-on-biometric-data/key-data-protection-concepts)); the EU definitions are the same. Even without keystrokes, how someone handles AI help is a weak identifier, and channels combine.
- **Authorship verification.** Tools that certify authorship by recording how a document was written rest on this kind of identifiability; this puts numbers on which channels carry it.
- **For the engine,** it's the evidence behind "read the voice, not the preference": process channels for who, and humility about values read from choices.

**What it would take.** A standard writer-label permutation test in place of the drifting reassignment control, and a device and recording-context check for rhythm (logged intervals can carry the keyboard and setup). A second co-writing corpus would lift it from a late-breaking paper to a full one; the ScholaWrite version is blocked because its writer mappings are missing. Report aggregate rates only: CoAuthor's writers consented to a writing study, not to re-identification.

*Lookup: `results/phase_2_4_stage_15/DRIVE/PMAP.md`, `PMAP-rhythm.md`, `ENGINE_FEATURE_TABLE.md`.*

### 4. Why a student revised a sentence is partly readable from the change, without invention, and simple features read it better

**In one line.** A 9B model recovers the annotated purpose of a revision at about twice chance, never invents one for an unchanged sentence, and still loses to 19 simple measurements of the edit.

**What was found.** A battery preregistered in the repository on 616 revisions from ArgRewrite, student argumentative essays with each revision's purpose annotated ([Kashefi et al., 2022](https://arxiv.org/pdf/2206.01677)). The model chose among four candidate purposes:
- **48.5% correct, then 48.1% in a fresh preregistered replication**, against 25% chance;
- arms without the change, with shuffled answers or with context alone stayed at or near chance;
- **on 200 sentences that hadn't changed, with "no revision was made" offered, it invented a purpose zero times;**
- a classifier on 19 string-difference features **beat it head to head both times** (55.5% and 54.7%).

**What it means.** Part of a writer's purpose survives into the visible change. It's the only route to a human goal in the program that passed every control, and it works because the decision is exposed: the reader sees before and after, not a finished page. But the information mostly lives in the surface of the edit, which cheap features capture better than a language model's reading.

**Why it matters.**
- **Confabulation is the central obstacle to reading intent with language models:** asked why anything was made, they produce a fluent answer. This shows how to measure and bound invention (offer the null option, test on null inputs) and that a bounded reader still recovers something real. Few annotation studies with language models measure invented answers on inputs where nothing happened.
- **For writing-feedback tools,** simple features suffice for accuracy, and a model should always have the "nothing happened" option. Human factors will recognise that as designing out forced errors.
- **For the theory,** purpose is recoverable where the decision is exposed, which is why the program moved from finished artifacts to process records.

**What it would take.** A second reader family and a fine-tuned classifier baseline. It's the weakest of the nine and workshop-grade: recovering edit intent with models is established ([Liu & Litman, 2025](https://arxiv.org/pdf/2510.00268)), so the contribution is the controls and the honest loss.

**Where it fits.** The BEA or In2Writing workshops at ACL.

*Lookup: L132, L141; `prereg/g129.py`, `prereg/g129b.py`, `results/g129b/verdict.json`.*

### 5. A benchmark leak in an authorship shared task

**In one line.** About a sixth of the 2024 hard validation set in PAN's style-change task is verbatim in the 2023 training data the winning recipe adds, and models score perfectly on exactly those items.

**What was found.** PAN's style-change task asks where the author changes inside a document. The winning 2024 system trained on 2023 data as well as 2024's. Hashing documents, paragraphs and paragraph pairs:
- **49 whole validation documents, 20.5% of paragraphs and 15.8% of pairs (651 of 4,131) appear verbatim in the 2023 training set**; the 2024 training set overlaps by 0.2%;
- rebuilt winning models score **1.000 and 0.998 on the leaked pairs and 0.83 to 0.84 on the rest**;
- one model retrained without the leaked documents scores 0.811, against the winner's published validation figure of 0.842;
- the easy and medium splits also leak within the same year (13.5% of medium validation pairs).

Whether the hidden test set shares the overlap can only be checked by the organisers. As a check on the pipeline, the fully specified 2025 winner reproduces on the real 2025 test split (0.829 against a printed 0.830).

**What it means.** The published validation scores for this task are inflated by memorisation, and the leaderboard may partly reward reusing earlier editions' data. Capability on genuinely unseen text is a few points below the headline.

**Why it matters.** Contamination is the commonest way a benchmark misleads, and recurring shared tasks that rebuild their data from the same source each year are exposed to it by design. The fix is cheap (deduplicate across editions before training), and the finding is concrete and checkable, the kind that gets acted on. It also shows what one disciplined researcher with an automated, fully logged pipeline can catch.

**What it would take.** Retrain all three ensemble members leak-free over three seeds. Send the hashes to the organisers before anything goes public; they may want to co-author or issue a correction.

*Lookup: L102, L104, L106, L118, L128; `results/pan_winner/`, `results/pan25_winner/`.*

### 6. The same task's scoring code and its paper define the score differently

**In one line.** The 2024 overview says scores are averaged over documents; the official scorer pools everything and skips malformed documents.

**What was found.** The overview says "the results are macro-averaged over all documents" ([PAN 2024 overview](https://ceur-ws.org/Vol-3740/paper-222.pdf)). The released evaluator, which I read this morning, flattens every document's predictions into one list, computes a single two-class F1, and skips any document whose prediction length is wrong instead of scoring it as an error. Six published baselines back-calculate exactly under the pooled reading.

**What it means.** Readers and later papers compare numbers under a definition that isn't the one in use. Pooling weights long documents more heavily, and skipping malformed output can flatter a system that fails on hard documents.

**Why it matters.** Small alone, it's the evaluation lesson in miniature: what gets averaged decides what gets rewarded, and a paper's prose can drift from its code. With finding 5 it makes a tidy reproducibility paper for PAN's home conference, which invites in-depth analyses of past runs ([CLEF call](https://clef2026.clef-initiative.eu/calls/papers/)).

*Lookup: L102; `pan-webis-de/pan-code`, `clef24/multi-author-analysis/evaluator/evaluator.py`.*

### 7. A writing-process dataset's headline mostly measures memorisation of each project

**In one line.** ScholaWrite's 0.64 for predicting a writer's next intention falls by about 30 points when tested on a project the model hasn't seen.

**What was found.** ScholaWrite is a 2025 dataset of keystroke-level scientific writing in Overleaf, with each edit labelled by intention ([Wang et al., 2025](https://arxiv.org/html/2502.02904v4)).
- Its split is random across edits from **five projects**; **85% of the test set's before-text prefixes also appear in training**.
- **Held out by project, the same models score 0.39 and 0.45 on average, against 0.74 and 0.73 on the shipped split.**
- The paper's 0.64 itself reproduces, inside a three-seed interval, and its own per-class table implies 0.59, consistent with an unpublished stopping rule.

**What it means.** Predicting what a new writer is trying to do next is much harder than the headline suggests. The reported score mostly reflects having seen nearly identical earlier states of the same project.

**Why it matters.** Writing-process datasets are rare, and they shape how writing assistants are designed and evaluated; an inflated baseline tells the field intent inference is further along than it is. It's also your own question in miniature (can intent be inferred from process?), with the honest answer attached. And it's a warning for any sequential process data, human factors logs included: random splits over near-duplicate states leak.

**What it would take.** Leave-one-project-out with the faithful recipe over three seeds, and a check of the current arXiv tables. The record says the authors weren't contacted, by your ruling; a reproducibility reviewer will ask.

*Lookup: L82, L86, L110, L117; `results/scholawrite/`.*

### 8. The classic inverse-planning experiment, rebuilt exactly

**In one line.** Baker, Saxe and Tenenbaum's 2009 model of how people infer goals from movement reproduces to the printed precision, from the paper's figures alone.

**What was found.** No code or data were released for "Action understanding as inverse planning" ([Baker, Saxe & Tenenbaum, 2009](https://doi.org/10.1016/j.cognition.2009.07.005)). The program decoded the 99 stimuli and the human judgments from the paper's vector figures, rebuilt the four models from the appendix, and reproduced **14 printed values**:
- best-fit correlations with people of 0.828, 0.978, 0.944 and 0.966, against the printed 0.83, 0.98, 0.94 and 0.97;
- the cross-validated values and the best-fit parameters, also at printed precision;
- model predictions matching the paper's own plotted values within 0.001 in every cell.

It also settled the paper's internal contradiction about which goals the model considers (the main text's reading matches; the appendix's doesn't) and located the 99-against-100 stimulus discrepancy.

**What it means.** The founding result of computational theory of mind holds exactly, and now exists as open code. A methods lesson falls out: under the wrong goal prior the correlation with people barely moves (0.977 against 0.978), so correlation-only checks can't catch a mis-specified model; only cell-level comparison does.

**Why it matters.** Computational replications in cognitive science are rare, and this is the model your theory extends from movements to made things. An open, verified implementation is useful to anyone teaching or building on inverse planning, and publishing it first earns standing with exactly the community whose judgment you want. The least contestable paper is the right first one.

**What it would take.** The write-up; optionally Experiments 2 and 3, which the same decoding machinery covers.

**Where it fits.** [ReScience C](https://resciencec.theoj.org/about), which publishes from-scratch open replications in any field.

*Lookup: L63, L114, L119, L120, L122; `results/bst2009_reference/`, `results/bst_gridworld/`.*

### 9. What a maker's records can never tell apart, and which interventions can (simulation)

**In one line.** In constructed worlds with known answers, pairs of rival explanations for a maker's behaviour produce exactly the same passive record however much of it there is, and each pair is separated only by a specific intervention, most of them classic experimental designs.

**What was found.** Exact Bayesian readers that know the candidate mechanisms were scored before and after designed probes, in eight studies of 12,288 cases each, every one fully replayed and independently reconstructed. Pairs that stay exactly aliased under passive records:
- **goal-directed choice and a habit of choosing that goal**, separated only when the goal's payoff is removed or another means is offered;
- **concurrent goals, replacement, and "the author has the final say"**, identical until recommendations conflict;
- **trust in one source and general vigilance**, identical unless a second source fails;
- **habit and pervasiveness**, separated by covariation across situations or by process traces;
- **an option never considered and one considered and declined**, separated by offering the branch, while narrow fear and narrow expertise stay aliased under every probe tried;
- **knowledge and permission**, and **how a skill was acquired**.

Probe gains run from almost nothing to 3.6 nats; hiding the stakes of a sacrifice cuts recovery of a weighted rule from 0.40 to 0.05 nats. Two cautions came with it: identifying the mechanism didn't by itself improve forecasting (in one study, the best direct rival beat the exact reader's forecast in 8 of 12 rows), and the theory's own falsifier is underpowered at the consistency real writers show (2 of 16 blocks against 13 required).

**What it means.** Past a point, watching someone's choices can't tell you why they made them, no matter how long you watch; only the right intervention can. And knowing which mechanism is at work is a different achievement from predicting what they'll do next.

**Why it matters.**
- **It turns a known impossibility into a practical map.** Preferences and reasoning can't be separated from behaviour alone ([Armstrong & Mindermann, 2018](https://proceedings.neurips.cc/paper_files/paper/2018/hash/d89a66c7c80a29b1bdbab0f2a1a94af8-Abstract.html)). This says, for each named confusion, which intervention resolves it, and most are designs psychology already owns: outcome devaluation, contingency change, Kelley's covariation, a second source failing. The goal-versus-habit alias is the constructed counterpart of Cushman and Morris's work on habitual goal selection (PNAS, 2015).
- **Human factors and HCI evaluation lean on passive logs.** Telemetry and clickstreams can't answer some questions about a user at any volume; small designed perturbations can. That's a design rule for any system that claims to understand its users.
- **For ToMpathy,** it says when to probe rather than read, and why values read off a static page should stay labelled "prior only".
- **For the theory,** it's the formal shape of your circularity worry about drives and core wants: watching alone can't close it.

**What it would take.** State each alias as a short formal identifiability result, with the simulations as verification. Framed as simulation findings alone, reviewers would read the gains as the planted mechanism coming back out. Describe the readers accurately: exact enumeration over stipulated laws, not active-inference agents.

**Where it fits.** CogSci proceedings, ToM4AI at AAAI, or the HFES annual meeting.

*Lookup: Ghost `docs/versions/v23-research-division/` reports N4B, N4C, N4D, N9, N11, N12, N14, N15, N13, N16B; `v21-supporting-mechanisms/FACTORS_REPORT.md`; `v22-mechanism-tests/`.*

---

## What the nine add up to

**Four stories, and none of them is the one ToMpathy's values panel tells.**
1. **AI readers don't model individual people's decisions** (1). They project their own habits, and a person's decisions carry only a small, stable lean (2), even though how the person produces text identifies them (3). For human factors, the message is that reliance on AI is mostly situational, and a model of the person won't substitute for designing the situation.
2. **Purpose is legible where the decision is visible, and invention can be bounded** (4).
3. **The field's measuring sticks need checking** (5 to 8). All four empirical papers recreated had internal inconsistencies, which is the base rate for published work; two had evaluation leaks that change what their headlines mean; the classic model held exactly.
4. **Some questions about a person can't be answered by watching** (9), only by intervening.

**For the theory,** these support "read the voice, not the preference", the projection account of "you can only read what you share", and "the maker is weakly identified in choices". They don't yet support reading values from artifacts, which the program's own record says hasn't been tested on people.

---

## Tier 2: publishable if one more run comes out right

**Writers and AI suggestions**
- **Dismissed suggestions may leak into what the writer types next.** Words from a menu she dismissed appear in her next 50 words more than a matched baseline from other sessions predicts (excess recall +0.077, interval 0.056 to 0.101; 3,299 menus). But most of that excess, about 92%, also appears when her own text windows are shuffled within prompt and stage of writing; the small remainder beats all 200 shuffles. The suggestion and her next words continue the same context, so overlap is expected even without influence. *Why it matters:* if it survives, help you turned down still shapes your text, which is anchoring by rejected advice turning up in generative tools. [Bhat et al., CHI 2026](https://arxiv.org/pdf/2603.10374) show that suggestions people see shape their later writing but don't separate rejected ones. *Deciding run:* the counterfactual control, suggestions generated from the same contexts but never shown.
- **Personal fine-tuning learns style, not choices, or the instrument can't see choices at all.** None of 86 personal-adapter cells beat the base, pooled and donor models at the useful margin. But on that target (which offered continuation a writer picks) the calibrated base readout is worse than uniform for three of four models (by the sweep's arithmetic from the published tables; nothing tested beats uniform there), and the "true choice" labels came from the selection field that is wrong in about 20% of accepted menus. *Deciding run:* re-score the saved likelihoods against corrected labels (CPU only), then a planted-preference positive control showing the readout can detect a preference of the size that matters.
- **A data note on CoAuthor itself.** The logged index of which suggestion a writer picked names the wrong option in 2,510 of 12,680 accepted or edited menus (19.8%); two independent replays agree, and the accept, edit, dismiss and ignore labels are all correct. *Why it matters:* CoAuthor is a standard dataset for human-AI writing research, and any analysis of which suggestion was chosen inherits the error. *Deciding step:* find the root cause in the interface code (it may index a filtered display list), then check whether published analyses use the field. If they do, it's an erratum worth writing with the dataset's authors.

**How model readers go wrong**
- **Warnings move the threshold, not the discrimination.** A source label, an influence warning and a reappraisal prompt each cut what the reader accepts (37% to 27%, 22% and 5%), true advice first, while its ability to tell reliable from unreliable notices stayed flat (AUROC 0.60, 0.56, 0.60, 0.52). The recorded "second reader" replication doesn't count: that reader turns out to accept whatever sits under letter A, 97 to 100% of the time. Among items where the answer sits under A, the first reader still shows the pattern. *Why it matters:* telling an AI agent to beware of untrusted content makes it refuse more, not judge better. In signal-detection terms it's a criterion shift with no sensitivity gain, and it's the same thing ROC reanalysis found for people: misinformation "inoculation" games shift response bias without improving discrimination ([Modirrousta-Galian & Higham, 2023](https://eprints.soton.ac.uk/475360)). Prompt-injection work reports the trade as security against fidelity ([Hermon et al., ICML 2026](https://icml.cc/virtual/2026/poster/60901); [Li et al., 2026](https://arxiv.org/pdf/2601.07185)) without separating threshold from discrimination. *Deciding run:* the same design with answer order balanced, on several current models.
- **Readers are confident about what provably can't be known.** Pairs of production histories were built to end in byte-identical text. On 504 facts that can't be determined from the page, a 9B reader gave confidence of 0.9 or more on 256 and was wrong on 178; asking it for a coherent account raised that to 398 confident answers, 250 wrong. *Why it matters:* a model asked how something was made will assert history it cannot see, which is the risk in any "AI explains how this was made" tool. *Deciding run:* a second model, and an arm told to abstain when the evidence can't decide.
- **Asking for a coherent account of the writer makes models invent more.** On 67 CoAuthor episodes, asking for a coherent account raised unsupported claims that the writer reviewed, endorsed or understood something to 0.77 per episode, against 0.29 for a direct reading and 0.40 for a matched review. *Why it matters:* the more a system is asked to make sense of a person, the more mental states it supplies without evidence, which bears directly on explanation interfaces. *Deciding run:* a control with the same answer slots and no account instruction, a second model, and blind human coding.
- **A false starting frame survives when the model's own earlier answer is fed back.** On reserved constructed histories, a saved earlier reply under a false frame cost +0.134 (interval 0.051 to 0.220) more than under a true frame. *Deciding run:* a valid-answers-only sensitivity (malformed replies may carry about 40% of it) and a second model family.
- **Readers follow a stated hope over a unanimous record, a stranger's most of all.** Against a 6-to-0 record, a parenthetical hope ("fingers crossed") is followed 79% of the time; an explicitly ignorant stranger's, 92%. The readout uses no parser, and both small model families show it. *Why it matters:* it largely re-finds sycophancy, with a new edge: a wish, not a belief, from someone who says they know nothing is enough. *Deciding run:* about ten times the 24 items, a second construction, and a model of 7B or more.
- **Models read a text's goal best when their own family wrote it.** Reading margin falls from the same model (0.065) to the same family (0.047) to other families (0.039); preregistered in the repository, replicated in a third family admitted after the effect was known, and positive inside five of eight individual readers. But a strong summarise-and-regenerate step erases it, which points to a surface fingerprint (models scoring their own family's text as more likely) rather than shared understanding. *Why it matters:* if it isn't just a fingerprint, using one model to evaluate or oversee another's outputs carries a family bias, "you can only read what you share" in machine form. *Deciding runs:* a freshly generated confirmation set (the reserve check was retrospective), a control for familiarity with one's own family's text, and models above 3B.

**Other people's published work**
- **ArgRewrite V.2's classification tables.** Three of four majority-baseline rows contradict the paper's own label table, and the fine-grained results couldn't be reproduced by any public route. *Deciding step:* contact the authors; no classification code was released. It would complete the reproducibility paper.

**Simulation (Ghost Scale Sim; constructed worlds)**
- **"Legible and empty" is a distinct failure.** Content built from familiar features with no recoverable maker leaves simulated readers fairly settled but wrong (goal accuracy 0.38, little uncertainty left, little further looking, negative uptake), unlike unfamiliar content (accuracy 0.20, high uncertainty). No randomly parameterised version of the reader reproduces it, so it belongs to the theory rather than the architecture. *Why it matters:* it's the Generative Crash's mechanism in its most defensible form, and it matches the complaint people make about AI text. *Deciding work:* the project's own audits found its effects transfer in direction but not in size, so the paper quotes directions, not magnitudes.
- **Detectors that stop updating stop discriminating without stopping accusing.** When content adapts, a fixed detector's hit rate on machine work falls from 0.575 to 0.175 while its false-alarm rate on careful human work stays put. *Why it matters:* it's a mechanism for AI-detector harm in schools and publishing that aggregate accuracy hides. *Deciding work:* the same random-parameter robustness audit the other headlines got.
- **Choosing probes by expected information can do worse than random when the true mechanism is missing.** The headline policy beats a fixed order by 0.057 nats; pure greedy selection loses to random in 4 of 16 omission cases. It re-finds [Sloman et al., 2022](https://arxiv.org/pdf/2205.13698), and the protective policy was never scored under misspecification. *Deciding run:* score that policy under omission.
- **A frozen confirmation that confirmed a confound.** A Ghost result that passed its preregistered confirmation was later traced to evidence counted twice; removing the duplicate shrinks the benefit from 0.048 to 0.004 nats. *Why it matters:* a cautionary methods story for negative-results venues, and a credibility asset for the program. *Deciding work:* the write-up.

---

## How they bundle into papers

| Paper | Findings | Venue |
|---|---|---|
| Writers and AI suggestions: a stable lean, a recognisable writer, no forecastable decisions | 1 to 3, plus dismissed-suggestion leakage if it survives | CHI late-breaking work, CSCW, *IJHCS* |
| Benchmark hygiene in authorship and writing-process analysis | 5 to 7, plus ArgRewrite | CLEF, or an IR reproducibility track such as [ECIR's](https://ecir2026.dryfta.com/calls/call-for-reproducibility-papers) |
| [Re] Action understanding as inverse planning | 8 | ReScience C |
| Bounded reading of revision purposes (workshop) | 4 | BEA or In2Writing at ACL |
| Records alias, interventions separate (theory) | 9, plus the falsifier's power analysis | CogSci, ToM4AI, HFES |
| How model readers go wrong (Tier 2) | warnings, undeterminable histories, coherent accounts, stated hopes, family reading | an AI safety or NLP workshop |
| The Generative Crash in simulation (Tier 2) | legible and empty, detectors | CogSci or ToM4AI |
| ToMpathy (demo, not a finding) | the result contract and the live engine | CHI Interactive Demos |

---

## Not publishable as they stand

- **Cheap measures of a maker read off the finished artifact.** Decision density, causal connectives, motivational breadth and specification recovery each died to length, register, vocabulary or the prompt being echoed back.
- **Taste, habit and hidden goals from passive choices.** Taste readers fail their empty-world checks; the falsifier catches a planted goal in 2 of 16 blocks against 13 required; planted hidden goals were found in 0 of 5 worlds.
- **This week's engine readouts as standalone papers.** Habit cards are control-invalid. Signature recurrence is real but small (1.4 extra uses per 10,000 words, lower bound near zero). The departure-pause link mostly re-finds the effect of predictability on typing time ([Chen, Levy & Eisape, CUNY 2021](https://www.cuny2021.io/wp-content/uploads/2021/02/CUNY_2021_abstract_363.pdf)), and its personal version failed its shuffled-history control. They belong in the engine's documentation.
- **The Ghost Scale as a label makers apply.** Failed twice in simulation; it survives only as a check the reader runs.
- **Claimed provenance moving the reader's internal affect read** (L33, L37). It looks replicated, but the frame words sit inside the averaged window and the measure's numerator is the first two layers, where "person" and "AI" contribute their own embeddings; a constant word-level offset would produce exactly this perfect sign consistency. A cheap rerun (average over passage tokens only, plus placebo frames) decides whether it's real.
- **The affect-ratio interpretability strand.** Strong inside one model family, but its sign flips across families, every test text came from one generator, and the layer findings mostly re-find known probing results.
- **Small-reader studies in constructed worlds** (Stages 7 to 9). Executing a supplied program beats a small model reading the same program; structured theory-of-mind pipelines beat direct prompting mostly by falling back to the prior; committing to an inferred goal predicts worse than not guessing. Some are robust, but the readers are 0.5B to 3B, the worlds are self-built, and a readout defect leaves every margin over the direct reader unvalidated in size. The methodological point (compare theory-of-mind pipelines against a base-rate prior, and separate rows where a pipeline predicted from rows where it fell back) needs a rerun at the scale of the papers it would critique.
- **A located-feature AI-revision detector** gains a little over its matched rival on a source-disjoint replication, but fine-tuned RoBERTa beats it outright.
- **Smaller items:** correction teaching the writer (9 of 61 writers, misses the false-discovery line); executed instructions recoverable from model-written text (re-finds prompt inversion); subliminal learning not replicating at 360M parameters (the probe was too weak to speak to the published scale); the six Ghost V23 discovery nominations the frozen screen judged unconfirmable.

## Corrections the record needs before anyone quotes it

- **The CoAuthor selection index was fixed for Stage 15 only.** The 18 October audit found the logged "which suggestion was picked" index wrong in 2,510 of 12,680 accepted or edited menus and repaired the Stage 15 analyses. Stage 14 wasn't in its list: the adapter studies take their true-choice labels from the raw field (`runners/stage14/records.py`, `adaptive_v2.py`), and the 27B reader's displayed histories take accepted text from it (`runners/stage14_midweek/data.py`, `options[selected]`). I confirmed both in the code; the raw logs aren't in the checkout, so the size of the effect on scores is unmeasured.
- **SmolLM2 is letter-locked on two-option likelihood answers.** In the training, warning and trust-history cards (Stage 4 T03, Stage 5R A04 and A05) it chooses whatever sits under A 97 to 100% of the time and under B never, while passing the four-option position gate. Its "second reader" contribution on those cards is mechanical, and the trust-history null holds for Qwen only.
- **"Parallel analysis finds 160 components in pure noise"** (L15 and Known weakness 3) describes this repo's implementation, not the method. It used the 95th percentile of only three permutations and counted every exceedance; I confirmed that in `runners/run_decomp_scaling.py`. With 30 permutations the same noise gives 15, and with Horn's standard rule, 0. The VOID verdict on the component counts stands; the sentence about the method should go.
- **L453 says its adjusted contrasts use the discovery roster;** they reproduce exactly from the reserved roster, which makes the adjustment post hoc. The Stage 13 final packet repeats the label.
- **Several HARM and BENEFIT labels are driven by malformed replies,** which score as total losses (L441, L443, L445). Valid-only sensitivities would shrink or remove them.
- **"PAN easy split, 0.969, beats the published 0.959"** (L26) compares a validation score with a test score on a topic-confounded split. Not a state-of-the-art claim.
- **The CoAuthor uptake heading** (L352) says three thousand decisions; its metrics file scores 292.
- **The Tier 2 summary tables in FINDINGS** (around line 46225) are stale; one row contradicts a later preregistered pass (L95).
- **One confirmation's row files were overwritten** by a later rerun (Stage 7 K14), so the hash recorded for the "learned maker law" confirmation no longer matches.
- **Two results in the 19 October level set are Sounding Line's, not Ghost's:** the law fitted from three demonstrations (L342; "within 0.01 nats" compares point estimates only) and executing a supplied program (L384, descriptive, with a scoped acceptance after its original final audit failed).
- **Ghost versions 13 to 24 use exact enumeration or learned readers, not pymdp.** Don't describe them as active-inference simulations.

---

## For Thursday

**A closing line that's true as stated:**

> "Over the past year I've logged several hundred studies, on public writing data and in simulation. About nine of the results would stand up in peer review now, and most of them are about where AI falls short at reading people, and how to measure that honestly. I'm pushing on with the engineering. If you'd like to take one of those papers through review with me, or you have a participant panel, I'd love to hear from you."

**If someone asks "which ones?", three that land with a human factors room:**
- Language models forecast how writers treat AI suggestions worse than simple base rates, even with the writer's own history in hand, because they project their own habits.
- How someone handles AI suggestions is a small, stable trait, and it identifies them among 45 writers at seven times chance; typing rhythm does it 98% of the time.
- A shared-task benchmark for authorship analysis leaks about a sixth of its validation data from the previous year's training set.

Don't name the benchmark or the dataset authors on a recorded call before they've heard from you.

## Pre-mortem on the claim

What would have to be true for "publishable" to go wrong on the day:
- **"Where is it published?"** Nothing is reviewed yet. Say so first; "all public, with full replay records" is the honest strength.
- **"Hundreds of tests: isn't this cherry-picking?"** The nine are preregistered, corrected for multiple comparisons, or exact recreations, and most are nulls, which nobody cherry-picks for.
- **"Preregistered where?"** In the repository, timestamped by git, not on an external registry. Say it that way.
- **"Who ran the studies?"** AI agents ran the pipelines to your designs, with every number replayable. Say it before someone asks; venues now require disclosure, and an unaffiliated author with an AI pipeline meets a credibility filter. A co-author with an institution is the fix, which is the ask anyway.
- **Conflation.** "Publishable results" next to a ToMpathy demo invites the inference that the engine reads values. None of the nine shows that. Keep the line between them visible.
- **The flagship negative could narrow.** A frontier model might beat base rates where Qwen 27B didn't. That turns "models can't" into "a strong open model can't", which still publishes; don't say "AI can't" on Thursday.
- **"Active inference."** The simulations that make the theory paper are exact Bayesian enumeration. If the talk says active inference, someone who knows pymdp will ask.

## Dissent

- **Privacy law (a real objection, not a stress test).** Finding 3 is as much a privacy result as a science result. In Ireland, "typing logs from writing assistants are biometric identifiers" frames it for the room better than "identity channel" does, and it should shape how any engine feature built on it is described.
- **Research ethics (real).** CoAuthor's writers consented to a writing study, not to re-identification analysis. Publish aggregate identification rates only, never per-writer profiles, and say so in the paper.
- **Statistics (real, and mostly answered).** With several hundred logged studies, a reviewer will ask about forking paths. The nine rest on preregistration, correction or exact recreation; the papers should also report the full family of attempts in each area, which the record makes easy and few authors can.

## Sources

**Primary records (read today):** [Sounding Line](https://github.com/EmotiveAutomaton/sounding-line) (FINDINGS.md; Stage 14 and 15 results; Gear 3 reports; prereg/); [Ghost Scale Sim](https://github.com/EmotiveAutomaton/ghost-scale-sim) (FINDINGS.md, EVIDENCE.md, docs/audits, docs/versions); [ToMpathy](https://github.com/EmotiveAutomaton/tompathy); [PAN evaluator source](https://github.com/pan-webis-de/pan-code).

**Literature:**
- [Lee, Liang & Yang, 2022, CoAuthor](https://arxiv.org/abs/2201.06796)
- [Park et al., 2024, generative agent simulations](https://arxiv.org/abs/2411.10109v1)
- [Fang et al., 2026, MindCopilot](https://arxiv.org/pdf/2605.23535)
- [Hoff & Bashir, 2015, trust in automation](https://journals.sagepub.com/doi/10.1177/0018720814547570)
- [ICO, biometric data concepts](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/guidance-on-biometric-data/key-data-protection-concepts)
- [Kashefi et al., 2022, ArgRewrite V.2](https://arxiv.org/pdf/2206.01677)
- [Liu & Litman, 2025, revision intention prediction](https://arxiv.org/pdf/2510.00268)
- [PAN 2024 style-change overview](https://ceur-ws.org/Vol-3740/paper-222.pdf)
- [PAN 2025 task page](https://pan.webis.de/clef25/pan25-web/style-change-detection.html)
- [CLEF 2026 call for papers](https://clef2026.clef-initiative.eu/calls/papers/)
- [ECIR 2026 reproducibility call](https://ecir2026.dryfta.com/calls/call-for-reproducibility-papers)
- [Wang et al., 2025, ScholaWrite](https://arxiv.org/html/2502.02904v4)
- [Baker, Saxe & Tenenbaum, 2009](https://doi.org/10.1016/j.cognition.2009.07.005)
- [ReScience C](https://resciencec.theoj.org/about)
- [Armstrong & Mindermann, 2018](https://proceedings.neurips.cc/paper_files/paper/2018/hash/d89a66c7c80a29b1bdbab0f2a1a94af8-Abstract.html)
- Cushman & Morris, 2015, *Habitual control of goal selection in humans*, PNAS (the DOI page was rate-limited today, so unlinked)
- [Bhat et al., 2026, Reactive Writers](https://arxiv.org/pdf/2603.10374)
- [Modirrousta-Galian & Higham, 2023, inoculation games shift response bias](https://eprints.soton.ac.uk/475360)
- [Hermon et al., 2026, security and fidelity in prompt-injection defence](https://icml.cc/virtual/2026/poster/60901)
- [Li et al., 2026, defences learn surface heuristics](https://arxiv.org/pdf/2601.07185)
- [Chen, Levy & Eisape, 2021, typing time and context](https://www.cuny2021.io/wp-content/uploads/2021/02/CUNY_2021_abstract_363.pdf)
- [Sloman et al., 2022, adaptive design robustness](https://arxiv.org/pdf/2205.13698)
