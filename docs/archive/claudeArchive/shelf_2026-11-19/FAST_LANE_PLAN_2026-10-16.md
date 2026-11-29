# Fast lane: run more, sooner, and cost it

*Analyst plan for the curator and the Sounding Line and Ghost Scale coding agents, 16 October 2026. Written in the theory and analyst thread. It proposes and costs; it launches nothing.*

> **Superseded the same afternoon.** For Sounding Line, use `claude/SOUNDING_LINE_DRIVE_PACKET_2026-10-16.md`; for Ghost Scale, `claude/GHOST_SCALE_ADDENDUM_2026-10-16.md`. One correction: this plan's "inside the $43.35 still approved" was wrong. Gear 3 approvals are per campaign, so new work needs its own approval. The packet's section 9 has it.

**The curator's request (11:56 PDT):**
- **Gear 3:** "Can we just queue up all [...] of our questions in this space and quickly do checks on all of them on gear three? How much would that even cost?"
- **Gear 2:** "we still have gear two open [...] I want that queued up as well."
- **Pace:** he wants to move faster ("faster, faster"), ahead of the IHFES talk on Thursday 22 October.

**State read:**
- **Sounding Line** `c95dff4ad`: Stage 14 closed, Stage 15 open, no active scientific worker, $43.35 of the campaign left.
- **Ghost Scale** `50e28a6f7`: V23's scientific queue is idle and stalled, with 36.5 of 90 CPU-hours used.
- **ToMpathy:** `codex/0.3-engine` `82789fd`.

## 1. The diagnosis: gates, not compute, are the constraint

**Sounding Line.**
- Every real-data family in the 14 October spec (F1 to F13) waits on three things before it can run:
  - the pinned engine;
  - a matching Ghost twin, which supplies the planted-signal controls and calibrates the stopping rule;
  - natural-data admissions.
- The twins aren't built, so only the transcriber batteries ran. Stage 15's other work went into seven versions of the profile repair, health checks and preparation.
- The literal questions can't be admitted on natural data because no independent reference labels exist (`F4_NATIVE_READINESS.md`).

**Ghost.**
- Gear 2 allows three single-thread CPU workers on the curator's machine, shared with Sounding Line, which has priority.
- Six items are held on caps or failures:
  - the "together" theorem (N1);
  - diagnosticity weights (N2);
  - corrections (N3);
  - value recipes (N4);
  - stated against revealed (N7);
  - the irrelevant-cost null (R3).
- The queue is idle, and no confirmation has run.

**Compute is cheap.** Section 4 shows the whole question set costs roughly $90 to $130 on Gear 3 at today's prices, and most of the Gear 2 lane costs nothing.

**What actually unlocks speed** is three curator decisions (section 6):
1. a descriptive lane;
2. a cloud CPU path for Ghost;
3. Gear 3 spend.

## 2. The descriptive lane (curator decision 1)

**What it is.** Families run now on data already held, before twins and engine admission exist. Their results carry a **DESCRIPTIVE** label.

**Rules:**
- Freeze the code and comparators per card before outcomes are read.
- Report the whole specification curve.
- Retain failures.
- Never promote, and never use a result as an admission witness.

Anything promising goes back through the full gates for confirmation on the locked holdouts. This is the exploratory and confirmatory split ([Nosek et al. 2018](https://doi.org/10.1073/pnas.1708274114)), made explicit, not a relaxation of what counts as confirmed.

**Time box.** Each card gets about three hours of agent time. If it blocks on something missing, record the block and move to the next card rather than repairing indefinitely. Stage 15's seven profile-repair versions are the pattern to avoid.

## 3. Gear 2 queue (local, $0, can start today)

All cards use CoAuthor's replayed decisions, the same chronological cutoffs as Phase 0, writer-resampled intervals, and a within-writer shuffled control where a writer-specific claim is made. All results are DESCRIPTIVE.

### D1. A population model with content features

- **Why it's first.** It is the curator's "better results", and it's the engine's shared starting point.
- **Question.** How much does the suggestion's content, read against its context, improve forecasts of what writers do with it?
- **Evidence it should.** In GitHub Copilot telemetry from 535 programmers, acceptance prediction reached an AUC of 0.780 with prompt and suggestion features, but only 0.631 without the suggestion features. Adding programmer identity moved it to 0.795, under a changed data split ([Mozannar et al. 2024](https://arxiv.org/html/2306.04930v3)).
- **Method:**
  - Start from the Phase 0 backbone's features.
  - Add:
    - the stored MiniLM embeddings of suggestion and preceding context;
    - their cosine similarity;
    - suggestion length and menu position;
    - novelty against the document;
    - session state (recent accepts, time since the last request).
  - Fit a regularized logistic model and a gradient-boosted model, each forecasting every decision from strictly earlier sessions.
  - Then add partially pooled writer offsets on top.
- **Comparators:** population rates, and the Phase 0 backbone.
- **Prediction:**
  - The content model beats the backbone by at least 0.01 half-Brier overall.
  - Writer offsets add less than 0.01 on top.
- **Meaning:**
  - If both hold: overall accuracy was limited by missing content, and personal signal really is small.
  - If content adds nothing: CoAuthor's handling is dominated by state, not content.
- **Cost:** 1 to 3 CPU-hours.

### D2. Are suggestion menus near-ties?

- **Question.** Nothing beats a uniform guess at predicting which offered suggestion a writer picks. Is that because the suggestions are near-equivalent samples from the same model?
- **Method:**
  - For menus with more than one suggestion, compute within-menu dissimilarity: the mean pairwise cosine distance of the suggestions' embeddings.
  - Fit the content choice model.
  - Report the log-loss gain over uniform by dissimilarity quintile.
- **Prediction:**
  - Gain near zero in the most similar quintile.
  - Positive gain in the most dissimilar quintile.
- **Meaning.** If confirmed, the null is a property of near-tie menus: low-diagnosticity marks, as the 14 October noise discussion predicted. It is not a reader failure.
- **Cost:** under 1 CPU-hour.

### D3. Reversal timing: impulse, flow-state or near-tie

- **Question.** When writers accept a suggestion and later delete or rewrite it, were those accepts fast or slow?
- **Method:**
  - For accepted suggestions, record whether the accepted span survives to session end, and how much of it is later edited.
  - Plot the reversal rate against decision latency, standardized within writer.
  - Fit a model with content features as covariates.
- **Predictions:**
  - **The curator's flow-state account:** fast accepts that don't serve the larger goal get reversed on review. Reversals rise at short latencies.
  - **The near-tie account** ([Konovalov & Krajbich 2019](https://dlab.sauder.ubc.ca/sjdm/journal/18/181101/jdm181101.html)): slow choices are the ones reversed. Reversals rise at long latencies.
  - A U shape means both are present.
- **Meaning.** This decides whether "fast choices count more" measures endorsement or impulse in this domain, before the engine's diagnosticity weight is trusted.
- **Cost:** under 1 CPU-hour.

### D4. Corrections as preference records

- **Question.** Do content corrections reveal a direction that predicts later choices, when housekeeping corrections don't?
- **Method:**
  - Classify accepted-then-edited suggestions deterministically, following the surface-against-meaning split in the revision literature ([Sommers 1980](https://openlab.citytech.cuny.edu/fywpd/files/2019/01/sommors-revision-strategies.pdf)):
    - **housekeeping:** small character edit distance, a single word, or punctuation;
    - **content:** an embedding shift above a frozen threshold, or a clause added or removed.
  - Fit the half-space model: each content correction says the writer prefers "after" over "before".
  - Pool the directions, then score later choices among offered options by their projection onto the writer's direction.
- **Prediction:**
  - Content corrections beat uniform on later choices.
  - Housekeeping corrections don't.
- **Cost:** 1 to 2 CPU-hours.

### D5. The leapfrog inside a session

- **Question.** As more of a session is AI-written, where does the writer remain identifiable?
- **Method.** Bin sessions by AI share, the fraction of final text from accepted suggestions. Identify the writer of held-out sessions among the 61 from three channels:
  1. final-text character n-grams;
  2. human-typed text, matched for length;
  3. selections and timing (handling rates, latencies, edit patterns).
- **Predictions:**
  - Channel 1 falls with AI share. That's expected and trivial.
  - Channel 3 holds.
  - **The non-trivial one:** channel 2 becomes less distinctive per word as AI share rises.
- **Meaning.** If channel 2 falls, delegating the middle changes the writer's own prose within the session, not only the mix.
- **Privacy:** report aggregates only; publish no identification model.
- **Cost:** 1 to 2 CPU-hours.

### D6. Revealed attention: considered against not considered

**Question.** Separate not attending from attending and rejecting, as economics does with consideration sets. Economists recover preferences and what was attended from choices alone:
- [Masatlioglu, Nakajima & Ozbay 2012](https://econ.umd.edu/publication/revealed-attention);
- the random attention model, [Cattaneo et al. 2020](https://arxiv.org/abs/1712.03448v3).

**Method:**
- Map CoAuthor's handling classes onto "no engagement" and "engaged then rejected" from the replay's event definitions. Record the mapping.
- Fit a two-stage model. Whether a suggestion is considered depends on context: typing speed, time since request, session phase. Choice among considered suggestions depends on content.
- Compare it with the one-stage model.

**Predictions:**
- The two-stage model improves log loss.
- Consideration depends mostly on context.
- Some content features that looked like preferences in the one-stage model move into consideration.

**Cost:** 1 to 2 CPU-hours.

### D7. Attention decomposed (F11, descriptive)

- **Question.** Does dwell time on a suggestion split into three terms:
  - **preference:** dwell predicts acceptance;
  - **information:** longer dwell on novel suggestions at equal acceptance;
  - **cost:** dwell shrinks late in a session?
- **Method:** as specified in the 14 October Sounding Line spec, F11.
- **Prediction.** The information term adds prediction beyond preference.
- **Cost:** under 1 CPU-hour.

### D8. Stated purposes on Wikipedia (F6, descriptive)

- **Question.** Does a stated purpose (the edit summary) help explain an edit most when the diff itself says little?
- **Data:**
  - The labeled edits of [Yang et al. 2017](https://aclanthology.org/D17-1213/), which annotated Wikipedia revisions into 13 intent categories, if their labels are obtainable.
  - Otherwise, summary-derived categories, with that limitation stated.
  - Plus full histories of five project-subject articles, fetched with the engine's adapter (serial API calls): "Empathy", "Theory of mind", "Affective neuroscience", "Jaak Panksepp" and "Aesthetics".
- **Method.**
  - Predict the intent category from diff features alone, from the summary alone, and from both.
  - Stratify by diff size.
  - Then predict each editor's next intent from their history.
- **Prediction.** The constructed-world result from Ghost's stated-purpose family (up to 0.64 nats at the root when leaves are sparse) predicts the summary's value is largest for small diffs.
- **Why it matters.** This is the Le Mans candidate: public data, checkable by anyone.
- **Cost:** 2 to 4 hours, mostly serial fetching.

### D9. Pooling and preference stylometry on panels (F1 and F9, descriptive)

- **Data:** Community Alignment and DICES-350, both already intaken.
- **Pooling curves (F1).** Measure how individual prediction improves with each person's number of records.
- **Preference stylometry (F9).** Identify a person among others from their choices alone. Predicted: well above chance, far below chess.
- **Meaning.** Together these give the global tab a second real curve, from a domain where menus differ in content.
- **Cost:** 1 to 3 CPU-hours.

### D10. Embeddings for new datasets (local GPU)

- **What:** MiniLM encodings for the panels, and for samples of WildChat (200,000 user turns) and DiffusionDB (200,000 prompts).
- **Where:** local GPU, under an hour. No Gear 3 needed.

## 4. Gear 3 queue, costed

**Prices checked 16 October:**
- **Anthropic batch:**
  - Claude Haiku 5.5: $0.05 per million input tokens and $0.25 per million output tokens.
  - Claude Sonnet 5.5: $1 and $5.
  - Batches hold up to 100,000 requests or 256 MB, most finish within an hour, and they expire at 24 hours ([pricing](https://platform.claude.com/docs/en/about-claude/pricing), [batches](https://platform.claude.com/docs/en/build-with-claude/batch-processing)).
- **Modal** ([pricing](https://modal.com/pricing)):
  - L40S: about $1.95 an hour.
  - CPU: about $0.047 per physical core-hour, where a physical core is 2 vCPU.
  - Memory: about $0.008 per GiB-hour.
  - The Starter plan includes $30 a month in free credits.
- `gear3.py` adds a 1.4 safety factor.

| Card | What it answers | Assumptions | Forecast with safety factor | Wall-clock |
|---|---|---|---|---|
| **G3-A. Haiku literal pass over CoAuthor** | Literal option and correction features (Q1, Q3, Q4, Q5, Q7 on options; Q8, Q9 on content corrections) for D1, D4 and the corrections family | About 80,000 option inputs × 5 questions, plus about 5,000 correction pairs × 2, giving about 410,000 calls; about 520 input and 15 output tokens each. The agent counts actual deduplicated inputs first | **about $17** | under a day (5 batches) |
| **G3-A0. Haiku constructed batteries** | Whether Haiku passes the same 200-item batteries, before G3-A | 9 questions × 200 items | **under $0.10** | an hour |
| **G3-B. Sonnet audit slice** | Agreement on 5% of G3-A inputs, as one input to natural-data reference labels; not truth by itself | About 20,000 calls | **about $17** | hours |
| **G3-C. Ghost on cloud CPU** | The held families: N1 first, then N3, N2, N7, N4, R3; the CoAuthor twin (T1); confirmations | About $0.04 per single-thread worker-hour (half a physical core, 2 GiB); 200 to 500 CPU-hours | **$11 to $28**, possibly inside Modal's free credits | hours once ported |
| **G3-D. Chess slice** | Deviation classes and the stylometry positive control (F7, F9) | One CC0 Lichess month, players with at least 200 clocked games, parsed locally; Maia-2 inference on 20 to 50 million positions; existing engine evaluations only | **$2 to $6** | hours |
| **G3-F. Contingency: local-model literal pass on Modal** | Only if Haiku fails its batteries | Qwen 3.5 9B with vLLM on an L40S, about 15 calls a second | **about $21** (9B); about $60 (27B) | 8 to 24 hours |

**Totals:**
- **Inside the $43.35 still approved:** G3-A0, G3-A, G3-D and a first G3-C slice, about $35.
- **Everything,** with the Sonnet audit and the 9B contingency: about $90. With the 27B contingency instead: about $130.

**Not worth Gear 3:**
- Rerunning the 27B reader as a judge (it lost to base rates, and calibration didn't rescue it).
- More profile generation (the profiles exist; their test is blocked on a Ghost witness, not on money).

## 5. Ghost Scale

- **G1. Unstall.** Finish the dispositions and the frozen confirmation order for the four nominated families: suspicion against signature, withdrawal cost, stated-purpose cue and projection correction. The curator has already poked the agent.
- **G2. A cloud CPU path** (curator decision 2).
  - **What to wrap.** V23's worker is pure Python (NumPy, SciPy, pymdp's legacy API, a committed `uv.lock`). Wrap it in a Modal function, or run it on one rented Linux machine.
  - **Identity rules.** Keep the replay and independent-check rules. Start with N1, and require a byte-matching replay before scaling.
  - **Why N1 first.** The essays' anti-capture claim rests on that card.
- **G3. A new family: the delegated middle.**
  - **Setup.** Makers hand a share of their middle (the subgoals between their top goal and their actions) to a shared generator that has its own preferences.
  - **Measure:**
    - the personal signal left in artifacts;
    - readers attributing the generator's preferences to the maker;
    - growth of the makers' own expertise when they delegate;
    - preference drift toward the generator through the association route.
  - **Prediction.** When the generator sees only the maker's stated top goal, the artifact's middle carries no more information about the maker's deeper goals than the statement did (the data processing inequality). Corrections widen that channel.
  - **When.** Spec it after N1 runs.

## 6. Decisions for the curator, with words to paste

Each is optional and independent.

**1. Descriptive lane (Sounding Line).**
> "Descriptive lane authorized, 2026-10-__: run cards D1 to D10 of `claude/FAST_LANE_PLAN_2026-10-16.md` at Gear 2 on data already held, before Ghost twins and engine admission. Label every result DESCRIPTIVE, freeze code and comparators per card, report full specification curves, never promote or use as an admission witness. Time-box each card to about three hours of agent effort."

**2. Ghost cloud CPU.**
> "Ghost Gear 3 authorized, 2026-10-__: build a cloud CPU path for V23 workers (Modal or one rented Linux VM), preserving replay and independent-check identity. Start with N1. Spending cap $__ total; per-run approval as in Sounding Line's Gear 3 rules. V23's CPU-hour ceiling for cloud-run packets is raised to __ hours; local Gear 2 limits are unchanged."

**3. Gear 3 spend (Sounding Line).** `gear3.py` requires your words and date per use, plus a final approval request before cumulative spend passes $10.
> "Gear 3 approved, 2026-10-__: G3-A0 Haiku constructed batteries; if they pass, G3-A Haiku batch literal pass over deduplicated CoAuthor inputs, forecast $17, cap $20. I accept sending deduplicated CoAuthor inputs to the Anthropic API for this pass. G3-D chess slice, cap $6."

**4. Optional.** Unlock one $35 tranche now, ahead of a major positive, for G3-B and the rest of G3-C.

## 7. Timeline to Thursday

| Day | Sounding Line | Ghost | ToMpathy |
|---|---|---|---|
| Fri 16 | Decision 1; D1 to D3 | Unstall; decision 2 | Preview spec handed over; badges and labels |
| Sat 17 to Sun 18 | D4 to D6, D10; G3-A0 | Cloud port; N1 pilot | Deviation map; technique notes |
| Mon 19 | D7 to D9; G3-A if approved | N1 at scale | T1 extensions; global tab with the real curve |
| Tue 20 | One-page digest of descriptive results | N3 fix; T1 twin start | Five unseen pages, end to end |
| Wed 21 | Freeze | Freeze | Rehearsal; cached real runs as backup |
| Thu 22, 05:00 PDT | Talk | | |

## 8. Pre-mortem

| Failure | Guard |
|---|---|
| Descriptive positives that won't replicate | Frozen code per card, full curves, no promotion, confirmation on locked holdouts |
| CoAuthor exposure and licensing | Label exposure; API transfer only by decision 3's explicit words; aggregates only in public |
| Agents spend the week on operations, not science | The three-hour time box per card; blocks are recorded, not repaired indefinitely |
| The Ghost port breaks replay identity | One family first; byte-matching replay before scale |
| The demo week starves the machine | ToMpathy rehearsal has priority Wednesday; research yields |
| Haiku fails its batteries | The G3-F contingency, or local Qwen for the slice |
| Results look good because content features leak the outcome | Features are computed from the menu and the text before the choice only; the before-choice cutoff is checked in code |

## Sources

- **Repositories:**
  - Sounding Line `c95dff4ad`: `docs/design/stage-15/README.md`, `CONTINUATION.md`, `F4_NATIVE_READINESS.md`, `results/phase_2_4_stage_15/PHASE0_REPORT.md`, `runners/gear3.py`.
  - Ghost Scale `50e28a6f7`: `AGENTS.md`, `docs/versions/v23-research-division/CHECKPOINT_2026-10-16.md`, `CONTINUATION_REPORT.md`, `pyproject.toml`.
  - ToMpathy `82789fd`.
- [Anthropic pricing](https://platform.claude.com/docs/en/about-claude/pricing)
- [Anthropic batch processing](https://platform.claude.com/docs/en/build-with-claude/batch-processing)
- [Modal pricing](https://modal.com/pricing)
- [Mozannar et al. (2024), when to show a suggestion](https://arxiv.org/html/2306.04930v3)
- [Konovalov & Krajbich (2019), response times and preference strength](https://dlab.sauder.ubc.ca/sjdm/journal/18/181101/jdm181101.html)
- [Sommers (1980), revision strategies](https://openlab.citytech.cuny.edu/fywpd/files/2019/01/sommors-revision-strategies.pdf)
- [Masatlioglu, Nakajima & Ozbay (2012), revealed attention](https://econ.umd.edu/publication/revealed-attention)
- [Cattaneo et al. (2020), a random attention model](https://arxiv.org/abs/1712.03448v3)
- [Yang et al. (2017), edit intentions in Wikipedia](https://aclanthology.org/D17-1213/)
- [Nosek et al. (2018), the preregistration revolution](https://doi.org/10.1073/pnas.1708274114)
