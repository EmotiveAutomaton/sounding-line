# Data collection how-to (15 November 2026, evening)

*From the theory thread, for the curator. This is the one file to work from. It takes the place of `claude/DATA_COLLECTION_WALKTHROUGH_2026-11-15.md` (morning) and `claude/DATA_COLLECTION_PACKET_2026-11-15.md` (afternoon) as the thing to follow. Those two stay on the shelf as the record of what was done; the request texts and email template you may still need are in the walkthrough.*

**How far to trust it.** Every page marked "read today" I read on 15 November through a fetch tool that returns a summary and short quotations. Rows marked "from memory" were not opened. Where a live page disagrees with this file, the page wins. I can see Git. I can't see the NAS.

## 1. Where things stand tonight

From Sounding Line's tools catalog as committed today (`docs/TOOLS.md`, the entry headed "External collection inventory").

| Thing | State |
|---|---|
| The agent's registry | 120 entries: 75 newly acquired (62 of them openESM member releases), four collections you supplied, and 30 index entries for sets the repository already held. 101 held, nine waiting on you, ten stopped |
| In the open tree | ESConv, HappyDB, Little Alchemy (validation file only), enISEAR and deISEAR, Upworthy, ISEAR, the trivia set, NetHealth, New Yorker caption ratings, speed dating, Hippocorpus, Persuasion for Good, Deal or No Deal, Diplomacy, Change My View, openESM |
| In the private tree | ValueEval 2024 |
| On the catalog's pending list | CANDOR, PANDORA, EMOTE, Vent, K-EmoCon, the Wikipedia browsing diaries |
| Held or declined by the agent | UR-FUNNY (file format), CMU-MOSEI (not fetched, on purpose), a Kiva snapshot, Reddit r/Jokes (reuse terms) |
| Not yet in the catalog | this afternoon's four: LifeSnaps, MMASH, Enron email, Colors in Context |
| The catalog's own warning | "These are acquisition records, not independent scientific studies or admitted adapters." Nothing in it is cleared for a study yet |

The workstation's disk is no longer the limit: Sounding Line moved its July chess archive to the external store and resumed at 14:11 PST.

## 2. Your stops

| # | Stop | Why | Your time |
|---|---|---|---|
| 1 | CANDOR: add the tabular repository | the survey table, four transcript versions and the removals log live there; the page doesn't say processed contains them | 5 min, then an 11 GB download |
| 2 | The registry's nine entries waiting on you | they sit in the agent's `NEEDS_CURATOR` list on the NAS; nothing moves on them without you | 15 min |
| 3 | MIDUS daily diaries | sensitivity to drops and next-day carry-over in the same people, with traits and cortisol | 15 min |
| 4 | PANDORA by email | many pages per maker with trait scores | 10 min |
| 5 | A TalkBank login | conversation with timing, and now the Supreme Court audio | 5 min |
| 6 | Check your Zenodo requests (Vent, K-EmoCon) | still pending in the catalog | 5 min |
| 7 | Optional: EmoSurv | the one small set with typing under induced anger | 10 min |
| 8 | Optional: Stack Exchange from your own account | many timed pages per maker; only if the Enron test shows something | 20 min |
| 9 | Optional: a Synapse account, for DAPPER | body, mood and events over five days | 15 min |

### Stop 1: CANDOR

- You hold the processed version (about 350 GB: the audio and features derived from it). Keep it.
- Add `betterup/candor-tabular` (about 11 GB) under `private/candor/raw/tabular/`. Read today on its page ( https://huggingface.co/datasets/betterup/candor-tabular ): each version is "its own gated repository"; tabular holds the transcripts under four turn models, per-second voice and video features, the survey table (3,312 rows, one per participant per conversation), and `REMOVALS.md`.
- It is a trait set. A paper built on it says "Participants' personality traits were measured during the post-conversation survey using the Big Five Inventory" (1,456 people), with feeling rated before and after each conversation ( https://arxiv.org/html/2410.11043v2 ). Nobody on this side has seen the survey's column names.
- The licence, as read on the page: allowed, "General modeling of facial expression, speech, voice characteristics, and behavior is permitted."; forbidden, "face prints, voiceprints, or other biometric identifiers", sharing "by making its content available through any service or system", synthetic media of participants, linking participants to outside data. Removed conversations must be deleted within 30 days of the log.
- In practice: pitch, loudness, timing and feeling in the voice are fine. Anything that tells speakers apart by voice is not. No cloud agent session plays, lists or reads the media or rows.

### Stop 3: MIDUS

- **What:** Midlife in the United States, a national study running since 1995. Take its Daily Diary Project: an "8-day telephone diary study of self-reported daily stressors and well-being". The latest wave is study 38529 at ICPSR (2017 to 2019): 1,236 people, 9,301 diary days, saliva cortisol and alpha amylase on four days for a subset ( https://www.icpsr.umich.edu/web/NACDA/studies/38529/versions/V1 ). An earlier wave is study 37083 (2012 to 2014).
- **How:** a free ICPSR account, search the study number, accept the terms, download to `private/midus/raw/`. "Access does not require affiliation with an ICPSR member institution."
- **Terms** ( https://midus.wisc.edu/data-access/ ): users agree "to NOT upload MIDUS data to a public large language model or AI platforms", naming ChatGPT, Claude, Gemini and Copilot; no redistribution; non-commercial use only; no table cell under 10 people.
- **A local model:** the clause is aimed at systems "that process data externally". By my reading a model on your own machine is outside it. A sister study at the same archive treats local models case by case ( https://www.icpsr.umich.edu/sites/nacda/news/using-ai-with-midus-nshap-add-health-and-other-nacda-hosted-data ). One email to the archive gets it in writing.
- **To confirm from its scales document** (from memory, not read today): each stressor carries a type, a severity, which areas of life it put at risk, and how much control the person had.

### Stop 4: PANDORA

The page ( https://psy.takelab.fer.hr/datasets/all/pandora/ ) loaded from here again at 18:25 PST and still won't load for you, phone included. It shows a link named "Dataset Request Form" and the sentence "Feel free to contact us if you need one of our datasets for your research." Email remains your route; the template is in the walkthrough, stop 4, with the added line asking whether comments carry posting times.

### Stop 5: TalkBank

Access is by login ( https://talkbank.org/ca/access.html , read this afternoon). It now matters more: its Supreme Court corpus is "38 years of recordings" of oral arguments "linked to transcripts" ( https://talkbank.org/ca/access/SCOTUS/OralArguments.html ). No licence is named there; the page asks that any use cite its references.

### Stops 7 and 8

- **EmoSurv** ( https://ieee-dataport.org/open-access/emosurv-typing-biometric-keystroke-dynamics-dataset-emotion-labels-created-using ): 124 visitors typed a fixed and a free text before and after a video meant to induce anger, happiness, calm or sadness; key-down and key-up times. Files total about 5 MB. The page says both that files are "accessible to all logged in users" and that a subscription is required, and its licence section limits use to "non-commercial, educational, and research purposes" with no redistribution. Small, and worth one look.
- **Stack Exchange.** The official quarterly dump left the Internet Archive in 2024. It now comes from your own profile on each site after agreeing that the file is "for my own use and for projects that do not include training a large language model" ( https://www.devclass.com/development/2024/07/30/stack-exchange-restricts-access-to-dump-of-user-contributed-data-critics-complain-this-contradicts-license/1625192 ). Our use is scoring, not training. A community copy sits on the Internet Archive (91.6 GB, dated 31 December 2025) and its page warns that "Stack Exchange has started including watermarking/data poisoning in the data." I'd take the official route for two or three sites, and only if the Enron test earns it.

## 3. The big options

Read today unless marked. "Tests only" means aggregates only and nothing shipped.

| Source | What it gives | Size | Serves | Route | Licence as read |
|---|---|---|---|---|---|
| CANDOR surveys | Big Five and before/after feeling for 1,456 people, beside their words and voices | in hand | one dial or two (S8); belief about being liked (S10); cadence (S14) | you, stop 1 | CANDOR Corpus License 2.0 |
| MIDUS daily diaries | 8 days of stressors and feelings per person, traits, cortisol | small | sensitivity to drops; next-day carry-over; S15 | you, stop 3 | request terms; no hosted AI |
| IPIP-NEO item data ( https://osf.io/tbmh5/ ) | every answer to a 120-item inventory from 619,150 people and to a 300-item one from 307,313; thirty facets, anger and anxiety among them | about 95 and 103 MB | the inventory half of S8 | agent | public project; no licence on its record; tests only |
| Supreme Court oral arguments ( https://convokit.cornell.edu/documentation/supreme.html ) | about 1,800,000 utterances from 8,300 transcripts, 1955 to 2023, start and stop time per sentence, each justice's vote | text: agent; audio: TalkBank | cadence under pressure (S14); probe and response (S15) | agent, then you | none stated on either page; tests only |
| Chromium code review ( https://www.convokit.cornell.edu/datasets.html ) | about 1.5 million review conversations, 2.8 million comments, timed | medium | a repeated trigger with a known author (S15); many timed pages per maker (S11) | agent | none stated on the page |
| Wikipedia Articles for Deletion (same page) | about 3.2 million contributions by 150,000 editors in 400,000 debates, 2005 to 2018, timed | medium | S11, S12, S15 | agent | none stated on the page |
| Conversations Gone Awry, both versions (same page) | talk-page and Change My View threads that turn into attacks, timed | medium | what precedes a blow-up; S15 | agent | none stated on the page |
| StudentLife ( https://studentlife.cs.dartmouth.edu/dataset.html ) | 48 students over 10 weeks: mood and stress reports, a Big Five, loneliness and stress inventories, phone sensing, conversation start and end times | over 53 GB | body and day beside traits; S8's response half | agent | none stated; the page asks for citation |
| Wikispeedia ( https://snap.stanford.edu/data/wikispeedia.html ) | 51,318 finished and 24,875 abandoned walks through 4,604 linked articles toward a named target | 9.5 MB | the steered walk; where people give up | agent | the page points to a general licence page |
| LifeSnaps, MMASH, Enron email, Colors in Context | as in this afternoon's packet | small | S11, E11, the body | agent | as in the packet |
| Open-Source Psychometrics raw data | item-level Big Five with a time per item (from memory) | small | S8 | agent checks first | from memory: open |
| Small World of Words | what people say first to 12,000 cue words (from memory) | small | a map for the walk | agent checks first | from memory: open for research |
| Buckeye corpus | conversational speech with word timing (from memory) | small | the cadence baseline | agent checks first | from memory: free with registration |

**Not worth it, or closed to you.**

- CANDOR raw (about 950 GB): only if faces matter. They don't yet.
- MSP-Podcast and IEMOCAP, the two speech sets with anger marked: both want an academic licence (from memory). Don't sign as an institution you aren't.
- Any bulk Reddit archive: the terms are unresolved, and PANDORA covers the need.
- The full Wikipedia edit history: the two Wikipedia sets above cover it at a hundredth of the size.

**What 20 TB changes.** It removes the storage worry, so CANDOR processed and StudentLife are fine to hold. It doesn't change which sets are worth having. The limit is still tests run, not data held.

## 4. Duties by source

| Source | Duty | Who |
|---|---|---|
| CANDOR | read `REMOVALS.md` weekly; delete listed conversations within 30 days; no voiceprints; no outside linking; cite in anything public | the agent checks; you delete |
| ValueEval | value-detection research only; no third party; no released model | everyone |
| MIDUS | never into a hosted AI platform; no redistribution; non-commercial; no cell under 10 people | absolute |
| PANDORA, when it lands | re-check deletions through Reddit's API; aggregates only; no transfer | the agent drafts the check; you hold the key |
| Vent, when it lands | research and non-commercial; individuals only anonymized or aggregated | everyone |
| Stack Exchange, if taken | nothing that trains a model | everyone |
| EmoSurv, if taken | non-commercial research; no redistribution | everyone |
| Any request-only set | no row is printed into an agent's session or a chat; agents work from structure only | the agent's brief |

From tomorrow the private tree should be mounted on the Spark read-only, and the Spark should be the only machine where a model meets those rows.

## 5. Your own recordings

- **No field for his state.** Edited 16 November at his request: the collector keeps no field that describes his own state. If one was built, drop the field and its values.
- **Sessions.** You've scheduled around them and added an off switch.
- **Other voices.** Washington's statute makes it unlawful to record a "Private conversation, by any device electronic or otherwise" "without first obtaining the consent of all the persons engaged in the conversation", and counts consent as obtained when one party "has announced to all other parties" "in any reasonably effective manner" that it is about to be recorded ( https://app.leg.wa.gov/RCW/default.aspx?cite=9.73.030 ). I'm not a lawyer. In practice: calls and visitors get the announcement or the off switch.
- **Where it lives.** Raw audio stays on your machines. Transcribe and time-align it on the Spark, not in a cloud service.
- **What it can show.** In your words: "It can point to tests, but it can't confirm anything."

## 6. Paste block for the data agent

```text
Additions from the curator, 15 November, evening. No reply needed; work them into your queue.

1. CANDOR. I downloaded the processed version myself; register it where it sits. Give me the exact command for my own terminal to add the tabular repository (betterup/candor-tabular) under private/candor/raw/tabular/. In the card, list the survey table's column names (names only, no rows, no distributions) and say whether Big Five items and before-and-after feeling ratings are present. Weekly upkeep: read REMOVALS.md in the tabular repository and put any listed conversation on my list for deletion within 30 days. Terms note: general modeling of speech and voice is permitted; no voiceprints, face prints or other biometric identifiers; no sharing through any service or system; no linking participants to outside data; citation required.
2. MIDUS. When I place files under private/midus/raw/, register them. Terms note: never uploaded to any hosted AI platform; no redistribution; non-commercial; no table cell under 10 people. No row, value or distribution from it enters any agent session. Take column names from its codebook documents only.
3. Add to the open list, checking each licence on its official page first: Johnson's IPIP-NEO item data (osf.io/tbmh5: IPIP120.dat and IPIP300.dat with their DAT documents); from ConvoKit, the Supreme Court oral arguments corpus, the Chromium conversations corpus, Wikipedia Articles for Deletion, and both Conversations Gone Awry corpora; the Wikispeedia paths (snap.stanford.edu/data/wikispeedia.html); StudentLife study 1 (studentlife.cs.dartmouth.edu/dataset.html). Where a page states no licence, record "none stated; tests only" and put the source on my review list.
4. Check, and report what each page says before fetching: Open-Source Psychometrics raw data; Small World of Words; the Buckeye corpus.
5. Do not fetch: MSP-Podcast, IEMOCAP, any bulk Reddit archive, CANDOR raw, CMU-MOSEI, or the community copy of the Stack Exchange dump on the Internet Archive.
6. For every source that carries times, record in its card what the time is (send, post, sentence start, key press), its resolution, and whether it is the writer's local clock or universal time.
7. A second machine arrives on 16 November. Nothing moves yet. Plan for the private tree to be mounted there read-only.
8. Add scouting needs 15 to 17: spontaneous speech with word timing and anger marked, open to an independent researcher; typing logs that carry the writer's own report of feeling; daily diaries that record whether the person had control over each stressor.
```

## 7. What nobody checked

- The survey columns of CANDOR, and whether its Big Five is item-level.
- MIDUS's scales document: stressor type, severity, areas at risk, control.
- Whether processed CANDOR contains any of the tabular files.
- The licences of every ConvoKit corpus named here: the listing page states none.
- The three rows marked from memory in section 3, and the licence terms of MSP-Podcast and IEMOCAP.
- The agent's `NEEDS_CURATOR` list: it isn't in Git.
