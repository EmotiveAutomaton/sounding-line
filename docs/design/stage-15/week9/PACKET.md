# Sounding Line, Stage 15, Week 9: a week of studies in six-hour blocks (Round 39)

*Repository path: `docs/design/stage-15/week9/PACKET.md`. It implements lanes D, E, G and H of the Round 39 handoff (delivered with it), takes lane F's ratings, and adds rows the analyst could verify as runnable. Reference operators and made worlds are in `PREFLIGHT_2026-11-29_SL.zip`. It carries no questions. Every choice in it is made here, and the curator's approvals are in the message that delivers it. Read at this repository's head `0fc11dea8`. The implementing agent may change during the week, so this sheet and the block state file (section 2) are written to be enough on their own.*

## 0. Read first

- **What this is.** A week of studies, from the hour this packet lands to a closing table on Friday 4 December 2026: 31 rows, a new gear (Week 9), and a new way of running the week: six-hour blocks with one wake a block.
- **The aim, in the curator's words of 29 November.** "the open hole is the engine, not the theory." And of the person: "I'm expecting it to be some clever bit of math that is derived from the overall model and extracts what we think are these relative weightings." This repository holds the sets where the events are known (the phone game, the diaries), so the second of the handoff's three aims, the person as settings, is mostly here. The third, the shape of the needs, is here under the seal.
- **How the week runs.** His ruling (R52): "set up such that the systems build out six hours in advance, insofar as it's possible, and then set themselves to wake only after that long queue has been completed, or at the end of six hours." Section 2 turns that into rules. In short: at each wake the agent files what the last block produced, builds and arms a queue of more than six hours with fillers behind it, pushes one return and stops. Nothing wakes it at a landing or a failure.
- **Why it changed.** His reason: "can't maintain our current week schedule throughout the week". On 28 November the watcher was set to wake the owner at each terminal marker, and all 29 commits of the day touched the return.
- **Less code a row.** The bundle ships each new operator as code to import (`ops/op_<name>.py`, with `run`, `verdict` and `selftest`), not only as a made world. A row that uses one is built once, as a loader that turns the bound source into the arrays the operator takes (amendment EE).
- **Yesterday's lesson, kept.** Fourteen rows landed in 13 hours, ten of them in the first 3.6, and the ready list was empty from the 15:00 hour. Compute does not limit this repository; verified rows do. So this sheet's depth is in lattices defined by rule over sources already bound (rows SET8, SET10, ATL4 and NUL9) and in sealed parts (row TRT2), and section 0's sizing counts nothing that waits on another party.
- **What changed from the handoff, and why.** Each is the analyst's.
  1. **D1 is answered in the bundle.** The made world of a person as settings was written and run before this sheet. At the middle spread of made people, against a bar of 0.70: the baseline came back from one play, from two weeks of diary and from a dozen texts. The dial came back from four plays of the game (0.78) and from a hundred marked texts (0.78). In a diary of 56 days it reached 0.67, 0.66 and 0.67 with one, two and four needs (all short of the bar), and at 120 days 0.79, 0.80 and 0.79 (all past it). With two needs a share reached 0.49 at 56 days and 0.67 at 120. A fading rate reached 0.56 at best (`pf_slopes.py`, `pf_settings.py`, `pf_slopes_ext.py`, `pf_settings_ext.py`). Row SET1 replays it and extends it as a filler. Rows SET2 to SET9 fit a setting on real people only at a count where the made world recovered it.
  2. **E4's first arrow is already in print for this very panel.** A study of its first two waves reported that meaning went before later connection and that connection went before later meaning mainly for ties to a community. Row SHP4 is therefore a second look, with the third wave and a form inside the person added. In made panels with no lead at all, the usual cross-lagged form called one in 95 of 200 runs whenever one score was measured better than the other, so the row registers a form in changes, which called the registered lead in 2 there (a lead either way in 8) and in 11 where a shared shock moved both scores (either way in 23) (`pf_crosslag.py`).
  3. **E3 gains its rival and its guard.** A second pairing is scored beside his: Respect with Belonging and Competence with Meaning. And the handoff's guard is replaced: in a made panel where one general factor ran through the four needs with unequal weights, taking out the first shared component still called his pairs in 27 of 100 runs and the plain comparison in 99, so row SHP2 holds a general score measured apart, which called them in 2 (`pf_shape.py`).
  4. **E5 is scored with a correction for stand-ins that measure badly.** In a made panel a general factor alone, with equal or unequal weights, made the body's link to Competence "stay" in 75 to 92 of 100 runs with Respect and Belonging held, so the row also holds a general score, and with that a false link was called in at most 8 (`pf_shape.py`).
  5. **G is rebuilt, because exit 12 was not the cap.** Both sealed pilots of 28 November ended with native exit 12 with CPU to spare: no form of the table passed the release selector. Row TRT1 fixes one roster for every cell, reads the same number of comments for every author in rounds, and runs a small pilot whose exit code says which test refused.
  6. **H's first and third clauses are already answered.** Row GAT3 has intelligence and ambition in one model, and intelligence was clear with ambition held, which is the handoff's "above what their ambition would predict". Only the distance in both directions is new (row BND1). In a made set of this size a true band was called in 89 of 100 runs, a false one in at most 3 where no band was planted, and 19 where only one side was planted, so a met verdict needs both arms (`pf_band.py`).
  7. **E7.** In made diaries with equal fading and one feeling at the floor, the registered statistic called the registered direction in 0 of 200 runs and a difference either way in up to 94 of 200, every one of them the wrong direction for his guess: the feeling at the floor looked as if it faded faster, so row FAD1 carries a guard for the floor (`pf_tworates.py`).
  8. **F1 is here and waits on a small file.** The film set's ratings are a separate public set of a few megabytes (fifty rated items a second for fourteen films), with no dialogue. Row FLM1 opens when the data collection thread cards it. In made films a lead of 8 seconds was called in 100 of 100 runs and one of 3 seconds in 3, since raters themselves lag by seconds (`pf_leadlag.py`).
  9. **Four of the handoff's rules are met in another form.** Its rule 1 numbers blocks by machine; one owner wakes once for the local queue and the sealed lane together, so blocks run in one sequence. Its rule 7 asks for a freeze, drain and final a block; a block's cutoff is its wake and stops nothing that is running, so those three clocks stay the campaign's (amendment EK). Its rule 9 asks for full paths and commands; section 2 names Week 8's forms once, and the first build writes each unit's exact command into the state file. And its branch rule sends the slots of a failed count to lane F, which waits on a file this week, so they go to rows SET8 and ATL4.
  10. **Added by the analyst** (section 3 marks each): anxiety as a mix, on people's own ratings (ANX1); what a person says moves her against what does (SET7); the count curve on real diaries (SET8); a rater's weights in speed dating (SET9); three ways to predict her next feeling across the diary shelf (SET10); fading by need (FAD2); feelings across three yearly waves (WWR1); a person-level atlas of the diary shelf (ATL4); and a shuffle check on every landed row (NUL9).
- **Sizing, from what was measured.** Week 8 landed 21 rows in 10.97 hours and the addendum 14 in 12.97, with the owner attending. This sheet has 31 rows. Leaving out the rule-defined rows, the week's table and FLM1 and SHP5, which wait on others, 24 are specified one by one. If a wake builds 5 (the analyst's assumption, not a measured rate; the addendum's 14 rows in 12.97 hours is about one an hour), they are queued in about 5 wakes, which is 30 hours of blocks out of a window of 111. That is the real figure, and it is under half the week. What carries the rest: the sealed lane (at most 36 jobs, one at a time; a part of row TRT2 at two thirds of the cap is about 1.9 hours, so its 20 parts are about 37 hours of that lane); the four rule-defined rows (SET8, SET10, ATL4, NUL9), which need no new source; and section 4, which counts as zero. After the specified rows land, a wake only closes a block and re-arms fillers, which costs few tokens.
- **Machines.** CPU only. Sealed runs go to the second machine by the installed route, one at a time.
- **The window.** Blocks start when this packet lands. The closing wake is fixed at Friday 4 December 03:00 PT; the week's table (row WK9T) is pushed by 04:00 PT. The gear's freeze is Saturday 5 December 08:00 PT, so that fillers do not stop on Friday if the next packet is late.
- **Files.** This packet as `docs/design/stage-15/week9/PACKET.md`. The handoff as `THEORY_HANDOFF_R39.md` beside the earlier ones. The bundle as `docs/design/stage-15/week9/PREFLIGHT_2026-11-29_SL.zip`; its `README.txt` lists every operator's signature and every made world's table, and `tools39/replay.py` in it runs a replay.

## 1. Terms

| Term | Meaning |
|---|---|
| Block | A queue of local units and sealed jobs, built and armed in one working session, holding more than six hours of machine work at measured rates, with fillers behind it. Numbered from 1 |
| Unit | One run with one command, one set of expected files and one stop rule, in Week 8's forms (section 2, the paragraph on what a unit is on disk) |
| Filler | A named unit, long enough to outlast a block, that runs when a block's listed units are done |
| Wake | One working session of the owner. It begins on one of the three triggers of amendment EB and ends when the next block is armed and one return is pushed |
| Settings | The few numbers that describe how one person reacts: a dial (how hard a miss or a gain lands), shares (her weights on the needs), two fading rates (how much of a bad and of a good surprise is still felt one step later) and a baseline. Catalog lines E2 to E5, E7 and E11, in `ops/op_settings_model.py` |
| Count | The number of rated occasions a person has: ratings in a play and plays for the game, days for a diary, dates for a rater |
| Recovered | In the made world: the rank correlation between a person's true setting and the estimate is 0.7 or more. The handoff's rule: a setting under 0.7 at a count is not fitted on real people at that count |
| Repeat | The rank correlation, across people, of a setting estimated on two halves of her own data (odd and even days, first and second play), stepped up to full length, scored by `verdict(result, what, "repeats", bar=B)`, with the bar B as this row sets it. The bar for the repeat of a dial or of a share is 0.5 (`pf_slopes.py`, `pf_slopes_ext.py`). In the made game and the made texts a repeat of 0.5 sits near a recovery of 0.7: the dial's stepped-up repeat was 0.42 and 0.28 to 0.30 where it was recovered at 0.65 and 0.54 to 0.55 (two plays, 30 texts), and 0.61 and 0.60 to 0.63 where it was recovered at 0.77 and 0.77 to 0.78 (four plays, 100 texts). At 0.5 the dial's repeat was called in 30 of 30 runs at four plays, in 30 at 100 texts and in 30 at 120 days of diary, at the middle spread; it was called in 0, 0 and 0 to 2 of 30 at two plays, 30 texts and 56 days. It was called in 0 of 30 with nothing planted at every count, and in 0 where only fading rates, a reader's accuracy, or baselines with a floor differed. At the operator's default of 0.7 the same repeats were called missed in 30 of 30 runs at four plays and 26 to 30 at 100 texts, where the dial was in fact recovered, so the default is not used for a dial. In the made diaries the repeat runs ahead of the recovery: 0.48 to 0.53 at 56 days with a recovery of 0.56 to 0.60, and 0.68 to 0.71 at 120 days with 0.66 to 0.71. So in a diary a dial met at 0.5 is also scored at 0.7, and one met at 0.5 alone is filed as repeating, short of recovered. Where ratings pile up at the ends of the scale, 0.5 was met in up to 7 of 30 runs at 56 days with a recovery of only 0.48, which is the floor rule's case. The level has its own bars. Where only fading rates differed between made players and no baseline did, the level's repeat across plays was 0.59 at four plays, called at 0.5 in 30 of 30 runs and at 0.7 in 0: a player whose bad surprises fade more slowly than her good ones sits lower on average, so a level that repeats is her average and need not be her baseline. Where a baseline was planted the level's repeat across plays was 0.84 or more, and 0.7 was met in 30 of 30 runs at two, four and eight plays. In the made diary of 14 days, 0.7 called a level recovered at 0.83 to 0.87 missed in 5 to 29 of 30 runs, where 0.5 called it in 17 to 30. So a level is scored at 0.7 in the game and at 0.5 in a diary or in text. No diary was made in which only fading rates differ, so a level that repeats in a diary carries the same sentence. Inside one play the two halves share the play's mood (a repeat of 0.42 with nothing planted), so a level is scored across plays or across days, never inside one. |
| Her own slopes against the group's | Ratings held out from the fit are predicted twice, each time from her own level: once with her own slopes pulled toward the group's, once with the group's slopes. In the made world (`pf_slopes.py`), with nothing planted, her own settings beat a stranger's in up to 30 of 30 runs, because her own level does the work, so this is the pair that is scored (`kind="pooled_slopes_beat_group"`): it was met falsely in at most 2 of 30 with nothing planted and no floor (and with a rival of fading rates or of reader accuracy), and up to 30 of 30 where a floor and differing baselines were planted (11 to 13 at 30 days, 30 at 56 days). |
| One roster | Every statistic in a sealed job's table is computed over the same people, fixed by rule before the job: complete cases on the job's registered fields. The table states the roster's size once |
| Round | In the sealed trait job: one comment from every author on the roster, chosen by a hash of its id. A part reads whole rounds, so every author has the same number of comments at every release |
| Stand-in | A scale already in the panel that is read as a need's level: purpose for Meaning, mastery for Competence, and so on (row SHP1) |
| Floor rule | A feeling with more than a fifth of its ratings at the scale's lowest step is not scored for slopes or a dial by the plain fit: in the made world a floor alone made slopes look personal. Such a feeling goes to the inverted model with `robust=True`, and its plain figures are filed as a description |
| Replay | Running a made world from the bundle on the machine that will run the row and getting the bundle's table (`python tools39/replay.py <name>`). It passes when the table is identical, or when no share differs by more than one run of the made world's count and no other figure by more than 0.01. The bundle was made with Python 3.13.18, numpy 2.5.3 and scipy 1.18.1; another numpy can draw other random numbers, and that is the usual reason for a difference |
| Positive control | A relation in a row's own arrays that must show if the rows are joined correctly. A row whose control fails is held as a binding fault and is not filed as a null |

## 2. Rulings, amendments and how a block runs

**The curator's words this sheet rests on.**

| Id | Ruling | His words |
|---|---|---|
| R52 | Six-hour blocks and one wake a block | "set up such that the systems build out six hours in advance, insofar as it's possible, and then set themselves to wake only after that long queue has been completed, or at the end of six hours." |
| R53 | Packets that last the week | "We're making downstream packets that last the full week." |

R48 stands: every study returns a report, class S sources release only statistics over groups of 11 or more, and the gate and its checks stay as installed. No row reads a column for sex, and no analysis by sex is made.

**Amendments (the analyst's, under R52 and R53; the curator's approval of each is in the message that delivers this packet).** The letters run on from the engine's DZ. EA to EF have the same ids and purpose in the engine's sheet of today; their texts differ where the two repositories' mechanics differ. EG to EJ are the engine's own.

| Id | What | Text |
|---|---|---|
| EA | Blocks | The week runs in blocks (section 1). A block is built from section 5's order, sized from measured rates, and armed in one session |
| EB | One wake a block | After a block is armed the owner does not act until the first of three triggers. (1) The block's done marker: every listed unit and sealed job of the block is finished, failed, held or void. Fillers then run on until the wake. A block that lists only fillers has no done marker: its wake is the sixth hour. (2) Six hours have passed since arming. (3) A safety stop, which reaches the owner as an interrupt file. The queues write one for exactly two stops: a sealed job's exit 13 and the disk floor. A terminal marker, a failure and a pause are collected by the watcher and are not triggers |
| EC | What a wake does | Section 2's six steps, in order. A session does not stay open to watch a unit |
| ED | A queue that outlives its units | The local queue and the sealed queue already start the next unit when one ends and hold a unit that cannot be admitted. Four things are added. A unit that fails is marked and the queue goes on, with every unit that needs it marked held. Fillers start only when the block's listed units are done. The local queue writes the block's done marker, `.agent-state/drive-20261129/week9/BLOCK_DONE.json`, when every listed unit is terminal and the sealed lane has nothing left that can start. The marker holds the block's number and the time, so that no two markers are the same file. And a queue writes `.agent-state/drive-20261129/week9/INTERRUPT.json`, with the unit and the reason, in two cases: a sealed job ends with exit 13; or a unit stops at the shared resource floor and the resource snapshot shows free disk under its floor. A stop at the memory floor is a failure like any other and waits for the wake |
| EE | One build and three checks | For a row whose operator is in the bundle's `ops/`, the operator is the registered form and is imported unchanged. The row's fixture gate is three checks. Replay (section 1): one replay an operator, run as a unit of its own, which the operator's rows wait on. If it differs by more than the term allows, the made world is run once more under the bundle's library versions; if it still differs, that operator's rows are held and the return says so. A sealed row's operator is replayed locally like any other; inside the seal its check is the rehearsal on invented data. Control: the row's positive control shows. Counts: the loader prints people, occasions and missing values for each source, and the report sets them beside this sheet's. A row with no bundle operator keeps the fixture rule of Week 8 |
| EF | The window | The closing wake is Friday 4 December 03:00 PT: the block armed last before it is scheduled to that hour in place of six hours. A block's own cutoff is its wake: nothing running is stopped there, units not started stay queued, and the next build reorders them by section 5. The one freeze, drain and final of a campaign belong to the gear (amendment EK) |
| EK | The Week 9 gear | A new module `runners/drive/cards/week9_gear.py`, after the pattern of Week 8's. Twenty-nine modules import Week 8's gear by name. Two must take the new one first, or no Week 9 sealed job can run: the sealed packager `runners/drive/sealed/week8_package.py`, which writes the gear's DRAIN into every sealed entry, and the sealed tool (`tools/week8_sealed.py`, copied as below), which refuses a card that is not in the gear's CARDS. The unit runner (`tools/week8_run.py`), the local queue, the sealed queue's tool (which otherwise stops at the old gear's freeze), the queue clock, the study packager and the prepare tools follow. The successors tool imports no gear. The cheapest form for the gear is one import point, a module `runners/drive/cards/week_gear.py` that re-exports the current week's gear and that this week's tools import, so that a later week changes one line. The tools themselves are copied and not re-pointed, because Week 8's hold their week in their own code: `tools/week8_run.py` sets its state folder (`.agent-state/drive-20261127/week8`), its design folder and the card prefix `week8_`; `tools/week8_queue.py` sets its state folder, its design folder, its return file and its public folder; `tools/week8_sealed.py` sets its state folder. The Week 9 copies are `tools/week9_run.py`, `tools/week9_queue.py` and `tools/week9_sealed.py`, with the state folder `.agent-state/drive-20261129/week9`, the design folder `docs/design/stage-15/week9`, the card prefix `week9_`, the return file `docs/exchange/WEEK9_RETURN.md` and the public folder `results/phase_2_4_stage_15/WEEK9`. Re-pointing the gear import alone would leave the unit runner looking for `week8_` cards and writing its reviews under Week 8's state. The sealed tool's own copy of the installed gate (`installed_sealed_gate.py`, which it checks by hash against the installed one) is read where it is or copied unchanged; the gate is not touched. Week 8's cards and record are left as they are. CAMPAIGN is `S15-WEEK9`, ROOT is `results/phase_2_4_stage_15/raw/drive-week9-20261129` and AUTHORITY is this packet's path. The cap of 20,000 CPU-seconds on one sealed call stays, and row TRT2's parts are sized against it. OPEN is the hour this packet is pinned. FREEZE is 5 December 16:00 UTC, DRAIN 18:00 UTC, FINAL 19:00 UTC. CEILING is 3,700,000 CPU-seconds. SEALED_LIMIT is 36. CARDS and ROW_LIMITS are section 3's rows and limits, and a row's sealed jobs are the third column of that table. The packet pin is this file's hash |
| EL | The watcher in block mode | The live configuration is `.agent-state/watch.json`. `tools/codex_setup.py` writes that file only when it is absent, so the file itself is edited and the setup tool's defaults are brought into line. Six changes. (1) `owner_idle_requires_work` is false and `transition_only` is removed, so a landing is no longer urgent. (2) `owner_idle_seconds` is 21600. (3) `health_interval_seconds` is removed. It is not set to another value: the watcher refuses a changed interval against its stored health plan, and a health wake cuts across a block's plan. (4) `paths` gains the block's done marker and the interrupt file (amendment ED); a file that is not in `paths`, in the queue inventory or in a manifest is never seen. (5) `urgent_paths` is set to the done marker alone, since earlier weeks' launchers left their own terminal paths in it. (6) A new key, `block_mode: true`, is read by one new line at the top of `urgent()` in `tools/codex_watch.py`: under it an event is urgent only if its file is named `INTERRUPT.json` or `INTERRUPTS.json` or its path is in `urgent_paths`. `FAILED` and `PAUSED` markers are then collected and wait for the next wake. The key `wake_mode` exists already and is read nowhere; it is left alone. At each wake the owner acknowledges every event delivered to it, the previous deadline among them, and only then calls `schedule(21600, ...)`: a new plan is refused while the last deadline is unacknowledged, and an urgent event left unacknowledged is sent again. An owner that takes over from another calls `schedule` as its first act, since with no plan of its own every collected event goes out at once. The change takes effect by the refresh path and not by the install step, which refuses when a receipt exists. In order: the line in `tools/codex_watch.py` is written first, since `refresh` refuses if a tool's source changed after `prepare`; then `tools/codex_setup.py prepare` (it needs `--codex` and `--thread`, which default to the installed `codex` and to the thread id in the environment); then `refresh`; then the watcher is cancelled and started again with resume (`tools/start_codex_watch.ps1 -Resume`). A health event made before the change and not yet acknowledged would go out at once and take every collected event with it, so any outstanding health event is acknowledged before the cutover. The paragraph of `AGENTS.md` that begins "Wake the idle owner promptly" and the section of `docs/CODEX_OPERATIONS.md` on completion wakes and the three-hour fallback are rewritten to say this. The rule of one pending wake stays |
| EM | One roster a sealed job | Section 1's term is a rule for every sealed row of this sheet. Two tables from one source differ by a whole registered field list, never by a handful of people. Where a job needs two rosters (a wave's roster and the three-wave roster), each is a table of its own with its own size |
| EN | A pilot names its refusal | Only the long sealed rows start with a pilot: row TRT1's before row TRT2, and one before row TMP6r. The short jobs of rows SHP1 to SHP4 are their own pilots. A pilot of a few CPU-minutes goes through the same release selector as the full job, and the selector and its tests stay as installed. If no form passes, the job's wrapper maps the refusal to a native exit code from a short list the row registers before the run, where the installed route can carry one; a code names a test and carries no value from the data. Where the route cannot carry it, exit 12 stands and the return says so. The handoff's branch rule then applies: one retry in the next block, then the lane closes with its disposition |
| EO | Sources admitted this week | Section 3's source table. No newly admitted source is read for text: ratings and answers only. (The sealed rows TRT1, TRT2 and TMP6r read comments inside the seal, as Week 8's rows did.) A set is admitted to a row on its card in `docs/TOOLS.md` and its terms line, as now |

**How a block runs.** One file holds the week's state: `docs/design/stage-15/week9/BLOCK_STATE.json`. For each block it has the time armed and the list of units and sealed jobs. For each unit it has the exact command, the review file's path, the files it must produce, its stop rule, its state and the path of its report. It also has the measured CPU-seconds of every row so far. An owner that reads this sheet and that file can run the next block. At each wake, in this order:

1. **Read.** The state file, the watcher's collected events and each queue's status. Nothing older is needed.
2. **Close.** For each unit that finished: its report in R48's seven parts (built by `tools/r48_reports.py` from the row's table), its digest line, its row in the week's table. For each unit that failed or was held: its exit, the last lines of its log, and the branch rule of section 5 that applies. A failed unit is tried once more in the next block and then closed with its disposition.
3. **Build.** Take the next rows from section 5's order whose sources are bound. A new row runs its control and its counts, and waits on its operator's replay (amendment EE). A row that needs another row's output is queued behind it in the same block or at the head of the next, never beside it with nothing tying them (the handoff's rule 5). Stop adding when the block holds more than six hours of machine work at the rates in the state file, or when nothing more is ready. Then put the fillers behind it.
4. **Arm.** Write the review files. Remove the last block's done marker. Start the local queue and the sealed queue. Acknowledge every event delivered to this wake, then call `schedule(21600, ...)` (amendment EL).
5. **Return.** Push once: the reports, the digest, the state file and the block's section of the return (section 7).
6. **Stop.** If the stop hook holds the first stop because queued units count as open work, stop again.

**What a unit is on disk (the handoff's rule 9).** Week 9 keeps Week 8's forms, named here once so that nothing is left to memory. A row's card is the module `runners/drive/cards/week9_<row in lower case>.py`, with the four functions Week 8's cards have: `design(unit)` (its inputs, source, peak memory, CPU cap and operations), `fixture()`, `run(unit, d, mode)` and `check(unit, d)`. Its design note is `docs/design/stage-15/week9/<ROW>.md`. A local unit is run by the unit runner: `python -B tools/week9_run.py <ROW> <unit> qualify`, which writes the review file `.agent-state/drive-20261129/week9/reviews/<unit>.json` (the card, the unit, the source, the peak, the cap, the operations, the pins and the fixture's proof), and then `dispatch`, which runs the reviewed operations (`execute`, `verify`) as measured jobs. The Week 9 tools are copies of Week 8's with their own state folder and card prefix (amendment EK); Week 8's tools cannot run a Week 9 card as they stand. This week the fixture's proof is the three checks of amendment EE. A unit's run folder is `results/phase_2_4_stage_15/raw/drive-week9-20261129/<unit>/` (the gear's ROOT, amendment EK) and holds `LOCAL_REVIEW.json`, `PROGRESS.json`, `COST.json` and one terminal file, `COMPLETE.json` or `FAILED.json`. It stops, as installed, at its row's CPU cap, at the campaign's drain and at the shared resource floor. A sealed job is packaged and sent by the sealed tools as in Week 8, one at a time, and returns its released table or a native exit. The first build writes each unit's exact command and expected files into the state file.

**What is no longer a fault.** Free slots between wakes are one line of the next return. A block that ends early wakes the owner early, which is the ruling's first trigger and not a fault; the answer to it is a longer next block, not a shorter wait.

## 3. Rows

Every row that names an operator from `ops/` is built once under amendment EE. Intervals are 95% and resample whole people (whole families in the long panel, and whole raters and whole partners in turn for speed dating). A row with no prior-art line had no search made and is not called new. No row here uses a reading head, so the rotated band does not apply; row NUL9's shuffles stand in its place. Every guess is entered in the predictions table before its data are read. A report has R48's seven parts with the row's limit sentence word for word. A row's CPU limit is in the table at the end of this section.

**Sources this week (amendment EO).**

| Source | Class | What is read | Rows |
|---|---|---|---|
| The phone game. The repeat set is row TR1's from Week 5 (`results/phase_2_4_stage_15/WEEK5/TR1_COMPLETE_20261113.md`; `docs/design/stage-15/week5/TR1_BACK_HALF.md`): 15,463 people with more than one play, 59,291 plays, 711,492 ratings. Week 8's game card (`runners/drive/cards/week8_game.py`) accepts first plays only (42,380 players checked); 12,715 of them are held out. A row that needs plays after the first binds TR1's set through its own Week 9 loader | P | a play's thirty trials, its twelve happiness ratings (0 to 100), the standard model's terms | SET2, SET3, SET4, ADP2 |
| The 35 diaries of row ADM3's table | P | each diary's bound feelings, needs and events | SET5, SET6, SET8, SET10, FAD1, FAD2, ANX1, ATL4 |
| Neubauer Study 2, osf.io/ewhvs (CC BY 4.0), admitted this week: 1,102 people, up to ten evenings | P | `id`, `day`; eighteen daily need items (`rel_sat_1_dd` to `aut_dis_3_dd`); `pa1` to `pa5` (active, determined, attentive, inspired, alert) and `na1` to `na5` (afraid, nervous, upset, hostile, ashamed); the baseline items `pn_*` on how much each need moves her. Week 8 left it out for lacking a sadness item, which these rows do not need | SET5, SET6, SET7, NKY3 |
| The Real World Worry Waves, osf.io/9b85r (CC BY 4.0): 1,152 people in three yearly waves | P | ratings only, 1 to 9: `worry_waveN`, `anger_waveN`, `disgust_waveN`, `fear_waveN`, `anxiety_waveN`, `sadness_waveN`, `happiness_waveN`, `relaxation_waveN`, `desire_waveN`; in wave three, each life event's month, year and impact (minus 10 to plus 10). No text is read. A platform id column is hashed in the loader | ANX1, WWR1, FAD3 |
| The need-support writing, osf.io/uxneu (CC0): Studies 1c and 2b only, the two that hold the nine mood words, about 396 people (198 each) | P | ratings only: the eighteen need items about the recalled episode (`as1` to `rf3`), the nine mood words, `study`, `nscond`, `regfoc` | NKY2 |
| Speed dating, the keyed file | P | `iid`, `pid`, `dec`, `attr`, `intel`, `amb`, `amb3_1`, `order`, `wave` | BND1, SET9 |
| The long panel | S | by row SHP1's check | SHP1 to SHP4 |
| The sealed trait set | S | as row TMP4 repaired it: 868 authors | TRT1, TRT2 |
| The sealed conversation set | S | as row TMP6 | TMP6r |

### A. The person as settings (the handoff's lane D)

### SET1. The made world, replayed and extended (D1)

- **What.** Lane D1 was run before this sheet. The simulator of a person is `ops/op_settings_model.py`; the two fits are `ops/op_person_slopes.py` (her own slopes, pulled toward the group) and `ops/op_settings_inv.py` (the model inverted); the made worlds are `pf_slopes.py` and `pf_settings.py`, with `pf_slopes_ext.py` and `pf_settings_ext.py` for the counts added later.
- **Replay.** The four scripts pass the replay of section 1 on this machine (`python tools39/replay.py slopes`, then `settings`, `slopes_ext` and `settings_ext`; the longest, `settings`, took about a quarter of an hour of CPU where the bundle was made). That is the row's first unit and the gate for rows SET2 to SET9.
- **What the made world showed.** A made person has a dial, shares over her needs, two fading rates and a baseline, drawn around a middle person at a middle and at a wide spread, with a rating that has steps, ends and a few arbitrary answers. Three kinds of source were made at the counts held: a game (one need, twelve ratings a play), a diary (one, two or four needs, one rating a day) and text (one marked event a text, a reader right six or eight times in ten, a reading of reliability 0.3). Two fits were tried on each: her own slopes pulled toward the group's (`ops/op_person_slopes.py`) and the model inverted (`ops/op_settings_inv.py`). The gate table below has the recoveries; in the game and in text the two fits were within 0.06 of each other, and in diaries from 14 days on the inverted model was ahead or level in every cell, by up to 0.17. With no differences planted, at the bars registered for this week (0.5 for the repeat of a dial or a share; 0.7 for a level in the game and for the inverted model's baseline and fading rates), a repeat was called in 0 runs at every count by the slopes and a setting was called sayable in 0 runs at every count by the inverted model. Her own slopes against the group's was met falsely in at most 2 of 30 with nothing planted and no floor, and up to 30 of 30 where a floor and differing baselines were planted (11 to 13 at 30 days, 30 at 56 days); it was met in 29 of 30 at two plays and 28 at 56 days where people differed at the middle spread: that a person has slopes of her own shows earlier than what they are. The dial's recovery was close to the square root of its stepped-up repeat in the game and in text (within 0.06); in diaries it fell short of it by up to 0.25 and at the smallest counts lay above it by up to 0.09. The inverted model's 80% interval held the true dial or baseline in 43% to 81% of people, short of 80% in 68 of its 76 cells, and at 7 days of diary it held the true dial in only 33%: at a week the inverted model is not used. A mood that persists by itself was read as a fading rate of her own in at most 1 of 8 runs (0 of 12 at the other counts) at the bar of 0.7, which the fading rates keep for that reason. The floor: where a third of ratings sat at the lowest step and people differed only in baseline, her own slopes beat the group's in 30 of 30 runs at 56 days and the dial seemed to repeat at 0.49. A floor alone looks like a dial, hence the floor rule of section 1. With nearly half the ratings at the floor the inverted model recovered the dial at 0.44 at 56 days, and at 0.58 when it read end ratings as censored (`robust=True`) (`pf_slopes.py`, `pf_settings.py`, `pf_slopes_ext.py`, `pf_settings_ext.py`).
- **The gate table.** 

| Kind of source | Count a person | Baseline | Dial | First need's share (in text, the need read most often) | Fading rate of a bad surprise |
|---|---|---|---|---|---|
| Game, one need | 1 play (12 ratings) | **0.84**, **0.88** | 0.52, **0.74** | none | 0.29, 0.48 |
| Game, one need | 2 plays | **0.90**, **0.93** | 0.65, **0.82** | none | 0.42, 0.60 |
| Game, one need | 4 plays | **0.94**, **0.96** | **0.78**, **0.88** | none | 0.49, 0.68 |
| Game, one need | 8 plays | **0.96**, **0.93** | **0.85**, **0.92** | none | not made |
| Diary, one need | 14 days | **0.91**, **0.93** | 0.41, 0.62 | none | 0.22, 0.34 |
| Diary, one need | 30 days | **0.94**, **0.94** | 0.55, **0.75** | none | 0.31, 0.51 |
| Diary, one need | 56 days | **0.96**, **0.96** | 0.67, **0.80** | none | 0.42, 0.62 |
| Diary, one need | 120 days | **0.97**, **0.97** | **0.79**, **0.86** | none | 0.56, **0.72** |
| Diary, two needs | 14 days | **0.91**, **0.92** | 0.44, 0.61 | 0.27, 0.42 | 0.26, 0.41 |
| Diary, two needs | 30 days | **0.93**, **0.94** | 0.55, **0.73** | 0.40, 0.59 | 0.36, 0.55 |
| Diary, two needs | 56 days | **0.95**, **0.94** | 0.66, **0.80** | 0.49, 0.69 | 0.41, 0.64 |
| Diary, two needs | 120 days | **0.96**, **0.95** | **0.80**, **0.82** | 0.67, **0.80** | 0.54, **0.73** |
| Diary, four needs | 7 days | **0.71**, **0.78** | 0.16, 0.27 | 0.05, 0.09 | not used |
| Diary, four needs | 14 days | **0.90**, **0.90** | 0.40, 0.62 | 0.15, 0.28 | 0.28, 0.45 |
| Diary, four needs | 30 days | **0.93**, **0.93** | 0.54, **0.71** | 0.25, 0.40 | 0.38, 0.58 |
| Diary, four needs | 56 days | **0.94**, **0.92** | 0.67, **0.78** | 0.30, 0.53 | 0.45, 0.67 |
| Diary, four needs | 120 days | **0.95**, **0.94** | **0.79**, **0.81** | 0.45, 0.66 | 0.55, **0.74** |
| Text, reader right six times in ten | 12 texts | **0.93**, **0.95** | 0.42, 0.62 | 0.14, 0.29 | none |
| Text, reader right six times in ten | 30 texts | **0.97**, **0.98** | 0.56, **0.79** | 0.25, 0.40 | none |
| Text, reader right six times in ten | 100 texts | **0.99**, **0.99** | **0.78**, **0.90** | 0.42, 0.62 | none |

Each cell gives the recovery at the middle spread of made people and then at the wide spread, the better of the two fits, and a figure of 0.70 or more is in bold. Two rows have one fit only: eight plays were made for her own slopes alone (`pf_slopes_ext.py`), and at 7 days the inverted model is not used, so that row is her own slopes. For the four-need diary the slopes were made in two forms of the event column, the need's rating as it stands (which rows SET5 and SET8 feed) and its fading sum, and the better is shown; at 7 days only the rating as it stands is shown. The fading rates come from the inverted model alone (the slopes do not fit them). At eight plays the baseline came back lower at the wide spread than at the middle (0.93 against 0.96); that is what the table holds. A row below fits a setting where the middle spread passes. Where only the wide spread passes, the row fits it and its report says that the made world passed it only for people who differ widely; the real repeat then decides. Where neither passes, the setting is not fitted and the row reports the group's figure. A diary with three needs reads the four-need rows, and a count between two rows reads the lower. A row below fits a setting on real people only where this table says it was recovered at that kind of source and that count.
- **Extension, as a filler.** The bundle's `pf_slopes_ext.py` and `pf_settings_ext.py` already add diaries with one need and with two, and 120 days; `pf_slopes_ext.py` alone adds eight plays of the game. As a filler, the four scripts are run again with the replicates raised to 100 and diary counts of 21, 45 and 90 days added, by the constants at the top of each script, and the tables are filed beside the bundle's. Nothing else in this sheet waits on it.
- **Guesses (the results thread's, scored here).** At the game's counts the dial and the baseline pass and the fading rates fail. At 14 diary days only the dial and the baseline pass. Shares for two needs pass at 56 days. Scored at the middle spread, against a bar of 0.70. The first guess, that at the game's counts the dial and the baseline pass and the fading rates fail: the baseline passes at every count (0.84 to 0.94), the fading rate fails at every count (at most 0.49), and the dial passes at four plays only (0.52, 0.65 and 0.78 at one, two and four plays): met in part. The second, that at 14 days of diary only the dial and the baseline pass: the baseline passes (0.90) and a share and the fading rate fail (0.15, 0.28), but the dial does not pass (0.40 with four needs, 0.41 with one and 0.44 with two): missed for the dial. The third, that shares for two needs pass at 56 days: a share reached 0.49 there (and 0.67 at 120 days): missed.
- **Limit sentence.** The made people react by the model's own lines. Real people may not, and a setting recovered here can still fail there.
- **Prior art.** Slopes inside a person are unstable at diary lengths in print (Neubauer and others 2020: reliability near 0.45 at about 19 days, and 0.14 between two bursts), and about 100 occasions a person have been advised. The made world's count for a share is set beside that.

### SET2. The phone game: her own slopes (D2, first part)

- **Source.** Row TR1's repeat set from Week 5, bound through this row's own Week 9 loader (`runners/drive/cards/week9_set2.py`), since Week 8's game card accepts first plays only; and, for one play, Week 8's held-out first plays.
- **Ask.** `ops/op_person_slopes.py`. `y` is the happiness rating. `X` is one column, the standard model's fading sum of surprises at that rating with the group's fading rate, as rows MD1 and RR3 computed it; a second run adds the fading sums of certain rewards and of gamble values as two more columns. `person` is the player. `half` is, in turn, the parity of the rating inside a play (people with one play) and the parity of the play (people with two or more). A third run (the analyst's) asks whether one dial is two: its columns are the fading sum of good surprises and the fading sum of bad ones, so that the share is how much of her dial answers to gains.
- **Scored.** Only what row SET1's gate table passes at this count. `verdict(result, "dial", "repeats", bar=0.5)`; `verdict(result, "level", "repeats", bar=0.7)`, which is the level's bar in the game (section 1, the row "Repeat"); and on held-out ratings `verdict(result, None, "pooled_slopes_beat_group")`. The level is scored across plays only, never inside one play. A level that repeats is filed as her average and not as her baseline: in the made game a level repeated where only fading rates differed. Her own against a stranger's is filed beside it as the handoff asked, with the made world's warning. In the made world a recovery was close to the square root of the stepped-up repeat; that is filed as a description.
- **Guesses.** The results thread's: the dial repeats (row TR1 has 0.73 by another route) and her own settings beat a stranger's by a small clear margin, scored as her own slopes, pulled toward the group, beating the group's on held-out ratings (`kind="pooled_slopes_beat_group"`). The analyst's, for the third run: for the group a bad surprise moves happiness more than a good one of the same size, and a person's share between the two does not repeat at these counts.
- **Control.** The group's slope on surprises is positive, as every earlier game row found.
- **Limit sentence.** A play lasts minutes and the stakes are points. A dial for surprises in a game need not be her dial elsewhere.
- **What changes in the engine.** The first place a person row could rest on her own reactions and not on her topics.

### SET3. The phone game: the model inverted (D2, second part)

- **Source.** As SET2: row TR1's repeat set, bound through this row's own Week 9 loader (`runners/drive/cards/week9_set3.py`).
- **Ask.** `ops/op_settings_inv.py`: `run(y, x, person, reset=..., half=...)`, which fits the population and reads each player. One need (K = 1), so the settings are the dial, the baseline and the two fading rates. `x` at a rating is the sum of the trial surprises since her last rating, signed, in SD units; `reset` is true at the first rating of each play; `half` is the play's parity, without which the verdict is void.
- **Scored.** For the dial (players with four or more plays) and the baseline, which the gate table passes: the repeat of its posterior mean across plays (`verdict(result, "dial", bar=0.5, narrow=0.8)`; `verdict(result, "base", bar=0.7, narrow=0.8)`), the mean narrowing, and the share of players for whom `cannot_tell(posterior(...), setting)` is true after one play, after two and after four or more. For the two fading rates, which the gate table passes at no count: the same verdict with `bar=0.7`, scored for the guess below and filed as a description; a "met" there carries no claim about a person.
- **The bars.** The inverted model's `can_say` is scored at a bar of 0.5 for the dial and for a share, and at the operator's default of 0.7 for the baseline and for a fading rate; its narrowing rule is unchanged. Both bars were run in the made world before this was written (`pf_settings.py`, `pf_settings_ext.py`). At 0.5, at the middle spread, the dial was called sayable in 9 of 12 runs at four plays, 8 of 8 at 100 texts and 7 to 8 of 8 at 120 days of diary, where it was recovered at 0.78, 0.78 and 0.79 to 0.80; and in 0 of 12 at two plays, 0 of 12 at 30 texts and at most 1 of 12 at 56 days, where it was not (0.65, 0.56 and 0.66 to 0.67). At 0.7 it was called in 0 of 12, 0 of 8 and 0 of 8 at the three larger counts, so 0.7 is not used for it. A share at 0.5 was called in 8 of 8 runs where it was recovered best (0.80, at 120 days with two needs at the wide spread; 2 of 8 at 0.7), in at most 5 of 8 where its recovery lay between 0.6 and 0.7, and in 0 where it was under 0.6. With nothing planted a dial or a share was called in 0 runs at every count. The baseline loses nothing at 0.7: at the middle spread it was called in every run from one play, from 14 days and from 12 texts on, and in 0 runs where no baseline was planted. At 0.5 a baseline of her own was called in 1 of 12 runs with nothing planted (at one play, where the two halves fall inside the play) and in 1 of 12 where only a persisting mood was planted (30 days). A fading rate keeps 0.7 for a stronger reason. Where a mood persists by itself and no fading rate differs between people, 0.5 called a fading rate of her own in 12 of 12 runs at 30 days and 7 of 8 at 56, against 0 of 12 and 1 of 8 at 0.7; and where fading rates did differ, 0.5 called one at a recovery as low as 0.37. At 0.7 a fading rate was called in at most 2 of 8 (recovery 0.73). Where people stretch the scale differently, which this fit cannot tell from a dial, a dial was called in up to 8 of 8 runs at 0.5 and 6 of 8 at 0.7: a dial read from ratings is a dial or a stretch of the scale. Where ratings pile up at the ends, the plain fit called a dial at 0.5 in 2 of 8 runs at 56 days with a recovery of only 0.44, and the fit that reads end ratings as censored (`robust=True`) in 0 of 8.
- **Guess (the results thread's).** The dial and the baseline pass and the fading rates fail.
- **On record.** For the group, bad surprises faded more slowly than good ones (row ADP1, 28 November). This row asks whether that is hers.
- **Limit sentence.** As SET2. The posterior is only as good as the model's lines.
- **What changes in the engine.** Whether the engine can say "cannot tell yet" about a person and be right about when.

### SET4. Three ways to predict her next rating (D2, third part)

- **Source.** As SET2: row TR1's repeat set, bound through this row's own Week 9 loader (`runners/drive/cards/week9_set4.py`).
- **Ask.** Three sets of columns. Level: the fading sum of what she has won less what was expected. Surprises: the standard model's three terms. Level, slope and slope of slope: that level, its change since her last rating, and the change of that change (catalog line E3's first, third and fourth terms). `ops/op_model_compare.py` scores the three on ratings held out twice over, in time and in people: the weights come from other players, the level is her own, and `half` is the play's parity. Then `ops/op_person_slopes.py` on the third set gives the repeat of each player's own weight on the slope of slope.
- **What the made world showed.** In made players with two plays of twelve ratings, a first form that fitted each player's own weights on one play called the model with more columns the worse one in every run, whatever was true. The registered form takes the weights from other players and only the level from her: with nothing to choose between the models it called a difference in 0 of 100 runs, it called the standard model over level alone in 100 where the three kinds of event truly weighed differently, and the third set over both others in 100 where a slope of slope was planted (`pf_model_compare.py`).
- **Guesses.** The results thread's: the fourth term of E3 does not repeat for a person. The analyst's: surprises beat level alone, and the third set does not beat surprises.
- **On record.** Row ACC1 found the group's slope of slope; this is its person-level sequel.
- **Limit sentence.** Three sets of columns are compared on twelve ratings a play. A term can matter and still not be told apart at that count.
- **What changes in the engine.** Whether catalog line E3 keeps a fourth term in a person's forward model.

### SET5. Diaries: her own slopes (D3, first part)

- **Sources and pairs.** One component for each diary below, as row SAD1 ran components.

| Diary | People | Occasions a person | Feelings | Needs or events |
|---|---|---|---|---|
| 0039 | 515 | 64 days | sadness | belonging |
| 0064 | 245 | 21 days by 6 | sadness, anger, fear, interest | belonging |
| 0056 | 327 | 19 days by 5 | pride, shame, sadness, anger | respect; criticism, admired, respected, upstaged |
| 0072 | 562 | 16 days | sadness, anger, fear, interest | autonomy, belonging, competence, respect |
| 0062 | 322 | 13 days by 4 | sadness, anger, fear | autonomy, belonging, competence, respect |
| ewhvs | 1,102 | up to 10 evenings | the mean of `na1` to `na5`; the mean of `pa1` to `pa5` | satisfaction less dissatisfaction for autonomy, competence, relatedness |
| 0057 | 2,272 | 8 days by 3 | pride, shame, sadness, anger | respect; criticism, admired, respected, upstaged |
| 0063 | 173 | 5 days by 10 | sadness, fear, interest | autonomy, belonging, competence, respect |
| 0070 | 82 | 5 days by 10 | sadness, anger, fear | competence |

- **Ask.** `ops/op_person_slopes.py` for each diary and feeling: `y` the feeling, `X` one column a need (its rating centred on her own mean, so that a shortfall is negative) or an event, `person`, `half` the parity of the day. A diary's count is the median number of occasions with the pair observed.
- **Scored.** Only settings the gate table passes at the diary's count: the level, the dial (the sum of her slopes) and each need's share, each by `repeats` at the bars of section 1 (0.5 in a diary; a dial met at 0.5 is also scored at 0.7 and, if met at 0.5 alone, filed as repeating, short of recovered). On held-out days, her own against a stranger's as the handoff's D3 asks: `verdict(result, None, "pooled_slopes_beat_group")`. A feeling caught by the floor rule (section 1) is not scored by this fit; it goes to `ops/op_settings_inv.py` with `robust=True`, and its plain figures are filed as a description.
- **Guess (the results thread's).** It fails at 7 days. In the longest diaries the dial and one need's share pass.
- **Control.** In each diary, the group's slope of a bad feeling it holds on the shortfall of a need it holds is positive. The pair: sadness on belonging in 0039, 0064, 0072, 0062 and 0063; sadness on respect in 0056 and 0057; sadness on competence in 0070; in ewhvs, which has no sadness item, the mean of `na1` to `na5` on the shortfall of relatedness.
- **Limit sentence.** Needs and feelings are rated at the same prompt. A slope can be a bad day colouring both. Where a diary has several occasions a day its count is in occasions, and the made world counted days: occasions inside a day share the day, so the gate is a best case for those diaries (0064, 0056, 0062, 0057, 0063, 0070).
- **Prior art.** As SET1's.
- **What changes in the engine.** Whether his "relative weightings" can be recovered from a person's own reports, and at how many days.

### SET6. Diaries: the model inverted (D3, second part)

- **Ask.** `ops/op_settings_inv.py` for the diaries of SET5 with two or more needs (0072, 0062, 0063, ewhvs): K is the number of needs; `x` is each need's rating centred on her own mean, signed; `y` is the feeling, turned so that higher is better; `reset` false.
- **Scored.** For each setting the gate table passes at the diary's count: the repeat of its posterior mean across odd and even days (`verdict(result, setting, bar=0.5, narrow=0.8)` for the dial and a share; `bar=0.7` for the baseline and a fading rate; `half` the day's parity), its narrowing, and which settings trade off in the posterior. A share is scored in every diary with two or more needs for the guesses below, and where the gate table does not pass it at that count the verdict is filed as a description. The bars are row SET3's.
- **Guess (the curator's expectation, entered as his).** "I'm expecting it to be some clever bit of math that is derived from the overall model and extracts what we think are these relative weightings." Scored as: at least one need's share passes in the longest diary with two or more needs. The results thread's rival: none passes under 30 days.
- **Limit sentence.** As SET5. Shares from a diary of sixteen days rest on a prior about people in general as much as on her.
- **What changes in the engine.** The form of a person row: shares with a width, or nothing.

### SET7. What she says moves her against what does (the analyst's)

- **Source.** ewhvs: the baseline items `pn_*`, in which she says how much each need moves her mood, and her diary.
- **Ask.** Across people, for each need: the rank correlation of what she said with her own pooled slope from SET5 and with her posterior share from SET6, each with the ceiling that the slope's split-half reliability sets.
- **Guesses.** The analyst's: inside the margin (m = 0.10). Rival: positive and above 0.2 once divided by the ceiling. No made world was run for this margin, so the row is filed as a description and carries no verdict.
- **Limit sentence.** One sample, ten evenings. A slope that barely repeats cannot agree with anything.
- **Prior art.** Not checked this round; the guess is the analyst's and the row is not called new.
- **What changes in the engine.** Whether asking a person can stand in for watching her, which is the fourth of the four setups in the theory threads' record (the thread state file).

### SET8. The count curve on real diaries (the analyst's; rule-defined)

- **Rule.** Every diary with a median of 14 or more days a person and at least one feeling bound with one need or event. For k = 7, 14, 21, 30, 45 and 60 days where the diary has them: draw k of her days at random, twenty times, and compute the stepped-up repeat of the level, of the dial and of each slope (`ops/op_person_slopes.py`). Of the diaries with no pair bound, the six of 30 days or more a person (0004, 0015, 0033, 0037, 0040, 0066) are bound by row ADM3's method if they hold any feeling with any event, and listed as empty if not. The diaries of 14 to 29 days with no usable pair (0001, 0014, 0035, 0055 and 0076, which bind none, and 0060, whose one pair has a feeling answered yes or no) are listed by id and left out this week.
- **Filed.** One curve a diary and setting, beside SET1's curve for a diary of that count.
- **Guess (the analyst's).** At every count real people's curves lie below the made world's middle spread.
- **Limit sentence.** Days dropped at random are not days never asked. A person who answers for 60 days differs from one who stops at 14.
- **What changes in the engine.** The number of days the engine should ask for before it shows a person row.

### SET9. A rater's weights in speed dating (the analyst's)

- **Gate.** Row SET1's table at fifteen occasions.
- **Ask.** `ops/op_person_slopes.py`: `y` is her yes or no; `X` is the partner's attractiveness, intelligence and ambition as the other raters saw them (row GAT3's consensus, which leaves her own rating out); `person` is the rater; `half` is the parity of the date's order.
- **Scored.** `verdict(result, "level", "repeats", bar=0.5)` and, for each of her three weights, `verdict(result, "slope_0", "repeats", bar=0.5)` to `"slope_2"`. Nothing fades between dates, so the game's bar for a level does not apply here.
- **Guess (the analyst's).** Only her level, how often she says yes, repeats. Her weights do not.
- **Limit sentence.** About fifteen four-minute dates a rater. No column for sex is read and no analysis by sex is made.
- **What changes in the engine.** Nothing unless a weight repeats; then LUST's row could carry a person's weights.

### SET10. Three ways to predict her next feeling, on the diary shelf (the analyst's; rule-defined; a filler)

- **Rule.** Every diary of row ADM3's table with a feeling rated on a scale and a need bound, and a median of seven or more occasions a person (0060, whose feeling is a yes or no, is left out). For each such pair, `ops/op_model_compare.py`: `y` is the feeling at an occasion. Three sets of columns from the need's ratings, each centred on her own mean. Level: the need at that occasion. Level and change: that, and its change since her occasion before. Level, change and change of change: those, and the change of that change (catalog line E3's first, third and fourth terms, on a need in place of a game's winnings). The weights come from other people and the level of the feeling is her own; `person` is the diary's person id, `half` the parity of the day, and `names` the three sets' names.
- **Filed.** For each diary and feeling, the skill of each set and the two differences with whole-person intervals; then one table by feeling with every diary's figures, their median and their range. No pooled interval is made, since the operator returns no draws to pool. Descriptions, with no verdict: the made world for this operator was run at the game's counts only (`pf_model_compare.py`).
- **Guess (the analyst's).** For the bad feelings a change in the need adds to its level: a drop is felt beyond a low level. The change of the change adds nothing.
- **Limit sentence.** Need and feeling are rated at the same prompt, and a change is noisier than a level. A term can matter and still not show at a week of days.
- **What changes in the engine.** Whether catalog line E3's later terms are worth carrying outside the game.

### B. What each feeling answers, on people's own ratings

### ANX1. Anxiety as a mix (the analyst's; the handoff's C3(c) on ratings)

- **Sources.** Diaries with anxious, afraid, sad and angry rated at one prompt: 0056, 0057, 0070, 0072. The Worry Waves ratings of anxiety, fear, sadness and anger at three waves.
- **Ask.** `ops/op_mix.py` for each source: the four ratings and the person. The verdict is read for each source apart. Across the diaries the mean of the statistic and its range are filed as a description; no pooled verdict is made, since the operator returns no draws to pool.
- **Guesses.** The curator's ("anxiety isn't fear. Anxiety is a mix of sadness and fear."): `verdict(result, "mix", m=0.01)` is met. Print's rival: anxiety is fear by another word (`kind="fear_only"`). A second rival: one bad mood under four words.
- **What the made world showed.** The plain comparison (sadness's weight for anxiety against anger's) was positive in 200, 200 and 200 of 200 made diaries in which anxiety was not a mix at all: the cleanest item wins the weight. The registered statistic uses only the four correlations inside the person: r(anxious, sad) r(afraid, angry) less r(anxious, angry) r(afraid, sad). It is zero when anxiety is fear by another word, when one bad mood sits under all four, and when threats and losses merely arrive together, and positive under a mix. It called a mix in at most 12 of 200 runs of those rivals, with or without a floor. A true mix was called in 200 of 200 made diaries and 193 of the three-wave panels, and with half the answers at the floor in 200 and 150. One rival it cannot rule out: a source that fear and anger share and anxiety does not, which gave the same sign in 200 and 185 of 200. No statistic of four ratings can, so the report names it. With the margin for a miss at 0.01, a true mix was called missed in 0 of 200 runs, and a rival in 24 to 198, least often in the three-wave panel, where a rival mostly reads as undecided. (`pf_mix.py`)
- **Limit sentence.** Each feeling is one item, and most answers sit at the scale's lowest step. A source shared by fear and anger alone gives the same pattern, and four ratings cannot tell it from his mix. Diary 0070 asks about nervousness in place of anxiety.
- **Prior art.** In print, loss predicts onsets of anxiety as well as of depression, and danger is only weakly specific to anxiety (Kendler and others 2003). A test of his mix on momentary ratings was not found; not called new.
- **What changes in the engine.** What an anxious reading is shown as: FEAR alone, or FEAR with SADNESS.

### NKY2. Which mood answers which need's frustration, across episodes (the analyst's)

- **Source.** The need-support writing's ratings, Studies 1c and 2b only (about 396 people), the two studies that hold the nine mood words. No text is read.
- **Ask.** `ops/op_own_cross.py`, with ratings on both sides: `R` is the three needs' frustration scores (again their satisfaction scores); `Y` is three mood scores (the mean of depressed and unhappy; worried; the mean of angry and frustrated). The happy score (the mean of happy, joyful, pleased and enjoyment) is left out of `Y` and kept for the control alone, so that a cross row of opposite sign does not lift the margin. `covariates` are the study's dummy; `cluster` is the person. Registered pairs: relatedness frustration with depressed and unhappy; autonomy frustration with angry and frustrated. Then the same contrast by design: in Study 2b (about 198 people), each mood under low need support against high (`ops/op_cell_contrast.py`, one stratum, since Study 2b alone of Study 2 holds the mood words).
- **Guesses (the analyst's, from the map).** Both registered pairs clear zero and their cross rows (`kind="above"`). No guess for worried.
- **Control.** Every frustration score goes with less of the happy score.
- **Limit sentence.** One episode a person, recalled to order, with needs and mood rated together. A general bad memory moves every score.
- **Prior art.** Need frustration and negative affect are tied in print in general; the cell-by-cell form is row NKY1's, carried to a new set. Not called new.
- **What changes in the engine.** The people's side of the key column: which need's miss shows as which feeling.

### NKY3. Row NKY1 on a larger diary (the analyst's)

- **Source.** ewhvs.
- **Ask.** Row NKY1's operator as registered (`runners/drive/cards/week8_nky1.py`, weights inside a person with the correction for unreliable needs, which three items a need allow here): each of `na1` to `na5` and `pa1` to `pa5` on the six need scores. Registered pairs: hostile with dissatisfied autonomy; ashamed with dissatisfied competence; inspired with satisfied competence.
- **Guess (the analyst's).** Each registered pair's need has the largest weight for its feeling. Row NKY1 found no clear lead at Week 8's sizes. Filed beside it, print's claim that bad is stronger than good: for each need, whether its dissatisfaction moves the bad feelings more than its satisfaction moves the good ones.
- **Limit sentence.** As row NKY1's. The feeling words are single items of a short mood scale.
- **What changes in the engine.** As NKY2.

### FAD1. Two rates on standing (E7)

- **Sources.** The status diaries 0056 and 0057: at each prompt in an interaction, ratings from 1 to 6 and the events `beh_criticism`, `status_admired`, `status_respected`, `status_upstaged`.
- **Ask.** `ops/op_tworates.py`: `y_a` shame, `e_a` criticism; `y_b` pride, `e_b` admired; `person`; `order` the prompt's running number; `scale_min` 1. The registered statistic is `diff_rho`, read with `verdict(result, "a_fades_slower_floorguard")`. A second run pairs upstaged with admired.
- **Beside it, as a description (the analyst's).** With `runners/drive/cards/week8_cluster_ols.py`: pride at a prompt on admired at the prompt after, at the same prompt and at the prompt before, inside a person. The curator reads PRIDE as "a future prediction of status"; a weight on the prompt after is what that would look like here, and it can also be pride earning the admiration.
- **Guess (the curator's, from his reading that set points rise fast and fall slowly).** Shame after criticism fades more slowly than pride after admiration.
- **What the made world showed.** In made diaries of these two sizes, with both feelings fading at the same rate, the registered statistic (the difference of the two fitted fading rates) called the registered direction in at most 9 of 200 runs and a difference either way in at most 16 of 200, with or without a feeling's own inertia and with three prompts in ten missing. With shame at the floor in seven prompts of ten and pride in two, and equal rates, it called the wrong direction in 94 and 64 of 200 runs: a feeling at the floor looks as if it fades faster. The guard added for that (no call in the direction the floors favour when their shares differ by more than 0.2) brought those to 0. With shame fading at 0.6 and pride at 0.2 it was called in 200 and 200 of 200. The plainer ratio of the first lag to the same prompt was wider and, with equal rates in the longer diary, called the registered direction in up to 12 of 200 and a difference either way in up to 22, so it is filed and not registered (`pf_tworates.py`).
- **Limit sentence.** Events are the rater's own report at the same prompt, and prompts are hours apart. Most shame ratings sit at the lowest step.
- **Prior art.** Bad events outlasting good ones is an old claim in print; for these two feelings on standing no test was found. Not called new.
- **What changes in the engine.** The note beside catalog line E11.

### ADP2. The start of the next play (the analyst's)

- **Source.** Row TR1's repeat set from Week 5, bound through this row's own Week 9 loader (`runners/drive/cards/week9_adp2.py`): a play's first rating is given before any reward.
- **Ask.** With `runners/drive/cards/week8_cluster_ols.py`, across consecutive plays of one player: the first rating of a play on how the play before went (what she won less what was expected), with the first rating of the play before held, and with one slope for plays that went well and one for plays that went badly. The contrast of the two slopes, with whole-player intervals.
- **Guess (the curator's two rates, at the scale of a play).** More of a bad play than of a good one is still in her first rating of the next play.
- **Control.** Her first rating follows the first rating of her play before.
- **Limit sentence.** The time between two plays is not bound, and players who came back after a bad play differ from those who did not.
- **Prior art.** Row ADP1 found the same direction inside a play on 28 November. Across plays no test was found; not called new.
- **What changes in the engine.** The note beside catalog line E11, at a second scale.

### FAD2. Fading by need (the analyst's)

- **Sources.** Diaries 0072, 0062 and 0063 (four needs and sadness). Diaries 0039 and 0064 bind belonging only.
- **Ask.** `ops/op_tworates.py` on 0072, 0062 and 0063 only, with `y_a` and `y_b` both sadness, `e_a` a shortfall of belonging (her rating under her own mean by one step or more) and `e_b`, in turn, a shortfall of competence, of respect and of autonomy. The weights at lags 0, 1 and 2 for each need are filed. For 0039 and 0064 the row files belonging's lag weights alone, as a description.
- **Guess.** None. Catalog line E7 has one rate for every need; a clear difference would be new.
- **Limit sentence.** A day is the step, and a shortfall is her own rating. Two needs that fall together cannot be told apart.
- **What changes in the engine.** Whether E7's one rate stands.

### FAD3. A named event, months later (the analyst's)

- **Source.** The Worry Waves third wave: up to two life events a person, each with a month, a year and an impact.
- **Ask.** `runners/drive/cards/week8_cluster_ols.py`, across people: her wave-three sadness, anxiety and happiness on the size of her most recent event's impact, the months since it, and their product, for bad events (impact under zero) and good events apart, with her wave-two rating of the same feeling held.
- **Guess (the curator's two rates, at the scale of months).** A bad event still shows after more months than a good one: the product term is nearer zero for bad events.
- **Limit sentence.** People chose which events to name and rated their impact at the same sitting. This is one wave and a comparison between people.
- **What changes in the engine.** A description for the note beside E11, at a scale the diaries do not reach.

### WWR1. What holds across a year (the analyst's)

- **Source.** The Worry Waves ratings.
- **Ask.** For each of the nine ratings: its repeat across waves. For the shape: each person's nine ratings less her own mean at a wave, correlated with her own shape a year later and with twenty other people's, and the difference, with whole-person intervals.
- **Guess (the analyst's).** Her shape matches her own next wave better than a stranger's by a clear margin. No made world was run for this margin, so the row is filed as a description and carries no verdict.
- **Limit sentence.** Three sittings a year apart, all about one situation.
- **What changes in the engine.** The baseline's time scale: what a person row may keep from one year to the next.

### C. The shape of the needs (the handoff's lane E; the long panel, under the seal)

Every job here follows amendments EM and EN, runs by the installed route, and returns aggregates only. The cluster for every interval is the family id.

### SHP1. The field check (E1; the lane's first job)

- **Before the job.** From the held survey codebooks (documents, not data: the survey codebook that rows SLD6 and SLD9 cite by page, and the scale report `SCALES_AND_COMPARABILITY.md` held beside the supplied files), the owner writes the list of scale variables at each wave for each line below, before any sealed job, and files it with its hash. A second, shorter list is filed with it as the registered fallback: the fields rows SLD8 and SLD9 already bound (the five traits, purpose, mastery, positive relations, the ladder). Both lists are fixed at SHP1 and are not changed after. The analyst's starting list, from memory of the public documentation and to be corrected against the codebook, is in the right-hand column for the second wave.

| What it stands in for | Scales looked for | Names to check at the second wave |
|---|---|---|
| The five traits, and agency | the trait composites | `B1SAGREE`, `B1SNEURO`, `B1SEXTRA`, `B1SCONS1`, `B1SOPEN` (bound); `B1SAGENCY` |
| Meaning | purpose in life | `B1SPWBU2` (bound) |
| Competence | environmental mastery; personal mastery; perceived control | `B1SPWBE2`, `B1SCTRL` (bound); `B1SMASTE` |
| Belonging, as a bond | positive relations; support from family, friends and a partner | `B1SPWBR2` (bound); `B1SKINPO`, `B1SFDSPO`, `B1SSPEMP` |
| Belonging, as nearness | social integration; how often she is in touch with family and friends | `B1SSWBSI`; the contact items by the codebook |
| Respect | her standing on the community ladder; social contribution | the ladder as row SLD9 bound it; `B1SSWBSC` |
| The body | self-rated health; chronic conditions (turned round); sleep | `B1PA1`; `B1SCHRON`; the sleep items by the codebook |
| A general good feeling, held in row SHP2 | life satisfaction; negative affect (turned round) | `B1SSATIS`; `B1SNEGAF` |

- **The job.** One sealed job on the three-survey alias returns roster sizes only: the complete-case roster on the filed list at each wave, and across the three waves. It releases no presence flag and no count for a single field. If a listed name is missing from the sealed table, the job exits with a registered code that gives the line of the filed list that failed, a line number and no value (amendment EN), so the owner knows which public name to correct. Rows SHP2 to SHP4 use SHP1's rosters unchanged.
- **The stand-in rule, fixed now.** A need's score is the mean of its listed scales, each standardized. A need with no scale on the filed list is dropped from rows SHP2 to SHP4, which say so (the handoff's branch rule). Belonging's two readings are kept apart where both exist.
- **Limit sentence.** A scale stands in for a need by its name and items. The check shows what can be asked of this panel, and measures nothing.

### SHP2. Trait labels, the pairs and the body's path at the second wave (E2, E3, E5)

- **The job.** One sealed job on one roster. Inside it, `ops/op_shape.py`: `Z` holds the listed scales; `needs`, `traits`, `body` and `general` index them; `rel` is each stand-in's reliability, from the codebook's printed figures or from item halves computed inside the seal; `cluster` is the family id. The released table is the operator's four blocks and the roster's size.
- **E2, the labels.** For each need, the trait with the largest partial rank correlation, the others held, and the gap to the next. The map's guess: Respect with Extraversion, Belonging with Agreeableness, Competence with Openness, Meaning with Conscientiousness (`verdict(result, "label_map:<need>")`). Print's rival: Neuroticism turned round leads every row (`"label_n:<need>"`). Beside both, the map's trait against the other three with Neuroticism set aside (`"label_map_xn:<need>"`). Print's meta-analysis of traits and these scales has Neuroticism leading most of them, Conscientiousness leading purpose in life, Extraversion leading positive relations and Openness leading personal growth.
- **E3, the pairs.** The curator's ("Maybe respect is a social identity of competence, and belonging is a social identity of meaning."): Respect with Competence and Belonging with Meaning exceed the two cross pairs (`"rows"`, read in `version="held_eiv"`). The analyst's rival pairing: Respect with Belonging, which other people grant, and Competence with Meaning, which they do not (`"columns"`). Null: neither is met. The plain form and the form with the first shared component taken out are filed beside it as descriptions.
- **What the made world showed, for the pairs: where one general factor of feeling well ran through the four needs with unequal weights and nothing else tied them, the plain comparison called his pairs in 99 of 100 runs, the comparison with the first shared component taken out (the handoff's form) in 27, and the registered form in 2. The registered form holds a general score measured apart (life satisfaction and low negative affect) and corrects it for its own unreliability (`version="held_eiv"`). It called a planted pairing of his kind in 100 of 100 and of the rival kind in 100, and read one as the other in at most 3 of 100. It cannot tell a pair from a chain: where the body moved Respect and Belonging, and those moved Competence and Meaning, it read his pairs in 100 of 100, and the rival pairing in 23 to 28 as well. For the labels: where Neuroticism turned round drove every need and the map's trait added a little, the map's label was called for no need (0 of 100) and Neuroticism for all. So the report also reads the map's trait against the other three with Neuroticism set aside (`"label_map_xn:<need>"`), which found the map's label under it in 67 to 79 of 100 runs, and found one where none was planted in at most 1 (`pf_shape.py`).**
- **E5, the body's path.** The curator's ("That means your body indicators would not predict competence and meaning directly because they couldn't."): with Respect and Belonging held, the body's link to Competence and to Meaning both fall inside the margin (`"body_inside_held:<need>"`, m = 0.10). The results thread's: the link to Competence stays (`"body_stays_held:competence"`).
- **What the made world showed, for the body: where a general factor alone ran through everything, with equal or unequal weights, the body's link to Competence "stayed" in 75 to 92 of 100 runs with Respect and Belonging held, so the general score is held as well (`"body_stays_held:<need>"` and `"body_inside_held:<need>"`). Read that way, with stand-ins corrected for their unreliability, a link that was not there was called in at most 8 of 100 runs, a planted direct link of 0.15 was called in 100, and "inside" was met in 99 where the body worked only through Respect and Belonging and in 0 where it also worked directly. The correction leans on the reliabilities given to it: with each overstated by 0.1 the false calls rose to at most 25 of 100, so the report gives the figure under both (`rel_alt`; `pf_shape.py`).**
- **Control.** Purpose and life satisfaction correlate positively, and every need's stand-in correlates negatively with Neuroticism.
- **Limit sentence.** Each need is read from scales written for other purposes, answered in one sitting. One general factor of feeling well runs through all of them, and a pair cannot be told from a chain in which one need feeds the other.
- **Prior art.** The trait pattern of these well-being scales is in print (Anglim and others 2020). This panel has been used for control, health and support (Gerstorf and others 2011). His pairing has not been tested; not called new.
- **What changes in the engine.** Nothing on the display. The trait labels on the map, the rows of his shape and the body tier are the theory threads' to move, and two databases are his bar (row SHP5).

### SHP3. The same at the first and third waves (the analyst's)

Two more jobs, as SHP2, on the first wave's and the third wave's rosters, where row SHP1's filed list has the fields. The same people in part, so this is a repeat inside one database and not the second database his bar asks for. Limit sentence as SHP2's.

### SHP4. The arrows across waves (E4)

- **The job.** One sealed job on the three-wave roster. Inside it, `ops/op_crosslag.py` for two pairs: Meaning with Belonging, and Competence with Respect. `X` and `Y` are the stand-ins at the three waves.
- **Which form is read.** The first-difference form (`fd`): the change in one score from the second wave to the third on the change in the other from the first to the second, both ways, and their difference. In made panels of this size with no lead either way, the usual cross-lagged regressions called the registered lead in 6 of 200 runs (a lead either way in 8) when the two scores were equally well measured, and in 95 of 200 (either way in 95) when one was measured better than the other (0.8 against 0.6): the better-measured score looks as if it leads. The first-difference form called the registered lead in 4 and 2, and in 11 where a shared shock moved both; a lead either way in 7, 8 and 23 of 200. Its price is power: a true lead of 0.10 was called in 70 of 200 runs and one of 0.20 in 150. The form with wave-one levels as instruments called a true lead of 0.10 in 10 of 200 runs and one of 0.20 in 3, against 3 to 5 with no lead at all, so it has no power here and is not used. The usual form is filed beside the registered one with this warning (`pf_crosslag.py`).
- **Guesses.** Print's: Meaning leads Belonging more than the reverse. The results thread's: mastery leads standing more than the reverse.
- **Limit sentence.** Waves are about nine years apart, and people who stayed differ from people who left. A lead between two questionnaire scores is not a cause.
- **Prior art.** For this panel's first two waves a published study already reports the first arrow (Stavrova and Luhmann 2016). The third wave and the form inside a person are what this row adds; not called new.
- **What changes in the engine.** Nothing on the display; what an arrow between tiers means is a question with the curator.

### SHP5. A second database (E6; waits in section 4)

When the curator exports the Human Connectome Project's behavioural table (step 3 of the data guide): `ops/op_shape.py` on its open scores (the five traits; meaning and purpose; self-efficacy; loneliness, friendship and the two support scores; perceived rejection and hostility; sleep quality, strength and endurance; life satisfaction). It has no measure of standing and no family id in the open table, so Respect is dropped and intervals resample people. Class and terms by the data collection thread's card. Limit sentence: a second database gives a second sample and the same questionnaires' wording; agreement between them is not agreement between methods.

### D. The sealed trait job (the handoff's lane G)

### TRT1. The trait job's pilot (the analyst's repair of rows TMP5 and TMP6)

- **What went wrong.** Both pilots of 28 November ended with native exit 12 with CPU to spare. No form of the table passed the release selector (`runners/drive/sealed/r48_forms.py`), and the code does not say why.
- **The repair.** One roster: the 868 authors of row TMP4. Rounds (section 1): every author's comments are ordered by a hash of the comment id, and round r is each author's r-th comment, so at any release every author has the same number. Five cells in place of 145: Extraversion with the Respect group, Agreeableness with the Belonging group, Openness with the curiosity tag, Conscientiousness with the Meaning group, Neuroticism with the worry score.
- **Units.** A rehearsal on invented data through the whole release path. Then the pilot on the sealed set: rounds 1 to 5 (4,340 comments). It releases, for each cell: the rank correlation across the 868 authors, its whole-author interval, its rotated band from 200 rotations, the reading's split-half reliability over odd and even rounds, and the ceiling. The CPU-seconds a comment are computed outside the seal from the job's elapsed time and the public count of comments; they are not a released statistic.
- **If no form passes.** Amendment EN's codes say which test refused. One retry in the next block with that one thing changed, then the lane closes with its disposition.
- **Limit sentence.** Writers chose to post their scores from different tests. Five comments an author measure the release path and nothing about a trait.

### TRT2. The trait job in parts (G)

- **Runs when.** TRT1's pilot released a table.
- **Parts.** Each part reads whole rounds, sized under two thirds of the cap from the pilot's CPU-seconds a comment, and releases the same five-cell table over every round read so far. Parts go on to round 100, which every author has, and are the sealed lane's filler.
- **Verdict.** Each cell is set against print's range for traits read from text, 0.2 to 0.3, with its ceiling beside it. The results thread's guess: all five estimates are under 0.1.
- **Limit sentence.** As TRT1's first sentence. A tag group was built to read a need in one text and not a trait across a hundred comments.
- **Prior art.** Print's range is on record from Round 37. Not called new.
- **What changes in the engine.** The trait labels on the map, by the theory threads; nothing on the display.

### TMP6r. The conversation job on one roster (rank last)

Row TMP6 as registered, with TRT1's repair: one roster, equal turns a speaker in rounds, a pilot first. It runs only if TRT1's pilot released a table, and behind every part of TRT2. Limit sentence: one roster and one release test; a refusal says nothing about the cells.

### E. The rest

### BND1. LUST's band, stated so it can lose (the handoff's lane H)

- **Source.** Speed dating, as rows GAT3 and GAT4 bound it.
- **Ask.** `ops/op_band.py`: `dec` her yes or no; `rater`, `partner`; `c_int`, `c_amb` and `c_attr` the partner's intelligence, ambition and attractiveness as the other raters saw them (GAT3's consensus); `self_amb` her own rating of her ambition (`amb3_1`).
- **Guesses.** The curator's ("you want someone with a lot of competence and an equivalent amount of status."): a yes rises with the partner's intelligence (`"int_draws"`) and falls with the distance between the partner's ambition and her own, on both sides (`"band"`). Null: the distance term inside the margin (`"inside"`, m = 0.03).
- **On record.** Row GAT3: intelligence was clear with ambition in the model, which is the handoff's third clause. Row GAT4: an edge for partners above her own ambition was negative and clear on raters' draws only.
- **What the made world showed.** In a made set of this size, the band was called in 3 of 100 runs with nothing planted, in 0 where a yes only flattens at high ambition, and in 0 where raters use their own scale differently from the scale for others. A true band of 0.04 a standard deviation of distance was called in 89. Where only partners above her own ambition lose (one side of a band), it was called in 19, so a met verdict needs both arms negative and the report prints both. The margin for "inside" is 0.03: it was met in 92, 95 and 98 of 100 runs of the three worlds with no band, and still in 8 of 100 with the true band, so "inside" does not rule out a band of that size. The second fit has no curve in ambition beside the two arms, since the two arms and a curve cannot be told apart (`pf_band.py`).
- **Limit sentence.** Ambition as shown on a four-minute date stands in for status. Raters may use their own scale differently from the scale they use for others.
- **What changes in the engine.** LUST's row: whether it carries a band on standing or only a slope.

### FLM1. Order in rated time (the handoff's F1; waits in section 4 on a small file)

- **Source, when carded.** The film set's ratings (OpenNeuro ds004872, CC0): for each of fourteen films, fifty items rated once a second and already averaged over raters. No dialogue and no scans are read.
- **Ask.** `ops/op_leadlag.py`: `curves` one array a film. Pairs: fear with sadness; anger with sadness; fear with anger; sadness with wanting to undo; and, among the set's action items, wanting to tackle with wanting to oppose, and wanting to oppose with wanting to undo. Beside them, at lag zero, the correlation of sadness with wanting to undo.
- **What is not asked.** The ratings set holds no scene or event codes, so the handoff's "around scenes of loss" cannot be asked of it. The weaker form is filed as descriptions with no guess: lead and lag between the set's own items Suddenly, Attention, Tackle and Pride and the feelings already paired (fear, anger, sadness).
- **Guesses.** The results thread's: sadness lags anger and fear (`"a_leads"` for each, margin 3 seconds). The curator's chain's first link: no guess. The analyst's: sadness and wanting to undo move together (`"together"`), which is what his reading of SADNESS as a search would look like in ratings.
- **What the made world showed.** With fourteen made films, four raters an item who each lag by 1 to 6 seconds, and agreement between raters near 0.41, a lead was called in 0 of 100 runs where the two feelings moved together, and in 0 where one item's raters were slower by 2 seconds (the measured lag there was 2.0 seconds, inside the margin). A true lead of 8 seconds was called in 100 of 100, also with half as many events. A true lead of 3 seconds, which equals the margin, was called in 3. "Together" was met in 100 of 100 where nothing led. So this row can call a lead well beyond 3 seconds and cannot call one near it; the interval covers sampling and not the raters' own lag (`pf_leadlag.py`).
- **Limit sentence.** A rater moves a slider seconds after the scene, and different raters rated different items. Fourteen films are the sample.
- **Prior art.** Raters' reaction lags of about 3 to 5.5 seconds are in print (Mariooryad and Busso 2014). No published lead and lag among rated feelings in film was found; not called new.
- **What changes in the engine.** Time order on rated time, which sentence order in a text could not give.

### ATL4. A person-level atlas of the diary shelf (the analyst's; rule-defined; a filler)

For every diary of row ADM3's table and every pair of a bound feeling with a bound need or event: `ops/op_person_slopes.py`, giving the stepped-up repeat of her level and of her slope, and her own settings pulled toward the group against the group's on held-out days. The floor rule (section 1) applies: a feeling with more than a fifth of its ratings at the lowest step is not scored by the plain fit and goes to `ops/op_settings_inv.py` with `robust=True`; its plain figures are filed as a description. Pooled tables by feeling family and by days a person, with a false-discovery mark at 0.10. It carries no verdict. It shows where on the shelf anything of a person repeats. Limit sentence: an atlas of many cells finds some by chance; a cell marked here is a lead for a registered row.

### NUL9. A shuffle check on every landed row (rule-defined; a filler)

For each unsealed row of this sheet that landed with a verdict: its operator on the same arrays, 200 times, and the share of shuffles that return "met". For rows that work inside a person (SET2 to SET6, SET9, NKY3, FAD1, FAD2, ADP2, ANX1, BND1), the occasions are shuffled inside each person. For rows that compare people (NKY2, FAD3, and WWR1's description), the score is shuffled across people. Sealed rows (SHP1 to SHP4, TRT1, TRT2, TMP6r) are not covered, nor is FLM1, whose curves are films and not people. A row whose share is over 0.10 is flagged in the week's table. Limit sentence: a shuffle shows what the operator returns when occasions carry nothing; it cannot show that a met verdict is true.

### WK9T. The week's table

Filed at the closing wake and kept current at every return. One row for every lane of the handoff and every row of this sheet: its state (landed, running, stopped and why, void and why, waiting and on whom), its verdict word, its headline figure with interval, its limit sentence, its report's path. For the sealed lane, the count of jobs used and what each released.

**Limits for the gear (CPU-seconds a row).**

| Row | Limit | Sealed jobs at most |
|---|---|---|
| SET1 | 600,000 |  |
| SET2 | 60,000 |  |
| SET3 | 150,000 |  |
| SET4 | 60,000 |  |
| SET5 | 150,000 |  |
| SET6 | 200,000 |  |
| SET7 | 20,000 |  |
| SET8 | 300,000 |  |
| SET9 | 20,000 |  |
| SET10 | 150,000 |  |
| ANX1 | 40,000 |  |
| NKY2 | 20,000 |  |
| NKY3 | 60,000 |  |
| FAD1 | 30,000 |  |
| ADP2 | 30,000 |  |
| FAD2 | 60,000 |  |
| FAD3 | 10,000 |  |
| WWR1 | 10,000 |  |
| BND1 | 30,000 |  |
| FLM1 (waits, section 4) | 30,000 |  |
| ATL4 | 400,000 |  |
| NUL9 | 300,000 |  |
| SHP1 | 40,000 | 2 |
| SHP2 | 40,000 | 2 |
| SHP3 | 60,000 | 3 |
| SHP4 | 40,000 | 2 |
| SHP5 (waits, section 4) | 20,000 |  |
| TRT1 | 41,600 | 3 |
| TRT2 | 400,000 | 20 |
| TMP6r | 61,600 | 4 |
| WK9T | none |  |
| SAD1b (waits, section 4) | 150,000 |  |
| NKY1b (waits, section 4) | 60,000 |  |
| Sum | 3,643,200 (ceiling 3,700,000) | 36 |

## 4. Opens when (counted as zero hours)

| What | Waits on | Owner |
|---|---|---|
| FLM1 (the film ratings) | a card for the ratings set alone (OpenNeuro ds004872, CC0, a few megabytes); the scans are not needed | the data collection thread |
| The need diary's arms of rows SAD1 and NKY1, and its seven days in SET5 | `BWR2A_RESPONSE_CODES.json`: each field's answer range, direction and missing code, from the study's paper and materials. Week 8's units cannot start after Week 8's freeze, so the two arms are re-registered as Week 9 cards SAD1b and NKY1b: the same registered analysis as rows SAD1 and NKY1, with the need diary as the added source, and with those rows' limit sentences, prior art and Week 8 limits. They still wait on this file | the data collection thread |
| The film set's scans (the handoff's F3) | not this week: the imaging landing and row FLM1 | |
| SHP5 (a second database) | the Human Connectome Project's behavioural table, exported by step 3 of the data guide, with its card | the curator, then the data collection thread |
| The engine's card TP111 | this repository's return on rows SET2 to SET6 | this repository |
| His chain inside a loss, at its own scale of weeks | posting histories with dated posts, approved | the curator |
| The laughter lanes | nothing; ranked after every row here and not opened this week | |

## 5. Order, branch rules and what to drop

**Block 1.** The first wake sets the week up (amendments EK and EL: the gear, the watcher in block mode, the state file) and arms: the replay of SET1 and one replay for each other operator a block-1 row uses (`band`, `tworates`); SHP1 on the sealed lane, with TRT1's rehearsal and pilot behind it; and the rows whose sources and operators are already bound: BND1, FAD1, FAD2, ADP2, SET2, SET9. SET1's extension is the local filler.

**Then, in this order.** SET3, SET4. The admissions of ewhvs, of the Worry Waves ratings and of the need-support ratings, then SET5, SET6, SET7, ANX1, NKY2, NKY3, WWR1, FAD3. SHP2 as soon as SHP1 has released its table, then SHP4, then SHP3. TRT2's parts as soon as TRT1's pilot has released a table. SET8, SET10, ATL4 and NUL9 as fillers. FLM1, SHP5, SAD1b and NKY1b when they open. TMP6r last. WK9T at each return and at the close.

**The sealed lane's order.** SHP1, TRT1's rehearsal, TRT1's pilot, SHP2, SHP4, SHP3 (two jobs), then TRT2's parts, then TMP6r's pilot, then TMP6r. One job at a time, as installed. A pilot comes only before a long row: TRT1's pilot before TRT2, and one pilot before TMP6r. SHP1 to SHP4 are short and are their own pilot.

**Branch rules, written now.**

| If | Then |
|---|---|
| SET1's gate table passes no setting at a count | the rows that need that count do not fit that setting; they report the group's figures and say so; their slots go to SET8 and ATL4 (the handoff sends them to lane F, which waits on a file this week) |
| In SET2 and SET3 her own settings, pulled toward the group, do not beat the group's on held-out ratings | the week's table says the person was not recoverable at the game's counts; the engine's card TP111 is closed; SET5 and SET6 still run, since a diary's counts differ |
| SHP1's filed list has no stand-in for a need | SHP2 to SHP4 run on the rest and say which is missing |
| SHP1 itself ends with no table | if its exit names a line of the list, that name is corrected from the codebook and the job is run once more; if it fails again, SHP1 runs on its registered fallback list, and SHP2 with it, with Belonging as nearness and the body dropped and said so |
| A sealed job ends with no table | amendment EN's code is filed; one retry in the next block with that one thing changed; then the row closes with its disposition |
| TRT1's pilot releases no table after its retry | TRT2 and TMP6r do not run; the sealed lane's remaining jobs go to SHP3 |
| A unit fails | one retry in the next block, then closed with its disposition; nothing behind it waits unless it needs that unit's output |
| A newly admitted source does not bind as section 3 says | the rows that need it move to section 4 with the reason |

**What to drop if the week runs short, in this order.** TMP6r. NUL9. ATL4. SET10. SET8's long diaries with no pair bound. FAD3. WWR1. SET9. NKY3. SHP3. Nothing in sections A, C and D is dropped before these.

**A block's own drop order.** At each wake, units not yet started are ranked again by this section's order. What does not fit the next six hours at the rates in the state file is left out of that block from the end of the order upward, and stays in the week's list.

**Standing rule.** Where this sheet leaves a choice open, take the reading that claims less, and write the choice in the report. Nothing here waits on a question to the curator.

## 6. Guesses before data

| Row | Whose | Guess |
|---|---|---|
| SET1 | results thread | At the game's counts the dial and the baseline pass and the fading rates fail; at 14 days only the dial and the baseline pass; shares for two needs pass at 56 days (scored in the bundle) |
| SET2 | results thread | The dial repeats; her own settings beat a stranger's by a small clear margin, scored as her own slopes, pulled toward the group, beating the group's on held-out ratings (`kind="pooled_slopes_beat_group"`) |
| SET2 | analyst | Third run: for the group a bad surprise moves happiness more than a good one of the same size, and a person's share between the two does not repeat at these counts |
| SET3 | results thread | The dial and the baseline pass; the fading rates fail |
| SET4 | results thread | The fourth term of E3 does not repeat for a person |
| SET4 | analyst | Surprises beat level alone |
| SET4 | analyst | The third set does not beat surprises |
| SET5 | results thread | Fails at 7 days; in the longest diaries the dial and one need's share pass |
| SET6 | curator | His relative weightings can be extracted: at least one share passes in the longest diary with two or more needs |
| SET6 | results thread | Rival: no share passes under 30 days |
| SET7 | analyst | What she says moves her and her pooled slope or share fall inside the margin (m = 0.10); no made world was run for this margin, so it is filed as a description |
| SET7 | analyst | Rival: positive and above 0.2 once divided by the ceiling |
| SET8 | analyst | At every count real people's curves lie below the made world's middle spread |
| SET9 | analyst | Only her level repeats |
| SET10 | analyst | For the bad feelings a change in the need adds to its level; the change of the change adds nothing (a description) |
| ANX1 | curator | Anxiety is a mix of sadness and fear |
| ANX1 | print | Anxiety is fear by another word |
| ANX1 | analyst | Second rival: one bad mood under four words |
| NKY2 | analyst | Relatedness frustration goes with depressed and unhappy; autonomy frustration with angry and frustrated; each above its cross row |
| NKY3 | analyst | Each registered pair's need has the largest weight for its feeling: hostile with dissatisfied autonomy, ashamed with dissatisfied competence, inspired with satisfied competence |
| FAD1 | curator | Shame after criticism fades more slowly than pride after admiration |
| FAD3 | curator | A bad event still shows after more months than a good one: the product term is nearer zero for bad events |
| ADP2 | curator | More of a bad play than of a good one is still in the first rating of the next play |
| WWR1 | analyst | Her shape matches her own next wave better than a stranger's by a clear margin; no made world was run for this margin, so it is filed as a description |
| SHP2 | the map | Respect with Extraversion, Belonging with Agreeableness, Competence with Openness, Meaning with Conscientiousness |
| SHP2 | print | Neuroticism turned round leads every row |
| SHP2 | curator | Respect with Competence and Belonging with Meaning exceed the cross pairs; the body's link to Competence and to Meaning falls inside the margin once Respect and Belonging are held |
| SHP2 | analyst | Rival pairing: Respect with Belonging, and Competence with Meaning (`"columns"`) |
| SHP2 | results thread | The body's link to Competence stays |
| SHP4 | print | Meaning leads Belonging more than the reverse |
| SHP4 | results thread | Mastery leads standing more than the reverse |
| TRT2 | results thread | All five estimates are under 0.1 |
| BND1 | curator | A yes rises with intelligence and falls with the distance in ambition on both sides |
| FLM1 | results thread | Sadness lags anger and fear |
| FLM1 | analyst | Sadness and wanting to undo move together |

## 7. The return

`docs/exchange/WEEK9_RETURN.md`, pushed once a block, newest block first. Each block's section has these lines and no others.

1. Block number; when it was armed; when the wake came and by which trigger.
2. Landed: one line a unit, with its verdict word and its report's path.
3. Stopped or held: one line a unit, with its exit, its reason and the branch rule applied.
4. "Against, and clear": any result that went against a registered guess with its interval clear of it.
5. The sealed lane: each job's unit, elapsed seconds, native exit, what it released, and the count of jobs used and left.
6. Compute: CPU-seconds charged against the ceiling, free slots in minutes and why.
7. Next block: the units queued, the sealed jobs in order, and what was ready and not built.
8. The paths of the state file, of WK9T's table and of the predictions table.

The first return also says that the gear and the watcher were changed as amendments EK and EL have it, with the watch configuration's changed keys and the names of the Week 9 tools, and gives SET1's replay result.

## 8. Limits of this sheet

- The specified rows are fewer than the week is long. At this repository's measured pace they are built in the first days; after that the week is carried by the sealed parts, by the four rule-defined rows (SET8, SET10, ATL4, NUL9) and by what opens in section 4.
- The long panel's field names in row SHP1 are from the analyst's memory of public documentation, and only the names marked as bound are from this repository's record. The codebook and the check decide.
- Nothing about a person is fitted at a count the made world did not pass, and the made people react by the model's own lines.
- Rows NKY2, FAD3 and WWR1 compare people with one another, and say so. The others that concern a person work inside her.
- Every sealed row can end with no table. The pilot is there to make that cheap and to say why.
- The wake rule trades speed for sessions. A result can sit unread for up to six hours.
