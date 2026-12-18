# Theory: the hypothesis store

Every claim this project makes, with what we checked and what came back. **`FINDINGS.md` was the
claims index and is now the method archive.** It holds how each test was run, looked up when a row
here needs its detail.

**Complete the initial read of this whole folder, newest first, before research or scientific
interpretation.** Under the curator-approved continuity rule in `../../AGENTS.md` (2026-09-06),
this read may span context windows. Record source hashes and the last fully read portion;
after compaction resume the first unread portion and re-read changed sources. Reload this
index and the current operating records after compaction. Before research, literature
comparison or theory edits, re-read the relevant sections, afterwords, correction history
and this README. Hashes, summaries and truncated output do not establish that text was read.

---

## Format: every section, every file

    TOP OF FILE   a blockquote stating the theory in his words, then two or three lines of what
                  it claims. A visitor should get the shape from the first screen
    EACH SECTION  1. the date it was said
                  2. HIS WORDS, as a blockquote
                  3. WHAT IT SAYS -- mine, short
                  4. HYPOTHESES, with status and evidence

**Sections run in decreasing load-bearing order.** The core claim first, then whatever explains the
theory most naturally. Not the order things were written in.

**Tests go in `TODO.md`, not here.** This folder holds *results*. The exception is a test that cannot
be run yet, which stays as an OPEN row with the blocker named.

**Blockquotes are the curator's words only.** Not superseded claims, not literature, not emphasis.
Superseded material takes a bold **Superseded** prefix and stays in the section it belongs to.
**Corrections are folded in, never appended.** Two rulings from the 2026-08-10 quote pass: the
curator may supply direct edits to his own quote blocks without restating them, and when he
directs outright removal of a quote, remove it; the git history is the record then.

**Spoken-source quotations (curator instruction, 2026-09-07).** Retain small excerpts
only when they contribute to the theory. Repair clear transcription errors to recover
the words the curator probably spoke; preserve his uncertainty, repetitions, unusual
phrasing, and tiredness rather than polishing his thought. Never turn a stronger analyst
reconstruction into a curator quotation. Mark substantive lexical repairs individually
and retain their source wording in the handoff. If the intended words remain uncertain,
use an explicitly labelled analyst paraphrase outside the quote block or leave the
passage out. Separate noncontiguous excerpts or mark an omission. Record the source
walkthrough and distinguish its date from the date the quotation is filed. Identify
retired or changed older quotes in the curator-facing errata.

**Status:** SUPPORTED · REJECTED · VOID (*could not answer its own question, which is not a negative
result*) · OPEN · CONTESTED (*the literature says the opposite; that difference is the contribution*) ·
INSTRUMENT DEAD (*our measure died, not the idea*).

**Source and scope must both be stated:**

    (test)  a measurement made in this project
    (sim)   a result from the parent simulation
    (lit)   published work; READ for the inspected source, SNIPPET otherwise

A result-bearing row also identifies its substrate: human artifact or process record,
model-generated text, or a constructed world. State whether the readout is a human,
a model, or an exact program wherever that changes the claim. A `(test)` tag does not
turn a constructed-world result into human evidence. Simulation can validate a method
under its assumptions; correspondence to a human mechanism is a separate question.
Evidence strength depends on the target, construction, controls, and replication rather
than on the source tag alone. Apply this clarification to changed rows now; retain
existing identifiers and provenance while bringing other rows into compliance during
their next substantive maintenance.

**A hypothesis with a history gets one indented timeline line.** Contradiction without a timeline is
not acceptable.

**A disconfirmed thing gets one line and no elaboration.** State what was checked and what came back,
and stop. **Nobody is going to ask a follow-up about a dead idea**, so auxiliary detail about it is
pure cost that buries the live claims around it. The reasoning that produced a *useful* measurement is
worth keeping even when its conclusion was wrong; the reasoning behind a claim that simply failed is
not.

**Under every hypothesis table, a short paragraph saying what those results add up to.** Not how many
were run. **A first pass at combining them into a claim**, weighing the relative strength of the
evidence, what follows logically, and what cannot all be true at once, so the section has a
conclusion and not just a ledger.

**Whenever a table changes in any way, the paragraph under it is revisited in the same edit.** A new
row can change what the set implies even when it changes nothing else. **A stale conclusion under a
fresh table is worse than no conclusion**, because it reads as current.

**The paragraph is read BEFORE the table, not after.** A reader lands on the conclusion first and
climbs up only if they want the detail, so it must stand alone. Plain words, the current state as
one interpretation, **no dated update-narrative** ("extended 08-09…" is a changelog, not a
conclusion; the folded-in rule applies to these paragraphs hardest of all), and identifiers only in
parentheses after the plain-language claim they tag, never as the subject of a sentence.

**Every paragraph ends with a fixed-vocabulary confidence line**, so validity is read at a glance
instead of re-derived per claim:

    Confidence: untested, logic only.
    Confidence: one bad test away.           a single run or family, or controls still outstanding
    Confidence: replicated and controlled.   multiple corpora or families, survived the audit;
                                             reversing it needs a NEW kind of fault, not a subtle one
    Confidence: instrument-dead.             the measure failed, so this says nothing either way

A mixed table joins two of these with a semicolon, each tied in plain words to the half it rates.

**Identifiers are stable. Never reused, never renumbered.**

**A result-bearing row cites its FINDINGS entry inline** — `(test, L53)` — so the row-to-entry
mapping stays greppable in both directions.

**The mechanical half of this spec is enforced in code.** `tools/theory_lint.py` runs after
every edit to this folder (a PostToolUse hook) and flags a missing afterword, a wrong Confidence
vocabulary, or a dash in prose for same-turn correction. The judgment-shaped rules above are not
mechanically checkable and still bind by being read — re-read this block before each batch of
edits here.

## Files

| | |
|---|---|
| **[THE_TRIPLE_INFERENCE.md](THE_TRIPLE_INFERENCE.md)** | **What is inferred?** The inference targets, their dependencies, value identifiability, and convergence. The core claim; everything else is downstream |
| **[THREE_COGNITIVE_LAYERS.md](THREE_COGNITIVE_LAYERS.md)** | **What human/model architecture might support the inference?** Carries the missing-middle prediction and the build gates |
| **[DECISION_TRACES.md](DECISION_TRACES.md)** | **What observable traces do the maker's decisions leave, and how are they measured?** Target × control × terminal topology. *(Renamed from `POLISH_AND_DEPTH.md` 2026-08-09)* |
| **[READER_HEURISTICS.md](READER_HEURISTICS.md)** | **How does a bounded reader find, combine, and calibrate those traces?** Priors, entry cues, traversal, updating, stopping, calibration, held as candidate feature-extracting amplifiers. *(Renamed from `HUMAN_HEURISTICS.md` 2026-08-09)* |
| **[ALIGNMENT.md](ALIGNMENT.md)** | **What objective should govern a system after it can read them?** The balanced sum of seeking and acting, the one claim that does not depend on the rest |
| **[essays/](essays/)** | the two personal essays, kept as the rawest form of the intent |

## Approved wording and source history

The [November 19 delta](../design/archive/SOUNDING_LINE_THEORY_ERRATA_2026-11-19.md)
and [application receipt](../design/archive/THEORY_ERRATA_20261119_APPLIED.json)
file Rounds 25 to 30 after both November 15 errata. All 23 supplied anchors match
once; G305 to G318 remain OPEN, with confirmed names separated from unresolved
statements and analyst proposals. That delta used Competence, Meaning,
Belonging, Respect, Compassion and the body. Earlier names, every existing
hypothesis row and quotation, and subsequent result sentences are preserved.
Both affected afterwords have been revisited. The supplied Markdown and edit
manifest agree exactly and remain byte-preserved beside the receipt.
The eight new quotation excerpts and literature read levels are attributed to
the supplied theory-thread record; the full six original messages were not
supplied for independent comparison. No new literature review or empirical
confirmation is claimed there.

On November 20 the curator confirmed SADNESS as the name of the channel
previously called PANIC/GRIEF. The current needs are Competence, Meaning,
Belonging, Respect and the body. Compassion is included in Belonging.
Need code N5 and its tag remain available. Need-level exports show the two
components separately as well as their merged value. Claim N5 is a separate
identifier. RAGE's target is a schema, and the curator allows individual
variation in the channels. These rulings set the theory wording for new
work. The twin study stays parked. [Round 32 handoff](../design/stage-15/week6/THEORY_HANDOFF_R32.md).



The November 15 version-2 errata and its version-3 delta are applied in that order.
Their [version-2 source](../design/archive/SOUNDING_LINE_THEORY_ERRATA_2026-11-15_v2.md)
and [receipt](../design/archive/THEORY_ERRATA_20261115_APPLIED.json), followed by the
[version-3 source](../design/archive/SOUNDING_LINE_THEORY_ERRATA_2026-11-15_v3.md)
and [receipt](../design/archive/THEORY_ERRATA_20261115_V3_APPLIED.json), preserve all
41 exact unique-anchor edits, before/after hashes and the existing quotations and
hypothesis rows. G266–G304 and the nine new reader rows retain their supplied OPEN
standing. The current names are Toolbox and Capital; earlier names and rulings
remain with their correction timelines. The three affected afterwords are updated.
The supplied November 15 excerpts could not be checked against full transcripts;
all quotation notes and literature read levels belong to the supplied analyst
review. This filing claims no new literature review or empirical confirmation.


The November 7 curator errata is applied across the three named theory files.
The [supplied source](../design/archive/SOUNDING_LINE_THEORY_ERRATA_2026-11-07.md)
and [twelve-edit receipt](../design/archive/THEORY_ERRATA_20261107_APPLIED.json)
preserve exact anchors, source and before/after hashes, quotations and transcription
notes. G252–G265 and the three new closing/shared-inference rows remain OPEN.
The edits refine graded channels, uncertainty and stress, set-point inference,
identity, multiple motives, revision, laughter and recursive refinement. Existing
results and hypothesis rows remain intact. Literature read levels belong to the
supplied analyst review and are retained exactly; this filing does not claim a
new literature review or independent comparison with the original audio transcript.


The November 6 curator errata is applied across four theory files and this README. Its
[original text, quotations and repair ledger](../design/archive/SOUNDING_LINE_THEORY_ERRATA_2026-11-06.md)
and [application receipt](../design/archive/THEORY_ERRATA_20261106_APPLIED.json) preserve the exact
source, anchor checks, stable identifiers and before/after hashes. It files three sources in the
curator's own words, lightly cleaned: his 1 November walkthrough of the analyst's 30 October
questions, his turns of 3 and 4 November in the project's separate theory discussion thread, and his
6 November message answering the analyst's readiness questions and evidence. The channels are held
as pre-solved functions run forward and backward at graded strength, with triggers as slopes
measured against the balance of needs (G235 to G240); set points, power, status and respect, what
each channel is for and whom it serves, and DISGUST on trial follow (G241 to G247), with the theory
thread's trial channel table as the analyst's draft, made at his request and not confirmed by him.
The ladder ends in identity, which nothing trades for while it answers first, and values and
channels are read from costly action and from output (G248 to G251). The reader's own autopilot and
slotting, the closing of the model and AI read as opaque authority are reader heuristics
(HH-OWN-AUTOPILOT, HH-SLOTTING, HH-CLOSE-MODEL, HH-OPAQUE-AUTHORITY), and flow, planning stops,
global revision and the hand on the mouse are decision traces (D-FLOW-ENACTS, D-PLAN-STOPS,
D-GLOBAL-REVISION, D-HAND-SWITCH). Research standing sits beside his words as the analyst's, never
inside his quotations. Every position filed is OPEN. Ghost V26 results are not imported by this
errata and await curator uptake.

The supplied literature reading labels belong to the packet's analyst review, not a new
full-text review by the filing operator. The original transcript and companion edit JSON
were not supplied locally; quotation wording and repair provenance are preserved from the
packet, without claiming an independent transcript comparison. The application receipt
records the two afterword merges that preserve subsequent results, the corresponding
measurement cross-references, and the qualification of the analyst's utility statement.


The October 21 positions and October 25 morning and walk positions are filed from
the [Week 3 packet](../design/stage-15/week3/PACKET.md), Appendices A, B and C.
The supplied appendices are condensed accounts, so this filing uses attributed
paraphrases and adds no invented verbatim quotations. The reusable-piece process,
channel-specific functions, learned ends, current trust, selective uptake,
repetition and group resistance remain proposals with their stated uncertainties.
Existing quotations, corrections and measured-result scopes are retained. The
current account keeps persistence tentative, the meaning of PANIC/GRIEF open,
and shared fundamental ends an assumption the curator himself questions.
No new literature verification or empirical confirmation is claimed by this filing.

The [application receipt](../design/stage-15/week3/THEORY_FILING_APPLIED_20261025.json) maps all 34 supplied positions to the exact edits and records the new open identifiers G226–G234.


The October 18 twelve-position walkthrough is applied in the existing sections of
the three affected theory files. Its [supplied filing](../design/archive/SOUNDING_LINE_THEORY_FILING_2026-10-18.md)
and [application receipt](../design/archive/THEORY_FILING_20261018_APPLIED.json)
preserve quotation repairs, identifiers G203–G225 and source limitations. The
filing distinguishes communal fluency, acceptance lean, production stability,
shared expertise, habit and flow, model letdowns, separate choices, overlaying
corrections, fear/expertise aliases, play, sacrifice and the person entry.
Ghost N4d/N9/N8 are now imported with their constructed-world and discovery
limits; they do not establish human mechanisms. Completed local canonical
comparisons and control failures are integrated. Most linked full texts were
inaccessible or uninspected, so their vocabulary remains an attributed analyst
summary; READ marks inspected abstracts only. No exhaustive novelty search is
claimed. Earlier sources below retain their own dates and reading status.


The October 17 curator errata is applied across four theory files and this README. Its
[original text, quotations and repair ledger](../design/archive/SOUNDING_LINE_THEORY_ERRATA_2026-10-17.md)
and [application receipt](../design/archive/THEORY_ERRATA_20261017_APPLIED.json) preserve the exact
source, anchor checks, stable identifiers and before/after hashes. It files the curator's three
walkthroughs of that day. The triple inference is held as one joint inference with three entries,
function, person and process (G198); a value is a decision the maker still endorses (G199);
deliberate processing builds automatic routines, and one-shot aversive experience acts as broad
expertise (G200, G201); language models may lack the corrector, on his hedged reading (G202); goals
emerge, overlay and are topped by the last pass; attention allocates trust; aesthetics is one scale
of resolution speed on the curator's account; and pervasiveness locates a choice in its maker, with
automaticity a separate check. The curator asked that the files use the research literature's own
terms and teach them in place. His quotations keep System 1 and System 2, and the prose uses Type 1
and Type 2 processing, the current terms. Every position filed is OPEN. Ghost V23 results, N4b and
N4c included, are not imported by this errata and await curator uptake.

The October 16 curator errata is applied across the five theory files. Its
[original text, quotations and repair ledger](../design/archive/SOUNDING_LINE_THEORY_ERRATA_2026-10-16.md)
and [46-edit application receipt](../design/archive/THEORY_ERRATA_20261016_APPLIED.json)
preserve the exact source, anchor checks, stable identifiers and before/after
hashes. The vocabulary now separates needs (set points), deviations, inherited
drives and learned values. Learned ends, reader convergence, attention sources,
decision-level authorship and the aesthetic distinctions retain their stated
curator/analyst attribution and open empirical status. The newer saved-forecast
result in the reader dashboard is retained. Supplied literature reading labels
remain attributed handoff evidence, not a new review by the filing operator.
Ghost V22 and N4b outcomes are not imported by this errata. The source preserves
the superseded quote and its reading rule; G188 is withdrawn in favor of G191.

The October 14 curator errata is applied across the five theory files. Its
[original text and quotation-repair ledger](../design/archive/SOUNDING_LINE_THEORY_ERRATA_2026-10-14.md)
and [application receipt](../design/archive/THEORY_ERRATA_20261014_APPLIED.json)
preserve the source, exact edits, fresh identifiers and before/after hashes.
The supplied literature reading labels are retained as attributed handoff evidence;
this filing pass did not conduct a new literature review. Ghost V22 results remain
awaiting curator uptake. Earlier quotes remain in place under the new reading rules.

## Elsewhere

| | |
|---|---|
| [`../../FINDINGS.md`](../../FINDINGS.md) | the method archive |
| [`../method/`](../method/) | what a control licenses, the ledger, deviations, literature reviews |
| [`../sim/`](../sim/) | simulation traffic, both directions. Newest first |
| [`../archive/`](../archive/) | superseded. Nothing deleted, only moved |
| [the simulation's theory store](https://github.com/EmotiveAutomaton/ghost-scale-sim/blob/main/docs/theory/READING_INTENT.md) | **the most live representation of the author's theory (art, empathy, values, and AI) in an accurately tested, applied form.** Every claim of the ghost-scale model under its umbrella hypothesis, each row carrying a committed-verdict status; the surrounding [theory folder](https://github.com/EmotiveAutomaton/ghost-scale-sim/tree/main/docs/theory) holds the essays and the code-to-theory crosswalk. What this folder states as claims, that one runs as a model |

## His methodology record: 5 for 5

**Cited by `AGENTS.md` as a prior: when he pushes back on a method, assume he is right until shown
otherwise.**

| | claim | outcome |
|---|---|---|
| **D1** | censor dates, because a cue must *dominate*; symmetry is the wrong test | **right.** I argued and was wrong |
| **D2** | the rich-arm prompt leaks instruction-following | **right.** It said "name three things you decided NOT to cover" |
| **D3** | option D is not "years" | **right.** 2 to 3 days; `pymdp` was already installed next door |
| **D4** | the shuffle test is not correct | **right**, and worse than he guessed; it perturbs ~3× the signal |
| **D5** | near-significance means raise the power, not report a failure | **adopted as standing policy** |

## The maintenance rule

**A result goes in the hypothesis table of the section it bears on, in the same pass as
`FINDINGS.md`.** Findings is organised by *when we ran it*; this folder by *what we believe*. A result
recorded only in findings gets lost.

**Simulation results are harvested here too, marked `(sim)`**, with the constructed
substrate and reader identified. Judge their strength for the claim actually tested. A
controlled result may establish a property of its declared world; the corresponding human
claim remains a separate hypothesis unless independently tested. Preserve the source,
assumptions, and claim boundary when carrying either into the relevant section.

## Round 39 evidence for G237 and G316

| Hypothesis | Human observations | Reading |
|---|---|---|
| G237, mood and recent change | Within returning players the next-play bad-minus-good contrast was +0.00044 [−0.00321, +0.00427]. The two standing diaries left the shame versus pride fading contrast undecided under both gap rules. | Persistence across plays or diary occasions remains open. The phone control was imprecise. |
| G316, attraction on short dates | Other people’s ratings of intelligence predicted a yes decision. The ambition-distance interval included zero under both resamplings, and the two arm estimates had opposite signs. | The intelligence clause met its bar. The two-sided band and equivalence remain undecided. |

The [week table](../design/stage-15/week9/WK9T.md) links every repeat-play, diary and dating report, including controls and failed prerequisites.

## Round 39 film timing and need specificity

The 14 film consensus curves left both predicted leads and the sadness–Undo timing equivalence undecided. In 398 recalled episodes the proposed frustration–mood pairs were positively related, but neither pair was more specific than both cross comparisons. Film-average ratings and same-sitting memories limit both readings. [Film study](../exchange/r48/W9-FLM1-consensus-curves.md) · [Need-support study](../exchange/r48/W9-NKY2-episode-comparisons.md).

## Round 39 need changes in diaries

Across five diaries with sadness estimates, adding the change since the previous need rating had a median held-out skill gain of −0.00016, ranging from −0.00101 to +0.00434 across diary medians. Small changes in either direction leave the value of this term for other settings open. The combined sheet reports each of the 41 estimable feeling families and retains unsupported comparisons. Need and feeling are rated at the same prompt, and a change is noisier than a level. A term can matter and still not show at a week of days. [Seven-part report and tables](../exchange/r48/W9-SET10-diary-shelf.md).

The Round 39 diary atlas screened 35 diaries for repeatable differences in how people respond to a need or event. Of 960 pairs eligible for the plain-fit test, 359 were marked after one adjustment across the shelf. The 1,249 floor-heavy pairs supplied descriptive fits only. The marks nominate comparisons for a registered test. They do not establish stable traits. [Atlas report and uncertainty](../exchange/r48/W9-ATL4-shelf.md).

The extended plain-slope simulation reproduced all 78 reference settings. The two larger grids show recovery and false detections in constructed worlds at 100 replicates per setting. Their results do not establish which settings can be recovered from a human diary. [Main grid](../exchange/r48/W9-SET1-plain-slopes-hundred.md) · [Extended grid](../exchange/r48/W9-SET1-plain-slopes-ext-hundred.md).

The day-count curve for diary 0039 records how consistently people's usual depressed feeling and its association with loneliness rank across odd and even days. The group with 60 complete days is smaller than the group with seven. The floor-heavy fit is descriptive, and gives no minimum diary length for an individual decision. [Day-count table](../../results/phase_2_4_stage_15/WEEK9/SET8-0039-curve.csv).

## Round 40 robustness checks for carry and dating

| Registered comparison | Original | Half 0 | Half 1 |
|---|---|---|---|
| Attraction versus shared interests on the night | Met | Met | Met |
| Shared interests and a later date | Unsupported | Unsupported | Unsupported |
| Income versus consensus intelligence | Missed | Unsupported, 1,999 valid draws | Unsupported, 1,719 valid draws |
| Interest similarity and an initial yes | Undecided | Undecided | Undecided |

The distance-weighted form missed its joint prediction in all five game sensitivity checks. Attraction outweighed shared interests in initial choices in both dating halves. Both halves lacked a second eligible later-date response, and neither income model supplied its complete bootstrap. Both interest-similarity intervals included zero. The game checks concern returning players. Smaller rater groups give wider intervals. Within-person shuffling keeps each person's levels and removes the original ordering or pairing. An undecided result reproduced by shuffling does not validate the original association. [Full control tables and registered comparisons](../exchange/WEEK9_RETURN.md).

## Round 40 repeat-player and diary controls

| Phone-game comparison on withheld plays | First player half | Second player half |
|---|---|---|
| Players and plays | 7,763 players, 29,732 plays | 7,700 players, 29,559 plays |
| Distance-weighted form, registered joint criterion | Missed | Missed |
| Lower error with own simple carry settings than with another player's | All three play-count bands | All three play-count bands |

In each of two disjoint groups of returning players, the distance-weighted model missed its registered joint prediction. A player's own simple carry settings predicted the last play better than another player's settings in each of the three play-count bands, in both groups. The split tests reproducibility among returning players. The two diary thresholds reuse many of the same people. Shuffling preserves personal rating levels and removes the original timing. These controls measure predictive performance and cannot identify the process that generated it. [Full control tables and registered comparisons](../exchange/WEEK9_RETURN.md).

## Round 40 repeatability of dating choices and personal game settings

Corrected odd–even repeatability of yes rates and attribute weights, with 95% whole-rater intervals.

| Registered measure | First rater half, 245 contributing raters | Second rater half, 219 contributing raters |
|---|---:|---:|
| Usual yes rate | −0.169 [−0.530, 0.107] | 0.206 [−0.074, 0.416] |
| Attractiveness weight | 0.298 [0.078, 0.470] | 0.078 [−0.215, 0.310] |
| Intelligence weight | 0.204 [−0.040, 0.394] | −0.031 [−0.362, 0.232] |
| Ambition weight | 0.174 [−0.074, 0.354] | 0.111 [−0.158, 0.332] |

Neither half of the speed-dating sample reached the registered repeatability threshold of 0.5 for the usual yes rate or any of the three attribute weights. All four comparisons also fell below the threshold in every one of 200 within-rater shuffles. In the phone game, shuffling mood within player reproduced the advantage of personal carry settings over another player's in 3, 5 and 5 of 200 shuffles across the three play-count groups. Each dating participant made about fifteen decisions. Short histories limit estimates for an individual. The game shuffles keep a person's mood distribution and break its alignment with the sequence of rewards. Shuffle frequencies are descriptive. Pleasant feelings in one diary share an occasion and a scale. [Completed controls and limits](../exchange/WEEK9_RETURN.md).

## Round 40 reward timing and diary support

Within-player mood shuffles compared with the original held-out game predictions.

| Game comparison | Original decision | Shuffles matching original, out of 200 | Other decisions |
|---|---|---:|---|
| Standard reward model over level only | Met | 0 | 200 undecided |
| Derivatives over standard reward model | Missed | 0 | 200 undecided |
| Repeatability of the second-difference weight | Missed | 200 | 0 |

In the original game sequence, the standard reward model improved on a level-only prediction. Across 200 within-player mood shuffles, every comparison of these two models was undecided. The personal second-difference weight missed the repeatability threshold in the original sequence and all 200 shuffles. The shuffle preserves each player's distribution of mood ratings and breaks their timing against rewards. Its frequencies are descriptive. The two diaries routed the feelings to different prompts, leaving no eligible comparison. [Counts and scientific limits](../exchange/WEEK9_RETURN.md).

## Round 40 controls for the pairing of partner ratings and choice

Initial-choice decisions under shuffling within each rater.

| Initial-choice comparison | Raters | Decisions | Original | Met in shuffles | Missed | Undecided |
|---|---:|---:|---|---:|---:|---:|
| Attractiveness over shared interests | 534 | 7,188 | Met | 3 | 7 | 190 |
| Neighbourhood income against consensus intelligence | 531 | 4,232 | Missed | 4 | 7 | 189 |

In the original speed-dating data, attractiveness predicted an initial yes more strongly than shared interests. Shuffling choices within each rater reproduced that decision in 3 of 200 shuffles. The original income comparison missed its registered prediction against consensus intelligence, a decision reproduced in 7 of 200 shuffles. The same raters and partner attributes appear throughout. Shuffling preserves how often each rater said yes and breaks its pairing with a particular partner. The frequencies are descriptive. The initial choice does not establish what happens on a later date. [Counts and scientific limits](../exchange/WEEK9_RETURN.md).

## Round 40 · What survives shuffling diary occasions

Diaries on which the usual feeling level survived all within-person shuffles. The final column counts items.

| Diary | People examined | Valid occasions | Shuffles | Usual levels meeting the bar in every shuffle |
|---|---:|---:|---:|---:|
| 0039 | 515 | 28,027 | 200 | 1 |
| 0056 | 316 | 17,538 | 200 | 4 distinct feelings in both fits |
| 0062 | 6 | 11 | 0 | 0 |
| 0063 | 173 | 8,491 | 200 | 3 |
| 0064 | 245 | 29,178 | 200 | 4 |
| 0070 | 82 | 4,248 | 200 | 3 |
| 0072 | 562 | 7,747 | 200 | 4 |
| ewhvs | 1,102 | 8,600 | 200 | 0 |

In six diaries, 19 distinct usual feeling levels met the repeatability threshold in the original data and in all 200 within-person shuffles. The four feelings in diary 0056 did so under both the needs and events fits, which share the same ratings. In two diaries, the original advantage of personal over group predictions for interest or doing something interesting returned in only 3 of 200 shuffles each. A shuffle keeps the person’s rating distribution and the pattern of answered items. A repeatable usual level can therefore survive the shuffle. Needs and feelings were reported together. The game halves use different players and have wider intervals than the full roster. The two disjoint player halves gave the same decision on 23 of 30 comparisons. Among players with four or more plays, all three reward models met the registered threshold for repeatability of the response to rewards in both halves. The surprise-only personal slopes also beat the group predictor in both halves of that panel. [Reports and whole-player comparisons](../exchange/WEEK9_RETURN.md).

## Round 40 · Usual mood, reward responses and pleasant feelings

Comparisons of repeatability in the phone game. Each entry counts shuffles meeting the same threshold that the original reward model met, among players with at least four plays.

| Quantity | Standard reward model | Surprise-only model | Separate gains and losses |
|---|---:|---:|---:|
| Player’s usual mood level | 200 of 200 | 200 of 200 | 200 of 200 |
| Player’s response to rewards | 0 of 200 | 0 of 200 | 0 of 200 |

A stable usual mood can account for some personal prediction differences. The repeatability of responses to rewards depended on preserving their timing in this game. In the diary comparison, most estimable pairs of pleasant feelings changed similarly with sadness, with five clear exceptions. Pairs shared occasions and items, and 83 pairs lacked an estimate. Both results narrow the measurement claim to the quantity and sample actually tested. [Game controls and diary-by-diary evidence](../exchange/WEEK9_RETURN.md).

## Round 40 · Which game settings can be distinguished across plays

Four-play estimates among 2,740 returning players. Repeatability is the split-half correlation corrected for test length, with a 95% whole-player interval. The last column is the share whose posterior standard deviation exceeded 80% of its prior value.

| Setting | Repeatability [95% interval] | Registered threshold | Players still uncertain |
|---|---:|---:|---:|
| Usual mood | 0.817 [0.799, 0.833] | 0.70 | 0.0% |
| Response to surprise | 0.615 [0.581, 0.646] | 0.50 | 0.2% |
| Fading of bad surprises | 0.220 [0.154, 0.281] | 0.70, descriptive | 74.3% |
| Fading of good surprises | 0.243 [0.179, 0.307] | 0.70, descriptive | 82.2% |

Usual mood and the response to surprise both repeated across plays in this roster. The uncertainty about a player’s fading rates remained broad for most players. The actual-data rerun matched byte for byte, but the earlier calibration replay missed twice. A player who uses a wider rating scale can look more responsive to surprise. The study covers minutes of play among players who returned. [Setting-by-setting report](../exchange/r48/W9-SET3-game-actual-prefixes-FM.md).

## Round 41 · Do a writer's topics reveal the proposed trait–need pairing?

The first row compares each of five traits with its proposed need against that trait's four other associations. The last two rows describe writing sessions with fewer than the registered 100 writers.

| Measure | Estimate [95% whole-writer interval] | Contributors | Reading |
|---|---:|---:|---|
| Mean paired-minus-other topic association | −0.0265 [−0.0657, −0.0003] | 868 writers | Missed the calibrated margin of 0.0582 |
| Mean paired-minus-other topic association using the external atlas | -0.0574 [-0.0964, -0.0307] | 868 writers | Missed the same 0.0582 margin |
| Mean paired-minus-other association with directly rated needs | 0.0595 [0.0338, 0.0804] | 1,578 diary participants | Met on interaction prompts |
| Repeatable personal responses to need shortfall | 0 of 4 slopes passed the 0.70 reliability floor | 324 people with estimates in both halves | Trait associations could not be interpreted |
| Repeat of personal weights on interaction features across odd and even days, diary 0057 | 0.147 [0.103, 0.192] | 1,252 people | Met the source-specific margin |
| Same reading, diary 0056 | 0.121 [0.034, 0.204] | 288 people | Met the source-specific margin |
| Rank of the proposed trait–need pairing among 120 assignments | 43 [7, 86] | 868 writers | Descriptive |
| Added predictive skill from topics or tags, ten tests across five traits | All ten intervals included zero | 868 writers | All ten missed their calibrated gain |
| Association of a sentence-start pause with topic change | 0.0401 [0.0135, 0.0633] | 52 writers | Descriptive |
| Excess topic purity between pauses, two-second threshold | −0.00236 [−0.00386, −0.00074] | 61 writers | Descriptive |

On December 12, the interaction diaries answered a narrower question about pleasure. A model learned how each person weighted the reported features of an interaction and tested those weights on held-out days. Relative to using common weights, prediction error fell by 2.41% [1.75%, 3.14%] in diary 0057 and 1.55% [0.26%, 3.08%] in diary 0056. The personal split also repeated after accounting for how strongly a person responded overall. Features and pleasure were reported at the same prompt, so unmeasured features and differences in how people use the response scale remain possible explanations. The separate trait comparison lacked the registered sensitivity to settle the proposed links. [Diary 0057](../exchange/r48/W11-T21-0057.md) · [Diary 0056](../exchange/r48/W11-T21-0056.md) · [Trait comparison](../exchange/r48/W11-T81-0057.md).

Applying the reader-marked atlas to the same writers also missed the proposed ordering. The average association with a designated need fell below the average magnitude of the other four associations. This comparison measures how writing maps onto outside topic profiles. The writers’ own need ratings were unavailable, and stress was represented by predicted worry. [External atlas comparison](../exchange/r48/W10-TRN3-research.md).

A separate diary measured rated needs directly. The mean paired advantage was 0.0595 [0.0338, 0.0804] among 1,578 people. Extraversion with Respect and Neuroticism with Stress met the individual criteria. Openness with Competence and Agreeableness with Belonging remained undecided. The study addresses average experiences during interactions. In the separate test of how shortfalls affected each person, 324 people had estimable responses in both chronological halves. Even the highest upper confidence limit for corrected repeatability was 0.504. This diary leaves the proposed trait differences in personal weights unresolved. [Personal-slope report](../exchange/r48/W10-TRD1-slopes.md). The participant-half decisions on the mean contrast were met, met. The extended shuffle decision was met. These checks reuse the same respondents. [Participant halves](../exchange/r48/W10-HLF2-TRD1-diagonal.md) · [Extended shuffle](../exchange/r48/W10-NUL11-TRD1-diagonal.md). [Direct diary comparison](../exchange/r48/W10-TRD1-levels-routing1.md).

Topic mix previously predicted traits in these writers. Comparing 32 topic shares and 19 tag means on held-out writers, neither feature set added the calibrated gain over the other for any of the five traits. Both came from the same comments, and the intervals admit smaller gains. [Joint prediction report](../exchange/r48/W10-TXT1-research-tags1.md). The proposed ordering of the five needs did not account for that result on the registered tag projections. In the full table its assignment lay inside the shuffled rank band. The direct and topic routes reuse the same writers and tags. [Full assignment table](../exchange/r48/W10-TRN2-research.md). The writing study found a small pause association compatible with planning a new sentence, and bursts showed slightly less single-topic concentration than the sentence-position reference. These measures concern writing behaviour. The essay's claim about a brain region in focus remains open. [Trait pairing](../exchange/r48/W10-TRN1-research.md) · [Sentence boundaries](../exchange/r48/W10-BRS1-boundaries.md) · [Writing bursts](../exchange/r48/W10-BRS1-purity.md).

## Round 43 · Can two dimensions account for interaction feelings?

On December 12, 2026, the sheet registered a test of whether pleasure and activation could account for the links between features of a social interaction and the feelings people reported. The test learned patterns in one group of people and measured their strength in another. It compared the share of strength beyond the first two patterns with a margin set by simulated diaries of the same size. The rank test uses the feature and feeling ratings directly.

Each row is one human interaction diary. The interval describes uncertainty in the share of pattern strength beyond two. The last column counts within-person shuffles that reached the observed excess strength.

| Diary | People | Interactions | Share beyond two patterns [95% interval] | Source margin | Shuffles reaching the excess |
|---|---:|---:|---:|---:|---:|
| 0057 | 1,429 | 37,997 | 30.2% [28.3%, 32.1%] | 3.39% | 0 of 20 |
| 0056 | 296 | 17,969 | 15.4% [11.4%, 19.3%] | 4.46% | 0 of 20 |

Both diaries exceeded their margins. In 0057, the advance guess was that the third pattern would distinguish being criticised from being sidelined, with loneliness and exclusion on one side and anger and resentment on the other. Comfort had the largest feature loading there. In 0056, whose feature list lacked comfort, being ignored had the largest loading on the third pattern. The fourth patterns also differed. The tables give both sets of feature and feeling loadings. [Diary 0057](../exchange/r48/W11-T91-rank-0057.md) · [Diary 0056](../exchange/r48/W11-T91-rank-0056.md).

Two patterns leave repeatable structure unexplained on the tested scale. A third general dimension, such as dominance, or a nonlinear response to two underlying dimensions could produce extra patterns. People rated features and feelings at the same prompt, so these data leave the causal route open. Adding features to the two sliders improved held-out prediction for anger, loneliness and pride in 0057. Measurement error in the simulated sliders produced the same gain, so that second comparison is descriptive. [Slider comparison](../exchange/r48/W11-T91-cond-0057.md) · [0057 calibration](../exchange/r48/W11-T91-cal-0057.md) · [0056 calibration](../exchange/r48/W11-T91-cal-0056.md).

## Round 45 · Do people with different traits report different encounters?

The December 18 test distinguishes who reports an encounter from how strongly someone reacts to it. The first comparison uses people who answered both interaction and non-interaction forms. The second checks four counts against five traits and moves each person's five scores together in the shuffle. Earlier comparisons involving mean ratings leave those ratings descriptive.

These are human reports from diary 0057. The original slope is in standard deviations. The exploratory rows use the units shown, per standard deviation of Extraversion. Intervals come from 2,000 draws of people. The comparison count uses 200 joint shuffles.

| Question | Estimate | Reference |
|---|---|---|
| Does Extraversion go with a higher share of interaction reports? (test, S15-W12-EXPO-one) | [0.195, interval 0.130 to 0.256, in 920 people](../exchange/r48/W12-EXPO-one.md) | Absolute shuffle band 0.061 |
| How many trait associations exceeded their own bands? (test, S15-W12-EXPO-any) | [7 of 20](../exchange/r48/W12-EXPO-any.md) | The 95th percentile was 3 |
| Does a busy reporting day drive the association? Exploratory human diary check (test, S15-W12-EXPO-extra-days) | [3.61 percentage points per standard deviation of Extraversion with equal day weights, in 920 people](../exchange/r48/W12-EXPO-extra-days.md) | Change from weighting each answer equally, −0.17 [−0.47, 0.14] |
| Do people report a wider variety of roles at equal opportunity? Exploratory human diary check (test, S15-W12-EXPO-extra-roles) | [0.138 additional roles per standard deviation in ten reports from each of 817 people](../exchange/r48/W12-EXPO-extra-roles.md) | Change from using every interaction, −0.092 [−0.154, −0.034] |
| Do two reports differ in the kind of partner? Exploratory human diary check (test, S15-W12-EXPO-extra-mix) | [2.24 percentage points more per standard deviation with five broad groups, in 817 people](../exchange/r48/W12-EXPO-extra-mix.md) | With eleven categories, 2.27 points. Paired change, −0.03 [−0.67, 0.61] |

People higher in Extraversion reported a larger share of interactions even when every observed day counted equally. They also reported a wider mix of roles. Giving everyone ten reports to draw from reduced the difference in variety. At higher Extraversion, two reports drawn from the same person were more likely to describe different partner roles. The difference persisted when we grouped work roles together and family roles together. The diary leaves the choice of encounters entangled with the choice to answer a prompt. Confidence: one bad test away.

## Round 45 · Does anger subside when the same kind of partner returns?

The December 18 description follows unusually angry reports of criticism to the next warm interaction within a day. The numbers are adjusted differences in anger points for the same role less a different role. They hold earlier anger, next respect and elapsed time fixed. Each interval draws whole people. The analyst had seen the first diary.

| Human diary and warmth cue | People | Difference and 95% interval |
|---|---:|---|
| [0057, respect](../exchange/r48/W12-X21-table.md) (test, S15-W12-X21-table) | 584 | 0.013 [−0.113, 0.137] |
| [0057, comfort](../exchange/r48/W12-X21-table.md) (test, S15-W12-X21-table) | 439 | −0.040 [−0.179, 0.091] |
| [0056, respect](../exchange/r48/W12-X21-0056.md) (test, S15-W12-X21-0056) | 176 | 0.089 [−0.082, 0.271] |
| [0057, respect, within person](../exchange/r48/W12-X21-extra-within.md) (test, S15-W12-X21-extra-within, exploratory) | 133 | −0.102 [−0.298, 0.082] |
| [0057, comfort, within person](../exchange/r48/W12-X21-extra-within.md) (test, S15-W12-X21-extra-within, exploratory) | 90 | −0.139 [−0.345, 0.074] |

All five intervals span zero. Comparing each respondent with themselves gives the same uncertainty. Only 72 people in the second diary reported both kinds of return, below the minimum of 80 for this comparison. A return to a co-worker can mean a different co-worker. Both diaries lacked enough observations for the partner-only comparison, so whether anger subsides when the original person restores the situation remains open. Confidence: untested, logic only.

## Round 44 · What carries into the next interaction?

The December 16 question asks whether two different social experiences leave distinguishable traces at the next interaction. In a human diary, do people report more anger after criticism and more exclusion after being ignored? Each estimate compares criticism with being ignored, then subtracts the same comparison with report order reversed. The proposed pattern requires the anger interval to lie above zero and the exclusion interval below zero.

The rows use the same diary. Each linked report gives the forward and reverse fits, the linear check and the secondary comparisons. The ordered differences below use 95% intervals from 200 paired draws of people.

| Interaction pairs in diary 0057 | Anger | Exclusion | Reading |
|---|---:|---:|---|
| [All complete pairs](../exchange/r48/W11-AQ2-all.md) (test, S15-W11-AQ2-all) | −0.130 [−0.278, 0.006] | 0.007 [−0.146, 0.116] | Neither leg |
| [Minimal unpleasant features at the rated interaction](../exchange/r48/W11-AQ2-clean.md) (test, S15-W11-AQ2-clean) | −0.219 [−0.425, −0.022] | 0.038 [−0.186, 0.313] | Neither leg |
| [Different kinds of partners](../exchange/r48/W11-AQ2-other.md) (test, S15-W11-AQ2-other) | −0.066 [−0.229, 0.108] | −0.091 [−0.295, 0.117] | Neither leg |
| [Same middle report, exploratory](../exchange/r48/W11-AQ2-extra-middle.md) (test, S15-W11-AQ2-extra-middle) | −0.125 [−0.416, 0.169] | 0.097 [−0.328, 0.563] | Unresolved |

None of the three original comparisons showed the predicted pair of differences. When all four unpleasant ratings at the target interaction were at their minimum, anger pointed the other way. That cut allowed different reports in each direction. Using the same 6,979 middle reports from 1,088 people kept the negative estimate, but its interval spanned both directions. Only 333 people varied in anger in this subset. The smaller comparison cannot establish why the estimates differ. The diary records kinds of partners and the order of answers, leaving identity and event order uncertain. Confidence: one bad test away.

## Round 44 · Who was there before and after a sadder episode?

The December 16 time-use study asks whether two equally happy episodes in one person's day lead to different company when one episode was sadder and the other more stressful. The survey distinguishes specified companions from being alone. Some companions count in neither group. People rated feelings the following day.

Each row compares sadness with stress for the following activity, then for the preceding activity. The last column subtracts the second comparison from the first. The bracketed range is the middle 95% of within-person shuffles. Share differences and ordered model estimates have different units.

| Human diary comparison of company | Following activity | Preceding activity | Following less preceding [shuffle band] |
|---|---:|---:|---:|
| [Matched on happiness](../exchange/r48/W11-AQ3-next.md), percentage points (test, S15-W11-AQ3-next) | +0.44 | +0.78 | −0.34 [−3.98, 4.16] |
| [Adjusted for ratings, current activity and time](../exchange/r48/W11-AQ3-next.md), log odds (test, S15-W11-AQ3-next) | 0.014 | 0.110 | −0.096 [−0.062, 0.052] |
| [Same pairs on both sides](../exchange/r48/W11-AQ3-extra-balance.md), percentage points (test, S15-W11-AQ3-extra-balance) | +0.48 | +1.56 | −1.08 [−4.66, 4.79] |
| [Same pairs and equal sadness plus stress](../exchange/r48/W11-AQ3-extra-balance.md), percentage points (test, S15-W11-AQ3-extra-balance) | −0.52 | +2.07 | −2.58 [−6.45, 6.51] |

The clearest association with company was in what came before. For the following activity, the difference in company stayed within its shuffle band in every comparison. The last two rows are exploratory. Requiring the same pairs on both sides left 831 pairs from 761 people. Matching the total of sadness and stress reduced that to 387 pairs from 369 people. This tighter match changed the difference between directions by −1.50 percentage points, inside the paired shuffle band of −4.70 to 5.04 points. A simple sum may miss differences in distress, and daily schedules constrain the next activity. These reports cannot show that sadness made people seek company. Confidence: one bad test away.

## Round 41 · Changes in rewards and momentary happiness

Across 14,808 repeat players, adding both the first and second differences of the published reward sums improved held-out prediction across all three baselines. With two fading rates already in the model, the gain was 0.01368 [0.01257, 0.01483]. First differences alone missed the 0.002 margin on the training-selected single rate. The direct comparison against the prediction-error level passed on all three baselines.

| Player group | Gain from both differences with two fading rates | Gain for prediction-error differences with two fading rates |
|---|---:|---:|
| First hash half (7,428 players) | 0.01163 | 0.00931 |
| Second hash half (7,380 players) | 0.01215 | 0.01024 |

Both gains held up in each player half. In the full roster, zero of 2,000 shuffled copies cleared the criterion on each baseline. These checks test robustness within this game. [Split players](../exchange/r48/W10-HLF2-GEN1-combined.md) · [Longer shuffle check](../exchange/r48/W10-NUL11-GEN1-direct.md).

This supports a role for changes in reward history in this game's ratings. The comparison cannot establish a general controller for needs. Each play contributes twelve ratings and the preflight did not simulate a second fading rate. [Three-base comparison](../exchange/r48/W10-GEN1-rate.md).

### December 11, 2026 · Does a player's earlier cleaning pace help predict mood?

The cleaning game provides a separate check on G237. Its outcome was a mood rating during play. Each model learned on one set of a player's sessions and predicted ratings in her other sessions. Across 327 players, 925 sessions supplied 3,748 ratings.

| Addition to the model | Skill change: level, slope and bend | Skill change: four lags and a tail, slope and bend |
|---|---:|---:|
| Average earlier cleaning pace in the same session | −0.0203 [−0.0307, −0.0109] | −0.0196 [−0.0313, −0.0102] |
| Distance of the current pace from that average | −0.0069 [−0.0241, 0.0051] | −0.0066 [−0.0243, 0.0056] |

**Afterword.** In both models, adding the earlier average made predictions worse in held-out sessions. The intervals for distance from that average included zero. This leaves a preferred cleaning pace unresolved. The cleaning-game calibration covers lag weights; it does not establish a meaningful size for a change in prediction skill. [PSL1 report, player intervals and shuffle checks](../exchange/r48/W11-PSL1-pws-pairs.md).

## Round 41 · Do people return to their usual mix of daily ratings?

| Personal history compared with the community on the same dates | Eligible people | Difference in skill [95% interval] | Registered reading |
|---|---:|---:|---|
| 0040 | 205 | −0.256 [−0.280, −0.232] | Missed |
| 0039 | 431 | −1.011 [−1.078, −0.953] | Descriptive; no community margin calibrated |

Within-person scaling used all recorded days, including the days being predicted, and put each item's personal mean at zero. These comparisons concern fluctuations around those means. They cannot settle whether people have different stable average weights. Neither simulation recovered the planted return often enough to tell return from drift in the real diaries. [Diary 0040](../exchange/r48/W10-SPM1-0040.md) · [Diary 0039](../exchange/r48/W10-SPM1-0039.md).

## Round 41 · Do earlier shortfalls weigh more than later ones?

| Need rating compared with feeling depressed in diary 0039 | People | Past minus future predictive skill [95% interval] |
|---|---:|---:|
| Loneliness | 441 | 0.00024 [−0.00153, 0.00192] |
| Feeling left out | 436 | −0.00030 [−0.00151, 0.00097] |
| Feeling left out, 5-day window | 443 | −0.00012 [−0.00123, 0.00107] |
| Loneliness, 5-day window | 448 | 0.00022 [−0.00117, 0.00163] |
| Feeling left out, 10-day window | 419 | −0.00069 [−0.00190, 0.00049] |
| Loneliness, 10-day window | 426 | 0.00023 [−0.00150, 0.00186] |

The original seven-day test and both sensitivity windows put all upper bounds below the preflight margin of 0.003. Each test omitted the nearest day on either side. [Five days](../exchange/r48/W10-SEN2-PID1-0039-days5.md) · [Ten days](../exchange/r48/W10-SEN2-PID1-0039-days10.md). This narrows the evidence for a running total of social shortfalls in this diary. Feelings can shape later ratings of the same need, and the exact sensitivity at the real margin of 0.003 remains unmeasured. [Diary 0039](../exchange/r48/W10-PID1-0039.md).


Diary 0040 supplied eligible matched windows for only 13 people. The past-minus-future skill difference was 0.063 [−0.058, 0.168] for affect and 0.034 [−0.155, 0.165] for stress. Both left the registered advantage undecided. Neither diary established the forward advantage needed to interpret the fitted decay rate. [Diary 0040](../exchange/r48/W10-PID1-0040.md) · [0039 decay](../exchange/r48/W10-LEK1-0039.md) · [0040 decay](../exchange/r48/W10-LEK1-0040.md).

With adjacent days omitted, a persistent current need alone produced a positive call in 0/10 simulated worlds at diary 0039's size and 2/10 at diary 0040's. In each simulation all 60 worlds containing a planted total passed. The models used a margin of 0.005 and regular observation with 10% missing days. Diary 0040's real matched-window result rests on only 13 people. [0039 calibration](../exchange/r48/W10-CAL1-PID1-0039.md) · [0040 calibration](../exchange/r48/W10-CAL1-PID1-0040.md).

Three further diaries illustrate how much of a time series this comparison uses. In 0062, 322 people contributed observations, but no one supplied both windows for any of 21 pairs. In 0060, 11 of 15 pairs yielded estimates on at most 20 of 199 people. The other four were void. In 0001, none of the 79 respondents had matched windows for any of five comparisons with lack of companionship. [Diary 0001](../exchange/r48/W10-LAT1-0001.md). Diary 0022 had joint prompt observations, but none of its 27 work-autonomy and feeling pairs supplied both required seven-day windows. Diary 0061 measured connection without a separate prompt rating of affect. In [diary 0076](../exchange/r48/W10-LAT1-0076.md), none of five same-form pairs had the necessary two windows. Three diaries measured confidence in quitting, success at learning goals and felt acceptance. Their comparisons retained 49, 66 and 40 people respectively, below the 100-person decision floor. [Acceptance diary](../exchange/r48/W10-LAT1-0033.md). These sources leave the proposed advantage of earlier shortfall unresolved. [Confidence in quitting](../exchange/r48/W10-LAT1-0037.md) · [Learning goals](../exchange/r48/W10-LAT1-0015.md). [Diary 0022](../exchange/r48/W10-LAT1-0022.md) · [Diary 0061](../exchange/r48/W10-LAT1-0061.md). [Diary 0062](../exchange/r48/W10-LAT1-0062.md) · [Diary 0060](../exchange/r48/W10-LAT1-0060.md).

### December 13, 2026 · Can an earlier day’s need predict a feeling in the opposite direction?

Each diary fit compared the same day’s need rating with the preceding seven days. A gap restarted the series. The table gives the people and eight-day windows in each diary, and the number of simulated diaries in which the test recovered the largest planted reversal. That plant gave the mean of the three previous days an opposite effect 40% as large as the current day’s effect.

| Diary | People | Eight-day windows | Largest plant recovered, out of 100 | Observed diary |
|---|---:|---:|---:|---|
| [0039](../exchange/r48/W11-T52-0039.md) | 424 | 12,932 | 100 | Could not say |
| [0064](../exchange/r48/W11-T52-0064.md) | 224 | 3,080 | 30 | Could not say |
| [0056](../exchange/r48/W11-T52-0056.md) | 244 | 2,184 | 5 | Could not say |
| [0072](../exchange/r48/W11-T52-0072.md) | 272 | 2,195 | 14 | Could not say |
| [0060](../exchange/r48/W11-T52-0060.md) | 153 | 1,304 | 1 | Could not say |
| [0062](../exchange/r48/W11-T52-0062.md) | 69 | 298 | 0 | Could not say |

**Afterword.** Even the diary that reliably recovered the planted reversal left the sign of the older-day contribution unresolved. In the other five diaries the calibration could miss the largest effect tested. The evidence from changes in reward across minutes of play therefore leaves open what happens to a need across days. [Source-specific calibration for 0039](../exchange/r48/W11-T52-cal-0039.md).

## Round 41 · How much of yesterday's stress persists after accounting for measured shortfalls?

The ratio compares day-to-day carry after and before including the diary's need items. A ratio of one means all the original carry remains. The registered boundary is one half.

| Diary and outcome | People | Ratio [95% whole-person interval] |
|---|---:|---:|
| [0040, stress](../exchange/r48/W10-STR1-0040.md) | 217 | 0.990 [0.977, 1.002] |
| [0076, stress](../exchange/r48/W10-STR1-0076.md) | 419 | −0.322 [−11.283, 10.096] |
| [0070, stress](../exchange/r48/W10-STR1-0070.md) | 78 | 0.582 [−3.352, 3.349] |
| [0039, COVID anxiety as a stand-in](../exchange/r48/W10-STR1-0039-standin.md) | 492 | 0.968 [0.957, 0.978] |

In 0040, social contact and affect explained about 1% of within-person stress variation, leaving almost all its persistence. The other two stress diaries had so little original carry that the ratios could fall on either side of one half. The anxiety comparison concerns a different outcome. At the five-day size of 0070, the registered stress rule recovered none of 60 planted examples. The other three sizes recovered all 60 each. Needs omitted from these diaries could account for some of the persistence. [Five-day calibration](../exchange/r48/W10-CAL1-STR1-0070.md).

## Round 41 · Do mastery and generativity amplify one another in predicting purpose?

| Wave-two MIDUS proxy | People | Interaction in purpose standard deviations [95% interval] | After adding squared terms |
|---|---:|---:|---:|
| Environmental mastery | 805 | −0.044 [−0.093, −0.003] | −0.053 [−0.113, 0.004] |
| Sense of control | 805 | −0.027 [−0.074, 0.026] | −0.016 [−0.082, 0.053] |

| Time-use interaction on the standardised meaning scale | Respondents | Estimate [95% interval] | Margin |
|---|---:|---:|---:|
| Activity score × company score, held-out respondents | 40,949 | 0.00350 [−0.00153, 0.00862] | 0.016 |

The December 12 comparison asked whether caring episodes felt more meaningful than other episodes in the same respondent’s day after accounting for happiness. The adult-care comparison met its registered rule. The child-care comparison was inconclusive. With activity family held fixed, the predicted positive stress association missed its margin. Duration, activity and company describe these episodes but cannot establish why a respondent found one meaningful. [Adult care](../exchange/r48/W11-T31-care-adult.md) · [Child care](../exchange/r48/W11-T31-care-child.md) · [Stress](../exchange/r48/W11-T31-stress.md).

The activity-by-company interaction missed the time-use margin, and the separate lift-ratio check met in 199 of 200 shuffles. These unweighted episodes use activity and company as proxies. [Time-use study](../exchange/r48/W10-TUS1-product.md).

Both upper bounds fell below the proposed positive interaction of 0.138. The negative mastery estimate became compatible with zero when the model allowed curvature. These same-wave questionnaires leave causal direction unresolved. The sealed return did not release the corner comparisons needed to distinguish a simple sum from the other proposed relationships. [MIDUS research report](../exchange/r48/W10-MNP1-research.md).

## Round 41 · Does exceeding a date's own standing make another meeting less appealing?

The December 5 sheet asks whether a yes becomes less likely as a date's standing moves farther away in either direction. Each slope below is per standard deviation of partner standing, conditional on the partner-level curve. A positive lower slope rises toward equality. The predicted upper slope falls beyond equality.

| Mark of standing | Raters | Yes/no decisions | Above equality [95% interval] | Below equality [95% interval] |
|---|---:|---:|---:|---:|
| Ambition | 542 | 8,263 | 0.187 [0.041, 0.347] | 0.222 [0.089, 0.362] |
| Intelligence | 542 | 8,263 | 0.245 [0.058, 0.434] | 0.250 [0.075, 0.429] |
| Home-neighbourhood income | 281 | 2,178 | 0.007 [−0.108, 0.118] | 0.005 [−0.082, 0.089] |

Ambition and intelligence both gave positive upper slopes, contrary to the predicted drop in this sample. The income intervals span both signs, and its roster recovered only three of 40 planted drops at the registered margin. The two ratings compare other people's judgments with a person's self-assessment. The choice after a four-minute date leaves felt respect and belonging unmeasured. [Ambition](../exchange/r48/W10-GAP1-ambition.md) · [Intelligence](../exchange/r48/W10-GAP1-intelligence.md) · [Neighbourhood income](../exchange/r48/W10-GAP1-income.md).

The ambition result also missed the predicted drop when the partner-level curve was omitted. Both traits retained positive point estimates in both rater halves, but the registered rise was clear in only the 257-rater half. When gaps were shuffled 2,000 times within raters, the rise appeared in zero copies for ambition and two for intelligence. These checks use the same dates. [Ambition sensitivity](../exchange/r48/W10-SEN2-GAP1-ambition.md) · [Ambition halves](../exchange/r48/W10-HLF2-GAP1-ambition.md) · [Intelligence halves](../exchange/r48/W10-HLF2-GAP1-intelligence.md).

### December 12, 2026 · What did daters who prioritized ambition choose?

The upper third by share of points assigned to ambition comprised 115 raters who made 1,698 decisions. Raters with the same share stayed together. After holding the partner’s attractiveness fixed, the standardized slope for intelligence minus ambition was −0.002 [−0.051, 0.045]. Other raters supplied all three partner ratings. The entire interval fell below the registered positive margin of 0.059. This narrows the proposed preference for a gap between intelligence and ambition on these dates. The margin comes from a simulation that holds activity type fixed, whereas the dating study holds attractiveness fixed. [Registered comparison](../exchange/r48/W11-T73.md) · [Calibration](../exchange/r48/W11-T73-cal.md).

The own-warmth comparison could not tell whether people preferred a partner at their own level of fun and sincerity. Its simulated peak cleared the registered margin in zero of 100 planted worlds. The separate comparison of how much a person was liked with the share of points they gave ambition was also inconclusive. [Warmth comparison](../exchange/r48/W11-T72.md) · [Received liking](../exchange/r48/W11-T74.md).

## Round 41 · Does an unmet social need make the next shortfall feel worse?

The December 5 sheet predicts that the preceding week's shortfall steepens the association between today's shortfall and today's feeling. The table shows the interaction on the within-person feeling scale, with whole-person intervals.

| Diary and daily shortfall | Eligible people | Eligible person-days | Change in the shortfall slope [95% person interval] |
|---|---:|---:|---:|
| 0039, loneliness | 405 | 12,970 | −0.0413 [−0.0862, 0.0056] |
| 0039, feeling left out | 406 | 12,949 | −0.0036 [−0.0427, 0.0335] |
| 0040, low social contact, against either stress or low-valence affect | 0 | 0 | No estimable interaction |

Neither depressed-mood comparison settled the prediction in diary 0039. In 0040 no participant supplied two eligible histories for either outcome, so the diary gave no estimate. Requiring all seven preceding days restricts the result to regularly observed weeks. [Diary 0039](../exchange/r48/W10-SNS1-0039.md) · [Diary 0040](../exchange/r48/W10-SNS1-0040.md).

The remaining seven diaries gave the following pair-level readings using the same complete-week rule. A negative primary interval describes a weaker association after greater shortfall. Counts overlap across feelings.

| Diary | Registered pairs | Positive rule met | Undecided | Void | Negative primary interval with a valid control |
|---|---:|---:|---:|---:|---:|
| 0056 | 54 | 0 | 54 | 0 | 1 |
| 0057 | 64 | 4 | 58 | 2 | 4 |
| 0063 | 40 | 0 | 0 | 40 | 0 |
| 0064 | 7 | 0 | 7 | 0 | 0 |
| 0070 | 40 | 0 | 0 | 40 | 0 |
| 0072 | 77 | 1 | 76 | 0 | 2 |
| support | 3 | 0 | 3 | 0 | 0 |

The four positive pairs in 0057 involved admiration shortfall with self-esteem, enthusiasm and worry about children's health, and respect shortfall with comfort. The positive pair in 0072 linked feeling unappreciated with parental exhaustion (0.065, 95% interval 0.005 to 0.139, 251 people). Higher self-esteem, enthusiasm or comfort has a different interpretation from greater distress. No eligible repeated history survived the complete-week rule in 0063 or 0070. The five positive fits are source-specific and await the registered participant splits and longer shuffle checks. [Status diary](../exchange/r48/W10-SNS1-0057.md) · [Parent diary](../exchange/r48/W10-SNS1-0072.md).

### Round 41 · Sensitivity of the diary results to participant and time-window choices

Five diary pairs selected on the original full-sample interaction. The final column counts participant halves passing the primary, rank, curvature and shuffle checks together.

| Diary and pairing | People | Full-sample interaction [95% interval] | Positive shuffles out of 2,000 | Participant halves meeting all checks |
|---|---:|---:|---:|---:|
| 0057 · Admiration shortfall and self-esteem | 539 | 0.087 [0.015, 0.149] | 0 | 1/2 |
| 0057 · Admiration shortfall and enthusiasm | 539 | 0.088 [0.025, 0.153] | 1 | 0/2 |
| 0057 · Admiration shortfall and worry about children's health | 366 | 0.201 [0.090, 0.322] | 1 | 0/2 |
| 0057 · Respect shortfall and comfort | 539 | 0.146 [0.061, 0.227] | 1 | 0/2 |
| 0072 · Feeling unappreciated and parental exhaustion | 251 | 0.065 [0.005, 0.139] | 4 | 0/2 |

All five met the full-sample rule with the longer shuffle control. None met it in both participant halves. The splits reuse the same respondents and have less precision. The original associations remain specific to these diaries. A stronger self-esteem or comfort rating has a different meaning from greater exhaustion.

At each of the three diary sizes, the skipped-day history test recovered none of 60 invented worlds with an accumulated effect. The simulation used a gain margin of 0.005 and the real diaries used 0.003. Failure to detect a history effect in these short diaries therefore leaves its presence unresolved. In diary 0040, personal histories missed both comparison criteria at stretches of five and twenty observations. The gains against other people on the same dates were −0.142 [−0.157, −0.128] for 205 people and −0.546 [−0.610, −0.488] for 186. The drift readings remain descriptive. [Reports and limits](../exchange/WEEK10_RETURN.md).

### Round 41 · Attention, meaning and the room comparison

The estimates use different scales. Correlation describes writing pauses, the interaction uses standardized meaning, predictive gain measures held-out performance, and a thermal ratio of one means equal slopes.

| Comparison | Contributors | Estimate [95% interval] | Registered reading |
|---|---|---:|---|
| Writing pause and topic change, minimum sentence length three words | 54 writers, 732 usable sessions | 0.035 [0.005, 0.058] | Descriptive, below the 100-person floor |
| Interaction of activity with any company versus alone | 40,949 people, 121,061 episodes | 0.0048 [−0.0010, 0.0104] | Missed the 0.016 margin |
| Predictive gain for partner intelligence relative to the room versus raw intelligence | 551 raters, 21 sessions | −0.0041 [−0.0074, −0.0009] | Descriptive, no calibrated margin |
| Far-to-near thermal slope ratio, 2.5-degree hinge | 65 contributing buildings | 0.875 [0.610, 1.168] | Undecided |
| Same ratio in naturally ventilated buildings | 37 contributing buildings | 0.914 [0.614, 1.249] | Undecided |
| Same ratio in air-conditioned buildings | 18 contributing buildings | No estimate | Void, minimum 30 buildings |
| Warm side of each building’s neutral temperature | 37 contributing buildings | 0.632 [0.451, 0.894] | Shallower slope beyond the hinge |
| Cool side of the same neutral temperature | 22 contributing buildings | No estimate | Below the 30-building floor |

Admitting three-word sentences increased the number of contributing writers from 52 to 54. The association remained small and compatible with planning a sentence. In the time-use study, the low-to-high company lift ratio met its separate criterion, but the joint interaction fell below the required margin. The two respondent halves gave different interaction readings. Combining activities or companions into proxies limits what either comparison says about meaning.

All 200 shuffled thermal fits in each estimable comparison lacked sufficient buildings. On the warm side the change in sensation per additional degree was smaller farther from neutral. All 2,000 copies in the extended shuffle lost sufficient building support, so they cannot establish a false-positive rate. The cool side supplied too few buildings for a comparison between sides. [Two-sided fit](../exchange/r48/W10-THM1-sides.md) · [Extended shuffle](../exchange/r48/W10-NUL11-THM1-warm.md). The two- and three-degree hinge checks also left the slope change undecided. The full-sample interval allows a substantial reduction in sensitivity farther from neutral. The ordered votes come from different occupants, and the observation counts do not identify distinct people. The Columbia relative-standing result is descriptive, and the separate size attempts supplied no estimate. [Reports, sources and controls](../exchange/WEEK10_RETURN.md).

### Round 41 · A source-sized check on thermal sensitivity and fading

Each count in the last three columns is out of 30 simulated repetitions. The simulation kept each building's vote count and generated its temperatures and votes.

| Simulated building roster | Buildings / votes | False steep / dull calls on a flat slope | Detected steepening at 1.2 | Detected dulling at 0.8 |
|---|---:|---:|---:|---:|
| All | 213 / 38,982 | 2 / 1 | 28 | 26 |
| Air-conditioned | 116 / 11,738 | 0 / 0 | 12 | 10 |
| Naturally ventilated | 74 / 21,974 | 2 / 1 | 25 | 26 |

The air-conditioned roster recovered fewer than half the planted changes in either direction. In the original survey only 18 air-conditioned buildings contributed, below the required 30. The all-building and naturally ventilated survey estimates remain undecided. Every fitted simulation condition averaged 20 void shuffled copies out of 20. The narrow-range and absent-signal conditions were void throughout. These checks describe what the instrument could detect at each roster size.

Does a common fading rate predict a returning player's next set of ratings? With two complete plays, the best rate was 0.3 [0.3, 0.4] among 12,371 contributing players. With four plays, it was 0.4 [0.3, 0.5] among 2,740. The bracketed values are whole-player bootstrap intervals for the grid optimum. Gain and loss shared one rate, and a single play gave no held-out comparison. This establishes an interior predictive optimum. It leaves the distinction between psychological carry and ordinary smoothing open.

The Round 43 audit repeated each fit and tested whether its controls could also select an intermediate rate. Counts below show how often the control met the same criterion as the observed game. [Common-rate audit](../exchange/r48/W11-TAUD-W10-LEK1-game.md).

| Plays per person | Shuffled ratings | Simulated no signal | Simulated immediate response | Simulated fully persistent response |
|---|---:|---:|---:|---:|
| First two | 0/200 | 0/100 | 0/100 | 0/100 |
| First four | 0/200 | 0/100 | 0/100 | 0/100 |

The shared fading rate held up to these controls. Does knowing how strongly a particular player responds to surprise also help predict mood? Across 15,463 returning players, the estimated gain was 0.22 with a 95% interval from −0.86 to 1.03. That interval allows both improvement and harm beyond the margin simulated with a common response. The 4,240 people who played at least four times showed a gain, but they also contribute to the larger sample. They cannot independently confirm a gain for returning players in general (test, S15-W11-UNUL-W9-SET2-phone-recovered-FM). [Personal-response audit](../exchange/r48/W11-TAUD-W9-SET2-phone-recovered-FM.md) and [simulation check](../exchange/r48/W11-UNUL-W9-SET2-phone-recovered-FM.md). Confidence: one bad test away.

With five percent of feeling variance assigned to a carried total, the two-day ordinary-history test recovered it in 10/10 simulations at a 0.5 leak for each diary size. At a 0.8 leak it recovered 4/10 at 2,203 people by eight days and 5/10 at 1,102 people by nine days. With nothing planted it met in 0/10 at both sizes. The source's skipped-day primary uses a different history. Its supplied seven-day simulation cannot fit either calendar. [Reports and sources](../exchange/WEEK10_RETURN.md).

### Round 41 · Can diary 0039 check the history result at prompt resolution?

All 28,027 records used beep 1. Seven of 28,020 observed person-days contained two records with that same beep. The released date and beep fields cannot order the two responses on those days. A second prompt-level estimate would depend on an assumed order for tied records. The daily-mean comparison is the only reading available here. [Clock audit](../exchange/r48/W10-SEN2-PID1-0039-prompts.md).
