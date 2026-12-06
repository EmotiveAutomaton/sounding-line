# Data gathering guide (eleventh edition, 4 December 2026)

Do the steps in order. Each one stands alone. The record is at the bottom.

**Where you are.** HCP is complete. The agent landed almost all of the 2 December block, plus your WVS, eRisk, FACED and NSHAP downloads. Dezutter answered: try Dewitte again in spring, and ask Tatjana Schnell meanwhile. Two things changed under us: **Add Health can't be used** (its terms forbid analysis with any AI, local included), and **NSHAP needs the archive's case-by-case approval** before any model touches it.

**Your HCP count, explained.** 21,000 is right. My count command also counted the nested level-2 folders inside each task (their names start with `tfMRI_` too), so you got about 19 per person instead of 3. With 1,100 people, the download is complete. The agent will confirm the exact per-task numbers.

---

## Step 1. Paste the new block to the data agent (2 minutes)

It answers results and alignment's new ranked list (meaning beside text first, then longer diaries, then a team-outcome set), adds Theory and Research's two asks, and carries a few suggestions of mine. Open the data agent's session and paste the whole box.

```text
Curator additions, 4 December 2026. Keep every transfer that is running.

1. If the 3 December block hasn't run, start it now, with EmoBank and CaSiNo first. If it has, give one status line per item.

2. HCP: confirm per task (EMOTION, SOCIAL, GAMBLING) how many people have level-2 GrayordinatesStats files. The curator's folder count included nested level-2 folders; report the per-task numbers only.

3. A meaning score beside text (results and alignment's first need).
   a. Qualify three held sets, structure only: sutin-memory-phenomenology (is there memory text, and does the purpose scale bind to the same people?); cosowell-release-2 (any purpose or meaning items, and in which test_session?); personae-corpus (what the assessment fields are).
   b. Census: open studies where the same people wrote something and completed a meaning-in-life measure (MLQ, SoMe, a purpose-in-life scale). Search OSF, Zenodo, Dataverse and figshare for "Meaning in Life Questionnaire" or "purpose in life" together with essay, narrative, open-ended, expressive writing, best possible self, life story or diary. List each hit with its terms before fetching anything request-gated.

4. Diaries of 21 days or more with event or need items. One table across held sets (every openESM member, LifeSnaps, Kossakowski, the StudentLife companion): days per person (median; how many people reach 21 and 56) and which event or need items each carries. Then the same census for open sets not held.

5. A team-membership and outcome set, from existing data only.
   a. ConvoKit subreddit corpora for the 32 NFL team subreddits, from Cornell's direct links (fetch only, don't load). Card the date range and posts per author.
   b. nflverse schedules (github.com/nflverse/nflverse-data releases, "schedules"): every game with its date, result and closing spread line. Card the terms of the underlying data, not just the package licence.
   Together these give fan text dated around games, the outcome, and how unexpected the outcome was (the spread).

6. Big Five aspects with meaning: Anglim et al. 2020 (Psychological Bulletin), data at osf.io/42rsy. Check whether the Big Five Aspect Scales sample (about 700 people) and its psychological well-being scores, purpose in life among them, are in the release. Note on the card that purpose in life is Ryff's scale, not the MLQ.

7. Theory and Research: Schultheiss, Wirth and Stanton 2004, osf.io/zv7f2: the data file, syntax, output and the transcribed picture-story texts, with salivary progesterone and testosterone before and after an affiliation or power film. WESAD if the 3 December block hasn't fetched it.

8. Status checks for results and alignment, one line each:
   - Change My View: can each commenter's past awards (deltas) be counted from the held files?
   - Hippocorpus: are the retold versions staged?
   - GoEmotions: are the raw per-rater labels held, with caring, sadness and admiration on the same texts?
   - Carried: the HCP missing-value convention; the need diary's (bwr2a) response key and numeric range; Worry Waves' repeated keys.

9. Policy:
   - Add Health: skip every ICPSR edition whose terms carry the AI Use clause. Card the clause and hold nothing for analysis.
   - NSHAP: keep packed. No analysis by any model until the archive approves it.
   - No more brain sets for now (results and alignment, citing the curator). If agent B is running, drop its OpenNeuro item.

10. Cards and reports as usual: R48 class, the terms sentence that bars reporting results (quoted or "none found"), the remote-model line; five lines per batch, then the paste line.
```

---

## Step 2. Two emails in your Gmail drafts (2 minutes)

1. Gmail, **Drafts**.
2. **"RE: Data request: sources of meaning in late life"** (to Dezutter). A two-line thank-you that keeps spring open. Send.
3. **"Data request: meaning in life beside participants' own writing"** (to Tatjana Schnell). It asks for the "Have a good day!" diary, the earlier request that went unanswered, and for any dataset that pairs writing with a meaning measure. **Check the address** before sending: I used `tatjana.schnell@uibk.ac.at` from memory. Her faculty page at the University of Innsbruck will show the current one.

---

## Step 3. TILES: finish the agreement (10 minutes)

**Why now.** Results and alignment needs diaries of 21 days or more: a person's level repeated at .59 with 14 days and .68 with 21. TILES followed about 200 hospital workers for 10 weeks with daily prompts on stress, mood and work. It's the strongest long diary on our list, and it has sat since 21 November because nobody confirmed the signed agreement went in.

1. Open the TILES data site where you made the account on 21 November and sign in.
2. Look for the data use agreement status (often on your profile or the request page).
3. **If it says approved or shows download links:** download everything into `_inbox\tiles-2018`.
4. **If it asks for the signed agreement:** open the form you filled on 21 November, place your signature in the blank slot, save it as PDF, and upload it there.
5. **If you can't find the form:** tell me, and I'll rebuild it from the site's current version.

---

## Step 4 (optional). Pew Research's "what makes life meaningful" answers (10 minutes)

**Why.** In September 2017, Pew asked a national panel, in their own words, what about their life they find meaningful, fulfilling or satisfying; 4,492 people answered. It's the largest open-ended meaning set I found. **The catch:** Pew often releases the codes for open answers rather than the words, and its meaning items were in a different wave, so this may not give text beside a score. Only worth the time if the download holds the verbatim answers.

1. Go to https://www.pewresearch.org/datasets/ and create a free account (top right, **Sign in**, then **Create account**).
2. Search the datasets for **American Trends Panel** waves fielded in **September 2017**. I don't know the wave number for sure; the dataset page lists field dates.
3. Download it, and open the questionnaire PDF inside.
4. Look for the meaningful/fulfilling question. If its variable holds text (not just numbered codes), save the whole download to `_inbox\pew-atp-2017-meaning`. If it holds only codes, skip it and tell me.

---

## Step 5. Waiting (nothing to do)

- **World Values Survey:** held already.
- **WASSA organizers:** no reply since 2 December.
- **eRisk 2019:** asked again on 3 December.
- **UK Data Service:** reset or help desk still open.
- **Add Health:** if ICPSR approves you, don't download it. Its terms rule out the engine.

---

## Optional, when you have time

Click-by-click versions are in `claude/DATA_GATHERING_GUIDE_2026-12-02.md`, "Optional steps, explained": Stack Exchange (each site's own profile, then **Settings**, then **Data dump access**), ArtEmis, HRS, PSID.

---
---

# The record (4 December 2026, 11:45 Pacific)

## What landed since 2 December (from the repository's record)

| Source | What it gives |
|---|---|
| LEMON (behaviour, EEG, physiology selection) | a large lab battery; open |
| SAPA (two Dataverse releases) | large open personality-item surveys |
| Sense of purpose and autobiographical memory (osf.io/mf7d2) | a purpose scale with later memories; whether there's memory text needs checking (step 1, item 3a) |
| Vaughn need support with LIWC | may overlap with the need-support writing already held |
| Personae | Dutch student essays with assessment metadata |
| PowerWash Simulator | landed, but median one mood-report day; no one reaches 30 days. Doesn't serve long diaries |
| Kossakowski 239-day single case | landed |
| Brede motive coder | model files archived, never loaded |
| Keller and Vosshall 2016 smell ratings | per-person ratings with 20 descriptors |
| Jones hormone sets (two) | hormones and sessions; no desire item in either |
| MFQ-2, Pick social motives, Zickfeld kama muta, Walter mate preferences | all landed (Walter tests-only) |
| ConvoKit grief, widowers, divorce and breakup subreddits | landed, unopened |
| World Values Survey, eRisk 2020 and 2021, FACED, HCP session summaries | landed from your inbox |
| NSHAP rounds 2 and 3 | landed. Round 1's public file is incomplete; round 4 has documentation only |
| LifeSnaps v4 | held. StudentLife's original route still needs working terms |
| Blind-date physiology | needs DataverseNL access |

## Results and alignment's ranked needs (3 December), and where each stands

| # | Need | Where it stands |
|---|---|---|
| 1 | Meaning score beside text | still none. Leads: three held sets to qualify, a census, the Schnell email, Pew (optional), Dewitte in spring |
| 2 | EmoBank | in the 3 December block; status asked |
| 3 | Diaries of 21+ days with events or needs | TILES (step 3); a held and open census (step 1, item 4) |
| 4 | Team membership and outcomes | NFL team subreddits plus game results and spreads (step 1, item 5), my suggestion |
| 5 | Big Five aspects with meaning | Anglim et al. 2020 (step 1, item 6): it has purpose in life, not the MLQ |
| 6 | Negotiation set | CaSiNo, in the 3 December block |

## What I'm adding beyond the asks

- **NFL team subreddits with game results and spreads.** Fan writing dated around each game, who won, and how surprising the result was. It tests pride in a team (results' need 4) and PRIDE as community surprise from the walk of 1 December: pride should scale with how unexpected a success was, size held fixed. The spread gives "unexpected" a number.
- **Schultheiss 2004's picture stories.** Theory asked for the hormones. The release also holds the transcribed stories, so the motive coder already archived can read the same people's writing beside their progesterone.
- **Anglim's facet data,** as the nearest open answer to the aspects-and-meaning ask.

## What could go wrong

1. **Meaning beside text may simply not exist openly.** Two weeks of searching have found meaning scores without text (HCP, GFS, LEMON's battery) and text without meaning scores. If the census comes back empty, the honest move is to drop the need, or ask labs one by one as with Schnell.
2. **Purpose isn't meaning.** Ryff's purpose in life measures direction and goals; the MLQ's presence scale measures felt meaning. An Industriousness result on Anglim's data tests the first, and the card has to say so.
3. **Fan subreddits measure crowds, not a person's model.** Posters in a team's forum after a win are a self-selected crowd. "How much of her model the team shares" has no direct measure there; posting history in the team forum is a weak proxy, and the subreddit corpora stop in October 2018.
4. **Archive AI clauses are spreading.** Add Health and NSHAP now restrict even local models. Expect more archives to follow, and read each set's AI terms before fetching, not after.
5. **The sex question is settled for the engine.** Sex stays out of the engine (Theory and Research, 3 December, citing your word). That doesn't stop collection; it constrains tests.

## What nobody checked

- Tatjana Schnell's current address.
- Whether Pew's public file for September 2017 carries verbatim answers.
- Whether Anglim's release includes the BFAS sample's raw data or only correlations.
- The TILES site's current agreement status.
- The terms of the underlying nfldata game files.
