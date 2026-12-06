# Data gathering guide (tenth edition, 3 December 2026)

Do the steps in order. Each one stands alone. Save every download into the agent's inbox, one folder per source. The record is at the bottom.

Whenever a step says "the inbox":

```powershell
explorer "$env:SOUNDING_LINE_DATA_ROOT\_inbox"
```

**Where you are this morning.** The HCP loop finished overnight. DREAMER approved you at 04:14. eRisk 2020 and 2021 are downloaded. Two drafts are still unsent (the eRisk 2019 ask and the UK Data Service help desk). Waiting on others: World Values Survey, Add Health, WASSA, Dezutter, UK Data Service.

---

## Step 1. Check the HCP download really finished (2 minutes)

"done" only means the loop ended. This counts what landed. Paste it in PowerShell:

```powershell
$t = "$env:SOUNDING_LINE_DATA_ROOT\_inbox\hcp-task-maps"
$people = (Get-ChildItem $t -Directory).Count
$tasks = (Get-ChildItem $t -Directory -Recurse -Filter "tfMRI_*" | Where-Object { (Get-ChildItem $_.FullName -Recurse -File).Count -gt 0 }).Count
$gb = (Get-ChildItem $t -Recurse -File | Measure-Object Length -Sum).Sum / 1GB
"{0} people, {1} task folders with files, {2:N1} GB" -f $people, $tasks, $gb
```

- **About 1,100 people and about 3,000 task folders:** it worked. Go to the next line.
- **Far fewer task folders:** some people failed quietly. Run the resume loop from yesterday's guide (step 3 there, the `sync` version). It only fetches what's missing.

Then turn sleep back on:

```powershell
powercfg /change standby-timeout-ac 30
```

---

## Step 2. Download DREAMER (5 minutes)

1. Open https://zenodo.org/records/546113 and make sure you're logged in (top right).
2. Scroll to **Files**. They're no longer marked restricted.
3. Click **Download all** (or the download button beside each file).
4. Move the files from Downloads into a new folder, `_inbox\dreamer`:

```powershell
$d = New-Item -ItemType Directory -Force "$env:SOUNDING_LINE_DATA_ROOT\_inbox\dreamer"
explorer $d
```

---

## Step 3. Two emails in your Gmail drafts (2 minutes)

1. Gmail, **Drafts**.
2. **"Re: eRisk 2019, 2020 and 2021 collections"** (to Ezra Aragón). It asks for the 2019 set he left out. Click **Send**.
3. **"Account registration stuck..."** (to the UK Data Service help desk).
   - If yesterday's reset link got you in, delete this draft.
   - If it didn't, or you never tried it, click **Send**.

---

## Step 4. Paste the new block to the data agent (2 minutes)

This one does three things: takes in what landed, asks for a status line on everything earlier, and starts a wave of sets **I'm suggesting**, not ones another thread asked for. Why each one earns its place is in the record below.

```text
Curator additions, 3 December 2026. Keep every transfer that is running.

1. Intake. Verify, card and register:
   - hcp-task-maps: the per-person loop finished. Count people and, per task (EMOTION, SOCIAL, GAMBLING), how many people have level-2 GrayordinatesStats files. Report any person with none. Card under the HCP open-access terms.
   - hcp-groupavg (netmats and PTN maps zips) and hcp-csv (two session-summary zips).
   - dreamer: access granted by the owners on Zenodo. Request-gated, so class S. Structure only.
   - erisk: 2020 Task 2 (training and test) and 2021 Task 3, under signed user agreements. Class S, sealed for remote models. Structure only: file lists, counts of users and posts, the questionnaire file layout, date fields. No post text in any report or card. 2019 has been requested.
   - faced, and anything else in the inbox not yet carded.

2. Status. One line each on every item in the 2 December morning block (1a to 5f) and the 28 November evening heavy wave: landed, running, blocked (why), or not started.

3. New sets, suggested by the data collection thread. Open ones: fetch now, in this order. Card each with terms, R48 class, people, texts per person, and the outside score.
   a. EmoBank (github.com/JULIELab/EmoBank): 10,000 sentences rated for valence, arousal and dominance from the writer's view and the reader's view, with individual per-annotator ratings.
   b. CaSiNo (github.com/kushalchawla/CaSiNo; also in ConvoKit as casino-corpus): 1,030 negotiation dialogues with each participant's demographics, Big Five, social value orientation, satisfaction, and rating of how much they liked the other person.
   c. Global Flourishing Study, waves 1 to 3, through the Center for Open Science on OSF: about 200,000 people in 22 countries; meaning and purpose, relationships, character, health, happiness. Released without pre-registration; if a login or form is still required, stop and list it.
   d. Reddit Mental Health Dataset (zenodo.org/records/3941387; PDDL; the authors note re-use is subject to Reddit API terms): posts from 28 subreddits, 2018 to 2020, dated, with author fields. Card posts per author and how many authors post both before and after March 2020.
   e. AI-art attribution studies with open data, where the same artwork is labelled human-made or AI-made: Bellaiche et al. 2023 (Cognitive Research: Principles and Implications, doi:10.1186/s41235-023-00499-6) and Millet et al. 2023 (Computers in Human Behavior, doi:10.1016/j.chb.2023.107707). Read each data statement; fetch what is open. Then census other label-manipulation studies with open trial-level data.
   f. WESAD (UCI Machine Learning Repository): 15 people, chest and wrist physiology through baseline, stress and amusement conditions, with self-reports after each.
   g. Enron email corpus (cs.cmu.edu/~enron): dated mail from about 150 employees, many messages per person. Card how sender roles can be joined from a published role list.
   h. EPITOME (Sharma et al. 2020, github.com/behavioral-data/Empathy-Mental-Health): the Reddit portion only; replies rated for three kinds of empathy.
   i. BIRAFFE2 (Zenodo; game play and affective stimuli with physiology and personality, about 100 people): check terms, fetch if open.
   j. Global Preferences Survey (gps.iza.org): risk, patience, altruism, reciprocity and trust for about 80,000 people in 76 countries. If the download needs a form, stop and list it for me.

4. Census, continuing: (a) open studies where the same people wrote text and completed a meaning-in-life measure (MLQ, SoMe or similar); (b) open sets where each person left 5 or more texts beside any questionnaire. List what you find before fetching anything request-gated.

5. Cards as before: R48 class, the terms sentence that bars reporting results (quoted or "none found"), and the remote-model line.

6. Report as usual: five lines per batch, then the paste line.
```

---

## Step 5 (optional, for speed). Start a second agent just for the big downloads (5 minutes)

The agent works one queue in order and checks every file, so a 2-terabyte pull blocks everything behind it. A second agent session that only downloads, and never touches the registry, lets the first keep carding small, valuable sets. Open a new agent session the same way you open the current one, and paste this:

```text
You are data agent B for Sounding Line. You only download. Agent A owns the registry; you never write to _registry, open/, private/ or _handoffs/, and you never verify or card anything.

Rules: official sources only; read the terms first; never run, unpickle or load anything you download; CPU only; keep at least 2 TiB free and stop if you'd go below it; no accounts, forms, licence clicks or emails.

Work this list, one source at a time, into $env:SOUNDING_LINE_DATA_ROOT\_inbox\heavy\<source-name>\, and keep a plain log at $env:SOUNDING_LINE_DATA_ROOT\_inbox\heavy\LOG_B.md (date, source, files, bytes, any refusal):
1. Seamless Interaction: all audio and all per-frame visual feature files; then video for the naturalistic (non-actor) interactions. Up to 14 TiB in all. Skip anything agent A already has (check the registry read-only).
2. Story and film fMRI on OpenNeuro with per-person questionnaires, comprehension scores or continuous ratings, up to 6 TiB in all; Emo-FilM imaging (ds004892) first.
3. Amazon Reviews 2023 review files (all categories) and item metadata without images, from amazon-reviews-2023.github.io, up to 1 TiB.
4. ConvoKit's large corpora (the Reddit corpora and wikiconv-English), up to 2 TiB.
When each source finishes, add one line to LOG_B.md saying "ready for A". Report to the curator every few hours in three lines.
```

Then tell agent A, in one line: `Agent B is downloading the heavy wave into _inbox\heavy; verify each source when LOG_B.md marks it ready, and don't fetch those sources yourself.`

**The catch:** two agents writing to the same NAS at once can slow each other down, and if B ever touched the registry the two could overwrite each other. The block forbids that, but if you see B writing outside `_inbox\heavy`, stop it.

---

## Step 6. Wait (nothing to do)

These come by email. When one arrives, the download goes into its own inbox folder:

- **World Values Survey:** to `_inbox\wvs-wave7`.
- **Add Health (ICPSR):** to `_inbox\add-health`.
- **WASSA organizers:** to `_inbox\wassa-2024`.
- **eRisk 2019:** to `_inbox\erisk`.
- **Dezutter:** tell me what she says.

---

## Optional, when you have time

The click-by-click versions are in yesterday's guide (`claude/DATA_GATHERING_GUIDE_2026-12-02.md`, "Optional steps, explained"):

- **Stack Exchange.** The dump is on each **site's** own profile page: join the site, open your profile, then **Settings**, then **Data dump access** under the Access heading.
- **ArtEmis** (a form), **HRS** and **PSID** (registration), and **K-EmoPhone** (only with a non-Gmail address).

---
---

# The record (3 December 2026, 05:15 Pacific)

## State

| Item | State |
|---|---|
| HCP | behavioural table and group averages held; netmats, network maps and session summaries downloaded; per-person task maps loop finished overnight (count in step 1) |
| eRisk | 2020 and 2021 downloaded; 2019 ask drafted, not yet sent |
| DREAMER | approved at 04:14 today; download is step 2 |
| FACED | downloading or done from yesterday; the agent cards it |
| World Values Survey | applied 2 December; waiting |
| Add Health | requested 2 December; waiting. DonorsChoose dropped |
| NSHAP | public-use rounds; state not confirmed |
| UK Data Service | registration loop; reset email 2 December; help-desk draft unsent |
| WASSA | asked 2 December; no reply |
| Meaning study | with Dezutter; Dewitte away until May 2027 |
| Record in the repository | no data intake has been pushed since 2 December morning, so I can't see what the agent has done with the 2 December block. Step 4 asks it for a status line on each item |

## Why each suggested set (step 4, item 3)

Ordered by what it would move.

| Set | What it would test | Lane or claim |
|---|---|---|
| EmoBank | whether a reading recovers the writer's feeling or the reader's; the per-annotator ratings give the spread between readers | the core of empathic inference; lane A |
| CaSiNo | each person's partner rates how much they liked them, beside that person's own Big Five and values: someone else's read of a person from a conversation | the outside-score yardstick; mirroring as liking |
| Global Flourishing Study | meaning and purpose, and close relationships, beside character and health, in 22 countries | lane E (needs on questionnaires); the meaning gap, though without text |
| Reddit Mental Health Dataset | dated posts by the same authors before and after a shared stressor (the pandemic's start) | lane D and dated texts around a loss |
| AI-art attribution studies | whether the "made by AI" label drops appreciation, trial by trial | the project's own paper (the generative crash, H1) |
| WESAD | labelled stress and amusement periods with physiology and self-report | PLAY on a steady level of Stress |
| Enron | many dated messages per person inside a known hierarchy | mirroring upward (Respect) |
| EPITOME | replies rated by experts for three kinds of empathy | reading empathy in text |
| BIRAFFE2 | play with physiology and personality | PLAY |
| Global Preferences Survey | altruism, reciprocity and trust across 76 countries | values; CARE and Respect at country level |

## What could go wrong

1. **More sets can mean slower answers.** Every set has to be carded and admitted before a test can use it, and admission has set the pace for weeks. That's why step 4 orders the suggestions by lane, and why step 5 splits the big downloads onto a second agent instead of adding them to the first one's queue.
2. **Most of the suggestions carry no text beside a need or meaning score.** GFS, GPS and WESAD are scores without writing. They strengthen lane E and the map, not the engine's readings.
3. **Reddit's terms.** The Reddit Mental Health Dataset is public domain from its authors, but they say re-use is subject to Reddit's terms. That's fine for analysis that reports statistics only; it rules out redistributing the posts.
4. **Enron is a single company in a crisis.** Mirroring upward found there may be about that company's culture, not people in general.
5. **The sex and family limits still stand.** Results and alignment says no analysis by sex; Theory and Research's tests are sex differences. And HCP's open export has no family ID.

## What nobody checked

- Whether the Global Flourishing Study files download without an OSF login.
- BIRAFFE2's terms and size, and whether the Global Preferences Survey needs a form.
- The data statements of the two AI-art studies.
- Whether your agent setup lets you run a second session against the same NAS.
