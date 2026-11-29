# Data collection walkthrough (15 November 2026)

**Updated the same day, after your first pass (Round 20):** the status line in Part 1, where files go (0.1), Block D's storage wording, the CANDOR and PANDORA routes, who fetches Part 2, and Part 4.

**What this is.** Every data source I could find that would widen the test environment, sorted by who has to act. Part 1 is the list only you can work, in order, with paste blocks. Part 2 is what the agents can fetch with no action from you. Part 3 is closed to you unless a faculty member signs. Part 4 is your own data.

**How far to trust it.** Helper agents read the public pages on 15 November. Forms behind a login were not seen by anyone. I read five sets of terms myself (ValueEval, Vent, PANDORA, and the eligibility lines for SEND and MIDUS). Where a live page disagrees with this file, the page wins; tell me what it said. Nobody on this side opened a form, made an account or accepted terms.

## Part 0. Set up once (15 minutes)

**0.1 Where files go.** Everything goes under your data folder on the NAS, in two halves: `open/` for openly published sources and `private/` for anything request-only or under an agreement. Keep `private/` readable by your account alone and out of every cloud backup or sync job, because Block D promises both. Drop a download anywhere in the folder and the data collection agent files it (its brief is `claude/DATA_AGENT_INSTANTIATION_NOTE_2026-11-15.md`). Keep the original archive file as downloaded; don't rename it. The Sounding Line packet still watches `data/external/isear/` inside the repository for ISEAR; the agent's first handoff tells the owner it's on the NAS instead.

**0.2 A terms note beside every download.** The repository's rule for ISEAR is "No note, no intake." Use the same note everywhere. Save as `TERMS_NOTE.md` in the same folder:

```text
Source:
Downloaded from (URL):
Date:
Obtained by: the curator, by hand
Terms shown at download (copied word for word from the page or agreement):

What I did to get it: (nothing asked / clicked accept / sent a request form / emailed the authors)
Limits I noticed: (research only / no redistribution / no upload to AI services / other)
Files and sizes:
```

**0.3 Accounts.** One Zenodo account covers three requests. If your preprint went up from your own Zenodo account, use that one.

**0.4 Your standard paste blocks.** They're written to be true. Delete any word that isn't. Your employer appears nowhere, because this is a personal project and naming an employer implies it stands behind the request.

Block A, affiliation or institution field:

```text
Independent researcher (no institutional affiliation)
```

Block B, "tell us about yourself":

```text
Abraham Haskins, Ph.D. (Human Factors and Industrial/Organizational Psychology, Wright State University, 2021). Independent researcher. This is a personal, unfunded research project with no institutional affiliation. Preprint of the project's first paper: https://doi.org/10.5281/zenodo.19407789
```

Block C, purpose in one line:

```text
Non-commercial research on how accurately a reader, human or model, can recover what people report about themselves (feelings, appraisals, values) from the text or speech they produced.
```

Block D, purpose in full (justification boxes):

```text
I study whether what a person reports about themselves (the emotion they named, how they appraised an event, the values they hold) can be recovered from text or speech they produced, and how accuracy changes with the amount of material. I would use this dataset as an answer key: scoring rules and small locally run models read the text or audio, and I compare their output with the participants' own labels.

Raw records stay on local, password-protected storage that only I can access. Analysis is done by scripts on my own machine. Raw records are not redistributed, not shown publicly, and not uploaded to cloud storage or to hosted AI services. I will not try to identify or contact anyone in the data. Results are reported only as aggregates. Use is non-commercial: the data will not be included in any product, and no model trained on it will be released without your written permission. I will delete the data whenever you ask.
```

Block E, research area field:

```text
Emotion and social cognition; inferring feelings, needs and values from text and speech; human factors.
```

**0.5 The promise in Block D binds the agents.** Codex sessions are hosted models. Anything a session prints into its own window leaves your machine. So for every request-only source, scripts may read the files and the agent may see only column names, counts and aggregates. Paste this to the Codex owner each time something lands:

```text
New curator-supplied data is at <path>, with TERMS_NOTE.md beside it. Handling class: private, aggregates only, the same as CoAuthor, plus one stricter rule from the provider's terms: no raw row, quotation or per-person record from this source may be printed to a console, a log, a prompt or any hosted model, this session included. Scripts may read the files; you may see schema, counts and aggregates. Before any git add, confirm data/external/ is in .gitignore and add it if it is not. Take it in under DATA_INTAKE.md's rules.
```

The same promise means nothing from these sources gets pasted into this thread or the packet thread.

## Part 1. Only you can do these

In order of value per minute. Stops 1 to 5 are the ones that matter most.

**Status after your first pass (15 November, from your message):** 1 and 5 downloaded. 2, 3 and 6 requested through Zenodo; open one request and confirm your justification text was saved, since the form showed an error about links. 4: the page wouldn't load for you; route below. 7: ready to request with the text below. 8: not mentioned. 9: emailed. 10: held until the data agent has compared openESM.

| # | Source | What it gives us | Your time | Odds for an independent |
|---|---|---|---|---|
| 1 | ISEAR | 7,665 own-emotion reports with shame and guilt; the repo is waiting for it | 10 min | open download |
| 2 | Vent | posts whose writers tagged their own feeling, at huge scale | 10 min | discretionary |
| 3 | K-EmoCon | speech rated by the speaker, the partner and observers | 15 min | "Other" is an option on the form |
| 4 | PANDORA | many pages per author with self-posted trait scores | 10 min | not stated |
| 5 | Trivia curiosity database | own curiosity ratings on 244 questions | 5 min | open download |
| 6 | ValueEval 2024 | values marked in texts as attained or constrained | 10 min | not stated; narrow use clause |
| 7 | CANDOR | recorded conversations with each speaker's own ratings | 15 min | "researchers and universities" |
| 8 | NetHealth | who people feel close to, against contact logs | 10 min | open, with a notice form |
| 9 | Hunters and busybodies | 21 days of self-chosen browsing with a diary | 5 min | by email |
| 10 | EMOTE | repeated own mood ratings | 10 min | not stated |
| 11 | Optional extras | see the stop | as wanted | mixed |

### 1. ISEAR

**Why.** People wrote an episode for each of seven emotions, including shame and guilt, and answered questions about it. Four waiting tests use it (IN8, IS2 to IS4).

**Go to.** https://www.unige.ch/cisa/research/materials-and-online-research/research-material . The site refused the helper, so nobody on this side has seen the page.

1. Find "ISEAR" on the page and download the databank and its questionnaire or codebook.
2. Put the files in `data/external/isear/`.
3. Fill in the terms note. If the page shows no terms, write "no terms shown" and paste the page's own sentence about use.
4. Paste the 0.5 block to the Codex owner with the path. ISEAR is an open download, so the "no raw row" rule can be dropped for it if the page's terms allow.

### 2. Vent

**Why.** More than 33 million posts from close to a million users, each carrying one of 705 feeling tags the poster chose in the app (a helper's reading of the paper's abstract). It's the largest answer key in the writer's own hand that I know of.

**Go to.** https://zenodo.org/records/2537982 . The condition I read on the page: "Researchers who want to access the text content for research and non-commercial use are welcome to contact us."

1. Log in to Zenodo and open the record.
2. Use the request box. Paste Block B, then Block D, then this:

```text
The full record is far larger than I can store. If a random sample of the text with its emotion tags is possible (a few million posts would be plenty), that would serve the purpose.
```

3. When access comes, read the file list before downloading. The record totals 328 GB. Take only what fits on the second drive, and tell me the file list if nothing does.

**Watch for.** These are personal posts. Research and non-commercial use only; the paper says results about individuals go out only anonymized or aggregated.

### 3. K-EmoCon

**Why.** The one speech set with the speaker's own ratings that an independent can apply for. 32 students in 16 debates of about ten minutes; feeling rated every five seconds by the speaker (afterwards, watching the footage), by the partner and by five observers. It's the first real test of the voice path.

**Go to.** https://zenodo.org/records/3931963 and the agreement form https://forms.gle/qmK8TcEDtw56Nqev5 . The Zenodo page links a second form nobody opened; read which applies.

1. Fill in the agreement form. Its fields, in order:
   - "Please enter below the same email address you submitted for the access request on Zenodo.": `<your Zenodo email>`
   - "Please enter below the user id of your Zenodo account...": look in your Zenodo profile; I haven't seen where the site shows it.
   - "What type of user are you?": Other
   - "Institution/Company": Block A
   - "For what purpose do you intend to use this data?": Block D, with this line added at the top:

```text
Specific use: testing whether pauses, pitch and loudness in recorded speech track the speaker's own moment-by-moment rating, compared with the partner's and observers' ratings. I need only the audio and the emotion annotation archives.
```

2. Then send the access request on the Zenodo record with the same email.
3. On approval, download only the audio archive and the emotion annotations archive. The whole record is 11 TB.

**Watch for.** The form says a request can be refused if the stated purpose looks insufficient, so the specific-use line matters. The agreement (as a helper summarized it) bars commercial use, including training or testing commercial systems, and redistribution.

### 4. PANDORA

**Why.** About 10,300 Reddit authors with millions of comments, and Big Five scores for about 1,600 of them, taken from test results the authors posted themselves. It's the best fit for telling a page from its maker and for traits as settings.

**Go to.** https://psy.takelab.fer.hr/datasets/all/pandora/ . The request form is on that page itself, under the heading Dataset Request Form. Fields not seen. Use Blocks A, B and D.

**If the page won't load.** It answered an automated fetch at 09:25 Pacific on 15 November, so try again later or from another network. Failing that, email: the paper's first page ( https://aclanthology.org/2021.socialnlp-1.12 ) prints the authors' addresses as the pattern name.surname@fer.hr, with Matej Gjurković first author and Jan Šnajder last. Use the email template below.

**Watch for.** Terms I read on the page: "You cannot transfer or reproduce any part of the dataset." and "You can report your findings publicly only on an aggregate level". They also ask you to check through Reddit's API whether authors have deleted their content. That last one is a standing duty; the intake card has to carry it.

### 5. Trivia curiosity database

**Why.** 1,898 people rated how curious they were about the answer to each of 244 trivia questions before seeing it, then rated their interest after. It's a direct answer key for what fires SEEKING.

**Go to.** http://koumurayama.com/resources.php (the paper, Fastrich and colleagues 2018, says it's free on the lab's website; robots rules stopped the helper).

1. Download the database files. 2. Put them in `data/external/trivia_curiosity/`. 3. Terms note.

### 6. ValueEval 2024

**Why.** Texts marked sentence by sentence for 19 values, each as attained or constrained (that description is from this thread's earlier notes; the page didn't confirm it). The marks are outside annotators', not the writers'.

**Go to.** https://zenodo.org/records/13283288 (849 MB). Log in, use "Request access", accept the Data Usage Agreement. Paste Block B and this in place of Block D:

```text
Purpose: scientific research on human value detection. I would use the dataset to evaluate how well small locally run models and scoring rules detect which values a text expresses and whether each is attained or constrained. Raw records stay on one local machine, are not shared with any third party or uploaded to hosted AI services, and no part of the dataset or any model trained on it will be released. Results are reported in aggregate.
```

**Watch for.** I read these in the agreement: "It may only be used for scientific research purposes in the context of human value detection." and "The dataset may not be redistributed or shared in part or full with any third party." So it can feed a Sounding Line test. It can't train anything ToMpathy ships.

### 7. CANDOR

**Why.** 1,656 recorded conversations between strangers (about 850 hours), each speaker's own survey afterwards, including how much they liked the partner and how much they thought the partner liked them. Audio plus own ratings per conversation, not per moment.

**Go to.** The corpus is on Hugging Face in three gated versions: https://huggingface.co/collections/betterup/candor-corpus-6ae90a597cbdf5d7b05eeada . One approval opens all three, so request once. Tabular (about 11 GB) holds the transcripts, turn tables, surveys and per-second voice and video features. Processed (about 350 GB) adds the audio. Raw (about 950 GB) adds the original recordings, which we don't need. Institution: Block A. Intended use (their limit is five sentences):

```text
Research question: how much of what each speaker reports in the post-conversation survey (for example how much they liked their partner, and how much they believed their partner liked them) can be recovered from their words alone, how much more from timing and voice (pauses, pitch, loudness), and how each speaker's belief about being liked compares with what the partner actually reported. Method: I compute fixed text and prosody features from the transcripts, turn tables and per-second acoustic features, then score them against each speaker's own survey answers with speakers held out, comparing words only, words plus timing and voice, and the partner's own guess as the human baseline. Data needed: the tabular release (transcripts, turn tables, surveys, feature tables), plus audio from the processed release for a subset of conversations to check the acoustic features; I do not need the video or the raw recordings. All analysis runs offline on local storage that only I can access, under the CANDOR Corpus License 2.0: nothing is redistributed, no voiceprints or other biometric templates are made, no participant is identified, and results are reported only as aggregates with the corpus paper cited. I am an independent researcher (Ph.D., Human Factors and Industrial/Organizational Psychology, Wright State University, 2021); this is personal, unfunded work, and the project's first preprint is at https://doi.org/10.5281/zenodo.19407789
```

Answer no to the TalkBank copy. On approval, download tabular first, into `private/candor/raw/`.

**Watch for.** The dataset card says an institutional email is required, while BetterUp's announcement asks for a work or school address only if you have one. Don't use an employer's address. The licence, as I read it on 15 November, allows research and commercial use and forbids redistribution, identifying participants, voiceprints or other biometric templates, and synthetic media of participants.

### 8. NetHealth

**Why.** Students' own reports of who they're close to and who supports them, beside phone contact logs and sleep. No text. It tests the Belonging read against real contact.

**Go to.** https://sites.nd.edu/nethealth/data-2/ . Files download directly; the page asks you to fill a short notice form (its title is "Sign-up for NetHealth Google Group"). Fields: Last Name; First Name; Affiliation (Block A); Research Area(s) (Block E); a tick list of files (tick what you took: Basic Survey, Network Survey and Communication Events are the three I'd take); Comments (blank).

### 9. Hunters and busybodies

**Why.** 149 people browsed Wikipedia freely for 15 minutes a day over 21 days and kept a diary. It's SEEKING as each person's own pattern.

**Do.** The paper ( https://pmc.ncbi.nlm.nih.gov/articles/PMC8082236 ) says the data are available on request from the corresponding author. Send the email template below to the corresponding author named on its first page.

### 10. EMOTE

**Why.** A database of experience-sampling studies: the same people rating their own mood many times a day. No text. It tests carry-over and the Neuroticism dial.

**Go to.** https://emotedatabase.com/ and use "Request data". Fields not seen. Blocks A, B, D. Try this only after the agents have looked at openESM (Part 2), which is open and may cover the same ground.

### 11. Optional extras

- **EmoSurv typing data** ( https://ieee-dataport.org/open-access/emosurv-typing-biometric-keystroke-dynamics-dataset-emotion-labels-created-using ): 124 people's typing rhythm with a feeling label; about 5 MB; needs a free IEEE DataPort account. Who supplied the labels isn't clear.
- **Creative-writing stories with the writers' own trait ratings** (Küfner and colleagues 2010, https://doi.org/10.1016/j.jrp.2010.05.003 ): the only study found where readers judged makers from stories. Data availability isn't stated; the email template is the only route. Low odds for 2010 data.
- **Jester courtesy note.** The agents can fetch Jester; its page asks users to email the author. Two lines from the template below cover it.
- **MIDUS daily diaries** ( https://midus.wisc.edu/data-access/ ): eight days of own stress and mood reports per person; the one place to test whether strong reactions lead to more problems later. Registration only. Its terms ban uploading the data to public AI platforms and name ChatGPT, Claude, Gemini and Copilot (I read that clause myself), so the 0.5 rule is absolute there. Skip unless openESM can't do the job.
- **StudentLife** (Kaggle account) and **GLOBEM** (PhysioNet credentialing with a training course, one to two weeks): own stress ratings over weeks beside phone sensors; no text. Skip for now.
- **DonorsChoose**: by emailed proposal, for academic researchers and select partners. Low odds.
- **Spoken BNC2014** ( https://cass.lancs.ac.uk/bnc2014/ ): free registration; conversation transcripts with no ratings. Skip until a test needs plain conversation.
- **Visual art** (ArtEmis by form, LAPIS and PARA by request): registered in the repo's 14 October plan, not re-checked today, and keyed to viewers, not makers. Parked until we decide to leave text and voice.

### Email template (author requests)

```text
Subject: Data request: <short title of the paper>

Dear Dr <name>,

I'm an independent researcher (Ph.D., Human Factors and Industrial/Organizational Psychology, Wright State University, 2021) working on a personal, unfunded project on how accurately a reader can recover what people report about themselves from what they wrote or did. Your paper <citation> says the data are available on request. Could I have <what you need, for example: the browsing histories with the diary and questionnaire scores>?

I would use it as an answer key for offline, non-commercial analysis on one local machine. Nothing would be redistributed or uploaded to cloud or hosted AI services, nobody would be identified, and results would be reported only in aggregate. I'm glad to sign a data use agreement, and I'll delete the data whenever you ask.

Preprint of the project's first paper: https://doi.org/10.5281/zenodo.19407789

Thank you for considering it.

Abraham Haskins
<your email>
```

## Part 2. The agents fetch these; nothing for you to do

The data collection agent fetches these, in the order its brief gives (`claude/DATA_AGENT_INSTANTIATION_NOTE_2026-11-15.md`); the packet thread cards the tests. Licence flags decide use: "clean" may be used freely with credit; "tests only" means aggregates only and nothing shipped.

| Source | What it answers | Answer key | Licence flag |
|---|---|---|---|
| Upworthy Research Archive | SEEKING: which headline wording draws clicks (32,487 experiments) | real clicks | clean (CC BY 4.0) |
| Jester | PLAY: millions of ratings on 100 to 158 jokes | the rater | research use with citation |
| New Yorker caption votes | PLAY: over 89 million funniness votes | crowd votes | data licence unseen; tests only |
| UR-FUNNY | PLAY: did the audience laugh after this sentence | live laughter | no licence shown; tests only |
| rJokes | PLAY, weakly: joke text against votes | community votes | Reddit terms |
| enISEAR and deISEAR | trigger reader: writer's own emotion beside five readers' guesses | the writer | no licence stated; tests only |
| Hippocorpus | Stress: author's own stress and importance ratings on recalled and imagined stories | the writer | agreement unread; tests only |
| ESConv | Stress bound, then resolved: seeker's own intensity before and after support | the writer | non-commercial |
| HappyDB | SEEKING and CARE in happy moments | the writer (valence only) | no licence stated; tests only |
| Persuasion for Good | values: own value survey beside an act of giving | the speaker; donation | wrapper clean, original unread |
| Change My View | exchange: the poster's own award of a delta | the poster's act | unseen; tests only |
| Diplomacy | lies marked by their senders | the sender | unseen; tests only |
| Deal or No Deal | prices: real offers and refusals | the act | non-commercial |
| Columbia speed dating | LUST at the level of mechanism: rating against decision; no text | the dater | none stated; tests only |
| A large open survey of sexual interests, public subsample (Zenodo 18625249) | LUST: which interests go together; ratings only, noise added | self-selected respondents | clean (CC BY 4.0) |
| openESM | carry-over and the Neuroticism dial: repeated own ratings | the rater | clean by label; check each set |
| Little Alchemy 2 experiments | SEEKING as exploration | behaviour | not stated; tests only |
| Kiva loan snapshots | CARE: giving to a stranger after a written appeal | funding | terms unread |
| CMU-MOSEI | shakedown for the voice pipeline only | outside raters | unread |

Already carded by the packet thread: Crowd-enVENT, EmpatheticDialogues, GoEmotions, the Buechel empathy essays, the Real World Worry Dataset, the Blog Authorship Corpus, CoAuthor, KLiCKe.

Not worth fetching: Dreaddit (labelled by crowd workers, not the writers), EmoBank's "writer" ratings (probably annotators imagining the writer), Wikispeedia (a goal task, not curiosity), the 2016 OkCupid scrape (taken without consent).

## Part 3. Closed to you unless a faculty member signs

Each of these says so in its own terms. Don't apply under your own name.

| Source | Why we'd want it | The rule |
|---|---|---|
| SEND (Stanford) | narrators rated their own feeling moment by moment while rewatching; the direct speech test | "Academic researchers can request access to the SENDv1" (read myself) |
| StressID | own stress ratings per task, with audio and video | a permanent academic must sign |
| RECOLA | natural conversation, rated continuously by observers | a permanent academic at a university must apply |
| Ulm-TSST (MuSe-Stress) | a stress interview, rated continuously | a professor must sign |
| MSP-Podcast | 238 hours of natural speech, rated by a crowd | a university's signing authority, or a commercial licence at ten thousand US dollars |
| IEMOCAP | acted sessions; six actors rated their own turns | release form; it's acted, which is your worry exactly |

SEND and StressID are the two worth a favour. If a former advisor or other faculty contact would apply, it has to be a real collaboration: the signer is responsible for the data and usually can't pass it on. I've left out a paste block for that on purpose; it's a conversation, not a form.

Dead or paid: myPersonality (closed for good), Switchboard and Fisher (fee behind a login).

## Part 4. Your own data

1. **Your dictation audio: parked (15 November).** You'd sooner start from normed sets, and nothing in the plan needs your voice or asks you to label a feeling. If that changes: run a recorder beside the dictation tool (Windows Sound Recorder works alongside another app, as far as I know), record only yourself dictating, save each take with a date and time in its name in a folder that doesn't sync to a cloud, and leave the files unprocessed. Your watch app already archives heart rate, skin temperature and body-response flags to the NAS with timestamps; that's a clock that could be lined up with dictation later. Parked with the audio.
2. **Your rulings are already an answer key.** Your dictated messages in this thread survive as text, and about forty of my numbered disagreements have your ruling on them. That's a probe log with real answers, made by one maker.
3. **The cleared dictation cache.** I can't tell whether it's recoverable: the tool's pages don't say where it keeps history. Check the Recycle Bin, then the tool's account for a cloud history. On a solid-state drive, deleted files are usually gone for good within hours. On a spinning drive, Microsoft's free Windows File Recovery sometimes gets them back, and every hour of use lowers the odds.
4. **Exporting this account's chats.** Settings, then Privacy, then "Export data". The link arrives by email and "will expire 24 hours after it's created". The [help page](https://support.claude.com/en/articles/9450526-export-your-claude-data) says exports include conversation data and "don't include the original files you uploaded", and it doesn't mention projects, so the project documents may need saving separately.

## What nobody checked

- Any form behind a login: Vent, ValueEval, PANDORA, CANDOR, EMOTE.
- Whether an independent applicant is accepted anywhere the page doesn't say.
- The ISEAR and trivia pages (both refused automated readers).
- Licence texts for the "unseen" and "unread" rows in Part 2.
- File sizes inside the K-EmoCon and Vent records.
- Two leads nobody ran down: whether the Stanford speed-dating recordings (each dater's own ratings after every date) can be had at all, and the terms for TalkBank's open conversation banks.
