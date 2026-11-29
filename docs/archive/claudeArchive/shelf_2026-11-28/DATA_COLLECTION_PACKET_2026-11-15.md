# Data collection packet, second pass (15 November 2026, afternoon)

*From the theory thread, for the curator. It follows `claude/DATA_COLLECTION_WALKTHROUGH_2026-11-15.md` (this morning's ten stops) and `claude/DATA_AGENT_INSTANTIATION_NOTE_2026-11-15.md` (the agent's brief). It does four things: says what the repositories show is in hand, lists what changed today, gives your next stops in order, and adds sources and needs for the agent. One paste block for the agent is at the end. Nothing here was downloaded by me, and I filled in no form.*

**How far to trust it.** I read every page marked "read today" myself on 15 November, through a fetch tool that returns a summary and short quotations. Rows marked "from memory" were not opened. Where a live page disagrees with this file, the page wins.

## 1. The audit: what the repositories show

I can see Git. I can't see the NAS, so I can't see the agent's registry or anything it has fetched.

| Store | What's in it, as far as Git shows | Who lists it |
|---|---|---|
| Sounding Line's pinned sources | 21 source locks pass. Its design and claims files name, among others: CoAuthor, ScholaWrite, KLiCKe, IteraTeR, ArgRewrite, Crowd-enVENT, ISEAR, Jester, the trivia set, the Real World Worry Dataset, DICES-350, Community Alignment, PRISM, MultiPref, chess games, Wikipedia editors, a thermal comfort set | intake receipts, spread over many files. `docs/TOOLS.md` has a data section, but it is dated 7 November and names only eleven older text sets |
| The data agent's root (on the NAS) | 9 sources registered at 12:49, per the owner's review. Which nine isn't in Git | its own `REGISTRY.json`, readable by the owner through `tools/external_data_store.py` (admitted today, metadata only) |
| The engine repository's local folder | the readers packet of 14 November has its agent download Crowd-enVENT, GoEmotions, EmpatheticDialogues, the Real World Worry Dataset, the empathic-reactions essays, EmoCause, CaSiNo and the Blog Authorship Corpus. No commit since 14 November, so whether any of it has landed isn't visible | nothing yet |

Three findings:

1. **There is no single list.** The agent's brief already tells it to register what Sounding Line holds. Nothing tells it about the engine's folder. The paste block fixes that.
2. **`docs/TOOLS.md` is not being kept up by the agent.** The owner's review of the agent's first delivery says: "The design mentions a tools-documentation patch that was absent at the review snapshot; no unseen patch is accepted." A separate catalog request was promised and had not arrived at 13:04. If you want a dataset list inside the repository, it has to come as one of the agent's builder-style deliveries, and the owner writes it in.
3. **The workstation's disk is the binding limit today.** Sounding Line paused at 13:04 with 19.867 GiB free against a 20 GiB floor. Every download below must land on the NAS, with no cache or temporary copy on the workstation.

## 2. What changed today

| Source | This morning | Now |
|---|---|---|
| CANDOR | waiting on your request text | **approved** |
| ValueEval 2024 | requested | **approved** |
| PANDORA | page wouldn't load for you | the page answered a fetch from here at about 13:50, so it's the path from your network. The third-party copy on Hugging Face is ruled out, by you |
| Vent, K-EmoCon | requested | no word in your message |
| Hunters and busybodies | emailed | no word |
| ISEAR, trivia set | downloaded | the agent's brief has it take them in; whether it has isn't visible from Git |
| NetHealth | not mentioned | still not mentioned |
| EMOTE | held | still held, for the agent's comparison with openESM |

## 3. Your stops, in order

Stops 1 and 2 aren't data. They're here because nothing else runs until they're done.

| # | Stop | Why | Your time |
|---|---|---|---|
| 1 | Ghost: yes or no to moving 20 unused CPU-hours | V30 is stopped at its reserve; 2,925 jobs wait | 1 min |
| 2 | Free a few GiB of your own files on the workstation's disk | Sounding Line is under its floor and won't delete anything itself | 10 min |
| 3 | PANDORA by email | the one set with many pages per maker and trait scores | 10 min |
| 4 | CANDOR: download the tabular version | believed liking beside the partner's report; voice features per second | 15 min, then the download |
| 5 | ValueEval: download | values marked in text | 5 min |
| 6 | NetHealth | closeness reports beside contact logs; open, with a notice form | 10 min |
| 7 | Check your Zenodo requests (Vent, K-EmoCon) | this morning's form showed an error about links | 5 min |
| 8 | Optional: a TalkBank login | natural conversation with timing, for later | 5 min |
| 9 | Optional: a Synapse account, for DAPPER | body, mood and events over five days | 15 min |

### Stop 3: PANDORA by email

The address starts psy: https://psy.takelab.fer.hr/datasets/all/pandora/ . Try it once from your phone on cellular data. If it still won't load, you don't need it: read from here, the request section shows no form fields, only "Feel free to contact us if you need one of our datasets for your research." Use the email template in this morning's walkthrough (stop 4 there has the paper and the authors' address pattern). Add one line:

```text
One question about the release: do the comments carry their posting times? One of my analyses looks at how a writer's pages relate when they are written close together in time.
```

Terms I read on the page today: "You cannot transfer or reproduce any part of the dataset.", "You can report your findings publicly only on an aggregate level", and a duty to check through Reddit's API whether authors have removed content or deleted accounts.

### Stop 4: CANDOR, the tabular version

One approval covers all three versions. Take **tabular only** (about 11 GB): transcripts, turn tables, surveys, and voice and video features per second. Leave processed (about 350 GB, the audio) until a test needs raw sound, and raw (about 950 GB) altogether.

1. Ask the data agent for the exact command to run in your own terminal, so your token never enters its session. Its brief already says to do this.
2. Destination: `private/candor/raw/` on the NAS. Check the command sends the tool's cache there too, not to your user folder on the workstation.
3. Fill in the terms note. What the licence binds, as I read the dataset page today ( https://huggingface.co/datasets/betterup/candor-tabular ; CANDOR Corpus License 2.0):
   - no redistribution, including "by making its content available through any service or system";
   - no "face prints, voiceprints, or other biometric identifiers", and no system that recognizes a person; ordinary modelling of speech and voice is allowed;
   - no linking participants to data outside the corpus;
   - a removals log: when a conversation is listed, "you must delete all copies of the removed conversation's data" within 30 days;
   - on termination, delete every copy;
   - cite the corpus paper and name the source in anything public.
4. The licence sets no rule about where the files sit. Your request text (which I wrote) says the analysis runs offline on local storage only you can access. If you sent it as written: make the folder readable by your account only, don't expose it outside the house, and keep it out of cloud backup.

### Stop 5: ValueEval

https://zenodo.org/records/13283288 (849 MB), into `private/valueeval/raw/`. Terms I read in the agreement this morning: "It may only be used for scientific research purposes in the context of human value detection." and "The dataset may not be redistributed or shared in part or full with any third party." The request text also promised that no model trained on it would be released. So it can feed a Sounding Line test and nothing ToMpathy ships.

### Stops 8 and 9: the two optional accounts

- **TalkBank's conversation bank.** Its access page says transcripts and media are "open to all, but users need to sign in and register" (an email address and a password; read today). I did not check which corpora sit behind the login. Skip until a test needs plain conversation.
- **DAPPER** (the data descriptor is https://doi.org/10.1038/s41597-021-00945-4 ; the data is on Synapse at https://doi.org/10.7303/syn22418021 ). 142 people over five working days: six mood reports a day, a nightly reconstruction of the day's events in their own words with feeling ratings, a 44-item Big Five, and a wristband's heart rate and skin response for 88 of them. The event descriptions are in Chinese. The descriptor names no access conditions; Synapse usually wants an account. Worth it only if the body stream becomes a line of work.

## 4. New sources for the agent

Read today unless marked. "Tests only" means aggregates only and nothing shipped.

| Source | Where | What it gives | Serves | Licence as read |
|---|---|---|---|---|
| LifeSnaps | https://zenodo.org/record/6826682 | 71 people, more than four months, a Fitbit Sense watch, mood reports through the day, PANAS, an anxiety inventory, a 50-item personality inventory; one 615 MB archive | the body beside mood and traits, from the same family of watch as yours; the day's clock | open; CC BY 4.0 |
| MMASH | https://physionet.org/content/mmash/ | 22 people over 24 hours: true beat-to-beat intervals, movement, mood at several times of day, daily stress, cortisol; 23.5 MB | checking a pulse-based proxy against real beats; the day's clock | open; Open Database License 1.0 |
| Enron email | https://www.cs.cmu.edu/~enron/ | about 150 people and half a million messages with send times; 1.7 GB | carry-over between a maker's pages and the day's clock (card S11) | public; the page asks users to "be sensitive to the privacy of the people involved"; it also carries a 2026 warning that some mailboxes may contain forged mail |
| Colors in Context | https://cocolab.stanford.edu/datasets/colors | 948 games, 53,365 messages: a speaker describes one of three colors for a listener, in easy, mixed and hard contexts, with message times | fit to the listener under harder conditions (card E11); the rational speech act models | none stated on the page; tests only |
| CaSiNo | https://huggingface.co/datasets/kchawla123/casino | 1,030 negotiations with each speaker's Big Five, social value orientation, own priorities and own reasons, satisfaction and liking of the partner | already in the engine's packet for priorities; the trait and liking fields are unused so far | CC BY 4.0 |
| Stack Exchange data dump | the official dump (from memory) | many posts per person with times, in universal time only | carry-over without time of day | from memory: CC BY-SA; check |
| WESAD | the authors' page (from memory) | 15 people in a lab stress task with wrist and chest sensors | a shakedown for a body pipeline only | from memory: non-commercial research; check |
| AMI meeting corpus | the corpus site (from memory) | recorded meetings with laughter marked | what was said just before a laugh (your scouting need 1) | from memory: CC BY 4.0; check |

Two notes. The Blog Authorship Corpus in the engine's folder has a date on every post, so the carry-over test can make a first pass there by day, with no time of day. And the empathic-reactions essays should be checked for two things I recall from the shared-task releases: each writer's Big Five and an empathy inventory. If they're there, the set can test whether CARE splits into distress and warmth along Neuroticism and Agreeableness.

## 5. Needs with no source yet (additions to the agent's scouting list)

10. **Many pages per maker with local send times**, beyond email: any public archive where the writer's own clock survives.
11. **Curiosity when the answer may be bad news**, with an anxiety or Neuroticism score beside it. It tests whether SEEKING's unpleasant half rises with the trait.
12. **The same writers watched and unwatched:** signed against anonymous, or public against private, by the same people.
13. **A hardship shared against the same hardship borne alone**, in the writers' own words, beyond ISEAR.
14. **Two people in conversation with both bodies recorded.** I found none that is open.

## 6. Standing duties, by source

| Source | Duty | Who |
|---|---|---|
| CANDOR | check the removals log weekly and delete listed conversations within 30 days; no voiceprints; no outside linking; cite in anything public | the agent checks; you delete |
| ValueEval | value-detection research only; no third party; no released model | everyone |
| PANDORA, when it lands | re-check deletions through Reddit's API; aggregates only; no transfer | the agent drafts the check; you hold the API key |
| Vent, when it lands | research and non-commercial; individuals only anonymized or aggregated | everyone |
| MIDUS, if ever | never into any hosted AI platform | absolute |
| Any request-only set | no row is printed into an agent's session or a chat. The agents work from structure only | the agent's brief, section 4 |

## 7. Your own data

- **Dictation and the watch.** You've decided to collect. The smallest form is in Round 21, section 5: confirm the watch is still collecting, keep the sound of your own dictation with its start time, nothing else yet.
- **Recording at home with your wife.** My opinion is in Round 22, section 5. It isn't a dataset the program can use without changing your October decision against studies with human participants, because it would make her a participant.

## 8. Paste block for the data agent

```text
Additions from the curator, 15 November, afternoon. No reply needed; work them into your queue.

1. CANDOR and ValueEval 2024 are approved. Put both on my list with the exact download command for my own terminal. CANDOR: the tabular version only, into private/candor/raw/. ValueEval: into private/valueeval/raw/. Every download, cache and temporary file goes to the data root on the NAS. Nothing goes on the workstation's own disk: Sounding Line is paused under its 20 GiB floor.
2. CANDOR's licence adds a standing duty. Add to your weekly upkeep: read the corpus's removals log and put any listed conversation on my list for deletion within 30 days. Record in its terms note: no redistribution, no voiceprints or other biometric identifiers, no linking participants to outside data, citation required.
3. The Hugging Face copy of part of PANDORA (Fatima0923/Automated-Personality-Prediction) is not to be fetched. I am requesting the official set by email.
4. A third store exists. The ToMpathy engine repository downloads public sets into its own untracked local folder under the readers packet of 14 November: Crowd-enVENT, GoEmotions, EmpatheticDialogues, the Real World Worry Dataset, the empathic-reactions essays, EmoCause, CaSiNo and the Blog Authorship Corpus. Enter each in REGISTRY.json as held by the engine repository, from that packet and the sources' public pages, without fetching them again.
5. Add to the open list, after your current sixteen, checking each licence on its official page first: LifeSnaps (zenodo.org/record/6826682), MMASH (physionet.org/content/mmash/), the Enron email dataset (www.cs.cmu.edu/~enron/; note the page's privacy request and its warning about forged mailboxes in the card), Colors in Context (cocolab.stanford.edu/datasets/colors). Then check and, if open, fetch: the official Stack Exchange data dump, WESAD, and the AMI meeting corpus.
6. Add scouting needs 10 to 14 from the curator's data packet of 15 November: many pages per maker with local send times; curiosity about possibly bad news beside an anxiety or Neuroticism score; the same writers watched and unwatched; a hardship shared against the same hardship borne alone; two people in conversation with both bodies recorded.
7. If the repository should carry a dataset list, deliver it as a builder-style request under _handoffs/repo-requests/. The owner's review found no documentation patch in your first delivery.
```

## 9. What nobody checked

- Which nine sources the agent has registered, and anything else on the NAS.
- Whether the engine's downloads have happened.
- The licence pages of the Stack Exchange dump, WESAD and the AMI corpus.
- Whether the empathic-reactions essays carry the trait fields I recall.
- Which corpora sit behind TalkBank's login, and Synapse's conditions for DAPPER.
- Whether PANDORA's comments carry posting times.
- Why the workstation's disk is falling. Two candidates: the chess run's own checkpoints, and files the collector leaves on that disk on their way to the NAS.
