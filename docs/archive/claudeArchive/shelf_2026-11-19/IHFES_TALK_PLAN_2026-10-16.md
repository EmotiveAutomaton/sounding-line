# IHFES Lunch'n'Learn: talk plan

*Analyst plan, 16 October 2026, for the talk on Thursday 22 October. Planning only: the slide outline and spoken text come after the decisions in section 9 are settled. Abraham writes the spoken text himself.*

## 1. The booking, from the mail

- **When:** Thursday 22 October, 13:00 Irish (IST, UTC+1) = **05:00 PDT**. 30 minutes plus 15 of Q&A, hard stop 13:45 so people can eat.
- **Where:** Microsoft Teams on HSE's tenant. Tony Hoey (HSE) sent the link on 13 October; that email is still unread.
- **Who:** 10 to 40 IHFES members, practitioner-heavy, healthcare-weighted. Fluent in automation complacency, vigilance and situation awareness; not in active inference, predictive processing or philosophy of art.
- **Recorded** for the IHFES YouTube channel. Everything said is permanent and public.
- **Advertised title (the contract):** *The Generative Crash: why AI content feels dead, and what that breaks in review and learning.* The blurb promises: the attention drop on learning content is AI-made; reading minds from artifacts as reverse-engineering an absent maker's decisions; generative output as fluent on the surface and unrecoverable underneath; then practice: review workflows that depend on engagement AI switches off, and skill formation that depends on decisions AI never made.
- **Host intro** will read the August bio (Boeing title, "preprint, interactive essay, and open-source tooling at abrahamhaskins.org"). ToMpathy isn't named in it.
- **TSC was withdrawn on 27 September**, so this is the first public showing. The only existing deck is the 12-slide Boeing hour version (Generative_Crash.pptx). Per the 11 September inventory, most of this talk already exists in it: slide 4 (the eyes-slide-off hook, nearly intact), slide 5 (appreciation as inverse inference, sharpen to inverse planning over artifacts), slides 6 and 7 (the label-swap evidence and the crash, rewritten as non-invertibility) and slide 8 (review and education failure modes, recast toward healthcare). The new work is the pyramid pictures, one honest-science slide, the demo and the close.

## 2. Why the essays can't be the spine

The three ToMpathy essays run 535, 992 and 1,712 words: 3,239 in all, about 22 to 25 minutes read aloud at 130 to 150 words a minute, before ToMpathy shows a single reading. The Core values essay alone is 11 to 13 minutes. Their arc (alignment, extinction stakes, Panksepp's drives) is also a different talk from the one advertised. Mine them for the pyramid metaphor and the pictures; don't walk them.

## 3. Proposed shape: the advertised talk, with ToMpathy as the last act

| Time | Beat | On screen | Grounding |
|---|---|---|---|
| 0:00-3:00 | **Hook.** The moment your eyes slide off a paragraph once you suspect a machine wrote it (your own recorded line from Gate 1, `docs/gates/gate1/CALIBRATION_03.md`, if you want it personal). Same picture, different label: rated lower on everything, worth and profundity most. Optional live version: show one grey-bordered essay picture, say it's AI-made, ask the room what changed. | Title; one evidence slide (Boeing slide 4) | Bellaiche et al. 2023 |
| 3:00-9:00 | **How reading works: the post-it pyramid.** The maker's steps along the bottom, the goal at the tip. Reading is running your own process and noticing where the maker departed from it. Expertise fills whole blocks at once; the top block explains everything below it. | Essay pictures G0, G2, G3 | Baker, Saxe & Tenenbaum 2009 own inverse planning; artifacts as frozen behavior is the extension |
| 9:00-14:00 | **The crash: legible and empty.** Labeled: the reader drops it at the first look, which is the reader correctly estimating nobody's there. Unlabeled: the reader builds a maker who was never there and walks away feeling finished. One honest-science slide (section 4). | G11, G12; Ghost plate 03 as the evidence slide | Boeing slide 6 label-swap evidence; Ghost E1, E37, E2, E39/E54, E55; Sounding Line real-text status |
| 14:00-20:00 | **What it breaks.** Review: the label decides which way a reviewer fails. Labeled, the engagement the job depends on switches off (complacency). Unlabeled, they invent a maker and trust it (miscalibrated trust). In the model, a surface-quality check catches nothing and asking who made it and why does better (plate 25). Learning: skill is built by reconstructing other people's decisions, and there are none to reconstruct. Endoscopists' unassisted adenoma detection fell from 28.4% to 22.4% after AI-assisted colonoscopy became routine at their centres. | Boeing slide 8 recast; Ghost plate 25 | Parasuraman & Manzey 2010; Lee & See 2004; Budzyń et al. 2025 |
| 20:00-27:00 | **One affordance: ToMpathy.** Attention as departures; the goal tree as the pyramid; the badges as appropriate-reliance design. Then Wikipedia's *Human factors and ergonomics* history: pseudonymized editors, content corrections as goal protection, edit summaries as stated goals. Values: one sentence. | Live or cached real runs; a screenshot slide as last resort | 0.3 research preview (P0) plus the existing history action |
| 27:00-30:00 | **Close.** One claim, one study anyone with a panel can run, one practical line, links. | One slide | Prediction 3; "reason, not origin" as a hypothesis |

About seven or eight slides, and half of them are pictures already planned for the essays. The demo is the elastic segment: cut it at 27:00 whatever is on screen.

## 4. The honest-science slide

Constructed worlds with known answers, no human data; quote directions, never sizes:
- **The drop.** Honestly labeled, goal-empty machine content is dropped at the first look, and goal recovery sits at chance (V1, E1). The repo now reads that drop as protective: a correctly low estimate of how much maker there is to read (V5; READING_INTENT §10, H1).
- **Legible and empty** (V6, E37, the finding the hypothesis store calls genuinely the theory's). On familiar-looking content with no recoverable maker, simulated readers end 76% settled at 0.38 accuracy; on human work, 100% settled. No randomly parameterised reader reproduces it. Plate 03 shows it and has a reviewed title.
- **The false label** (E2). A believed human label on machine work moves readers away from the truth. Direction only: it's mostly architecture, and an independent rebuild got it about 15 times smaller.
- **The labeling scheme I proposed didn't help, twice** (E39, E54).
- **A surface-quality filter did nothing** (0.826 against 0.827 with no filter); **asking who made it and why cut damage 23%** (V10, E55). Mostly a property of how the reader was built.

Pre-empt the two questions this room will ask: "you built it to agree with you" (plate 22 shows how much of each finding survives random settings, and the look cost was recalibrated so E1 wouldn't come back null, which is logged), and "where's the human data" (none; that's what the 2 × 2 study is for).

Real human text, one sentence: why a student revised a sentence is recoverable from the before-and-after text, narrowly (48% against 25% chance from four options, 616 events, replicated at 48.05% in a preregistered rerun, L141), but a 19-feature string-diff classifier still beats the AI reader at it (0.547 against 0.481), and a simple training-frequency baseline beats the model readers at predicting what writers do with AI suggestions (0.321 against 0.388 for the 27B reader on the primary score; Gear 3 report). That is why every ToMpathy estimate wears a badge. Don't call 0.232 a "floor" on a slide: it's what the text-blind control read, and chance is 0.25.

**Make "unrecoverable underneath" precise.** Your own data says it's too broad as worded. What was decided can survive into the text, even model-written text (executed instructions read at 0.86 against 0.22 for uninstructed twins, L146 and L148). Who chose among alternatives and who approved doesn't: selection and veto read at exactly 0.50 from the product, and at 0.975 and 1.0 with the process log (L160; constructed, model-written corpora, 40 items each, so only large effects were detectable). The repo's own words: contribution is auditable and not inferable from product. That's the review line for this room: if a sign-off depends on who decided and who approved, record it, because nobody can read it off the document. It pairs with Ghost plate 25 (ask who made it and why, not how good it looks).

## 5. Cut on purpose

- The Sounding Line stage arc and Ghost's version history: one honest sentence each.
- Drives, set points and this week's vocabulary. It changed again today; don't freeze it on a recording.
- Alignment and extinction: one closing breath at most.
- CoAuthor text on screen (the driver bars it in public; the aggregate result in section 4 is fine).
- The payoff map, two readers and the makers panel: not on the talk's critical path.
- A live run on a page the audience picks: up to three minutes of dead air on Teams, and possibly a reading of someone in the room.

**What the talk needs from the engine:** P0 (research preview with banner and badges) and the existing Wikipedia history action. Nothing in P1 is on the critical path.

## 6. Pre-mortem

What would have to be true for this to go wrong:
- **Nobody writes the talk.** The fast-lane plan and the ToMpathy driver schedule five days of engine and research work and no hours of talk prep. Agents can build the engine; only Abraham can write and rehearse this.
- **The engine isn't ready, or stalls live.** Tuesday night is the gate. If P0 isn't solid, present cached real runs and screenshots. The talk survives because the demo is the last act, not the spine.
- **Teams.** As an external guest on HSE's tenant, presenter rights aren't guaranteed. A 360 px side panel in a compressed share is unreadable on YouTube: widen the panel, zoom Chrome, and test a share with Tony.
- **5am.** Rehearse once at the real hour. Pre-warm models and open cached runs by 04:30.
- **The site.** The intro sends people to abrahamhaskins.org and the demo runs on the essay. On 16 October the live page still says "tens of thousands" of cortical columns and shows no correction notice. Whether the 2 October bibliography fixes are applied couldn't be confirmed from here.
- **This week's theory gets recorded.** Keep the values layer to one sentence and no taxonomy.
- **A reused Boeing slide carries a bad quote.** The deck predates the 2 October quotation check; re-verify any quotation on a slide that comes across.
- **A simulation plate reads as a human finding.** Plates 03 and 25 are titled in the second person about people ("You do not notice when AI work leaves you confidently wrong"; "you identify human work most easily by trying to connect with the maker's intent"). Both are simulated readers. Put the tier chip on them, or retitle, before they go on a recording.
- **Repo links land on queue status.** The Ghost README now opens on V23 queue status with no findings, and Sounding Line's on stage status. Put the Ghost walkthrough and the ToMpathy release page on the links slide, not repo roots. Sounding Line's CITATION.cff, which GitHub shows under "Cite this repository", still calls the project an intent detector, against its own README; its README also says production route reads "at chance" when five surface statistics read it at 0.48 against 0.20 (L154).
- **The repo contradicts the hook.** Ghost's FINDINGS.md lists "Readers do not disengage from machine-made content. They keep paying." without the empty-versus-foreign qualifier that READING_INTENT §2 and EVIDENCE.md attach. Anyone following a link reads that as contradicting the opening line. A one-line fix for the Ghost agent before Thursday.

## 7. Dissent

- **Logic, the irony question.** An LLM-written reading of a maker is itself fluent with nobody behind it: legible and possibly empty. Someone in an HF room will see it. The badges are the answer; saying it first is the strongest line available.
- **Data protection.** In an Irish room, "core values of a named author" draws an Article 9 question (inferred special-category data). The driver's answers cover it: local-only processing, pseudonymized editors, no per-person exports, no AI-use verdicts about people.
- **Human factors.** An elegant, confident panel is an authority cue, and fine print doesn't undo automation bias. The badges and "untested" defaults are the design response; present them as the HF move they are.
- **Human factors, the literature gap.** This room will hear the false-label result and the stale-detector plates as miscalibrated trust and complacency. Ghost's EVIDENCE, READING_INTENT and FINDINGS cite none of that literature (Lee & See 2004; Parasuraman & Manzey 2010). Make the mapping yourself on the slide; it's the bridge this audience already owns.

## 8. Likely questions in this room

- **"So what do we do in our review workflows now?"** Record the decision trail: who chose among options and who approved is auditable and not inferable from the document (L160). Beyond that, a hypothesis rather than a finding: in the simulation, labels of origin didn't restore the inference, so the candidate is labels of reason (what the draft was trying to do), which is untested.
- **"How would you know any of this is true for people?"** The 2 × 2 label study: true origin by label, readers say what the maker was trying to do and how sure they are. Prediction: on model-made work, a human label raises confidence and lowers agreement between readers.
- **"Isn't this just inverse planning?"** Yes, Baker, Saxe and Tenenbaum own the inversion. The extension: artifacts as frozen behavior, the maker living in what the reader's own process fails to predict, and non-invertibility as the failure case.
- **"Is it safe to profile authors?"** Section 7's data-protection answer.
- **"Isn't detection the answer?"** Detectors err unevenly: one widely cited study found non-native English essays flagged as AI-written far more often than native ones (later work disputes how general that is). That's why ToMpathy ships no statistical source signal and no verdict words about people.

## 9. Decisions for Abraham

1. **Which talk.** The advertised Crash talk with ToMpathy as the last act (this plan), or a ToMpathy walkthrough with the crash as setup.
2. **Live or cached.** Live research-preview runs with cached fallback, or cached real runs with one live run started early as proof it's real.
3. **Register.** The essays' voice is built for a tooltip someone chose to open; this is a recorded call on HSE's Teams. Keep the humor and directness; decide on purpose about profanity, the Mein Kampf and pipe-bomb examples, and "everyone dies".
4. **The ask.** One, said twice: the 2 × 2 label study for anyone with a panel; practitioners running AI-assisted review or training telling you where this breaks; or Irish contacts.

## 10. Days to Thursday

- **Fri 16:** settle section 9.
- **Sat 17:** outline to slides (essay pictures, Boeing slides 4 to 8, Ghost plates 03 and 25).
- **Sun 18 to Mon 19:** spoken openings and closings per slide; email Tony for presenter rights and a share test; bio update to Marie if wanted.
- **Tue 20:** full timed dry run on cached runs; the live-or-cached gate that night.
- **Wed 21:** rehearsal at 05:00 with the engine; Teams share test.
- **Thu 22:** models warm and runs open by 04:30; join at 04:45.

## Sources

- Mail: Marie Ward thread (August to September; blurb, bio, format, reschedule), Tony Hoey's Teams invite (13 October), TSC withdrawal (27 September).
- Project: `claude/TOMPATHY_ESSAYS_v4_CITED_2026-10-16.md`, `claude/TOMPATHY_ESSAYS_REVIEW_R4_2026-10-16.md` (word counts), `claude/TOMPATHY_DRIVER_2026-10-16.md`, `claude/FAST_LANE_PLAN_2026-10-16.md`, `claude/PROJECT_ASSESSMENT_2026-10-13.md`, `claude/TOMPATHY_ESSAYS_PICTURE_PROMPTS_v2_2026-10-16.md`; the 11 September talk-framing chat.
- Repos at today's heads: ToMpathy `main` 29728fa and `codex/0.3-engine` 82789fd; Sounding Line c95dff4; Ghost Scale b30e7d0.
- [Bellaiche et al. 2023, Cognitive Research: Principles and Implications](https://link.springer.com/article/10.1186/s41235-023-00499-6)
- [Budzyń et al. 2025, Lancet Gastroenterology & Hepatology (repository copy)](https://wrap.warwick.ac.uk/id/eprint/191005); figures via [ASCO Post](https://ascopost.com/news/august-2025/routine-ai-assistance-may-lead-to-loss-of-skills-in-endoscopists-study-shows/)
- Parasuraman, R., & Manzey, D. H. (2010). Complacency and bias in human use of automation: An attentional integration. *Human Factors*, 52(3), 381-410. [doi:10.1177/0018720810376055](https://doi.org/10.1177/0018720810376055)
- Baker, C. L., Saxe, R., & Tenenbaum, J. B. (2009). Action understanding as inverse planning. *Cognition*, 113(3), 329-349.
- Lee, J. D., & See, K. A. (2004). Trust in automation: Designing for appropriate reliance. *Human Factors*, 46(1), 50-80. [doi:10.1518/hfes.46.1.50_30392](https://doi.org/10.1518/hfes.46.1.50_30392)
- Ghost Scale plates: `figures/walkthrough/03_legible_and_empty.png`, `25_a_defence_that_works.png`, `22_how_much_is_the_theory.png` (1568 x 928, rebuildable from committed data with `scripts/make_walkthrough_plates.py`); `docs/theory/READING_INTENT.md` §10 H1; `FINDINGS.md` line 1399.
- Sounding Line: `results/gear3/G3-S10-READER-1/REPORT.md`; `results/phase_2_4_stage_15/PHASE0_REPORT.md`; `results/g129b/verdict.json` (L141); `results/g159/verdict.json` (L146); `results/g168r/verdict.json` (L160); README (choice recovery).
