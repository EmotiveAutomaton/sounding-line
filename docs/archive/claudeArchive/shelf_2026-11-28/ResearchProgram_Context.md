# Research Program Context — Ghost Scale / Sounding Line

**Snapshot: 2026-08-06.** Written from a full read of both repositories at their current heads.

**What this file is for.** The other two files in this project (`EmigrationContext_for_AcademicProject.md`, `OutreachCampaign_Maintenance.md`) are April snapshots of a *dissemination* campaign. The project is no longer primarily that. It is now an active empirical research program with two repositories, a queue, a results ledger, and a corpus acquisition problem. This file is the bridge: what chat-side Claude needs so it doesn't contradict the repo record, doesn't re-derive settled things, and can actually help with acquisition, literature, and drafting.

**It is not a duplicate of the repos.** They carry their own source of truth:

| | |
|---|---|
| `sounding-line/FINDINGS.md` | **the record.** Curator's file. Where it disagrees with anything, it wins |
| `sounding-line/docs/STATE.md` | agent orientation, what's running, working agreements |
| `sounding-line/docs/theory/README.md` | theory index, one line per finding, with status flags |
| `sounding-line/CLAUDE.md` | standing rules for the coding agent |
| `ghost-scale-sim/FINDINGS.md` | every simulation experiment, E-numbered |

Anything below that conflicts with those files is stale. Check before quoting a number.

---

## 1 · What changed since April

The Zenodo/arXiv outreach campaign was the whole project in April. It isn't now. Three things happened:

1. **The simulation kept going** and produced a body of ground-truth results (E1–E57, plus S/T/R series) that constrain what the real-text work can claim.
2. **Sounding Line was spun out** as the instrument that asks whether the simulated mechanisms are measurable on actual artifacts. 92 commits, four gates, 28 tests, a locked spec.
3. **The long-run goal acquired a fourth step and a mechanism**, on 2026-08-05:

```
detect depth  ->  give AI empathy  ->  extract values  ->  optimally defined behaviour
```

These are one inversion read out at four levels, not four projects. The fourth was aspirational until active inference supplied the link.

---

## 2 · The two repositories, and how they relate

### `ghost-scale-sim` — the mechanism environment
Simulation of a reader who can no longer tell whether there's a mind behind what they're reading. pymdp, POMDP creators, exact inference, pre-registration cards, bootstrap intervals, verdict files, four audit passes. **This is where questions about mechanism go**, because it has ground truth. In two batches it killed two of Sounding Line's measures, retracted two of its own results, and talked the other repo out of an unnecessary rebuild.

### `sounding-line` — the instrument on real text
"An instrument for reading intent out of real artifacts." Measures **depth: how many of a maker's decisions are recoverable from what they made.** Explicitly not an AI detector — it never claims authorship, so being wrong is a disagreement rather than an accusation.

**Gate status:** Gate 0 (literature) passed. Gate 1 (family exists, artifact readable) passed. Gate 2 **failed** on purpose-based measures, diagnosed and rebuilt. Gate 3 (the claim gate) is voided rather than failed — see §4.

### The traffic between them
`sounding-line/docs/sim/FOR_GHOST_SCALE_SIM*.md` and `FROM_GHOST_SCALE_SIM*.md`. Questions go one way, ground truth comes back. Three batches so far. **This channel is the most productive thing in the program** and nothing it found was findable on real text.

### Environments
- Sounding Line: venv at `.venv` (Windows), local `qwen3.5:9b` via Ollama on loopback, 12GB card. **No `torch`, `transformers`, `sklearn`, or `nltk`.**
- Ghost Scale Sim: its own venv, **pymdp working**, plus pandas/matplotlib/seaborn/scipy.
- Neither has the interpretability stack. Option B (activation readout) is blocked on installing it — an afternoon, not a project.

---

## 3 · The theory as it now stands

This has moved substantially past the paper in project files. Where they differ, the repo is current.

**Non-invertibility, not absence.** The wall in front of generated content is not an absent maker. Machine content is not goal-*empty*, it is goal-**foreign**: many maker-states mapping to one surface, where the surface is perfectly familiar and the state behind it can't be recovered. *Legible and empty.* This replaces the "partition function collapse → R = 0" framing as the primary account. It's also what readers report unprompted: "well-written, but it lacked a soul."

**Why the obvious build fails.** Point a model at a page and ask why it was made and it will always produce a coherent answer, for anything, including sludge. Free-form intent attribution is confident fabrication with good grammar. What makes a human maker recoverable is that **the human solution space is bounded** — architecture, embodiment, metabolic cost. So the probe imposes a bounded, human-shaped hypothesis family and measures fit inside it. **The boundedness is the mechanism, not a limitation.**

**Depth is a relation, not an attribute.** Depth is a property of the writer *with respect to the domain*. It doesn't vary within an artifact unless the domain does. Sharpest definition the project has, and it comes from the human readings.

**Surface and depth are two decision densities**, split by target. Surface = decisions aimed at the reader's attention (honeypot density). Depth = decisions aimed at the content. Prediction: **depth is stationary within an artifact, surface is not**, because surface performance is consciously held and therefore degrades. Simulation S-6 supports it — practised surface decays 6.5× faster than depth, and synthetic surface is flat.

**Flattened intent (C-22).** Corporate work isn't low-intent. It's dense intent with a **single terminal value** — immediately reconstructable, one level. Three categories, not two: individual human (layered, multi-level recoverable), corporate (dense, one level), machine (non-invertible). The project had been running a two-category design.

**The triangle, and its correction.** Empathy as three coupled variational inference problems — proximal goal, process, values/drives — each bootstrapping the others. Sim T-1 partly overturned it: three of six edges are exactly zero, goal is a sink already at ceiling, process is the source, edges are **additive not superadditive**, and **the values vertex does not exist** in the model (H(values | goal) = 0). Both directional predictions held. `THE_TRIANGLE.md` has not been rewritten — do not read it as current on structure.

**Values are a weighting over trajectories; a goal is one component temporarily amplified by attention.** This closes the founding loop: the reward function *is* the value set. And it explains a pile of failures — **values need many artifacts per maker, a goal needs one.** The simulation didn't discover values are empty; it discovered a single-artifact model can't represent a quantity only defined across artifacts.

**Affect: two layers, and it's the field's reconciliation position rather than a design choice.** Leaked (involuntary, Panksepp primary process, core affect) vs emblematic (chosen, Barrett tertiary, constructed emotion). **Function words are the leaked layer** — non-conscious, topic-independent, ~60% of words used, hard to fake, tracking *state* not just identity. Content-word choice is emblematic. Consequence: asking an LLM for an affect label returns an emblematic judgement by construction, and that is not fixable by rewording.

**Against impossibility.** Armstrong & Mindermann prove a policy can't be uniquely decomposed into planner and reward. The counter attacks the premise, not the proof: the theorems assume *unconstrained* inference. The three conditions single-episode goal inference requires — bounded hypothesis space, known transition model, rationality principle — are already in this framework under other names: **convergent midbrains, expertise, MaxEnt.** And the two unknowns the proofs call fatal are the same quantity here, the technique layer, which the project already claims is recoverable. The honest form: the theorems hold; what's contested is whether their conditions describe a human reading a human artifact. **That's empirical, not mathematical.**

**The alignment claim (2026-08-05, the largest thing here).** Not "learn W then maximise it" — that's what the impossibility results bite. Not corrigibility either — that's a constraint on top of an objective. **The terminal value is neither the seeking nor the thing sought. It is the balanced sum of both, under surprise minimisation.** Expected free energy already decomposes into exactly two terms: epistemic value (the empathy/extraction half) and pragmatic value (the acting half). Neither alone is an alignment proposal. Together they're a single objective with a built-in governor — **the imprecision in the value estimate is a term in the objective, not a defect the system tolerates.** Where the estimate is poor the system asks; as it sharpens the system acts.

Falls out of the same structure: **the anti-capture argument.** A system whose objective includes reducing uncertainty about human values has an appetite for evidence no subgroup can satisfy. Narrowing the target population makes residual uncertainty *larger*, which under this objective is *more* costly. Value breadth is an instrumental requirement, not an ethical add-on.

Named failure modes, logged before search: instrumental intrusion (incentive to experiment on people), **the manipulation shortcut** (making humans simpler and more predictable reduces uncertainty — the one to take most seriously, and it's the same structure as the project's own recurring error), aggregation across a non-unitary "humanity," and possible non-action-guidance.

**Status: unsearched, deliberately.** Recorded in his words, dated, before checking assistance games / CIRL / active preference elicitation, so the record shows independent arrival and from which direction.

---

## 4 · What the evidence has killed

Do not cite these as live. Ten measures ruled out, four tests void, three positives.

| | why |
|---|---|
| **Decision density counted from an artifact** | it was word count, then vocabulary diversity |
| **`purpose_breadth` / motivational variety** | it's a **difficulty meter**, confirmed twice (T-2, T-9). Excess breadth at matched difficulty: −0.013 to −0.025 |
| **Method unlock** | fails its own control. Machine-generated scored **1.111**, competent commercial work **0.917**. A measure that moves where there's nothing to measure is reading something else |
| **Gate 3 itself (the project's primary)** | **VOID, not failed.** Within-artifact variation was 9× the between-half difference; and 76 features separate the halves, so separating them was never evidence of anything |
| **Function-word vectors separating maker states** | the channel carries identity, not state. Genuine negative |
| **Causal connectives as intent** | inverted on humans — machines use nearly twice as many. Measures explicitness |
| **Reader displacement from resting state** | −0.005. Clean measure, real null |
| **Three feature-sweep survivors** (conditionals, contractions, coordination) | died to semantic induction. The prompt *causes* the feature without *containing* it |

**Two methodological corrections with tails behind them:**
- **The shuffle test is invalid for model-internal measures.** Exact for text statistics; a permuted text is out-of-distribution and shifted both arms upward ~14%. The curator caught this on instinct.
- **Length has been a *suppressor*, not a confound, at least once.** Every measure killed on "correlates with length" was killed without checking the sign. Re-audit is queued and is the most likely place a real result is buried.

**And a control that matters more than the gates:** artifacts with no maker at all scored *higher* on method unlock than competent commercial work. That result is why the successor design exists and why it was written before Gate 3's numbers were seen.

---

## 5 · What survives

**Three positives:**
- Function words separate *different works by the same author* at **2× chance**, every one of ten authors above chance. The channel has spare capacity beyond identity.
- A reading model contains **affect directions at 4× chance**, while word-counting scores exactly chance. Accuracy concentrated at two depths with a dead zone between — bimodal, which is the structure the layer-ratio prediction needs.
- Author identification at **7.6× chance**, now a standing gate that validates the pipeline before any real number is computed.

**One replicated open result — the project's best:** the **low-order to high-order affective activation ratio** falls as specified intent rises. Held-out ladder of 100 artifacts, −0.247 (p = 0.013), **−0.405 length-controlled (p < 0.0001)**. Survives induction, word-order granularity, noise ceiling. Lives at or below the sentence and needs local word order — the only effect here that has ever required order. **Not POSITIVE for a non-statistical reason: every rung is machine-written by the same model.**

**The pattern across everything:** every measure that reads the *artifact* has died to length, register, or vocabulary. **Both survivors are read out of the *reader*.**

**And the most load-bearing evidence is a person reading aloud.** Fifteen artifacts, sixteen readings, one reader. Three things keep mattering: the **variation of the veneer** is the primary detector (surface *change*, not surface level — the performance is what costs something, so the performance is what slips); **depth is a relation**; **reading enters at an anomaly**, then runs purpose→method *and* method→purpose. Those readings have outperformed every measure built.

---

## 6 · The corpus problem — this is the actual job now

**The binding constraint is no longer a measure. It is that there has never been a controlled comparison on human text.** Everything that works, works when register/topic/format are fixed *by construction*, and no such corpus of *human* artifacts with varying maker state exists in hand.

The AI-detection corpora (RAID, HC3, M4GT) mostly don't help — they're built for the human-vs-machine problem the field already solves at F1 ≈ 0.99. Downloading them to redo that is the wheel-reinvention `CLAUDE.md` forbids.

**Ranked acquisition targets, from `TODO.md`:**

| | what | why it fits | catch |
|---|---|---|---|
| **1. ArgRewrite v2** | 86 students, one prompt, three drafts each, revisions hand-labelled Surface vs Content, CC-BY-4.0 | same author, same prompt, same topic — **only intent state differs.** Already used: L5 found revision raises lexical sophistication at matched length. **The Surface/Content split is the next test and is why this corpus is worth more than its size** | n small |
| **2. PAN Style Change Detection** (all years, esp. topic-controlled HARD split) | the topic-controlled human corpus L3 needs, free, seven years of baselines. **The bar is F1 ≈ 0.86** | needed for F7 | shared-task formats |
| **3. RAID** | external validity — is the layer ratio a Qwen artifact? | cheapest way to find out if the one replicated effect generalises at all | not an intent corpus |
| **4. Wikipedia quality classes** | ~29,794 articles across FA/GA/B/C/Start/Stub, **a human ladder** with register held by convention | closest public thing to the synthetic ladder | **severe length confound**, worse than the ladder's +0.403. Needs hard length matching |
| **5. The dwell corpus** | *specified, not sourced.* **One maker, one venue, two structural forms** — incident postmortem vs the same engineer's weekly notes | T-3: dwell moves posterior concentration **2× what length does.** First corpus request with a reason attached | a sourcing decision, an afternoon of fetching |
| **6. Declared-value corpora** | many makers deliberately aligned to one declared value set, with **degree of adherence as a graded variable** | the only route to values ground truth anyone has proposed. Analyse the *followers*, not the founding text — a founding text defines the value set it's written under, which is circular | must hold topic constant by construction or it recovers topic |
| **7. Per-maker archives** | 10–20 posts per Half-A maker | turns every deviation into a within-maker deviation, which is what the leakage measure needs to mean anything | a fetch job, not research |

**Fetch discipline — read this before touching the network.** `fetch/` is a **security boundary, not a download script**. It imports nothing from `soundingline` and a test fails on it if it ever does. Fetch reaches the network and writes a content-addressed store; analysis reads only from that store and has no network. Never re-hosts (text is gitignored, manifests carry hashes/URLs/lengths and are the only thing committed). Never re-fetches during an experiment. Honours robots.txt and rate limits, **including for content the project finds contemptible** — the provenance of the method is part of the argument. Follows no redirect off its allowlist.

**What I should do here:** source and stage these, check licences, write manifest-compatible fetchers, and check the literature *before* proposing a measure. Not run the gates — that's the coding agent's job in-repo.

---

## 7 · Where the paper sits relative to all this

Worth being blunt, because the two are drifting and it's visible.

The paper in project files is the **origin document**. The repos say so explicitly — Sounding Line's README calls the essay "underlying theory," and the sim's README applies the Ghost Scale to its own prose. But several of the paper's load-bearing pieces have moved:

- **"R inferred = 0" / partition function collapse** is superseded by **non-invertibility**. Goal-foreign, not goal-empty. Better account, and it's the one two independent audits singled out as genuinely the theory's.
- **The Ghost Scale's own mechanism has failed to appear twice in the simulation.** E54 (a *read this differently* label) failed — applied to half a stream, no label beat no label. E39 found a hypothesis about the maker can't grant permission to stop, because it's redundant with what the reader already knows about origin. The sim's note: "second time this project has gone looking for the Ghost Scale's mechanism and not found one."
- **E55 is the constructive replacement** and it's a different object: a **reader-side gate on absorption**, not a classifier or a cultural convention. Cuts damage 23%, restores reading of genuine work 0.84 → 1.00, costs nothing on clean data, never reads the label, reproduces in 83% of random models. Against the same threat a surface-quality filter leaves a learner exactly as damaged as no filter. **And it needs no social adoption, which was the entire practical objection to the Ghost Scale.**
- **Zahavian signalling**: the field has largely abandoned the handicap principle. The framework's security argument reaches the same place by a different route, but the citation as written is a liability.

None of this means the paper is wrong. It means **the paper is April and the evidence is August**, and any resubmission, MSCA proposal, or cover letter should be written from the repo state rather than the PDF. The honest and stronger framing is that the theory made predictions, several were tested against ground truth, and some died — which is exactly the credibility the desk rejections were withholding.

---

## 8 · Working agreements

**From the repo (`CLAUDE.md`), and they apply here too:**

- **Disagree when you think he's wrong, and say it first.** Agreeableness that costs him accuracy is the failure mode, not rudeness. Concede the wrong half, keep the right half. When a disagreement is resolvable by running something, run it.
- **Do not shrink the claim.** When the literature says something is impossible, find the constraint the proof dropped. Never quietly narrow to fit someone else's theorem. When many literatures each hold a fragment and each misreads it, that's evidence of a missing unifying piece.
- **Never replace his terminology without telling him first.** Record the field's term as a synonym with a citation; keep his as the working word. *"If you replace what I said outright with these citations, you replace my mapping in your own head. This is one of the mechanisms through which AI sands down the process."*
- **Recontextualise with the theory before AND after external research**, or the literature's volume overwrites the framework's dictated fragments. This has already happened once.
- **Fetch the source, don't stop at the search summary.** Search adversarially ("criticism of", "failure to replicate", "abandoned"). Search the symptom, not the subject. Say which level a claim came from — "the abstract says" and "the paper shows" are different claims.
- **Check the literature before proposing a test.** Either it exists and has been attacked properly (take the ceiling, move on) or it doesn't (worth knowing explicitly — true for the intent-vs-machine distinction, the leaked/emblematic split, and the layer ratio).
- **Report in this order, every time:** what we were testing → what we did → what we found (every statistic named in words) → what it means. **No variable names in prose.** Define a statistic in the sentence that first uses it.
- **Near-significance means more power, not a verdict.** Held-out replication with hyperparameters frozen, never extend the original set.

**From his stated preferences:** contractions mandatory, no em-dashes, no AI-isms, dense over hedged, pessimism reflected honestly. Close correspondence *Cheers, Abraham Haskins, PhD*.

---

## 9 · Open and blocking

| | |
|---|---|
| **the corpus** | the binding constraint. Named, ranked, mostly a download away |
| **C-20 — a second reader** | one reader can't bound their own cap. Outstanding since day one. An hour of someone else's time |
| **C-14 → the dwell corpus** | oldest debt; the dwell spec is a better-specified version of the same need and should probably replace it |
| **the values vertex** | H(values \| goal) = 0 in the current model. It has to be **built** before the question can be asked |
| **rung −1** | does any measure *peak* on word salad? 25 minutes, unbuilt, and it's first |
| **A-1** | can a model without interoception predict what affect a human attributes? Needs curator labels |
| **rate interest** | ~20 min of his time, over artifacts already read. His own E3 makes reader-reported interest a direct instrument for the quantity nothing else can measure |

---

## 10 · Dissent — risks worth naming

**1 · The corpus has been the bottleneck for months and it keeps not getting fixed, because it's "sourcing, not compute."** Every artifact-reading measure has died; both survivors are reader-side; the fix is three downloads and an afternoon. This is the single highest-leverage item and it has the lowest activation energy, which is exactly the profile of a task that gets perpetually deferred behind more interesting work. **Nothing in §5 becomes a claim without it.**

**2 · Expansion versus the MSCA deadline (Sept 9).** "Do not shrink" is right as an epistemic stance and dangerous as a scheduling one. Five weeks. The alignment claim, the values corpus, the interpretability stack, and the benchmark races are each a real programme. A fellowship proposal needs *one* legible arc, and the current record's honest headline — *ten measures killed, three survive, all reader-side* — is a better proposal than any of the unbuilt ones.

**3 · The anti-capture argument has a soft joint.** "Capture fails because the captured system stays maximally uncertain and an uncertain optimiser kills its capturers" assumes the objective survives capture. Capture is precisely the act of editing the objective — a group that installs its values also removes the term that makes narrowing costly. The argument shows *a correctly specified system resists narrowing*, which is a different and weaker claim than *narrowing can't happen*. It's still interesting; it just needs restating as a property of the specification rather than a defence of it.

**4 · The theory folder is accruing known-stale files.** `THE_TRIANGLE.md` carries a structure the simulation overturned and its own README says so. That's honest bookkeeping and it works while one agent holds the whole thing in context. It stops working the moment a collaborator, reviewer, or co-author reads the folder — the status flags are in the index, not in the files.

**5 · One reader is a real ceiling, not a caveat.** The most load-bearing evidence in the project has n = 1, and E10 says reader skill caps extraction, so agreement between the curator and the probe is not evidence that either is right. Melissa, Gary, or Jacob Everist reading three sanitised artifacts against the same questions would close it for an hour of someone's time.

---

*Refresh after: any corpus lands; any gate verdict; the interpretability stack getting installed; a decision on how the paper is presented relative to the repo record.*
