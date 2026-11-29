# Data gathering guide (fourth edition, 26 November 2026, revised that evening; status of 27 November)

*From the data collection thread, which keeps the data guide from 26 November, for you and the data agent. It carries forward the guide of 19 and 20 November and the walkthrough of 21 November; where they disagree, this one wins. What you hold is taken from Sounding Line's tools catalog at commit `8a7275dc` (24 November) and from your Gmail as of this afternoon. I can't see the NAS.*

**How far to trust it.** I read every source below myself on 26 November: through the repositories' own interfaces where I could (OpenNeuro, OSF, figshare, Harvard Dataverse, Synapse, NeuroVault, the public S3 buckets and Meta's file server give exact sizes and licence fields), and through a fetch tool that returns summaries where I couldn't. Zenodo started refusing this workspace partway through, so three Zenodo records were never opened (section 7). Nothing was downloaded, no form was filled in and no account was made. One email is drafted in your Gmail and not sent. Where a live page disagrees with this file, the page wins.

**What changed since 21 November.** Your neural ask (ledger item MW48-41) is now a collection list: body maps, brain maps, receptor and gene maps, and brain and EEG sets with feeling ratings. The social-science side adds the biggest open surveys of needs and values, the largest open personality item pools, and corpora for RAGE, PLAY, CARE and respect. Two of the open needs have their first real candidates: need 18 (a couples' diary in which each partner guesses the other's feelings) and need 26 (a laughter-and-stress diary, by email).

**What the evening revision adds.** Space is no longer the constraint, so the agent now has a heavy wave (Wave C) and a standing census of the open repositories. The heavy wave is chosen for value, not bulk: about 4,000 hours of consented conversation with the speakers' own Big Five scores; every public brain map in NeuroVault; a census of every OpenNeuro dataset for people's own ratings; brain recordings of people hearing stories, so the engine's reading of a story can be set against listeners' brains; and two years of chess games for testing triggers as slopes in behaviour. Your HCP stop now ends with download commands, and the UK stop picks up two more surveys. Section 3 maps every set to the question it serves.

## Next three things (27 November)

Done since the first edition: the agent block is pasted (section 1), TalkBank is complete (stop 2), SEND is applied for (stop 3), and the Basel email is sent (stop 4).

1. **Finish stop 5**: the HCP table, then the brain files by command line. If BALSA shows a banner about IBM Aspera Connect, read the note at step 4 first.
2. **Stop 6**: FACED, including the raw recordings.
3. **Stop 8**: finish the UK Data Service registration, then the three UK surveys.

## 0. Where things stand on 27 November

*From Sounding Line's tools catalog at commit `5e6135d` (27 November, 02:56), your Gmail, and what you told me.*

| Item | State | Your move |
|---|---|---|
| The data agent's lists (section 1) | pasted; Wave A is running. CASE (4.55 GB) and the 101-country body maps (11.65 GB) are held, both matching the providers' checksums. The Wave B census is queued ahead of Wave C | none |
| Wilming | hold released; Dryad refused the agent (HTTP 403); it retries after a cooldown | none |
| CANDOR Raw | complete (170 files). The v1.1 dictionary has valence and arousal rated before and after each conversation, so need 25 is held. Laughter tied to a speaker is still open | none |
| TalkBank | all 2,232 approved media files passed and are registered | done |
| AMI close-talk audio | recovery filled all 394 gaps: 682 channels across 171 meetings, so need 28 is met | none |
| Hilton-Moser vocalizations | 404 matched speaker pairs, so need 24 is met | none |
| Need 18 | K-EmoCon's annotations cover all 32 targets on its five-second grid; openESM 0046 has event-level reports of another person's feeling, but without that person's own report beside it | SEND and the Sened couples set will add the pairing |
| Need 26 | no held openESM member pairs laughter or play with stress | wait for Basel |
| SEND | applied 27 November; Google's receipt is in your inbox | wait |
| Basel laughter diary | email sent | wait |
| HCP Young Adult | registered and terms agreed; table and brain files next | stop 5 |
| UK Data Service | the "Complete your registration" email of 23 November, unless you've already clicked it | stop 8 |
| EMOTE (two requests), Münster, Kreiss and Schnell, Vent, the TILES agreement, K-EmoCon media | no change | wait |
| European Social Survey; MIDUS 1 diary (ICPSR 3725); DataverseNL couples diary; DreamBank | held | none |

## 1. Kick off the data agent

**What to do.** Open the data agent's session and paste everything in the box below, in one go. That's all. It works down the list for days, one transfer at a time, and after each batch it reports in five lines and gives you a paste line for the Sounding Line owner.

**Three decisions are already written in, and you can change them before pasting.**

- **Caps.** The default cap per source goes from 10 GiB to 100 GiB. Wave C items carry their own caps, from a single brain set's snapshot size up to 6 TiB for the conversation audio; the whole of Wave C comes to roughly 12 TiB if every item fills its cap. To be more cautious, lower the numbers in line 1b and in Wave C.
- **Holds.** CASE and Wilming are released. To keep them held, delete line 1a.
- **Order.** CANDOR Raw keeps going; the agent slots the new items between its archives, small waves first. To give CANDOR Raw the line to itself until it finishes, change line 1e to say so.

```text
Curator additions, 26 November 2026, revised the same evening. From now on these lists come from the data collection thread. No reply needed: work them into your queue and report as usual. This replaces anything I pasted earlier today.

0. Unchanged rules. Official source only. Read the terms page before any data file and record the exact sentence; where none is stated, write "none stated; tests only" and add the source to my review list. Size before bytes. One transfer at a time, below-normal priority, CPU only. Structure only: no row, value or distribution from any file enters any session. Never run, import, load or unpickle anything downloaded: .py, .R, .sas, .m, .ipynb, .pkl, .pt, .mdl, .rdata and .RData files stay unopened. Quarantine undisclosed identifiers. You don't create accounts, fill in forms, accept click-through terms or email anyone: put those on my list. MIDUS and CANDOR duties as before. From any audio: no voiceprints, no face prints, no speaker identification.

1. Holds, caps, pacing, order.
   a. Release my transfer holds on CASE (case-full) and Wilming (wilming-free-viewing). Fetch both first.
   b. Caps. The default per-source cap is now 100 GiB. Wave C items carry their own caps, stated with each. Check free space before every transfer and always keep at least 100 GiB free. Expanding an archive: list its members first, reject absolute paths, parent-directory paths and links, and expand up to 500 GiB; above that, keep it packed and list its members.
   c. Participant-level images (MRI, PET, raw EEG) only where an item names them, and only each dataset's current snapshot: take the file list from the repository's own interface for that snapshot, never everything under a bucket prefix, which can hold old versions too. Group maps and atlases are fine anywhere.
   d. Pacing: at least 2 seconds between API calls to Zenodo, OSF, figshare, OpenNeuro, NeuroVault and Synapse, and at least 0.3 seconds between file requests to any one server. On HTTP 403 or 429, leave that host for an hour and take the next item. Zenodo blocked a burst of automated requests from another machine on 26 November.
   e. Order. CANDOR Raw keeps its place. Between its archives, take the next item: Wave A, then Wave B, then Wave C in the order given. Heavy items are serial and resumable; verify each file as it lands.
   f. Verification at scale: a manifest per source (path, bytes, sha256), checked against the provider's checksums wherever they're offered.

2. Wave A: open sources, in this order. Licences and sizes are as read on 26 November; the live page wins.
   1. Bodily maps of emotions, 3,954 people in 101 countries (Volynets et al. 2020). Zenodo 2645846, world_emBODY.zip, 10.85 GiB, CC BY 4.0 on the record. Card: which background fields sit beside each map.
   2. Maps of subjective feelings, 100 feelings (Nummenmaa et al. 2018). Zenodo 1291729, sensations.tar.gz, 1.91 GiB, CC BY 4.0. About 43,000 members: list them before expanding. Card: where the bodily maps, similarity ratings, dimension ratings and brain maps are.
   3. NeuroStore studyset release 2026-11: https://neurostore.org/api/neurostore-studyset-releases/2026-11/download (232 MB, 64,920 studies). Check its sha256 against archive_checksum at https://neurostore.org/api/neurostore-studyset-releases/ and read NeuroStore's terms. Also the four Neurosynth version 7 files in github.com/neurosynth/neurosynth-data (ODbL, about 15 MB; the repository calls itself deprecated and keeps them for reproducing old analyses).
   4. NeuroQuery training data: github.com/neuroquery/neuroquery_data (its LICENSE file: BSD 3-Clause). Data files only.
   5. Receptor and transporter PET atlas (Hansen et al. 2022): github.com/netneurolab/hansen_receptors, the data/ folder only (CC BY-NC-SA 4.0). Skip the HCP-derived MEG maps until I confirm HCP terms. Card: each PET map must cite its own paper (Table S3).
   6. neuromaps annotations: the 136 entries in https://raw.githubusercontent.com/netneurolab/neuromaps/main/neuromaps/datasets/data/osf.json. Fetch each from its url field and check its checksum field. Skip source hcps1200 until I confirm HCP terms. Toolbox CC BY-NC-SA 4.0; each map's own paper governs that map.
   7. Allen Human Brain Atlas, the six donors' normalized microarray files: https://human.brain-map.org/static/download (file ids 178238387, 178238373, 178238359, 178238316, 178238266, 178236545; 1.57 GiB together). Allen Institute terms: research or other noncommercial use, under its citation policy.
   8. CANlab signatures and atlases: github.com/canlab/Neuroimaging_Pattern_Masks. Public maps only; the NPS and fibromyalgia patterns are by request, so skip them. Size first. Read the repository's licence; none stated means tests only.
   9. Emo-FilM (OpenNeuro). ds004872, the annotations (44 raters, 14 films, 50 items; CC0; under 0.1 GiB). ds004892, the brain study (30 people; CC0): every file except images for now, that is beh, events, physio, derivatives and the top-level files, about 8 GiB as listed. The images come in Wave C. Card: which items are discrete feelings and which are appraisal, motivation, expression, body and feeling components.
   10. Horikawa et al. 2020 (2,185 videos, 5 people). figshare 11988351 (CC BY 4.0; 16 files, 36.11 GiB): all of it, feature.tar.gz first (10 MB, the labels of all 2,185 videos, including the emotion ratings). Also read Mendeley Data doi 10.17632/jbk2r73mzh (a 2026 deposit by the same authors) and card what it adds; don't duplicate.
   11. LEMON, the Leipzig mind-body-emotion study (227 adults, young and old). Anonymous bucket fcp-indi, prefix data/Projects/INDI/MPI-LEMON/ (licence on the INDI page: PDDL). Behavioural_Data_MPILMBB_LEMON/ (81 files, 0.01 GiB), Participants_MPILMBB_LEMON.csv, EEG_MPILMBB_LEMON/EEG_Preprocessed_BIDS_ID/ (11.07 GiB) and Continuous_Peripheral_Physiology_During_MRI_MPILMBB_LEMON/ (8.00 GiB). Not the raw EEG or the MRI. Card: the questionnaire list (NEO-FFI, BIS/BAS, ERQ, COPE, CERQ, LOT-R, MSPSS, F-SozU, MDBF mood on three days, and the rest).
   12. Affective music EEG (Daly et al.): OpenNeuro ds002721 (31 people; 3.35 GiB), ds002722 (6.10 GiB), ds002723 (2.60 GiB) and ds002724 (8.52 GiB), all CC0.
   13. EmoGator vocal bursts: github.com/fredbuhl/EmoGator (Apache-2.0; 32,130 clips from 357 speakers in 30 categories, each named by the speaker who made it). Size first.
   14. EmpatheticDialogues: https://dl.fbaipublicfiles.com/parlai/empatheticdialogues/empatheticdialogues.tar.gz (27 MB; the repository's LICENSE is CC BY-NC 4.0). The data tarball only, no model files.
   15. Embodied emotion in sentences: CHEER (Zhuang et al. 2024; github.com/yyzhuang1991/Embodied-Emotions) and CHEER-Ekman (ACL 2025; the repository its paper names). Licence first. Card: where the sentences came from and who labelled them.
   16. Word norms. Lancaster Sensorimotor Norms, osf.io/7emr6 (CC BY 4.0; about 40,000 words rated for six senses, interoception among them, and for five parts of the body that act). Glasgow Norms (Scott et al. 2019, doi 10.3758/s13428-018-1099-3), its supplementary file. Warriner, Kuperman and Brysbaert 2013 (doi 10.3758/s13428-012-0314-x), its supplementary file. For both supplements, the licence as stated, else tests only.
   17. SAPA personality items (Condon and Revelle): Harvard Dataverse doi:10.7910/DVN/SD7SVE (27.5 MiB) and doi:10.7910/DVN/GU70EV (63.5 MiB), both CC0. The .tab, .csv and .txt files; skip .RData.
   18. Open-Source Psychometrics raw data: https://openpsychometrics.org/_rawdata/ (47 zip files; no licence stated, so tests only; the page says "All data is anonymous"). All 47, starting with IPIP-FFM-data-8Nov2018 (1,015,342 people), HEXACO (22,786), ECR (51,492), EQSQ (13,256), SD3, NPI, MACH_data, RSE, DASS_data_21.02.19, itemsgen and SENTANCES1. If any file carries approximate latitude and longitude, list those fields in the schema and never use them.
   19. General Social Survey, cumulative 1972 to 2024: https://gss.norc.org/content/dam/gss/get-the-data/documents/stata/GSS_stata.zip (48 MB). Record the operative sentence of its Terms and Conditions page.
   20. Global Flourishing Study, waves 1 and 2, public since 8 April 2026: OSF component ge2x5 under osf.io/c8hbk (CC BY 4.0): gfs_all_countries_wave2.csv (117.7 MiB), and the codebook in component 28c5u. Not the sensitive files.
   21. COVIDiSTRESS: round I osf.io/z39us (CC0); round II osf.io/36tsd (CC BY 4.0).
   22. Human Penguin Project: osf.io/2rm5b (CC BY 4.0).
   23. Couples' daily diaries with each partner's guess of the other's feelings: osf.io/wsuta (Sened, Bar-Kalifa, Pshedetzky-Shochat, Gleason and Rafaeli; three samples, 262 couples; three .sas7bdat files and two measure lists; no licence stated, so tests only). This is need 18 in daily life. Card: the own-feeling and perceived-partner items by name.
   24. Two more couples sets, both with no licence stated (tests only): osf.io/6apg7 (Levavi-Francy and others; daily diaries over three and five weeks, with conflict and sex beside emotions; .sas7bdat files and a codebook) and osf.io/xbytk (Berlamont and others; conflict talks followed by each partner rating own and partner's feelings on video review; two small .xlsx files). Card for xbytk: whether the files hold moments or per-couple scores.
   25. PMData: datasets.simula.no/pmdata, also on OSF (16 people over five months; Fitbit with daily mood, stress, fatigue and readiness). Reported as CC BY-NC 4.0: read it.
   26. StudentLife 2013: studentlife.cs.dartmouth.edu/dataset.html (48 students over 10 weeks; stress, mood, PAM affect and loneliness prompts with phone sensing). Terms and size first.
   27. ConvoKit corpora not held. For each, read its page on convokit.cornell.edu for the download name and its Data License section, then fetch from the official server: Conversations Gone Awry (Wikipedia version), Stanford Politeness (Wikipedia; Stack Exchange), Intelligence Squared Debates, Tennis Interviews, Spolin, Switchboard Dialog Act, Group Affect and Performance, DeliData, Friends, Parliament Question Time, NPR Interviews 2P. No Reddit-sourced corpus without asking me.
   28. Animal and infant calls, terms first: Zenodo 15029872 (USCMed rat ultrasonic vocalizations; 5.54 GiB; CC BY 4.0 on the record; card what the rats were doing when recorded) and Zenodo 5003214 (data for "Decoding of baby calls: can adult humans identify the eliciting situation from emotional vocalizations"; CC0).
   29. PhoneStudy (Stachl et al. 2020): osf.io/kqjhr (CC BY 4.0): Personality_Prediction_rev2.zip (539.8 MiB), smartphone-sensed behaviour beside self-reported Big Five domains and facets for about 600 people. Its R code stays unopened.
   30. PRISM alignment data (Kirk et al. 2024): huggingface.co/datasets/HannahRoseKirk/prism-alignment (also github.com/HannahKirk/prism-alignment): 1,500 people from 75 countries, each with a self-description, stated values and demographics, beside 8,011 of their own conversations with language models and their ratings. The card shows "license: cc": read which one.
   31. BIRAFFE2 (games, body signals, personality, valence and arousal ratings): Zenodo 5786104 (CC BY 4.0; 18.29 GiB). List its files first; take physiology, game logs, personality and ratings; skip face images and anything computed from faces. The face-image records 5784512 and 5784524 are restricted: no request.

3. Wave B: the census. Structure only; it finds tests, it doesn't run them. Card every candidate in CANDIDATES.md with URL, licence as read, size, the answer key and who supplied it, and the need it serves.
   a. OpenNeuro, every public dataset (the API counted 1,962 on 26 November). From each: dataset_description.json, participants.json, and the column names of every events, beh and phenotype file. Flag the datasets whose columns hold a person's own rating: of a feeling, a liking, a pain, a craving, a mood, trust, effort, or a choice made for someone else. For every flagged dataset fetch every file except images now; whole flagged datasets come in Wave C item 3.
   b. Open repositories by need: Zenodo, OSF, figshare, Harvard Dataverse, DANS, Dryad and PhysioNet's open-access list, searched for experience sampling, ecological momentary assessment, daily diary, emotion, affect, stress, laughter, empathic accuracy, personality, interoception and bodily sensation. Fetch at once every candidate that is openly licensed, under 100 GiB, and keyed by the person's own report or behaviour; list the rest for me.
   c. Animal recordings tied to Panksepp's channels with behaviour labels (play, separation calls, maternal care, aggression): cards only, unless open and under 100 GiB.
   d. The three needs I added earlier today stay on your list: own-feeling ratings to shared stimuli in brain or body recordings; laughter or play with stress several times a day (the Basel set, osf.io/g8ecn, is private now and I've written to its authors); bodily-sensation reports beside the same person's own words or speech.

4. Wave C: heavy items, in this order, each with its own cap.
   1. Seamless Interaction (Meta 2025; CC BY-NC 4.0; public files under https://dl.fbaipublicfiles.com/seamless_interaction/). Cap 6 TiB.
      - First the four tables in github.com/facebookresearch/seamless_interaction under assets/: filelist.csv (129,370 file ids with label, split and flags), participants.csv (BFI-2 domain scores), interactions.csv (prompts coded on agency and communion) and relationships.csv.
      - Then, for every file id: <base>/<label>/<split>/metadata/transcript/<id>.jsonl and .../metadata/vad/<id>.jsonl; and .../annotations/<type>/<id>.json for types 1P-IS, 1P-R, 3P-IS, 3P-R and 3P-V wherever filelist flags them. A few GB in all.
      - Then the audio: <base>/<label>/<split>/audio/<id>.wav, 48 kHz WAV, about 44 MB each by a 24-file sample, about 5.2 TiB in all. Naturalistic files first, then improvised.
      - No video, no movement, body or face features. No speaker identification and no voiceprints. Card: who supplied each label (BFI-2 by the person; 1P annotations by the person about their own moment; 3P by trained observers).
   2. NeuroVault, the public archive (CC0 per its FAQ; 18,522 collections and 719,998 images on 26 November). Cap 1.5 TiB. The metadata of every public collection and image through https://neurovault.org/api/collections/ and https://neurovault.org/api/images/ (paginated). Image files: every group-level map, and every image in collections whose paradigm, contrast or description names emotion, affect, social, reward, punishment, pain, empathy, theory of mind, music, film, narrative or interoception. Prefer each collection's zip at https://neurovault.org/collections/<id>/download. Skip private collections.
   3. OpenNeuro, whole flagged datasets from Wave B (a). Cap 3 TiB. EEG, MEG and iEEG sets up to 200 GiB each; fMRI sets with 30 or more participants up to 500 GiB each, most participants first.
   4. Brain recordings of people hearing stories (OpenNeuro, CC0, whole current snapshots; cap: each snapshot's listed size): Narratives ds002345 (345 people, 132 GiB), Le Petit Prince ds003643 (112 people in three languages, 144 GiB), LeBel and others ds003020 (10 people hearing hours of podcast stories, 147 GiB) and the Podcast ECoG dataset ds005574 (9 people, 5.6 GiB). Card: the transcripts and their word timings.
   5. Films and mind-reading in the scanner (OpenNeuro, whole current snapshots; cap: each snapshot's listed size): the Emo-FilM images ds004892 (131.68 GiB), Partly Cloudy ds000228 (155 children and adults watching a Pixar short, 5 GiB, CC0), the Naturalistic Neuroimaging Database ds002837 (86 people, full films, 89 GiB, CC0) and studyforrest ds000113 (240 GiB; its licence field is empty on OpenNeuro, so read the studyforrest page), with its annotations at github.com/psychoinformatics-de/studyforrest-data-annotations (portrayed emotions, scene by scene).
   6. Lichess standard rated archives (https://database.lichess.org/standard/; CC0; about 30 GB a month lately). Cap 1 TiB. The 24 months before the held July 2026 archive and every month after it, so a player's rating path runs two years. Card: results, clocks, termination and rating fields. No player name in any session.

5. Checks of what's held. Structure only; answer each before fetching anything new for the same need.
   a. CANDOR v1.1 survey dictionary: every item that rates mood or feeling before the conversation and after it, with anchors. Need 25 may already be held.
   b. Held openESM members: which carry an item on laughing, fun, playfulness or humour together with a stress item, at three or more prompts a day? Item names only. Need 26.
   c. Held openESM members and the K-EmoCon subset: anywhere a person rates another person's current feeling. For K-EmoCon, confirm that partner and observer annotations exist for every participant, and give their time base. Need 18.
   d. Hilton-Moser vocalizations (Zenodo 5525161): the Zenodo record lists no licence; record the sentence the paper or repository gives (the catalog has CC BY-NC-SA 4.0). Confirm that each speaker has both infant-directed and adult-directed speech. Need 24.
   e. AMI close-talk audio: what the recovery has completed and what is still missing. Need 28.
   f. openESM: members added since your inventory; and the licence of member 0075, read again.
   g. Columbia speed dating: the licence field on OpenML 40536, beside what the original Columbia release says.
   h. TalkBank: when my verify_report_<date>.csv lands in open/TalkBank/media/, register only the files it marks OK.

6. Do not fetch.
   - Seamless video and its movement, body and face features.
   - LEMON MRI and raw EEG; BABYCRY-UJM-AXA (75 GiB); any Reddit dump.
   - As before: Random Acts of Pizza, the Reddit part of EPITOME, the Blog Authorship Corpus, the IRC poker database, J! Archive, LiveJournal mood posts, the 2016 dating-profile scrape, K-EmoPhone, Dreaddit, EmoBank's writer ratings, Wikispeedia.

7. Leave for me. I'll place files in _inbox/<slug>/; take each in under 9.2 and draft its terms note from the official page for me to confirm. Mine: the HCP Young Adult behavioural table and HCP's S3 files (BALSA keys, my terminal), FACED including its raw Data.zip (Synapse), SEND (form), WVS wave 7 (download form), the UK Data Service (Understanding Society, the UK Time Use Survey 2014-15, ELSA), DREAMER (Zenodo request), ArtEmis (form), HRS, PSID, Add Health, DonorsChoose, and the Basel laughter diary (email). Still pending from before: EMOTE (two requests), Münster, Kreiss and Schnell, Vent, the TILES agreement, K-EmoCon media.

8. Report as usual: five lines per batch, then the paste line. For each Wave C item, add one progress line per batch: files, bytes, verified.
```

## 2. Your stops

Stop 1 is section 1, the paste. A tracker for all of them came with this guide (`DATA_TRACKER_2026-11-26.xlsx`): type a date in the yellow cells as you go, and bring it back here next time. Each stop says why it's worth your time, how long it takes, then the clicks. Where a form has a field not listed here, leave it blank. Save every download into the agent's inbox, one folder per source (the name is given at each stop). The agent hashes it, files it, registers it and drafts the terms note for you to confirm, so you don't write one.

To open the inbox from PowerShell:

```powershell
explorer "$env:SOUNDING_LINE_DATA_ROOT\_inbox"
```

If that opens the wrong place, use the `_inbox` folder inside the data folder you used for TalkBank.

### The standing blocks

Same as before, repeated so you don't have to look for them.

**Block A, affiliation:**
```text
Independent researcher (no institutional affiliation)
```

**Block B, who you are:**
```text
Abraham Haskins, Ph.D. (Human Factors and Industrial/Organizational Psychology, Wright State University, 2021). Independent researcher. This is a personal, unfunded research project with no institutional affiliation. Preprint of the project's first paper: https://zenodo.org/records/19542109
```

**Block C, the project:**
```text
Non-commercial research on how accurately a reader, human or model, can recover what people report about themselves (feelings, appraisals, values) from what they wrote, said or did.
```

**Block D, data handling:**
```text
Raw records stay on local, password-protected storage that only I can access. Analysis is done by scripts on my own machine. Raw records are not redistributed, not shown publicly, and not uploaded to cloud storage or to hosted AI services. I will not try to identify or contact anyone in the data. Results are reported only as aggregates. Use is non-commercial. I will delete the data whenever you ask.
```

**Block E, research area:**
```text
Emotion and social cognition; motivation; inferring feelings, needs and values from text, speech and behaviour; human factors.
```

### Stop 2. TalkBank: say whether it's complete (10 minutes, mostly waiting)

**Why.** The audio downloads finished on 23 November, but nobody has checked every file against the server yet, and the agent registers only checked files.

1. Sign in at talkbank.org and export fresh cookies to `cookies_all.txt` in the TalkBank folder, as on 22 November.
2. In PowerShell:

```powershell
cd "$env:SOUNDING_LINE_DATA_ROOT\open\TalkBank\media"
powershell -ExecutionPolicy Bypass -File .\verify_talkbank.ps1
```

3. If the last line starts with `COMPLETE`, you're done. If it lists rows instead, run the same command with ` -Fix` added at the end, wait for it, then run it once more without `-Fix`.
4. Paste me the per-corpus summary it prints.
5. Delete `cookies_all.txt` from the TalkBank folder. It works like a password.

### Stop 3. SEND, the Stanford Emotional Narratives Dataset (5 minutes)

**Why.** 193 videos of 49 people telling true stories from their own lives. Each narrator rated their own feeling over time afterwards, and about 20 strangers per video rated the narrator's feeling over the same seconds. It's leg PA5 in the lab: the human reading of a moment, with the true answer beside it. The 19 November guide filed SEND under "an institution is required." The form itself asks for a verifiable researcher and says an academic website counts, so it's worth one honest try.

The ratings and the extracted features come for all 193 videos; raw video only for the 112 whose narrators allowed it. You want the ratings and features, not video.

**Before you tick yes, the terms in brief:** no sharing with anyone who hasn't accepted the licence; academic research only, and no commercial use, which the licence says includes training or validating commercial systems; no synthetic audio or video of the people; screenshots or short segments only to clarify a point in an academic publication or talk.

1. Open the form: https://docs.google.com/forms/d/e/1FAIpQLSeDOEVB5p_W-MagZbIKQoB3pFCb0JW-NX7Br068M8m1ILJ3Lg/viewform
2. Fill it in:

| Field | Paste |
|---|---|
| Email | `abrahamhaskins@gmail.com` |
| Full Name | `Abraham Haskins` |
| Position | `Independent researcher (Ph.D.), abrahamhaskins.org` |
| Institution | Block A |
| Department | `None (independent researcher)` |
| Supervisor name and email | leave blank |
| What type of research questions... | the block below |
| Do you agree to the terms... | Yes, I agree to the above terms and conditions. |
| Electronic signature | type `Abraham Haskins` |
| Date | today's date |

```text
Whether an observer's moment-by-moment reading of a narrator's feeling tracks the narrator's own rating at the level of the narrator's average, of the moment-to-moment changes, or both; and how a reader that sees only the transcript compares with the human observers. Non-commercial research; results reported only as aggregates; no video used.
```

3. Submit. When the data arrive, save them to `_inbox\send`.

### Stop 4. The Basel laughter diary (1 minute)

**Why.** 41 students answered eight prompts a day for 14 days: how often they'd laughed since the last prompt, how hard, whether something stressful had happened, and how stressed they felt. That's need 26 nearly word for word, and dense enough to see stress ease and laughter come back. The paper's data link (osf.io/g8ecn) now refuses visitors, so the project has gone private.

1. Gmail, Drafts: "Data request: laughter and stress EMA (Zander-Schellenberg et al., 2020, PLOS ONE)".
2. Read it, then Send. It goes to karina.wahl@unibas.ch, the address printed on the paper.

### Stop 5. Human Connectome Project, Young Adult (10 minutes for the table; 15 more for the brain files)

**Why.** 1,206 adults with the NIH Toolbox emotion battery (anger, fear and sadness; life satisfaction, meaning and purpose, positive affect; emotional support, friendship, loneliness, perceived hostility and rejection; perceived stress and self-efficacy), the NEO Five-Factor Inventory, and the Penn emotion-recognition test, which scores how well each person reads feelings in faces. That's needs and set points, the Big Five, and a human baseline for reading others, all in one table. Part 2 adds each person's brain networks, so individual differences in the table can be set against individual differences in the brain. Your agreement also unlocks the HCP-derived maps the agent is holding back.

**Part 1, the behavioural table.**

1. Go to https://balsa.wustl.edu/ and click Register. Use blocks A and B where it asks about you. HCP recommends an institutional email but doesn't require one, so your Gmail is fine.
2. Confirm the email BALSA sends, then sign in.
3. Click the grey **ConnectomeDB** tab at the upper right. Under **HCP-Young Adult 2025**, click **Data Use Terms**, read them, and agree to the Open Access terms.
4. Click **HCP-Young Adult 2025**. In the **Selected Subjects** section, click **Export CSV** at the bottom right, and choose **All Columns** if it asks; HCP staff say that button exports the full set of open-access variables for all released subjects.
   - **If a banner says downloading needs IBM Aspera Connect:** ignore it for now. BALSA needs Aspera only for imaging packages; the table comes through Export CSV in the browser. Scroll past the banner and click Export CSV.
   - **Only if Export CSV itself refuses without Aspera:** install it. Download https://d3gcli72yxqn2z.cloudfront.net/downloads/connect/latest/bin/ibm-aspera-connect_4.2.19.956-HEAD_win32_AMD64.msi, run it and click through with the defaults. Then add the browser add-on for the browser BALSA is open in: Chrome https://chromewebstore.google.com/detail/ibm-aspera-connect/kpoecbkildamnnchnlgoboipnblgikpn or Edge https://microsoftedge.microsoft.com/addons/detail/ibm-aspera-connect/kbffkbiljjejklcpnfmoiaehplhcifki. Refresh the BALSA page and try Export CSV again. (These are the links on IBM's own downloads page, under "IBM Aspera client-deployed software", then "IBM Aspera Connect". Nothing under "server software" is needed.)
   - Part 2 below uses Amazon's command-line tool, not Aspera.
5. Save the file to `_inbox\hcp-ya-behavioral`.

Don't apply for Restricted Data: it wants an institution's signature. What you agree to, as HCP describes it: open access for registered users; you'll follow your institution's rules (you have none); you won't try to identify or contact anyone; you'll cite HCP.

**Part 2, the brain files, by command line.** HCP's Amazon bucket holds the 2017 release, including the group averages and the parcellated timeseries and network matrices (the "PTN" package, about 13 GB, for 1,003 people). Your keys are a password: they live only in this PowerShell window and vanish when you close it.

1. Still signed in to BALSA, open https://balsa.wustl.edu/project?project=HCP_YA and click **Get/Reset AWS S3 access** at the top right. Keep that page open; it shows an access key ID and a secret key.
2. Install Amazon's command-line tool once, then close and reopen PowerShell:

```powershell
winget install --id Amazon.AWSCLI -e
```

3. In the new window, paste the keys when asked, then list what's there:

```powershell
$env:AWS_ACCESS_KEY_ID     = Read-Host "HCP access key ID"
$env:AWS_SECRET_ACCESS_KEY = Read-Host "HCP secret access key"
$env:AWS_DEFAULT_REGION    = "us-east-1"
aws s3 ls s3://hcp-openaccess/HCP_Resources/GroupAvg/ --recursive --summarize --human-readable | Select-Object -Last 40
aws s3 ls s3://hcp-openaccess/HCP_1200/100307/MNINonLinear/Results/
```

4. If the first listing's `Total Size` is under 100 GiB, copy it all:

```powershell
aws s3 sync s3://hcp-openaccess/HCP_Resources/GroupAvg/ "$env:SOUNDING_LINE_DATA_ROOT\_inbox\hcp-groupavg"
```

5. Paste me the second listing (one person's task folders). From it I'll write one command that takes every person's emotion, social and gambling task maps: faces, the animations where shapes seem to have minds, and wins against losses. I'd rather see the folder names than guess them.

### Stop 6. FACED, EEG to nine feelings (10 minutes, then the downloads)

**Why.** 123 people watched 28 clips chosen for nine feelings (amusement, inspiration, joy, tenderness, anger, fear, disgust, sadness and neutral) while 32-channel EEG ran, and rated what they felt after each clip. It's the largest open set of its kind, and it separates four positive feelings that most sets lump together. Synapse lets any signed-in user download it: when I queried the project today it had no access requirements, and registered users have download rights.

1. Go to https://www.synapse.org/ and register for a free account. Google sign-in works.
2. Open https://www.synapse.org/Synapse:syn50614194 and click the **Files** tab.
3. Download these, in this order: `Readme.md`, `Dataset_description.md`, `DataStructureOfBehaviouralData.xlsx`, `Recording_info.csv`, `Stimuli_info.xlsx`, `Task_event.xlsx`, `Electrode_Location.xlsx`, `EEG_Features.zip`, `Processed_data.zip`, and now `Data.zip` too (the raw recordings). Leave `Code.zip`.
4. Save everything to `_inbox\faced`.

If the browser stalls on `Data.zip`, use the command line instead. In Synapse, open your profile menu, then **Account Settings**, then **Personal Access Tokens**, and create one with view and download ticked. Then:

```powershell
py -m pip install --user --upgrade synapseclient
$env:SYNAPSE_AUTH_TOKEN = Read-Host "Synapse token"
cd "$env:SOUNDING_LINE_DATA_ROOT\_inbox\faced"
py -m synapseclient get syn50614821
```

`syn50614821` is `Data.zip`. The token lives only in that window. If a page asks you to validate your profile or pass a certification quiz, stop and tell me; downloading shouldn't need either.

### Stop 7. World Values Survey, wave 7 (5 minutes)

**Why.** 97,220 people in 66 countries, 2017 to 2022: values, trust, happiness, life satisfaction, religion and work. Beside the European Social Survey you already hold, it's the cross-society test of whether values hang together the same way everywhere.

1. Go to https://www.worldvaluessurvey.org/WVSDocumentationWV7.jsp
2. In the file list, click the data file in the format you prefer (Stata or CSV), then the codebook and the questionnaire.
3. If a small box asks who you are, paste: name `Abraham Haskins`; email `abrahamhaskins@gmail.com`; organisation Block A; country `United States`; purpose `Research`, or this block if it wants words:

```text
Non-commercial research: how values hang together across societies, compared with the European Social Survey's human values scale.
```

4. Tick the terms box if there is one, and download.
5. Same site, left menu: **Timeseries (1981-2022)**, for the trend file.
6. Save to `_inbox\wvs-wave7`.

The WVS says access is free, with no registration or payment. I couldn't open the box itself, so its fields above are from memory.

### Stop 8. UK Data Service: Understanding Society, the UK Time Use Survey and ELSA (20 minutes)

**Why.** Three surveys, one sign-in:

- **Understanding Society** (SN 6614) follows about 40,000 UK households every year since 2009: life satisfaction, loneliness, the GHQ, and life events. It's where needs that go unmet for years, and what follows a job loss, a death or a breakup, can be watched.
- **The UK Time Use Survey 2014-15** (SN 8128): more than 7,600 people kept diaries, and unlike the American survey you hold, they rated their enjoyment of every activity in the day, not three sampled ones.
- **ELSA** (SN 5050), the English Longitudinal Study of Ageing: loneliness, life satisfaction and the CASP-19 quality-of-life scale (control, autonomy, pleasure, self-realisation) across later life.

**Part 1, finish registering (3 minutes).**

1. Gmail: open "UK Data Service: Complete your registration" (23 November) and click its link.
2. Sign in with the username printed in that email (not your email address) and the password you chose.
3. Tick the boxes it asks for (you're not in the UK; you agree to the End User Licence), then click **Register**.

**Part 2, the data.** The screens after sign-in are from memory.

1. Go to https://datacatalogue.ukdataservice.ac.uk/studies/study/6614, click **Access data**, and sign in.
2. It asks you to add the study to a project. Create one with these:

Project title:
```text
Well-being, time use and life events across adulthood
```

Project description:
```text
Non-commercial, unfunded personal research by an independent researcher (Ph.D.). I will study how life satisfaction, loneliness and the enjoyment of everyday activities change with life events such as job loss, bereavement and partnership change, and with age, as part of a model of motivational needs. Data stay on local, password-protected storage; no redistribution; no upload to cloud storage or hosted AI services; aggregate results only; no attempt to identify anyone.
```

Type of use: personal research, non-commercial.

3. Accept any special conditions shown, then download the Stata or tab-delimited zip. Save to `_inbox\understanding-society`.
4. Add the other two studies to the same project and download them the same way: https://datacatalogue.ukdataservice.ac.uk/studies/study/8128 into `_inbox\uk-time-use-2014`, and https://datacatalogue.ukdataservice.ac.uk/studies/study/5050 into `_inbox\elsa`.

If a page says a study is for UK users only, or asks for an institution, stop and tell me.

### Optional stops, when you have time

**Stop 9. DREAMER (3 minutes).** 23 people, EEG and heart recordings during film clips, each rating valence, arousal and dominance afterwards. It overlaps FACED, so take it once FACED's EEG has proved useful. Go to https://zenodo.org/records/546113, sign in to Zenodo (your preprint account), and click **Request access**. The page wants your name, email, institution, position and reason: name and email as usual; institution Block A; position `Independent researcher (Ph.D.)`; reason:

```text
Non-commercial research on whether people's own ratings of feelings to shared film clips line up with EEG and heart measures across people, compared with other open sets. Data stay on local, password-protected storage; aggregate results only; no redistribution.
```

Save to `_inbox\dreamer` when it arrives.

**Stop 10. ArtEmis (2 minutes).** 454,684 times, someone picked the feeling an artwork gave them and wrote why. It's art, the project's own subject, with a first-person feeling and its reason. Form: https://forms.gle/7eqiRgb764uTuexd7. First name, last name, affiliation Block A, email, tick the terms, submit; the download links come by email after approval. The terms: non-commercial research and education only; you're responsible for your use, including the copyright of the WikiArt images; California law.

**Stop 11. HRS and PSID (20 minutes, a later evening).** The Health and Retirement Study surveys older Americans every two years, and its leave-behind questionnaire has loneliness, purpose in life, optimism, the Big Five and positive and negative affect. The PSID's Disability and Use of Time diaries (2009 and 2013) rate how three of each day's activities felt, and its Wellbeing and Daily Life supplement adds more. Both are free with registration and conditions of use (don't identify anyone; don't pass files on). HRS: https://hrsdata.isr.umich.edu/ then Register. PSID: https://simba.isr.umich.edu/default.aspx then Register, then the packaged data page. Both sites refused my workspace, so I haven't seen their screens: use blocks A to E, and tell me where you get stuck.

**Stop 12. ICPSR, carried over.** Add Health, public use (ICPSR 21600; adolescence into adulthood) and DonorsChoose (ICPSR 37898; 11 million donations). Your usual ICPSR sign-in and click-through. Save to `_inbox\add-health` and `_inbox\donorschoose`.

**Stop 13. K-EmoPhone, only if you have an email address that isn't Gmail.** 77 students for a week, with phone and wearable sensing and up to 16 prompts a day for emotion, stress and attention: dense enough to watch stress rise and fall. It's 590 GB, which used to rule it out. Its Zenodo page (https://zenodo.org/records/7606611) says requests from personal addresses such as Gmail are refused, and that a verifiable academic or company address is needed; an address at your own domain might pass. If you have one: **Request access**, with name, that address, and Block C with Block D as the justification. A user agreement follows by email.

## 3. What the new data buys the theory

| What the theory left open | The set | Who |
|---|---|---|
| Identifying people from their own talk: the engine's core | Seamless Interaction: about 4,000 hours of consented two-person conversation, BFI-2 Big Five for 2,260 speakers, prompts coded for agency and communion, friends beside strangers, and moments where people labelled their own state beside trained observers' readings. PhoneStudy: behaviour beside the Big Five. PRISM: people's own words beside their stated values | agent |
| Whether bodily sensation maps are the same everywhere: the closer look owed on MW48-42 | Volynets and others: 3,954 people in 101 countries, 13 emotions. Nummenmaa and others 2018: 100 feelings with bodily, similarity and brain maps | agent |
| Whether two feeling words' brain patterns are alike in proportion to how alike their channel mixes are (23 November; MW48-41) | Emo-FilM and Horikawa now; term maps from NeuroStore and NeuroQuery as a cheap first pass; NeuroVault's archive for every published emotion and social contrast. Koide-Majima is closed (section 4) | agent |
| Whether the engine's reading of a story tracks listeners' brains | Narratives (345 listeners), Le Petit Prince (112, three languages), LeBel and others (hours per listener), the Podcast ECoG set (millisecond timing) | agent |
| The channel table's neuromodulator column | PET maps of 19 receptors and transporters (Hansen; neuromaps); gene expression where no PET tracer exists, such as the oxytocin receptor (Allen atlas) | agent |
| Triggers as slopes, in behaviour at scale | Lichess: two years of rating paths, losing streaks and clock pressure for millions of players | agent |
| Need 18: one person reading another's feeling | daily life: 262 couples' own and guessed feelings (Sened and others). Lab, moment by moment: SEND. Held: K-EmoCon's partner and observer annotations. Seamless's self against observer moments | agent; you (stop 3); check 5c |
| Need 25: laughter in conversation, with mood before and after | CANDOR's own survey, if check 5a finds the items | check |
| Need 26: laughter and stress several times a day | the Basel diary | you (stop 4) |
| Needs and set points at population scale: meaning, belonging, competence, respect | Global Flourishing Study (about 200,000 people in 22 countries and one territory); HCP's NIH Toolbox; GSS; WVS; Understanding Society; ELSA | agent; you |
| How a day feels, activity by activity | the UK Time Use Survey 2014-15 (enjoyment of every activity); PSID's time diaries | you |
| Big Five and HEXACO as the largest identities | Open-Source Psychometrics (the IPIP-FFM file has about a million people; HEXACO); SAPA; the NEO-FFI in LEMON and HCP | agent; you |
| Feeling, body and brain in the same people | FACED; DREAMER; Daly's music EEG; LEMON (traits with resting EEG and heart); BIRAFFE2 (games with body signals and traits); HCP (traits with brain networks) | mixed |
| Words that carry the body | Lancaster norms (interoception, word by word); CHEER sentences | agent |
| CARE in talk | EmpatheticDialogues: the speaker describes a time she felt a given feeling (one of 32), then a listener answers | agent |
| PLAY | Spolin (improv "yes, and"); EmoGator amusement bursts; rat calls | agent |
| RAGE's onset | Conversations Gone Awry: civil Wikipedia talks that turn to personal attack, beside ones that don't | agent |
| Respect and status | Stanford Politeness; Intelligence Squared (audience votes before and after a debate); tennis press conferences just after a win or a loss | agent |
| How well people read others: the engine's human baseline | HCP's emotion-recognition test; SEND's observers; Sened's couples; Seamless's observers | you; agent |
| Art, the project's own subject | ArtEmis | you (optional) |

## 4. Closed, or not to use: additions in this edition

- **Koide-Majima and others 2020** (80 feelings, brain responses to movie clips). No open release found, and the preprint carries no data statement, so it would take an email to the Nishimoto lab. Emo-FilM and Horikawa carry the same question. Say if you want the email drafted.
- **The Pandemic Journaling Project** (about 27,000 weekly journal entries from 1,800 people). It needs approval from your university's ethics board, and until about 2029 the founders' permission too; it becomes a fully open archive in 2049.
- **Cam-CAN** (700 adults across the lifespan, with an emotion-regulation task using film clips). It refuses applications without a valid academic affiliation.
- **Seamless video, and its movement and face features.** Faces are biometric, and the audio and transcripts carry what the engine reads.
- **BABYCRY-UJM-AXA** (75 GiB of newborn cries): too large for what it would test.
- **BIRAFFE2's face images.** Restricted, and faces are biometric. Not requested.
- **Reddit dumps.** Reddit's terms, and the consent question that closed the Reddit part of EPITOME.
- **Still closed from before:** DEAP (a permanent academic post), AMIGOS (a signed agreement which, as I remember it, wants a permanent staff member's signature), RECOLA, Databrary, MSP-Podcast, ASCERTAIN, Emognition, and the no-consent list in item 6 of the block. **SEND has moved out** of this list and into stop 3, and K-EmoPhone into stop 13.

## 5. What could make this go wrong

All of these are real objections, not stress tests.

1. **The intake drowns.** Forty-odd sources, several of them in terabytes, reach the Sounding Line owner as handoffs, and each needs a card and a qualified reader before any test uses it. Guard: Wave A puts the theory's open questions first (body maps, needs 18 and 26), every card says which need it serves, and Wave C waits until A and B are filed.
2. **Bulk breeds false discoveries.** A census of 1,962 brain datasets and 18,522 map collections will turn up correlations by the thousand. It's for finding tests. Each test still gets its prediction registered before anyone looks, as the predictions register requires.
3. **Silence read as permission.** "None stated" stays tests-only, and the licence audit flags it. Several sources above state no licence at all, Open-Source Psychometrics and three of the couples sets among them.
4. **Brain maps that mislead** (from neuroimaging methods). A term map records where studies that used a word reported activity, so it carries those studies' tasks and reporting habits, not where a feeling lives. Panksepp's channels sit mostly below the cortex, where PET maps, meta-analytic maps and parcellations are coarsest, and Hansen's own analyses kept to the cortex. And neighbouring brain regions resemble each other, which inflates any map-to-map correlation; a comparison needs spatially aware nulls (spin or variogram tests, which neuromaps provides). A word-by-word receptor fingerprint is a cheap screen, not a test of the channel table.
5. **Raw images are not quick checks.** The story and film sets need preprocessing before any test, and the agent doesn't process. They earn their space only if the implementation thread specs that work; until then, their transcripts and annotations carry the quick checks.
6. **Voice at scale.** CANDOR and Seamless together hold the voices of thousands of people. Holding them is allowed; identifying anyone is not, and that rules out speaker embeddings that work as voiceprints, not only named identification.
7. **Body maps are reports.** People colour where they say a feeling is. Shared idiom could produce shared maps as easily as shared physiology, and languages share many body metaphors, so universality across 101 countries narrows this without closing it. That bears directly on the line between inherited channels and learned schemas.
8. **Portrayed is not felt.** EmoGator's bursts are productions to a named prompt, and Seamless's improvised third was played with at least one professional actor in each pair. Treat both as portrayals, not answer keys for feeling.
9. **Surveys can't see slopes.** GSS, WVS and the Global Flourishing Study measure people once or a year apart, so they serve set points and identities, never triggers.
10. **Online samples are self-selected.** Open-Source Psychometrics and SAPA skew young, online and English-speaking: fine for the structure of traits, weak for claims about populations.

## 6. Carried forward and still open

From earlier editions, still waiting on someone: EMOTE (which of its sets carry a trait score; ask too whether Sels and others' couples sampling study, with each partner's perceived partner feelings, is in the archive), Münster's recordings, Kreiss and Schnell, Vent, the TILES agreement, openESM 0075's licence (check 5f), the speed-dating table's rights (check 5g), the clinical diary key (no news here), and K-EmoCon's media.

Not the agent's job, and worth a spec if you want it: the heavy audio will be far more useful with features computed once (word timings, laughter, prosody), and the story sets need preprocessing. That's work for the implementation thread and your local machine, not for a collector.

## 7. What nobody checked

- Every licence the agent will read. The rows above say what I read today and from where; the agent reads each page again before any byte.
- Three Zenodo records were never opened, because Zenodo began refusing this workspace: 15029872 (the rat calls), 5003214 (the baby calls) and BIRAFFE2's file list. Their titles, sizes and licence fields came from Zenodo's search results before the block.
- Seamless's audio total is estimated from 24 sampled files (44 MB on average across 129,370 ids); the real figure may differ by a terabyte either way. Whether all 4,000 hours of transcripts exist for every file is unchecked (the code calls them optional).
- NeuroVault's total size; I counted collections and images but didn't sum file sizes.
- HCP's bucket layout beyond the two folders HCP staff name; that's why stop 5 lists before it copies.
- The Synapse token path and the `py -m synapseclient` route are from memory of the tool's documentation.
- The sizes of PMData, StudentLife, EmoGator, CANlab, CHEER, the ConvoKit corpora, the Glasgow and Warriner supplements, and each Lichess month.
- studyforrest's licence (its OpenNeuro field is empty).
- Whether SEND, DREAMER, ArtEmis or K-EmoPhone will approve an independent researcher.
- The WVS download box's fields, the UK Data Service's screens after sign-in, and the HRS and PSID screens: all from memory or second-hand.
- BALSA's registration fields.
- The Hilton-Moser licence, which the Zenodo record doesn't state (check 5d).
- Whether CANDOR's survey has a mood item before the conversation (check 5a).
- That the IPIP-FFM file carries approximate coordinates is from memory of its codebook.
- DREAMER's size: its Zenodo page shows a figure that can't be the dataset's.
- Whether Mendeley's 2026 Horikawa deposit adds anything to the figshare one.
