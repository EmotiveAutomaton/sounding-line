# Shelf retention plan, 19 November 2026

From a planning pass requested by the curator on 19 November 2026, 09:30 Pacific. For the curator, the theory thread and the implementation thread. It replaces `claude/PROJECT_SHELF_READOUT_2026-11-15.md`.

## Status

- **19 November, 09:50 Pacific.** T0 and T1 were deleted on the curator's instruction: 70 documents. The shelf is at 1,253,642 of 2,000,000 (63%), with 84 documents. All 70 are also in the snapshot.
- **T2:** its 32 files were sent to the curator to save. They stay on the shelf until he says they're stored.
- `PROJECT_SHELF_READOUT_2026-11-15.md` was in T1 and is gone. This plan replaces it.
- **20 November, 07:30 Pacific.** The curator archived 20 of the 32 T2 files in Sounding Line's working copy at `docs/archive/claudeArchive/`, unpushed. Each was matched by exact byte size to its shelf copy, then deleted from the shelf. Eight more were deleted after a git hash match at the current heads (Sounding Line `05ba9fc`, ToMpathy `c5ebcfc`, Ghost `fe7b22f6`): the 14 and 15 November Sounding Line packets, the Ghost V31 packet and its pre-flight, both ToMpathy packets of finding 2 (now committed at the engine branch's root), and the 19 November theory errata (applied, and archived in the repository). `CORRECTIONS_LOG_ADDITION_2026-11-19.md` was deleted because the theory thread merged it into the log. The shelf is at 1,089,554 (54%), with 64 documents.
- **Waiting on the curator:** the 12 remaining T2 files and 10 of the 14 October records that part C harvested, sent to him for `claudeArchive`; the 4 October theory records marked private, sent as a zip for the NAS, because `claudeArchive` is not git-ignored and goes public when committed. Each leaves the shelf once he confirms it is stored. As of 11:50 none had reached `claudeArchive`.
- **20 November, 11:50 Pacific.** On the curator's word, `EVIDENCE_LEDGER.jsonl` was deleted (byte-identical at Sounding Line's `results/EVIDENCE_LEDGER_SEED_R29.jsonl`). The theory thread's one-time cleanup note asked for book parts A and B to go, now that `THEORY_BOOK_PARTS_A_B.md` holds both. The checks it gave passed: both parts carried their 19 November SHA-256 versions, the merged book its filed version at 440,046 bytes, and all 188 of the parts' `###` headings and all 2,383 of their non-empty lines appear word for word in the merged book. Part B was deleted. Deleting part A was refused by a safety check, so part A waits on the curator's word. The note was then deleted, as it asked. The 19 November packet set left, since the 20 November set replaces it: the ToMpathy nine-channel packet and the 19 November pre-flight are byte-identical in the repositories. Sounding Line's `PACKET_EXTENSION_2026-11-19.md` differs from the shelf's lattice packet in one line only, where the Spark's host name is blanked out; the host name is kept in `SPARK_FACTS.md`. The shelf is at 1,154,839 (58%), with 65 documents, after the other threads' filings of the morning.
- **One generation for handoffs:** the theory thread asks that `THEORY_HANDOFF_2026-11-19.md` and `THEORY_HANDOFF_2026-11-20.md` be treated as one generation, since the second points into the first, until a full handoff replaces both.
- **Best time for a pass:** right after the theory thread's full close, which now runs once a day at the first round of each date.
- **28 November, 18:30 Pacific.** The shelf had reached 1,774,604 (89%) with 116 documents, up about 620K since 20 November. On the curator's green light for anything truly zero loss, 23 documents were deleted after a check against the heads fetched at 17:58 (Sounding Line `7190d09`, ToMpathy `a18493a`, Ghost `fe7b22f6`): five handoffs (19 to 27 November) and twelve week 6 and week 7 packets and addenda, each byte-identical in Sounding Line or ToMpathy, with the 20 November pre-flight; the corrections additions of 20 to 23 November, every entry of which is word for word in the frozen or live log (only each file's title and merge instruction are absent); and book part A, all 1,105 of whose non-empty lines are in `THEORY_BOOK_PARTS_A_B.md`. The shelf is at 1,592,072 (80%), with 93 documents.
- **Archive set of 28 November:** `SHELF_ARCHIVE_PUBLIC_2026-11-28.zip` (215 files) and `SHELF_ARCHIVE_PRIVATE_2026-11-28.zip` (7 files) were sent to the curator. Together they hold the whole 19 November snapshot and every document on the shelf at 17:58 on 28 November, with SHA-256 manifests. Public goes to Sounding Line's `docs/archive/claudeArchive/`; private goes beside the repository, outside it. None of the 20 November batches had reached `claudeArchive`; this set supersedes them. Documents filed after 19 November and removed before 28 November without passing through this thread are not in it; the ones this thread removed on 20 November all have repository copies or merges, except its own cleanup note of that day.
- **Private, found 28 November:** seven documents open with a private marker: the four October theory records, the level set of 14 October ("Private; not for the repo"), and both raw-words files ("Never copied into a repository"). The 20 November public batch wrongly included that level set; it never reached the repository.
- **Waiting on the curator:** once the archive is placed and checked, 19 superseded non-theory documents (about 125K: the three old map pages, stale pre-flights and addenda, the 19 November guide and 21 November walkthrough, answered notes, the closed week's dispositions, and five old miscellany) can leave. 27 theory-dense documents (about 288K: old theory handoffs, the October records, last week's ledger and raw words, the frozen logs) stay until he says, by his wariness of 28 November. The state file is 357K (18% of the limit) and is the results thread's.
- **Structure, 28 November:** the curator rejected per-thread deletion. This thread becomes the shelf archive thread, the only one that deletes, under a proposed skill `shelf-archive`. Sounding Line's grind skill uses "the archive chat" for the data agent's chat, so this one is called the shelf archive.
- **The curator's ruling, Round 31:** the shelf belongs to this cleanup thread, revisited at about 85%. The fourteen October records may leave "if they get archived properly".
- **Owed to the theory thread:** the state file is 877 KB after Round 32 (about 254K, 13% of the limit) and grows by about 28K a round. Step 7 is the theory thread's to make at a full close, because its closing script rebuilds the file; it has offered to cut Rounds 16 to 28 with the carried Checked in and Read status sections (about 409 KB) once the curator wants it and the frozen volume has a private home. The book merge is done (`THEORY_BOOK_PARTS_A_B.md`); the register was not folded into the gallery.
- **29 November, 12:30 Pacific.** The shelf had reached 1,861,374 (93%) with 104 documents, up 269,302 in about 18 hours since the pass of 28 November. Where it came from, in bytes: the standing files grew in place by about 328K (the state file 57K, the figures page 60K, the citations file 58K, the live log 43K, the new map structure page 60K, the rest 50K); the open week's ledger and raw words by 237K; the week's three spec sheets, pre-flight and corrections addition by 292K; notes and the handoff by 49K. This thread's forecast of 28 November (back to 85% in one to two weeks) was wrong by about ten times, because it was drawn from the state file's growth alone.
- Six documents were deleted after a check at Sounding Line `1ce82a5` and ToMpathy `584a046`, fetched at 12:20: the week 8 packet and addendum and the ToMpathy one-day packet of 28 November, each byte-identical in its repository; the 28 November handoff, byte-identical at Sounding Line's `docs/design/stage-15/week6/THEORY_HANDOFF_R38.md`; and the corrections additions of 27 and 28 November, every entry of which is word for word in the live log (only each file's title and merge instruction are absent). The shelf is at 1,811,483 (90.6%) with 98 documents.
- **Archive of 29 November:** `SHELF_ARCHIVE_2026-11-29.zip` holds the 24 documents whose bytes weren't in the 28 November archive, and `MANIFEST_2026-11-29.csv` lists all 246 files across the three dated folders. The curator copied the 28 November archive, private part included, into Sounding Line's working copy; as of 12:20 nothing under `claudeArchive` is committed. His word on the private part, 29 November: the theory records and raw words can be public. Three documents carry machine or personal details and should stay out of any repository: `SPARK_FACTS.md`, `Project_Context_Refresh_2026-08-28.md` and `PROJECT_ASSESSMENT_2026-10-13.md`.
- **Waiting on the curator:** the placement check (the README's check line, or the desktop tools) before 27 archived documents leave, about 163K, taking the shelf to about 82%: the 19 of 28 November, and eight more: the 28 November pre-flight, five answered notes of 27 and 28 November, and the data guides of 26 and 27 November, which the seventh edition replaces. Then his word on: the three current spec sheets already byte-identical in their repositories (about 70K); the fourteen October records that part C harvested, which his Round 31 ruling lets leave once archived properly (about 125K); 21 more theory-dense documents (about 225K); and freezing the state file (378K, 18.9%), which only the results thread can do.
- **The floor:** standing files are about 53% of the limit and grew by about 4.8 points in this one day, and the open week's ledger and raw words added 3.5 more. No pass can remove either. With everything else gone, the shelf refills from about 79% in two or three working days like this one.
- **Skill cards of 29 November:** small edits to the results walk skill (`theory-round`) and to `theory-to-spec-sheets`: the shelf archive thread named as the only one that deletes, removed sheets read from the repositories, a warning before filing at 85% and 95%, and the current sheet named in every agent paste block. And to this thread's skill: current sheets byte-identical in a repository may leave, one archive zip a pass with a cumulative manifest, a check line for when the desktop tools aren't connected, and a kept-off-GitHub class in place of the private one.
- **29 November, 13:20 Pacific, second pass.** The curator pushed the archive. Sounding Line `9a8a50c` (12:59) holds 219 of the 246 manifest files under `docs/archive/claudeArchive/`, each byte-identical to its manifest entry by git blob hash, and 2 more at their own repository paths. Missing, and why: `SPARK_FACTS.md` and `Project_Context_Refresh_2026-08-28.md`, kept out on purpose (both standing, both still on the shelf); `PROJECT_ASSESSMENT_2026-11-14.md`, moved out in place of `PROJECT_ASSESSMENT_2026-10-13.md`, which is now in the public archive at `shelf_2026-11-19/`; and the 22 files of the noon zip, not yet pushed. The curator saved the three skill cards of 12:30.
- 22 documents were deleted after a re-check at Sounding Line `9a8a50c`, Ghost `0dc614b4` and ToMpathy `584a046`, fetched at 13:14, each byte-identical at a fetched head. The three current spec sheets of 29 November, by the skill's rule saved that day: `docs/design/stage-15/week9/PACKET.md` in Sounding Line, the ToMpathy week packet at the engine branch's root, and `docs/versions/v32-the-wrong-model/PACKET.md` in Ghost. And 19 archived documents, each in `claudeArchive/shelf_2026-11-28/`: the map pictures of 19, 21 and 22 November; the pre-flights of 21, 22, 27 and 28 November; the data guide of 19 November, the walkthrough of 21 November and the guide of 27 November; six answered notes of 27 and 28 November; the level set of 2 October, the fourth essays review and the IHFES deck. The shelf is at 1,572,671 (78.6%) with 76 documents.
- **Held this pass, with the reason:** `PROJECT_ASSESSMENT_2026-11-14.md` and `NOTE_TO_RESULTS_AND_ALIGNMENT_2026-11-28.md` have no repository copy yet. `DATA_GATHERING_GUIDE_2026-11-26.md` waits on the data collection thread, since its fifth edition said the agent's full lists are in it. `MIDWEEK_LEDGER_WEEK_TO_2026-11-27_DISPOSITIONS.md` stays with the ledger it keys. `Stage7_PassA_2026-09-04.md` (a September theory pass) and the theory addenda of 23 and 25 November are theory-dense, like the handoffs they amend. `THEORY_TO_PACKET_PROCESS_2026-11-11.md` is called superseded by nothing on the shelf. The list of 28 November wrongly counted the dispositions, the September pass and those two addenda as non-theory.
- **Waiting on the curator:** about 38 theory-dense documents (about 357K), every one now byte-identical in the public archive, and freezing the state file (378K, 18.9%). Both only on his word.
- **Growth:** nothing new was filed between 12:16 and 13:20; the only change was this plan. Standing files are about 53% of the limit and grow fastest on days with a full close.

## 1. Where the shelf stood at 09:32

- 154 documents at 2,027,510 of 2,000,000. The shelf is 27,510 over its limit.
- The limit counts tokens, not bytes. The documents total 6,994,115 bytes, so one unit is about 3.45 bytes.
- On 15 November the shelf held 130 documents at 1,485,910. Four days added 24 documents and 541,600.
- Nothing has left since the 15 November readout. All 20 of its band 5 documents and all 37 of band 4 are still here.

| What | Documents | Size | Share of the limit |
|---|---|---|---|
| Packets and specs | 40 | 358K | 17.9% |
| Errata in markdown | 11 | 200K | 10.0% |
| Machine twins (`.json`, `.jsonl`) | 9 | 210K | 10.5% |
| New standing files (book, ledger, gallery, register) | 6 | 243K | 12.2% |
| Theory state file | 1 | 172K | 8.6% |
| Verification and corrections logs | 2 | 141K | 7.1% |
| Handoffs | 15 | 87K | 4.4% |
| Pictures | 10 | 76K | 3.8% |
| Everything else | 60 | 540K | 27.0% |

## 2. What was checked

| Check | Method | Result |
|---|---|---|
| Sizes | The session's read-only copy of the shelf at `/mnt/project`, taken at 09:32 Pacific | Every document measured. Per-document figures are bytes scaled to the reported total |
| Repository copies | Git blob hash of each shelf document against the trees at Sounding Line `005f38f` (main), Ghost `fe7b22f6` (main), ToMpathy `14e2ced` (codex/0.3-engine) | 42 documents are byte-identical in a repository. 2 more match on 98% to 100% of lines |
| Errata applied | Each edit's inserted text searched for in `docs/theory` at Sounding Line's head | 164 of 174 edits found word for word. The 10 misses are older edits that later errata could have rewritten; not chased |
| Book coverage | Quoted passages of 30 characters or more in each older document, searched for in the book, gallery, register, ledger and state file | See finding 3 |

Limits of these checks:
- JSON and HTML probably cost more per byte than the figures show. After each tier, read the true total from `project_info`.
- The coverage test counts quoted passages. It can't see a position the book restates in its own words.
- Repository checks were against the three heads named above and no other branch.

## 3. Findings that shape the plan

1. **Old packets can go, and the loss is zero.** Every Ghost and Sounding Line packet on the shelf has a byte-identical copy in its repository. The 15 November readout matched by file name only; this pass matched contents.
2. **Two ToMpathy packets exist only on the shelf.** `TOMPATHY_0.3_ENGINE_READERS_PACKET_2026-11-14.md` and `TOMPATHY_0.3_ENGINE_TRIGGER_READER_PACKET_2026-11-15.md` are not on the engine branch. Its `docs/ENGINE_READERS_2026-11-17.md` and `docs/ENGINE_TRIGGER_READER_2026-11-22.md` share 0% and 2% of their lines. Both packets stay until the ToMpathy workspace commits them.
3. **The Theory Book's first edition is a November book.** Of 596 quoted passages in parts A and B, 431 trace to the state file, 85 to handoffs, 48 to errata, and 7 to the 22 theory records of 13 October to 7 November. Of 608 quoted passages in those 22 records, 6% share even a seven-word run with the book, gallery or state file, and 27% with the repository's theory files. The records of 13, 14 and 16 October are marked private and not for the public repository. Removing them now would repeat the failure the book was built to stop.
4. **Packets are under a fifth of the shelf.** The errata family (markdown plus machine twins) is as large as all packets together. The state file alone is 8.6% of the limit, the 25 October verification file 5%, and the ledger is stored twice.
5. **The ledger's two files are twins.** All 238 row ids of `EVIDENCE_LEDGER.jsonl` appear in `EVIDENCE_LEDGER.md`.
6. **The official Round 24 handoff has no full copy elsewhere.** The repository's `week6/THEORY_HANDOFF_R24.md` is an earlier, shorter edition (33 KB against 57 KB; 60% of lines shared).
7. **Sessions can read the shelf from disk.** In this session the whole shelf is at `/mnt/project` with `/` and inner dots in names turned to `_`. Searching it costs no context. The 15 November readout assumed sizes could not be seen and that reading meant loading a whole document.

## 4. The tiers

| Tier | What it is | Documents | Size | Shelf after it goes |
|---|---|---|---|---|
| T0 | A verified copy in a repository | 40 | 514K | 1,513,996 (76%) |
| T1 | Machine twins, stubs, superseded versions | 30 | 270K | 1,244,072 (62%) |
| T2 | Spent, and unique to the shelf: goes to the private archive first | 32 | 324K | 919,654 (46%) |
| Twin | `EVIDENCE_LEDGER.jsonl`, once a repository holds it | 1 | 53K | 866,595 (43%) |
| T3 | His rulings and research not yet in the book: stays until harvested | 25 | 274K | 592,190 (30%) |
| State split | Rounds 16 to 28 of the state file, frozen into an archive volume | part of 1 | about 123K | about 469,190 (23%) |
| Keep | The live working set | 26 | 592K | |

T0 and T1 lose nothing and need no preparation. T2 and T3 leave only after the snapshot archive is stored somewhere private.

## 5. Order of work

1. **Store the snapshot.** `SHELF_SNAPSHOT_2026-11-19.zip` holds all 154 documents under their shelf paths with a manifest of sizes, SHA-256 hashes and tiers. It goes on the NAS, not in a public repository: three records are marked private.
2. **Delete T0 and T1** in one batch. The shelf lands near 62%. Read the true total from `project_info`.
3. **Delete T2**, holding `WEBSITE_QUOTE_ERRATA_2026-10-02.md` until the quote fixes are confirmed live on the site. The shelf lands near 46%, or a point higher while that file is held.
4. **ToMpathy workspace:** commit the two packets of finding 2 at the repository root, as their predecessors were.
5. **Theory thread, next round:** move `EVIDENCE_LEDGER.jsonl` into the repository where the programs append their rows, and keep the markdown on the shelf.
6. **Theory thread, second edition of the book:** harvest the T3 records (the 22 measured in finding 3, plus three October records that hold his decisions). Each record leaves the shelf when its positions have entries or History lines.
7. **Theory thread, after one full round run from the book:** freeze Rounds 16 to 28 and the carried "Checked in" and "Read status" sections of the state file into an archive volume. The live state file keeps its header, the current round and the standing tables.

## 6. Standing rules

1. **The shelf is the working set. It is not the archive.** Public work that agents execute is archived in its repository. Everything else that leaves goes into a dated private snapshot.
2. **One generation.** The shelf holds one handoff, one picture and one packet set. When the next is filed, the last one leaves: packets after a hash match in the repository, handoffs and pictures into the next snapshot.
3. **Standing files are edited in place.** No dated copies of the book, ledger, gallery, register, state file, corrections log or this plan.
4. **One format per record.** Machine forms (`.jsonl`, `.edits.json`) live in the repository beside the code that reads them.
5. **Nothing unique leaves unharvested.** A record with his rulings leaves only after the book carries them.
6. **A budget.** The limit is 2,000,000. The target after this cleanup is under 50%. Whoever files a round reports the total from `project_info`. At 70% the oldest generation and any twin go before anything new is filed.
7. **Read by search, not by load.** Start from `THEORY_BOOK.md` and the ledger's tally. Pull single entries from parts A and B, the gallery and the state file with `grep` and line ranges on `/mnt/project`. Confirm the folder exists at the start of a session; it is a copy from session start and won't show later writes.

## 7. What could go wrong

| Risk | Guard |
|---|---|
| A deleted record held a position nobody carried forward | The snapshot holds everything. T3 stays until harvested |
| The book is trusted as complete when it is not | Finding 3 goes to the theory thread. The state split waits for one full round run from the book |
| A repository copy changes or a repository is retired | Git history keeps the blob. Hashes are in the manifest |
| The two unrecorded ToMpathy packets are lost | They are in Keep until committed |
| A thread is writing while documents are deleted | Delete in one batch while both threads are idle. Each thread lists the shelf again before its next write |
| Token figures are off for JSON and HTML | Read `project_info` after each tier |

## Appendix A. T0: a verified copy in a repository

| Document | Size | Note |
|---|---|---|
| `claude/SOUNDING_LINE_THEORY_ERRATA_2026-11-06.md` | 38K | byte-identical at sounding-line:docs/design/archive/SOUNDING_LINE_THEORY_ERRATA_2026-11-06.md |
| `claude/SOUNDING_LINE_THEORY_ERRATA_2026-10-14.md` | 37K | byte-identical at sounding-line:docs/design/archive/SOUNDING_LINE_THEORY_ERRATA_2026-10-14.md |
| `claude/SOUNDING_LINE_THEORY_ERRATA_2026-10-16.md` | 33K | byte-identical at sounding-line:docs/design/archive/SOUNDING_LINE_THEORY_ERRATA_2026-10-16.md |
| `claude/SOUNDING_LINE_THEORY_ERRATA_2026-10-17.md` | 30K | byte-identical at sounding-line:docs/design/archive/SOUNDING_LINE_THEORY_ERRATA_2026-10-17.md |
| `claude/SOUNDING_LINE_THEORY_ERRATA_2026-10-17.edits.json` | 24K | byte-identical at sounding-line:docs/design/archive/SOUNDING_LINE_THEORY_ERRATA_2026-10-17.edits.json |
| `claude/SOUNDING_LINE_STAGE15_WEEK5_PACKET_2026-11-07.md` | 23K | byte-identical at sounding-line:docs/design/stage-15/week5/PACKET.md |
| `claude/GHOST_SCALE_V25_WEEK_PACKET_2026-10-25.md` | 22K | byte-identical at ghost-scale-sim:docs/versions/v25-pieces-and-ends/GHOST_SCALE_V25_WEEK_PACKET_2026-10-25.md |
| `claude/SOUNDING_LINE_THEORY_ERRATA_2026-11-15_v2.md` | 21K | byte-identical at sounding-line:docs/design/archive/SOUNDING_LINE_THEORY_ERRATA_2026-11-15_v2.md |
| `claude/GHOST_SCALE_V26_THEORY_DAY_PACKET_2026-11-06.md` | 20K | byte-identical at ghost-scale-sim:docs/versions/v26-top-and-ends/day-20261106/PACKET.md |
| `claude/GHOST_SCALE_V27_WEEK_PACKET_2026-11-07.md` | 19K | byte-identical at ghost-scale-sim:docs/versions/v27-motives-and-set-points/PACKET.md |
| `claude/GHOST_SCALE_NEXT_ROUND_SPEC_2026-10-14.md` | 17K | byte-identical at ghost-scale-sim:docs/versions/v23-research-division/GHOST_SCALE_NEXT_ROUND_SPEC_2026-10-14.md |
| `claude/TOMPATHY_ENGINE_SKELETON_SPEC_2026-10-14.md` | 16K | byte-identical at tompathy(0.3-engine):TOMPATHY_ENGINE_SKELETON_SPEC_2026-10-14.md |
| `claude/GHOST_SCALE_V26_WEEK_PACKET_2026-11-01.md` | 15K | byte-identical at ghost-scale-sim:docs/versions/v26-top-and-ends/GHOST_SCALE_V26_WEEK_PACKET_2026-11-01.md |
| `claude/SOUNDING_LINE_STAGE15_WEEK5_BACK_HALF_PACKET_2026-11-11.md` | 15K | byte-identical at sounding-line:docs/design/stage-15/week5/PACKET_BACK_HALF.md |
| `claude/SOUNDING_LINE_STAGE15_WEEK5_TWO_DAY_PACKET_2026-11-12.md` | 14K | byte-identical at sounding-line:docs/design/stage-15/week5/PACKET_TWO_DAY.md |
| `claude/PHASE_2_4_STAGE_8_CONTEXT.md` | 14K | byte-identical at sounding-line:docs/design/archive/stage-08/PHASE_2_4_STAGE_8_CONTEXT.md |
| `claude/TOMPATHY_DRIVER_2026-10-16.md` | 13K | byte-identical at tompathy(0.3-engine):TOMPATHY_DRIVER_2026-10-16.md |
| `claude/GHOST_SCALE_V29_PACKET_2026-11-12.md` | 11K | byte-identical at ghost-scale-sim:docs/versions/v29-above-the-loops/PACKET.md |
| `claude/SOUNDING_LINE_THEORY_ERRATA_2026-11-07.md` | 11K | byte-identical at sounding-line:docs/design/archive/SOUNDING_LINE_THEORY_ERRATA_2026-11-07.md |
| `claude/GHOST_SCALE_PACKET_2026-10-17.md` | 10K | byte-identical at ghost-scale-sim:docs/versions/v23-research-division/GHOST_SCALE_PACKET_2026-10-17.md |
| `claude/SOUNDING_LINE_THEORY_ERRATA_2026-11-15_v3.md` | 10K | byte-identical at sounding-line:docs/design/archive/SOUNDING_LINE_THEORY_ERRATA_2026-11-15_v3.md |
| `claude/GHOST_SCALE_V30_PACKET_2026-11-14.md` | 9K | byte-identical at ghost-scale-sim:docs/versions/v30-the-readers-side/PACKET.md |
| `claude/TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-10-25.md` | 9K | identical apart from whitespace at tompathy(0.3-engine):TOMPATHY_0.3_ENGINE_WEEK_PACKET_2026-10-25.md |
| `claude/TOMPATHY_ENGINE_PACKET_2026-10-17.md` | 9K | byte-identical at tompathy(0.3-engine):TOMPATHY_ENGINE_PACKET_2026-10-17.md |
| `claude/TOMPATHY_0.3_ENGINE_BACK_HALF_PACKET_2026-11-11.md` | 8K | byte-identical at tompathy(0.3-engine):TOMPATHY_0.3_ENGINE_BACK_HALF_PACKET_2026-11-11.md |
| `claude/SOUNDING_LINE_THEORY_FILING_2026-10-18.md` | 8K | byte-identical at sounding-line:docs/design/archive/SOUNDING_LINE_THEORY_FILING_2026-10-18.md |
| `claude/GHOST_SCALE_V28_PACKET_2026-11-11.md` | 8K | byte-identical at ghost-scale-sim:docs/versions/v28-maps/PACKET.md |
| `claude/GEAR3_ROUND2_MAKER_HISTORY_SPEC_2026-10-13.md` | 7K | byte-identical at sounding-line:docs/design/stage-14/GEAR3_ROUND2_MAKER_HISTORY_SPEC_2026-10-13.md |
| `claude/TOMPATHY_THREE_VIEWS_CARRY_FORWARD_2026-10-18.md` | 7K | byte-identical at tompathy(0.3-engine):TOMPATHY_THREE_VIEWS_CARRY_FORWARD_2026-10-18.md |
| `claude/TOMPATHY_0.3_ENGINE_TWO_DAY_PACKET_2026-11-12.md` | 6K | byte-identical at tompathy(0.3-engine):TOMPATHY_0.3_ENGINE_TWO_DAY_PACKET_2026-11-12.md |
| `claude/SOUNDING_LINE_WEEK_PACKET_2026-10-18.md` | 5K | 98% of lines identical at sounding-line:docs/design/stage-15/drive/WEEK_PACKET_20261018.md |
| `claude/GHOST_SCALE_PROGRAM_ERRATA_2026-10-10.md` | 5K | byte-identical at ghost-scale-sim:docs/versions/v21-supporting-mechanisms/GHOST_SCALE_PROGRAM_ERRATA_2026-10-10.md |
| `claude/THEORY_HANDOFF_2026-11-11.md` | 5K | byte-identical at sounding-line:docs/design/stage-15/week5/THEORY_HANDOFF_2026-11-11.md |
| `claude/GHOST_SCALE_PACKET_2026-10-18.md` | 4K | byte-identical at ghost-scale-sim:docs/versions/v23-research-division/GHOST_SCALE_PACKET_2026-10-18.md |
| `claude/GHOST_SCALE_ADDENDUM_2026-10-16.md` | 4K | byte-identical at ghost-scale-sim:docs/versions/v23-research-division/addendum/GHOST_SCALE_ADDENDUM_2026-10-16_REV2.md |
| `claude/GHOST_SCALE_NEXT_TEST_SET_2026-10-13.md` | 4K | byte-identical at ghost-scale-sim:docs/versions/v22-mechanism-tests/GHOST_SCALE_NEXT_TEST_SET_2026-10-13.md |
| `claude/GHOST_V28_PREFLIGHT_SUMMARY_2026-11-11.md` | 2K | byte-identical at ghost-scale-sim:docs/versions/v28-maps/preflight/PREFLIGHT_SUMMARY.md |
| `claude/GHOST_V29_PREFLIGHT_SUMMARY_2026-11-12.md` | 1K | byte-identical at ghost-scale-sim:docs/versions/v29-above-the-loops/preflight/PREFLIGHT_SUMMARY.md |
| `claude/PREFLIGHT_SUMMARY_2026-11-14.md` | 1K | byte-identical at ghost-scale-sim:docs/versions/v30-the-readers-side/PREFLIGHT_SUMMARY.md |
| `claude/RECORD_KEEPING_RECOMMENDATION_2026-11-10.md` | 1K | byte-identical at sounding-line:docs/design/program/RECORD_KEEPING_RECOMMENDATION_20261110.md |

## Appendix B. T1: twins, stubs and superseded versions

| Document | Size | Note |
|---|---|---|
| `claude/WEBSITE_QUOTE_ERRATA_2026-10-02.json` | 31K | machine twin of the markdown of the same name |
| `claude/SOUNDING_LINE_THEORY_ERRATA_2026-10-14.edits.json` | 30K | machine twin of an applied errata; the edits are in the theory files at HEAD |
| `claude/SOUNDING_LINE_THEORY_ERRATA_2026-11-06.edits.json` | 27K | machine twin of an applied errata; the edits are in the theory files at HEAD |
| `claude/SOUNDING_LINE_THEORY_ERRATA_2026-10-16.edits.json` | 27K | machine twin of an applied errata; the edits are in the theory files at HEAD |
| `claude/TOMPATHY_ESSAYS_v3_CITED_2026-10-16.md` | 14K | superseded by the fourth version or reviews one |
| `claude/PROJECT_ASSESSMENT_2026-10-13.md` | 14K | superseded by the 14 November assessment |
| `claude/THEORY_PICTURE_2026-11-15.html` | 11K | superseded picture; the 19 November picture replaces it |
| `claude/THEORY_PICTURES_2026-11-09.html` | 10K | superseded picture; the 19 November picture replaces it |
| `claude/SOUNDING_LINE_WING_PACKET_2026-10-25.md` | 9K | draft superseded the same day by the week packet |
| `claude/SOUNDING_LINE_THEORY_ERRATA_2026-11-07.edits.json` | 9K | machine twin of an applied errata; the edits are in the theory files at HEAD |
| `claude/TOMPATHY_ESSAYS_REVIEW_R3_2026-10-16.md` | 9K | superseded by the fourth version or reviews one |
| `claude/SOUNDING_LINE_THEORY_ERRATA_2026-11-15_v3.edits.json` | 8K | machine twin of an applied errata; the edits are in the theory files at HEAD |
| `claude/THEORY_PICTURES_2026-11-13.html` | 8K | superseded picture; the 19 November picture replaces it |
| `claude/THEORY_PYRAMID_2026-11-08.html` | 8K | superseded picture; the 19 November picture replaces it |
| `claude/TOMPATHY_ESSAYS_REVIEW_R2_2026-10-16.md` | 7K | superseded by the fourth version or reviews one |
| `claude/TOMPATHY_ESSAYS_PICTURE_PROMPTS_2026-10-16.md` | 7K | superseded by the fourth version or reviews one |
| `claude/GHOST_SCALE_WING_PACKET_2026-10-25.md` | 7K | draft superseded the same day by the week packet |
| `claude/THEORY_PICTURE_WHOLE_2026-11-10.html` | 6K | superseded picture; the 19 November picture replaces it |
| `claude/THEORY_PICTURE_WHOLE_2026-11-09.html` | 6K | superseded picture; the 19 November picture replaces it |
| `claude/PROJECT_SHELF_READOUT_2026-11-15.md` | 5K | superseded by this plan |
| `claude/THEORY_PICTURE_2026-11-14.html` | 4K | superseded picture; the 19 November picture replaces it |
| `claude/THEORY_PICTURE_2026-11-14_R18.html` | 4K | superseded picture; the 19 November picture replaces it |
| `claude/PROJECT_ASSESSMENT_2026-11-09.md` | 4K | superseded by the 14 November assessment |
| `claude/THEORY_PYRAMID_2026-11-07.html` | 2K | superseded picture; the 19 November picture replaces it |
| `claude/TOMPATHY_WING_ADDENDUM_2026-10-25.md` | 2K | draft superseded the same day by the week packet |
| `claude/SOUNDING_LINE_THEORY_ERRATA_2026-11-15.md` | 0K | pointer stub, under 1 KB |
| `claude/TOMPATHY_RESEARCH_PREVIEW_SPEC_2026-10-16.md` | 0K | pointer stub, under 1 KB |
| `claude/SOUNDING_LINE_THEORY_ERRATA_2026-10-13.md` | 0K | pointer stub, under 1 KB |
| `claude/GHOST_SCALE_V25_WEEK_PACKET_2026-10-25_DRAFT.md` | 0K | pointer stub, under 1 KB |
| `claude/SOUNDING_LINE_THEORY_ERRATA_2026-10-13.edits.json` | 0K | stub |

## Appendix C. T2: spent and unique; archive first

| Document | Size | Note |
|---|---|---|
| `claude/VERIFICATION_2026-10-25.md` | 100K | audit trail of one October delivery; 100K tokens |
| `claude/THEORY_HANDOFF_2026-11-15_R24_OFFICIAL.md` | 16K | spent handoff; packets written; superseded by the 19 November handoff |
| `claude/WEBSITE_QUOTE_ERRATA_2026-10-02.md` | 16K | HOLD until the quote fixes are confirmed live on the site |
| `claude/STEAL_LIST_2026-10-16.md` | 16K | dated snapshot or plan; superseded by later state |
| `claude/TOMPATHY_ESSAYS_v4_CITED_2026-10-16.md` | 15K | essay working files; the essays are published |
| `claude/TOMPATHY_HELP_OUTLINES_2026-10-15.md` | 13K | essay working files; the essays are published |
| `claude/TOMPATHY_ESSAYS_BIBLIOGRAPHY.md` | 11K | essay working files; the essays are published |
| `claude/Stage7_TheoryPass_Questions_2026-09-04.md` | 10K | September theory pass |
| `claude/TOMPATHY_ESSAYS_PICTURE_PROMPTS_v2_2026-10-16.md` | 9K | essay working files; the essays are published |
| `claude/Stage7_PassB_2026-09-04.md` | 9K | September theory pass |
| `claude/THEORY_HANDOFF_2026-11-12_R15.md` | 9K | spent handoff; packets written; superseded by the 19 November handoff |
| `claude/CURATOR_BRIEF_2026-10-25.md` | 8K | dated snapshot or plan; superseded by later state |
| `claude/TOMPATHY_DEMO_AND_ENGINE_PACKET_2026-10-18.md` | 8K | dated snapshot or plan; superseded by later state |
| `claude/THEORY_HANDOFF_2026-11-14_R18.md` | 7K | spent handoff; packets written; superseded by the 19 November handoff |
| `claude/THEORY_HANDOFF_2026-11-13.md` | 7K | spent handoff; packets written; superseded by the 19 November handoff |
| `claude/THEORY_HANDOFF_2026-11-12.md` | 7K | spent handoff; packets written; superseded by the 19 November handoff |
| `claude/FAST_LANE_PLAN_2026-10-16.md` | 6K | dated snapshot or plan; superseded by later state |
| `claude/THEORY_HANDOFF_2026-11-14.md` | 6K | spent handoff; packets written; superseded by the 19 November handoff |
| `claude/STATE_READ_2026-10-18.md` | 6K | dated snapshot or plan; superseded by later state |
| `claude/IHFES_TALK_PLAN_2026-10-16.md` | 5K | talk given 22 October |
| `claude/Stage7_PassA_2026-09-04.md` | 4K | September theory pass |
| `claude/THEORY_HANDOFF_2026-11-15_R20.md` | 4K | spent handoff; packets written; superseded by the 19 November handoff |
| `claude/THEORY_HANDOFF_2026-11-15_R23.md` | 4K | spent handoff; packets written; superseded by the 19 November handoff |
| `claude/THEORY_HANDOFF_2026-11-11_R13.md` | 4K | spent handoff; packets written; superseded by the 19 November handoff |
| `claude/THEORY_HANDOFF_2026-11-15_R21.md` | 4K | spent handoff; packets written; superseded by the 19 November handoff |
| `claude/LEVEL_SET_2026-10-02.md` | 4K | dated snapshot or plan; superseded by later state |
| `claude/THEORY_HANDOFF_2026-11-15_R22.md` | 3K | spent handoff; packets written; superseded by the 19 November handoff |
| `claude/THEORY_HANDOFF_2026-11-15.md` | 3K | spent handoff; packets written; superseded by the 19 November handoff |
| `claude/TOMPATHY_ESSAYS_REVIEW_R4_2026-10-16.md` | 2K | essay working files; the essays are published |
| `claude/LEVEL_SET_2026-10-14.md` | 2K | dated snapshot or plan; superseded by later state |
| `claude/IHFES_DECK_v10_2026-10-20.md` | 2K | talk given 22 October |
| `claude/THEORY_ADDENDUM_2026-11-18.md` | 2K | spent handoff; packets written; superseded by the 19 November handoff |

## Appendix D. T3: stays until the book carries it

| Document | Size | Note |
|---|---|---|
| `claude/THEORY_RECORD_2026-10-14.md` | 32K | his rulings or research; not yet in the Theory Book |
| `claude/RESEARCH_2026-10-18.md` | 32K | his rulings or research; not yet in the Theory Book |
| `claude/THEORY_UPDATE_AND_RESEARCH_2026-11-01.md` | 19K | his rulings or research; not yet in the Theory Book |
| `claude/STATE_READ_AND_QUESTIONS_2026-10-30.md` | 17K | his rulings or research; not yet in the Theory Book |
| `claude/RESULTS_AND_ENGINE_PLAN_2026-10-14.md` | 16K | his rulings or research; not yet in the Theory Book |
| `claude/THEORY_PASS_2026-10-17.md` | 16K | his rulings or research; not yet in the Theory Book |
| `claude/THEORY_DISCUSSION_2026-11-06.md` | 15K | his rulings or research; not yet in the Theory Book |
| `claude/THEORY_RECORD_2026-10-16_PM.md` | 14K | his rulings or research; not yet in the Theory Book |
| `claude/THEORY_RESEARCH_2026-10-25.md` | 11K | his rulings or research; not yet in the Theory Book |
| `claude/PANKSEPP_UNUSUAL_ACTIVATIONS_2026-11-01.md` | 10K | his rulings or research; not yet in the Theory Book |
| `claude/THEORY_PASS_2026-10-16.md` | 10K | his rulings or research; not yet in the Theory Book |
| `claude/THEORY_WALKTHROUGH_2026-11-07.md` | 10K | his rulings or research; not yet in the Theory Book |
| `claude/LEVEL_SET_AND_QUESTIONS_2026-10-19.md` | 8K | his rulings or research; not yet in the Theory Book |
| `claude/DRIVES_AND_NEEDS_PRIMER_2026-10-21.md` | 8K | his rulings or research; not yet in the Theory Book |
| `claude/THEORY_BREADCRUMBS_2026-11-07.md` | 7K | his rulings or research; not yet in the Theory Book |
| `claude/DIRECTION_2026-10-18.md` | 7K | his rulings or research; not yet in the Theory Book |
| `claude/THEORY_ROUND2_2026-10-17.md` | 7K | his rulings or research; not yet in the Theory Book |
| `claude/THEORY_RECORD_2026-10-13.md` | 7K | his rulings or research; not yet in the Theory Book |
| `claude/THEORY_READINESS_2026-11-06.md` | 7K | his rulings or research; not yet in the Theory Book |
| `claude/THEORY_QUESTIONS_2026-10-18.md` | 6K | his rulings or research; not yet in the Theory Book |
| `claude/THEORY_RECORD_2026-10-16.md` | 6K | his rulings or research; not yet in the Theory Book |
| `claude/THEORY_QUESTIONS_2026-10-17.md` | 4K | his rulings or research; not yet in the Theory Book |
| `claude/DISCUSSION_LEDGER_2026-11-01.md` | 3K | his rulings or research; not yet in the Theory Book |
| `claude/THEORY_QUESTIONS_2026-10-18_PM.md` | 2K | his rulings or research; not yet in the Theory Book |
| `claude/LEXICON_DRAFT_2026-10-13.md` | 1K | his rulings or research; not yet in the Theory Book |

## Appendix E. Keep: the live working set

| Document | Size | Note |
|---|---|---|
| `claude/THEORY_THREAD_STATE_2026-11-04.md` | 172K | dated archive of rounds; split in step 7 |
| `claude/TABLE_GALLERY.md` | 84K | standing file |
| `claude/THEORY_BOOK_B_NEEDS_TOOLBOX.md` | 56K | standing file |
| `claude/THEORY_BOOK_A_CHANNELS.md` | 44K | standing file |
| `claude/CORRECTIONS_LOG.md` | 42K | standing file both threads write to |
| `claude/EVIDENCE_LEDGER.md` | 39K | standing file; the tally is read first |
| `claude/THEORY_PICTURE_2026-11-19.html` | 17K | current picture |
| `claude/PREDICTIONS_REGISTER.md` | 15K | standing file |
| `claude/PUBLISHABLE_FINDINGS_2026-10-20.md` | 14K | the only record of what is ready to publish |
| `claude/TOMPATHY_0.3_ENGINE_READERS_PACKET_2026-11-14.md` | 14K | not in the repository yet; leaves once committed |
| `claude/SOUNDING_LINE_STAGE15_WEEK6_FULL_WEEK_PACKET_2026-11-15.md` | 13K | current packet; byte-identical in the repository |
| `claude/TOMPATHY_0.3_ENGINE_TRIGGER_READER_PACKET_2026-11-15.md` | 10K | current packet; not in the repository yet |
| `claude/GHOST_SCALE_V31_PACKET_2026-11-15.md` | 9K | current packet; byte-identical in the repository |
| `claude/DATA_COLLECTION_WALKTHROUGH_2026-11-15.md` | 8K | live: data collection is running |
| `ResearchProgram_Context.md` | 7K | his own context document |
| `claude/SOUNDING_LINE_STAGE15_WEEK6_PACKET_2026-11-14.md` | 7K | base of the current packet; byte-identical in the repository |
| `claude/PROJECT_ASSESSMENT_2026-11-14.md` | 6K | latest assessment |
| `claude/THEORY_HANDOFF_2026-11-19.md` | 6K | current handoff |
| `claude/DATA_AGENT_INSTANTIATION_NOTE_2026-11-15.md` | 6K | live: data collection is running |
| `claude/THEORY_BOOK.md` | 6K | standing file; the index to read first |
| `claude/DATA_COLLECTION_HOWTO_2026-11-15.md` | 5K | live: data collection is running |
| `claude/DATA_COLLECTION_PACKET_2026-11-15.md` | 5K | live: data collection is running |
| `claude/SPARK_FACTS.md` | 3K | live facts sheet |
| `claude/PREFLIGHT_SUMMARY_2026-11-15.md` | 2K | current packet set; byte-identical in the repository |
| `Project_Context_Refresh_2026-08-28.md` | 2K | his own context document |
| `claude/THEORY_TO_PACKET_PROCESS_2026-11-11.md` | 1K | how the two threads work together |
