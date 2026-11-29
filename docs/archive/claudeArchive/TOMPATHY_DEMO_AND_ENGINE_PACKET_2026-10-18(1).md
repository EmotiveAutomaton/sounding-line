# ToMpathy packet v2, 18 October: live demos on the example essay, then directed search

*Spec sheet for the ToMpathy agent. It replaces the 10:40 version of this packet. It runs from handoff to Sunday 25 October. Every decision is made here. Return to the curator only on the triggers in section 5.*

**What changed from the 10:40 version:**
- demos use the 481-word example essay, not the art essay;
- the example gets a real engine reading beside its authored illustration (A4);
- a faster live pin with its own receipts moves forward from Track B (A5);
- the freeze moves to Tuesday 20:00 (A7);
- B11 adds the maker's whole-work teardrop, the "you are here" inset.

## 0. How to run this

- **Two tracks.**
  - **Track A** is the demo for the IHFES talk on Thursday 22 October at 05:00 PDT. Its gate is **Tuesday 20 October, 20:00 PDT**.
  - **Track B** is post-talk engineering. It starts **Thursday 22 October, 07:00 PDT**.
  - Before Thursday, B items may be designed but not merged into the demo checkout.
- **The engine package and the capture path freeze at Tuesday 20:00, until Thursday 07:00** (A7).
  - The preview cache key hashes every `.py` and `.yaml` file under `engine/tompathy_engine/` (`admission.implementation_hash`).
  - The cached-load key also digests the whole request, which the extension builds (`src/content.ts`, `src/core/artifact.ts` and the request builder).
  - Before the freeze, changes are allowed: the example re-prepares in minutes.
- **The fixed-Qwen pin stays as it is:** CPU, one thread, `num_gpu: 0`. Its seven battery receipts are bound to it.
  - The new live pin (A5) needs its own receipts before any live page uses it.
- **No scientific admission changes.** Preview stays labelled as preview.

## 1. State on 18 October, 09:45 PDT (`5f3ad0a` on `codex/0.3-engine`)

The October 17 engine packet's items are implemented locally:
- all-question gate, certified fit, feature scale, packet parity, demo fallback, context limits, warm backend, health, privacy, three entries, goal lenses, departures, common-word comparison, payoff, probes, drive honesty, global findings, history and budget handling;
- the deliberate corrections in `docs/ENGINE_PACKET_2026-10-17_IMPLEMENTATION.md` stand.

**Independent checks** (clean Linux clone, no models installed):

| Check | Result |
|---|---|
| Typecheck and build | pass |
| Core tests | 44 of 44 pass |
| Engine tests | 237 pass, 2 skipped. One fails only because `torch` is absent (`test_incremental_preview.py::test_window_cache_survives_interruption_without_leaking_inference_mode`); it should skip |
| Browser, seven demo-path spec files | Of 25: 18 pass, 1 skipped (it needs the engine environment), 6 fail. One failure is a real bug, five are stale tests (A2, A3) |

**The real bug:**
- In the Core values panel, the corner heading (`h2#values-title`, class `essay-section-title`, inside `.section-heading`) covers the top-right value row.
- In the safe example, that row is **RAGE**: hovering it opens nothing.
- Verified with `document.elementFromPoint` at the row's centre at 400 px and at 1440 px.

**The five stale tests** were not updated when the drive diagram was unified:
- `frontend.spec.ts:152`: hovers a value by an accessible name that no longer exists;
- `frontend.spec.ts:413` and `:479`: expect 19 and 9 value rows; there are now 26 and 16, because seven drive rows were added;
- `stability.spec.ts:103`: clicks "Care for others" by a stale name;
- `engine.spec.ts:295`: expects recorded history on `preview-entries.json`, which has preview hypotheses, not recorded events. The same test passes on `revision-t1.json`.

All rows remain reachable by scrolling; checked.

**Batteries** (fixed Qwen, 200 constructed items each):
- Q1, Q3, Q4, Q5, Q7 and Q8 pass at 100%.
- Q9 is disabled: 88% overall, "no" at 76%, family-1 at 52%.

**Art essay preparation** (now retired from the demo; the 17 October 19:39 cache, capture revision `08d9b05c…`, 15,602 words, 328 passages):

| Module | Done |
|---|---|
| Habits | 328 of 328 |
| Departures | 328 of 328 |
| Reader comparison | 64 of 1,312 |
| Payoff | 309 of 3,636 |
| Technique checks | 15 of 100 |
| Goal groups | 1 of 21 |
| Values | none |

- The 06:59 continuation stopped at 07:00:48, about two minutes in, when available memory crossed a 16 GiB floor.
- Each goal call takes about 170 seconds on one thread; prompt evaluation is 80% of it. The live budget is 165 seconds (`serve/app.py`), so on this pin goals can't finish in any live run.

**The tag is out.** `certified-fit-1` has pointed at `5f3ad0a` on the remote since 09:45 Sunday. Ghost Scale Sim was idle, waiting for it; its eligibility window closes **Monday 19 October, 12:00 PDT**.

## 2. Track A: live demos on the example essay (gate Tuesday 20:00 PDT)

**The curator's decision (18 October, 11:01).**
- The art essay is too long for ToMpathy demos. Demos use the bundled example essay, "The door we stopped explaining": nine passages, 481 words.
- Live demos must work for real. He is practising them now.
- The art essay's preparation stops. Keep its partial cache and receipts; don't extend them.

**A1. `certified-fit-1` (done).**
- The tag points at `5f3ad0a`, which contains the certified `_fit`.
- Don't move it or re-tag. Ghost's checker reads it from the remote.

**A2. Fix the value-row hit target.**
- No row may sit under the corner heading or the bottom bar. Use layout spacing, or `pointer-events: none` on the heading's decorative box only if its help button stays clickable.
- **Add a test.** For every `.core-value-row`, after `scrollIntoViewIfNeeded`, `elementFromPoint` at its centre must resolve inside the row. Run it at 360, 420 and 1440 px, in the safe example and in one engine reading.

**A3. Repair the five stale tests and run everything.**
- Update names and counts to the unified drive diagram and keep each test's intent: "all supplied values reachable" still means reachable, now by scrolling.
- Make the torch-dependent engine test call `pytest.importorskip("torch")`.
- Then run the full browser suite (`npm run test:browser`), not a subset, plus `npm test`, `npm run build` and the full engine suite.
- **Zero failures** is part of the Tuesday gate. Save the JSON reports under `evidence/demo/`.

**A4. "Read this text with the engine" on the example.**
- The example page shows authored, fictional interpretations. Add one button to it: **Read this text with the engine**.
  - It sends the same nine passages to the engine in preview mode, through the existing pasted-text path, with a stable source id (for example `tompathy:example-engine`).
  - It shows the real reading in place of the illustration, with the preview banner and badges.
- **Labels.** A toggle switches between the two views, labelled at all times: "Illustration (authored)" and "Engine reading (real, preview)". The audience must never mistake one for the other.
- **Caching.** The exact-input cache stores the engine reading, so a second click loads it in under 2 seconds.
- **Acceptance:** a browser test toggles both views, checks both labels, and verifies the engine request carries exactly the nine passages.

**A5. A live pin that finishes inside the live budget.**
- **Why.** Each goal call took about 170 seconds on the fixed single-thread CPU pin (measured on the art essay), and the live budget is 165 seconds (`serve/app.py`).
  - The example's shorter passages cost less per call, but a few calls will still likely overrun.
  - This is the main reason live demos feel broken. Measure it on the example first.
- **Build** a second, explicitly named pin, `live-gpu-1`:
  - same model and digest;
  - GPU offload (`num_gpu` automatic, with the vision projector on the CPU if VRAM is short);
  - `num_thread: 2`;
  - every other option and every prompt unchanged.
- **Measure first** (seven calls on the example):
  - `prompt_eval_count`, `prompt_eval_cached_count`, `prompt_eval_duration` and `load_duration`;
  - with `OLLAMA_DEBUG=1`, the layers offloaded and where the projector went.
  
  Full offload of the text weights needs about 6 GiB.
- **Run the seven batteries** under the new pin. On a GPU they should take about an hour; measure it. Gates are unchanged, and a failing question stays disabled.
- **GPU etiquette.** Load the live pin only for practice and the talk, with a bounded `keep_alive` (10 minutes). Unload when the launcher closes. Sounding Line's GPU pass needs the card otherwise; never hold it overnight.
- **Fallback.** If the GPU can't be had by Monday 20:00, run the batteries on the CPU with two counted slots (four threads) as `live-cpu4-1`.
- **Which pin runs what.**
  - The fixed CPU pin stays for research comparability.
  - Live pages use the live pin only if its receipts exist.
  - Badges name the pin that produced them.

**A6. Prepare and cache the demo readings.**
- **Prepare:**
  - the example's engine reading, on the live pin if its receipts exist, otherwise the fixed pin;
  - Sneckdown and Desire path with their history snapshots (optional).
- **Memory guards.** Fix them in `scripts/engine-cpu-job.py` and `scripts/preview-prepare-stage.py` (both outside the engine package). Their fixed floors (24 GiB to start, 16 GiB to stop) count the job's own model against it.
  - Start when available RAM and commit headroom each exceed the job's measured peak working set plus 6 GiB.
  - Stop when either falls below 4 GiB.
  - Record the peak, the floors and which metric binds.
- **Coordination with Sounding Line.**
  - Write `tompathy-demo-prep.lock` beside the shared slot directory while preparing these readings and while running A5's batteries.
  - Remove it when they are done, and in any case by Tuesday 20:00.
  - Sounding Line honours it as its packet says: one counted slot kept free, and new cards started only with 8 GiB of RAM to spare.

**A7. The freeze moves to Tuesday 20:00.**
- The 15,602-word art cache no longer matters, and the example re-prepares in minutes. So the engine package and the capture path may change until the gate.
- After any such change, re-run A6 and A8.
- **At the gate:** tag `demo-ihfes-1`, record `implementationHash`, the receipt-set hashes for both pins, the reader and model pins and the frontend build id in `evidence/demo/IDENTITY.json`.
- **After the gate:** the engine package and the capture path (`src/content.ts`, `src/core/artifact.ts`, the request builder) are frozen until Thursday 07:00. Panel rendering, CSS, scripts, tests and docs may still change.
- **If an engine or capture change is still forced:** tag `demo-ihfes-2` and re-run A6 and A8. Exact raw calls replay from cache only if prompts and runner identities are unchanged.

**A8. Prove it loads,** after A2 and A3 have landed.
- **The example:** the illustration, and the cached engine reading in under 2 seconds.
- **The Wikipedia pages** (optional): cached loads in under 2 seconds.
- **Screenshots** at 420 px panel width and at 1920×1080 with Chrome zoom at 125%. Inspect them.
- Record everything in `evidence/demo/LOAD.json`.
- At Thursday 04:00, recapture both Wikipedia pages. They are live articles anyone can edit; drop a page from the morning's demo if its revision changed.

**A9. A live run that shows progress, not silence.**
- On the example, with the live pin warm:
  - first finding (habits or departures) within 15 seconds of the click;
  - goals inside the 165-second live budget;
  - a visible line naming the module that is working.
- If the budget expires, the existing "Continue reading" control must be in view without scrolling.
- Record five runs (two cold, three warm) in `evidence/demo/LIVE.json`. If goals still don't finish on the live pin, report the measured per-call time; that is a trigger.

**A10. Demo card,** one page, `docs/DEMO_CARD.md`:
- **Launch order:**
  - close older review Chrome windows;
  - run Practice ToMpathy.cmd;
  - Connect;
  - load the live pin.
- **The flow, with what each step shows and the one sentence that goes with it:**
  1. Open the example.
  2. Show the illustration, saying it is authored.
  3. Click **Read this text with the engine** (cached, or live if warm).
  4. Hover two findings and the AI-marked sentences.
  5. Open Sneckdown for observed history.
- **The panel width and zoom** that stay readable through a Teams screen share.
- **What to do when:**
  - the engine is offline: re-run the launcher, then Retry;
  - the live run stalls: the cached reading;
  - the panel is unreadable: zoom;
  - a hover fails: click instead.
- **Pre-warm** the live pin by 04:30 Thursday.
- **Don't update** Ollama, models, Chrome or the extension between the gate and the talk. Ollama upgrades older model downloads on first run after an update.

**A11. Fallback recording.** A 90-second scripted walkthrough of the example flow (illustration, then engine reading), recorded with Playwright video through the real launcher and companion at 1920×1080, plus six stills under `evidence/demo/`. The curator may re-record by hand.

**A12. Feature export for Sounding Line, by Monday 12:00.**
- Write `scripts/export-engine-features.py`. It lives outside the engine package and imports `tompathy_engine` at `certified-fit-1` (`5f3ad0a`).
- **Input:** a folder of UTF-8 texts.
- **Output:** one JSON line per text with:
  - `habits.describe` output;
  - per-word departure scores from the installed Qwen2.5-0.5B preview reader, with character spans;
  - recurring-departure ("signature") phrases as `render_deviation` defines them;
  - engine, reader and file pins.
- **Behaviour:** offline only, one thread, resumable, with a `--limit` for pilots.
- Sounding Line's EV cards use it. Test it on three texts with known repeats.

**A13. The machine during the talk window.** From Wednesday 12:00 to Thursday 07:00, ToMpathy has the machine. Sounding Line drains by Wednesday 12:00; Ghost ends by Wednesday 22:04.

**The Tuesday 20:00 gate,** `evidence/demo/FREEZE.json`:
- full suites at zero failures;
- the identity file;
- the live pin's battery receipts, or the reason they're missing;
- load times for the example and, where prepared, the two Wikipedia pages;
- the five live runs;
- the demo card;
- the recording.

If anything is missing, say what and why in the same file. That is a trigger.

## 3. Track B: directed search (from Thursday 07:00)

The research says where the person shows:
- **The person shows far more in how they produce than in what they pick.** Sounding Line identified writers across separate prompts:
  - 98% of the time from logged rhythm;
  - 47% from typed words and punctuation;
  - 31% from revision rates;
  - 16% from how they handled suggestions, seven times chance.
  - The content-of-choice channel can't be read: its control is invalid, and the taste instruments are blind.
- **Passive choices don't reveal goals.** Ghost's falsifier found the planted goal in 2 of 16 law blocks at 81 records.
- **Probes do better.** In Ghost's constructed worlds, probes separated mechanisms in most settings, by up to 3.6 nats.

So the engine should choose its next evidence instead of reading in page order, and read the person from production.

**B1. Directed scheduler ("anytime reading").**
- A planner orders module calls by expected information per second, so the first minute shows the most informative findings.
- **Inputs:**
  - each module's measured cost per call;
  - each region's priors: departure z, repeats, corrections in history;
  - the current uncertainty of each hypothesis family.
- **Score:** expected information about the decision-relevant partition (the hypothesis classes that would change what the panel shows), not uncertainty in general, per second of cost. Compute it by exact enumeration over a small hypothesis table; that takes about a second in NumPy ([Rainforth et al. 2024](https://doi.org/10.1214/23-STS915)). Merge exactly aliased hypotheses, since no item can separate them.
- **Policy:**
  - greedy score per second, with 20% of picks at random, stratified by section, until Ghost's N16 sets the share;
  - log every item's selection probability, so any estimate built from directed samples can be reweighted;
  - stop when the best score per second falls below the average rate of the remaining work (the marginal value theorem, as in information foraging; [Pirolli & Card 1999](https://doi.org/10.1037/0033-295X.106.4.643)).
- **Gate.** Adaptive selection can do worse than random when its model is wrong ([Sloman et al. 2022](https://arxiv.org/abs/2205.13698)). Ship the directed order as default only if it at least matches random in two places:
  - Ghost's N16 misspecification arm;
  - a replay benchmark on the example essay, the art essay and both Wikipedia pages: directed, random and page order, compared on time to the first three findings and on agreement of the final packet.
  
  Otherwise ship page order with the priority hints, keeping the scorer for logging.
  
  Sounding Line's DR1 gates something else: the order in which a maker's other works are read (B2), not module calls within a page.
- **Acceptance:**
  - on the example essay and both Wikipedia pages, a cold run on the live pin shows at least three findings from at least two modules within 60 seconds;
  - a run that finishes produces the same final packet as the unscheduled order: same calls, different order.

**B2. Person entry from production.**
- Use Sounding Line's definitions, from its feature table (its EV4).
- **Style profile:** the shared most-frequent-word list plus punctuation, computed for every page, from text the person typed. Tag provenance: typed, accepted from a model, accepted then edited.
- **Two or more works by the same in-scope maker (B9).** Show their style similarity against the population's, with three limits:
  - same genre only: cross-genre authorship verification is near chance, with a best AUROC of about 0.6 at PAN 2022;
  - at least 2,000 words on each side: stable style profiles need 2,000 to 5,000 words (Eder);
  - abstain below either, saying why. Some writers are much less legible than others; say "not enough to tell" rather than guess.
- **Rhythm:** only for the owner's own captures that carry timing. It is identity plus device: typing biometrics lose most of their accuracy across devices (TypeNet: 2.2% error on one setup, 13.7% to 21.4% across device types).
- **Badges:**
  - quote the measured identification and reliability, for example "tested on CoAuthor: 47% writer identification from style among 45 writers, within one interface";
  - rhythm carries the device and recording caveat.
- **Limits:**
  - Style supports no value or taste claim.
  - **Never** use style or rhythm to match identities across sources or to unmask a pseudonym. Timing alone re-identifies people at scale, so this display is also an identification vector. B9's test covers it.

**B3. The lean, as a criterion.**
- Where choice logs exist, show the maker's acceptance lean against the population, labelled "lean (criterion)".
- Explain it in one line: in signal detection terms, a lean mixes a belief (how often offers are good) with a cost (a missed good offer against a bad accept).
- Never call it a preference unless a stakes probe has moved it (Ghost N17).

**B4. Owner probe card.**
- **Who:** the owner only, opt-in, local.
- **When:** for a hypothesis the engine can't resolve, chiefly habit against deliberate style for a signature.
- **What:** offer one question chosen by the B1 policy. The first is the context-change test: "Would you keep this phrase for a different audience?" Habit persists across audiences; deliberate style adapts.
- **Recording:** answers are kept as owner testimony with their own badge, never as validated inference.
- Never pose a probe about, or to, anyone else.

**B5. CoAuthor adapter.**
- When the logged suggestion index disagrees with a single verified insertion, set `taken` to the verified option and record both.
- More than one match stays unknown.
- Add a mismatch fixture.
- Sounding Line found 2,510 such disagreements. Today the engine leaves the choice unknown on those rows, which loses information rather than mislabelling it. Corrections and the source-quality outcome already use the verified match.

**B6. Q9 failure analysis.**
- Inspect family 1's items and answers.
- Any change to the prompt or items is written down before rerunning.
- The gates stay as they are.

**B7. Faster still, after the talk.** A5 builds and measures the live pin before Thursday. After the talk, start from A5's measurements and build a further pin, `live-gpu-2`.

**What the levers are:**
- **Prefix reuse is fragile for this model.** Qwen3.5 is a hybrid recurrent model. Ollama posts rendered prompts, so llama-server checkpoints only near the prompt's end, and a shared prefix is reused only if the varying tail is shorter than `num_batch` ([llama.cpp PR #20288](https://github.com/ggml-org/llama.cpp/pull/20288); [issue #24714](https://github.com/ggml-org/llama.cpp/issues/24714)).
- **GPU offload is the biggest lever.** Full offload of the text weights needs about 6 GiB with the projector on CPU.
- **Threads help prefill roughly in proportion to physical cores:** about 5× at 8 threads.

**What `live-gpu-2` adds:**
- the order instructions, document, question, with the varying tail under 400 tokens;
- several questions per call where the logic allows;
- identical runner options from every component (any change reloads the model and wipes its cache);
- for CPU runs, 4 threads by claiming two counted slots (two numerical threads each), or 8 threads only when Sounding Line and Ghost are idle, for example after Sunday 25 October, 22:00.

**Adopting it.** It needs its own seven battery receipts. Adopt it for live pages only if the receipts pass and goal outputs on the example differ only where the pin changes them. Report prompt-evaluation time per call for each setting.

**B8. Badges from outside evidence.**
- Ingest Ghost's `v23-module-gate-witnesses.json` and Sounding Line's EV4 feature table as badge sources.
- Each badge says what was tested, on what (human logs or constructed worlds), and the number.

**B9. Search scope, as code with a test.**

Cross-source fetching about a maker is allowed only for:
- the owner's own works;
- sources that a page's named author links explicitly (today's Light context).

It never covers:
- a pseudonymous editor's contributions elsewhere;
- identity linking across sources, including by style or timing similarity.

**B10. Playful and fictional passages.**
- No weighting by default.
- Weight a playful or fictional passage's production features up, for identifying the person only, when both of these hold:
  - Sounding Line's GEN1 finds writers more identifiable in stories than in arguments;
  - the engine's play detector has a measured accuracy above Ghost's N18 threshold a*.
- Never use playful passages as evidence of what someone wants: in play, the literal reading can invert.

**B11. The maker's whole-work teardrop ("you are here").** The curator's bottom-right idea, built with four corrections from the analyst's review.
- **What.** In the bottom-right of the Expertise panel, a small inset shows the maker's whole-work goal structure. The current work's teardrop is highlighted where its top goal attaches. Clicking the inset expands it into the Creator tab. This is the standard overview-and-detail pattern.
- **Shape.**
  - **Several tips, not one.** The tip end fans out into the seven drives, the same rows as the Core values panel. A life's goal structure ends in several set points, not one apex.
  - **A lattice, not a tree.** The current work's top goal may attach to several higher goals, each with its support weight (one means can serve several goals).
  - **An evidence ceiling.** A line marks the highest level the current work itself supports. Everything above it is inferred from other works and labelled so. The top of the evidence is not the top of the person.
- **Time,** beside the shape rather than inside it.
  - Each higher-goal node carries a dot strip: one dot per supporting work, placed by date.
  - A slider rebuilds the whole-work teardrop from works up to a chosen date ("what it built up to").
  - Normalize support by the number of works in each period, so sparse early years don't look like late-arriving goals.
  - Label fading evidence "absent or automated", never "abandoned": a goal that became expertise stops leaving the same marks.
- **Scope.** Only the owner's own works and works the named author links (B9). Never pseudonymous editors.
- **Build order.**
  1. The interface, with a constructed example labelled as an illustration.
  2. A real version from the owner's own published works: the goal lens per work, joined by goal similarity, every join shown with its basis.
  3. The badge stays "untested" until validated. Ghost's N12 and N4d are constructed witnesses only.
- **Probe.** The owner probe card (B4) gains the value-level devaluation question: "If X no longer led to Y, would you still want X?" A yes moves X toward the terminal end; a no marks it instrumental.

## 4. Reporting

- One status line a day, in `docs/STATUS_2026-10.md`.
- The Tuesday freeze file.
- After the talk, a Track B receipt per item: tests, evidence and what changed.

## 5. Triggers (the only reasons to contact the curator)

1. The Tuesday gate can't be met, with what's missing.
2. Goals still don't finish inside the live budget on the live pin (A9), with the measured per-call time.
3. A privacy or security defect.

## 6. Pre-mortem

- **The live pin isn't faster in practice.** VRAM is short, so the model splits between GPU and CPU, or Sounding Line's GPU pass holds the card.
  - *Guard:* measure first (A5); the CPU four-thread fallback; the cached engine reading.
  - *Fallback:* the cached reading, then the recording.
- **The live pin answers differently from the CPU pin.** GPU arithmetic differs, so outputs can differ.
  - *Guard:* separate receipts, and badges that name the pin.
- **The audience confuses the illustration with the engine.**
  - *Guard:* A4's permanent labels. Say it out loud at the toggle.
- **The cache won't load on Thursday morning.** An engine or capture edit after the gate breaks the exact identity.
  - *Guard:* the freeze from Tuesday 20:00, and A8's load test on the morning itself.
  - *Fallback:* the recording.
- **The fix for the hit target breaks layout elsewhere.**
  - *Guard:* A2's test at three widths, plus the full suite.
- **The audience reads the badges as validation.**
  - *Guard:* the banner and badges already say "preview" and "untested". Keep them on screen during the demo.
- **The directed scheduler biases what the reading shows.**
  - *Guard:* the 20% random picks, and the identical-final-packet acceptance.
- **The owner probe gets used to quiz other people.**
  - *Guard:* the owner-only rule in B4, enforced in code.
