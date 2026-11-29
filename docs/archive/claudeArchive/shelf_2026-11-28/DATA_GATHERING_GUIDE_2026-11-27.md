# Data gathering guide (fifth edition, 27 November 2026)

*From the data collection thread, for you and the data agent. It carries forward the edition of 26 November, which still holds the full lists the agent is working through; this edition re-ranks the work by the note from results and alignment of 27 November (`claude/NOTE_TO_DATA_COLLECTION_2026-11-27.md`). Status comes from Sounding Line's tools catalog at commit `5e6135d` (27 November, 02:56), your Gmail, and what you told me this morning. I can't see the NAS.*

## The one yardstick

The note's finding: the engine's reading of a writer repeats across dates, and nineteen random heads on the same reader repeat as much. Repeating isn't the same as being right. So a text set is worth most when it carries **a score from outside the text, per writer or speaker**: a trait, a need, a state, or someone else's rating of them. That decides the order of everything below.

## Your next steps, in order

1. **Reset your HCP keys** (stop 5, part A). They were pasted into this chat in plain text, so treat them as spent. Two minutes.
2. **Paste the new block in section 2 to the data agent.** It moves the outside-score sets to the front and adds the codebook checks the note asks for.
3. **Finish stop 5** with the corrected clicks and commands.
4. **Stop 14, WASSA.** Essays and conversations whose writers reported their own Big Five, empathy and distress: the cleanest outside-score text set on the list.
5. Then stops 6, 7 and 8 as before (FACED, the World Values Survey, the UK Data Service).

## 0. Where things stand on 27 November

| Item | State | Your move |
|---|---|---|
| Stops 1 to 4 | done: the agent's lists are pasted, TalkBank's 2,232 approved media files passed and are registered, SEND is applied for, the Basel email is sent | wait for SEND and Basel |
| The agent's 26 November lists | Wave A is running. Held so far: CASE (4.55 GB) and the 101-country body maps (11.65 GB), both matching the providers' checksums. The Wave B census is queued ahead of Wave C | paste the re-ranking (section 2) |
| Wilming | hold released; Dryad refused the agent (HTTP 403); it retries after a cooldown | none |
| CANDOR Raw | complete (170 files). Its dictionary has valence and arousal before and after each conversation, so need 25 is held. Laughter tied to a speaker is still open | none |
| AMI close-talk audio | all 394 gaps filled: 682 channels across 171 meetings (need 28 met) | none |
| Hilton-Moser vocalizations | 404 matched speaker pairs (need 24 met) | none |
| Need 18 | K-EmoCon's annotations cover all 32 targets; openESM 0046 has reports of another person's feeling without that person's own report beside it | SEND and the Sened couples set add the pairing |
| Need 26 | none of the 63 held openESM members pairs laughter or play with stress | wait for Basel |
| HCP Young Adult | registered and terms agreed. "Export CSV, All Columns" needs restricted access, so the table takes the Column Selector. The group-average folder on Amazon is 1.2 TiB, not the small package I expected | stop 5 |
| UK Data Service | the "Complete your registration" email of 23 November, unless you've clicked it | stop 8 |
| EMOTE (two requests), Münster, Kreiss and Schnell, Vent, the TILES agreement, K-EmoCon media | no change | wait |
| Held from before | European Social Survey; MIDUS 1 diary (ICPSR 3725); DataverseNL couples diary; DreamBank | none |

## 1. The note's ten needs, and where each stands

| # | Need (from the note) | What already answers it | What's coming | Whose move |
|---|---|---|---|---|
| 1 | PANDORA's own readme: the names and scale of its five trait fields, and where its authors' score reports were found | PANDORA is held | the agent reads the readme (check 2a) | agent |
| 2 | Per-writer scores inside sets already held: the recalled-event stories, the reactions-to-news essays, CANDOR | all three are held | codebook checks 2b to 2d; the later reactions-to-news releases carry Big Five and empathy per writer | agent; you for WASSA (stop 14) |
| 3 | Text with a purpose or meaning-in-life score per writer | nothing yet | Kreiss and Schnell's meaningful-activities diary (requested 21 November); the census (block item 3); check 2g across held sets. A further candidate, Dewitte and Dezutter's sources of meaning in late life, has a closed OSF project: say the word and I'll find the address and draft the email | agent; waiting |
| 4 | Text with autonomy, competence and relatedness scores, or mastery or self-efficacy | nothing yet | the need-support writing set, osf.io/uxneu (CC0): about 2,100 people wrote about experiences beside their ratings of support for autonomy, competence and relatedness (block item 1d) | agent |
| 5 | Essays or posts with trait scores, clear terms | PANDORA | Seamless transcripts with BFI-2 for 2,260 speakers; Open-Source Psychometrics' free-text files; PRISM; WASSA | agent; you (stop 14) |
| 6 | A diary measuring play and current stress three times a day or more | none held | the Basel diary (asked); the census | waiting |
| 7 | Laugh times tied to speakers in CANDOR; person keys for the sixty unkeyed recordings | CANDOR is held | laugh times have to be computed from the audio, which is a spec for the implementation thread, not a download. The sixty recordings look like the Santa Barbara corpus you hold, and its participant table is public (block item 1f) | implementation thread; agent |
| 8 | MIDUS first wave: marital histories for people without a loss, and other role losses in the codebook | MIDUS is held | codebook check 2e, variable names only, under the MIDUS rules | agent |
| 9 | Adult-to-child and adult-to-adult speech (need 24); CANDOR's attention codes (CAD1) | need 24 met by Hilton-Moser | check 2f for the attention key; if the provider hasn't documented it, an email to the CANDOR team | agent; then you |
| 10 | Neural data | the 26 November lists | running: body maps held; brain and EEG sets in Waves A to C | agent |

The note's two cautions are now card rules (block item 4): every card says whether a one-word aggregate verdict may be published, and a set whose terms forbid sending it to a remote model stays sealed.

## 2. The new block for the data agent

Open the data agent's session and paste the whole box. It doesn't replace the 26 November lists; it re-ranks them and adds checks.

```text
Curator additions, 27 November 2026. Your 26 November lists keep running; this re-ranks them and adds checks. From now on, judge a set by the note from results and alignment of 27 November: text is worth most when it carries a score from outside the text, such as a trait, a need, a state or someone else's rating, per writer or speaker.

1. Move to the front of Wave A, in this order, ahead of everything not yet started:
   a. Seamless Interaction's four tables and every transcript, VAD file and annotation (the first two steps of Wave C item 1; a few GB). The audio keeps its place in Wave C.
   b. Open-Source Psychometrics: itemsgen and SENTANCES1 first (free text beside trait scores), then the rest of item 18.
   c. PRISM (item 30), then PhoneStudy (item 29).
   d. New: "Foundational tests of the need-support model", osf.io/uxneu (CC0 on OSF): about 2,100 people wrote about experiences they recalled, beside their ratings of support for autonomy, competence and relatedness. .sav and .dat files with .docx codebooks. Card: the text fields and the need scales by name.
   e. New: CoSoWELL release 2 (Kyröläinen, Paul and Kuperman 2025, Data in Brief, volume 61; follow the article's data link): written life stories by more than 2,000 adults aged 55 to 84, beside loneliness, social-network size and quality, how often they see people, and emotion regulation. Licence first.
   f. New: the Santa Barbara corpus's participant table, from https://linguistics.ucsb.edu/research/santa-barbara-corpus-spoken-american-english ("Metadata is available here") or its OpenSLR mirror, SLR155. Card how it keys speakers to the 60 SBCSAE recordings already held, and which fields it has.

2. Codebook checks. Structure only; answer each before fetching anything new for the same need.
   a. PANDORA (held): from the release's own readme, the names and scale of the five trait fields, and where the authors' score reports were found (which communities, which tests). Quote the readme's sentences in the card. Need 1.
   b. Hippocorpus (held): every per-writer field, including any openness or other self-description item. Need 2.
   c. Empathic Reactions (held): which release it is, and whether it carries per-writer Big Five, IRI or demographics. If not, say so; the later WASSA releases are mine to fetch. Need 2.
   d. CANDOR (held): every per-person trait or need scale in the survey, beyond the before-and-after mood items already found. Need 2.
   e. MIDUS (held; MIDUS rules unchanged): whether the first-wave folder carries marital histories for people with no loss, and which other role losses its codebook records (job loss, retirement). Variable names and codebook pages only. Need 8.
   f. CANDOR's perceived-attention item (CAD1): the numeric export key and skip codes, from every documentation file held. If none has it, say where the provider documents it. Need 9.
   g. Across every held set: any per-person score for purpose or meaning in life (the MLQ, a purpose subscale such as Ryff's, the NIH Toolbox meaning and purpose scale), and any for autonomy, competence, relatedness, mastery or self-efficacy, where the same people also left text or speech. Needs 3 and 4.

3. Add to the Wave B census, by need: text or speech beside a meaning-in-life score (need 3); beside need satisfaction, mastery or self-efficacy (need 4); essays or posts beside trait scores with clear terms (need 5); a diary with play and current stress three or more times a day (need 6). Fetch the openly licensed ones under 100 GiB; list the rest for me.

4. Two more lines on every card from now on: whether the terms allow publishing a one-word aggregate verdict; and whether the terms forbid sending the data to a remote model, in which case mark the set sealed.

5. Report as usual: five lines per batch, then the paste line.
```

## 3. Your stops

Stops 1 to 4 are done. Numbers carry over from the 26 November edition so the tracker still lines up. Save every download into the agent's inbox, one folder per source; the agent hashes it, files it, registers it and drafts the terms note for you to confirm.

```powershell
explorer "$env:SOUNDING_LINE_DATA_ROOT\_inbox"
```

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

### Stop 5. Human Connectome Project, Young Adult (corrected)

**Why.** 1,206 adults with the NIH Toolbox emotion battery (anger, fear, sadness; life satisfaction, meaning and purpose, positive affect; emotional support, friendship, loneliness, perceived hostility and rejection; perceived stress and self-efficacy), the NEO Five-Factor Inventory, and the Penn emotion-recognition test. That's a meaning-and-purpose score and a self-efficacy score (needs 3 and 4), the Big Five, and how well each person reads faces, all per person. The brain files let individual differences in that table be set against individual differences in the brain.

**Part A. Reset your keys (2 minutes).** The keys you pasted this morning are in this chat's text now, so treat them as spent.

1. Open https://balsa.wustl.edu/project?project=HCP_YA (sign in if asked).
2. Click **Get/Reset AWS S3 access** at the top right. The page shows a new key pair, and the old pair stops working.
3. Leave the page open for part C.

**Part B. The behavioural table (10 minutes).** "All Columns" is for approved restricted users; open-access users pick columns.

1. Same page, find the **Selected Subjects** table.
2. Click **Column Selector**.
3. Tick every column group that isn't marked restricted. If the groups follow HCP's data dictionary, the ones that matter most are **Emotion**, **Personality** and **Cognition**; add Alertness, Motor and Sensory if they're there, and age range and gender under demographics.
4. Close the selector, click **Export CSV**, and choose **Selected Columns**.
5. Move the file into the inbox:

```powershell
$d = New-Item -ItemType Directory -Force "$env:SOUNDING_LINE_DATA_ROOT\_inbox\hcp-ya-behavioral"
Get-ChildItem "$env:USERPROFILE\Downloads\*.csv" | Sort-Object LastWriteTime | Select-Object -Last 1 | Move-Item -Destination $d
```

If the selector shows hundreds of single columns with no groups, stop and send me a screenshot; I'll pick them for you.

**Part C. The brain files (10 minutes, then the copy).** This time the secret key doesn't show on screen, and the window clears itself before anything is listed, so whatever you copy afterwards is safe to paste.

1. Open a new PowerShell window and paste these five lines. It asks for the key ID, then the secret (typed as dots):

```powershell
$env:AWS_ACCESS_KEY_ID = Read-Host "HCP access key ID"
$sec = Read-Host "HCP secret access key" -AsSecureString
$env:AWS_SECRET_ACCESS_KEY = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec))
$env:AWS_DEFAULT_REGION = "us-east-1"
Clear-Host
```

2. Copy the group averages (1.8 GiB) and write the full listings to a file on your desktop:

```powershell
$d = New-Item -ItemType Directory -Force "$env:SOUNDING_LINE_DATA_ROOT\_inbox\hcp-groupavg"
aws s3 cp s3://hcp-openaccess/HCP_Resources/GroupAvg/HCP_S1200_GroupAvg_v1.zip "$d\HCP_S1200_GroupAvg_v1.zip"
$out = "$env:USERPROFILE\Desktop\hcp_lists.txt"
"== GroupAvg" | Out-File $out
aws s3 ls s3://hcp-openaccess/HCP_Resources/GroupAvg/ --human-readable | Out-File $out -Append
"== HCP_Resources" | Out-File $out -Append
aws s3 ls s3://hcp-openaccess/HCP_Resources/ | Out-File $out -Append
"== one person's results" | Out-File $out -Append
aws s3 ls s3://hcp-openaccess/HCP_1200/100307/MNINonLinear/Results/ | Out-File $out -Append
```

3. Attach `hcp_lists.txt` from your desktop here. It holds folder listings only, no keys.

**What your first listing showed.** The group-average folder holds 76 objects and 1.2 TiB. Most of that is group dense connectomes (about 31 GiB each, several versions of the same thing) and bundles of per-person network maps (55 to 103 GiB each). Your earlier command only showed the last 40 lines, so the package I meant, the per-person network matrices and node timeseries, may sit in the first 36. From the full list I'll name exactly what to copy: probably the network matrices and one set of per-person maps, not the connectome variants. The per-person task maps come from the third listing, which came back empty in your paste.

### Stop 14. WASSA: essays and conversations with the writers' own Big Five (10 minutes)

**Why.** People read news stories about someone harmed, wrote an essay about their reaction, then talked about it with another person or a chatbot. Afterwards each reported their own empathic concern and distress, their Big Five and their trait empathy (the Interpersonal Reactivity Index), and the conversation partner rated their empathy. Per-writer outside scores, on text, under research-only terms: the note's yardstick exactly, and partner ratings too (need 18).

1. Go to https://codalab.lisn.upsaclay.fr/competitions/18810 (the WASSA 2024 shared task, which extends the 2023 data).
2. Click **Sign Up** at the top right. Username of your choice, email `abrahamhaskins@gmail.com`, a password. Confirm the email CodaLab sends.
3. Back on the competition page, click the **Participate** tab. Read the terms (scientific or research use only; cite the dataset's papers), tick the box and click **Register**.
4. Once registered, the **Participate** tab shows **Get Data** (or **Files**). Download everything listed: training, development and, if offered, test data.
5. Save to `_inbox\wassa-2024`.

The competition closed in June 2024. If the Participate tab no longer offers the files, tell me, and I'll draft a note to the organizers.

### Stop 6. FACED, EEG to nine feelings (10 minutes, then the downloads)

**Why.** 123 people watched 28 clips chosen for nine feelings (amusement, inspiration, joy, tenderness, anger, fear, disgust, sadness and neutral) while 32-channel EEG ran, and rated what they felt after each clip. It's the largest open set of its kind, and it separates four positive feelings that most sets lump together. Synapse lets any signed-in user download it: when I queried the project today it had no access requirements, and registered users have download rights.

1. Go to https://www.synapse.org/ and register for a free account. Google sign-in works.
2. Open https://www.synapse.org/Synapse:syn50614194 and click the **Files** tab.
3. Download these, in this order: `Readme.md`, `Dataset_description.md`, `DataStructureOfBehaviouralData.xlsx`, `Recording_info.csv`, `Stimuli_info.xlsx`, `Task_event.xlsx`, `Electrode_Location.xlsx`, `EEG_Features.zip`, `Processed_data.zip`, and now `Data.zip` too (the raw recordings). Leave `Code.zip`.
4. Save everything to `_inbox\faced`.

If the browser stalls on `Data.zip`, use the command line instead. In Synapse, open your profile menu, then **Account Settings**, then **Personal Access Tokens**, and create one with view and download ticked. Then:

```powershell
py -m pip install --user --upgrade synapseclient
$t = Read-Host "Synapse token" -AsSecureString
$env:SYNAPSE_AUTH_TOKEN = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($t))
Clear-Host
cd "$env:SOUNDING_LINE_DATA_ROOT\_inbox\faced"
py -m synapseclient get syn50614821
```

`syn50614821` is `Data.zip`. The token types as dots and lives only in that window. If a page asks you to validate your profile or pass a certification quiz, stop and tell me; downloading shouldn't need either.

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

## 4. What the outside scores buy, in the yardstick's order

| Outside score | Sets | State |
|---|---|---|
| Big Five per writer or speaker | PANDORA (held; readme check); Seamless (BFI-2, 2,260 speakers, about 4,000 hours of talk); WASSA (essays and conversations); Open-Source Psychometrics free text; PhoneStudy (behaviour, no text) | agent; you (stop 14) |
| Meaning and purpose | HCP's NIH Toolbox scale (no text, but brains); Kreiss and Schnell (requested); Global Flourishing Study (no text); the census | mixed |
| Autonomy, competence, relatedness, self-efficacy | need-support writing (osf.io/uxneu); HCP's self-efficacy scale | agent; you |
| Loneliness and belonging | CoSoWELL's life stories; HCP's loneliness and friendship scales; Understanding Society; ELSA | agent; you |
| Someone else's rating of the person | SEND's observers; WASSA's partners; K-EmoCon's partners and observers (held); Sened's couples; Seamless's trained observers | mixed |
| A state right then | CANDOR's mood before and after (held); Seamless's own-moment annotations; FACED and the other EEG sets; the diaries | mixed |
| Stated values | PRISM; WVS; the European Social Survey (held) | agent; you |

The 26 November edition's longer map (neural, PLAY, RAGE, respect, art) still stands; this table only puts the outside scores first.

## 5. Closed, or not to use

Everything closed on 26 November stays closed: Koide-Majima (no open release), the Pandemic Journaling Project (a university ethics board), Cam-CAN (an academic affiliation), Seamless video and face features, BABYCRY-UJM-AXA, BIRAFFE2's face images, Reddit dumps, DEAP, AMIGOS, RECOLA, Databrary, MSP-Podcast, ASCERTAIN, Emognition, and the no-consent list. K-EmoPhone is stop 13, only with an address that isn't Gmail. New today:

- **HCP's restricted data.** "All Columns" in the table needs it, and it wants an institution's signature. The open columns are enough.
- **Most of HCP's group-average folder.** Several near-identical 31 GiB dense connectomes add little to one group-average package; I'll name what's worth taking once I see the full listing.

## 6. What could make this go wrong

All real objections, not stress tests.

1. **An outside score is only as good as its instrument.** PANDORA's traits are percentiles that its authors mapped from several different tests that users reported themselves, so its scale isn't one instrument's scale. Seamless and WASSA each used one instrument, which makes them better calibration targets even though PANDORA is bigger.
2. **Self-report isn't truth either.** A writer's Big Five score is their own reading of themselves. A reader that matches it has matched a self-description, not the person. The sets with someone else's rating beside the self-report (SEND, WASSA, K-EmoCon, Sened, Seamless) are what separate the two.
3. **The keys.** Anything that echoes a secret to the screen ends up in whatever gets pasted next. Part C now types the secret as dots and clears the window; the same habit belongs on every token from here on (Synapse, CodaLab).
4. **The 26 November cautions still hold**: the intake can drown, bulk breeds false discoveries, silence isn't permission, brain maps mislead, and raw images aren't quick checks.

## 7. What nobody checked

- The HCP table's Column Selector groups and the "Selected Columns" export: from HCP staff's forum answers, not from seeing the screen.
- What the first 36 lines of HCP's group-average listing hold, and why the subject listing came back empty.
- CodaLab's current Participate tab for the closed WASSA 2024 competition.
- CoSoWELL release 2's data link and licence (the agent reads them).
- Whether "the sixty unkeyed recordings" in the note means the Santa Barbara set. It's my reading; the counts match.
- Whether the need-support set's text fields hold the participants' own words or coded summaries (the agent's card will say).
- Everything listed as unchecked on 26 November that hasn't since been settled.
