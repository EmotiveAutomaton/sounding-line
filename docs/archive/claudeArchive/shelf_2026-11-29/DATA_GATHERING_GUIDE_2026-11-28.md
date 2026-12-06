# Data gathering guide (seventh edition, 28 November 2026, evening)

Do the steps in order. Each one stands alone. Save every download into the agent's inbox, one folder per source. The record of where things stand is at the bottom, below the steps.

Open the inbox whenever a step says to:

```powershell
explorer "$env:SOUNDING_LINE_DATA_ROOT\_inbox"
```

---

## Step 1. Paste the new block to the data agent (2 minutes)

It moves the heavy downloads forward now, adds large text sources where other people scored each text, and allows two transfers at once. Open the data agent's session and paste the whole box.

```text
Curator additions, 28 November 2026, evening. Everything from this morning's block has landed; thank you. Keep every transfer that is running. This block goes heavier and wider.

1. Start the heavy wave now; don't wait for the census to finish.
   a. Seamless Interaction: beyond the transcripts and annotations, fetch all audio, all per-frame visual feature files (face and body), and video for the naturalistic (non-actor) interactions. Up to 14 TiB for Seamless in all. If the provider's own size estimate for that selection is larger, drop video first, then the actor interactions' features. The provider's README puts the whole release at about 27 TB. Card: which feature files exist per interaction, and how they key to participants.
   b. Emo-FilM imaging (OpenNeuro ds004892), now.
   c. Story and film fMRI on OpenNeuro: raise that cap from 3 TiB to 6 TiB. First the sets that have per-person questionnaires, comprehension scores or continuous ratings beside the scans.
   d. Lichess stays at its 1 TiB cap.

2. Large text sources where an audience scored each text, with many texts per author. Card each: terms, R48 class, texts per author (median, and how many authors have 5 or more), and what the score is.
   a. ConvoKit (Cornell): every corpus on https://convokit.cornell.edu/documentation/datasets.html that isn't held. Use the direct download links; fetching is enough, don't load them with ConvoKit. Card the speaker- and conversation-level outcomes: Supreme Court votes, Intelligence Squared audience votes before and after each debate, Change My View deltas, Reddit scores, Wikipedia derailment labels. Up to 2 TiB.
   b. Amazon Reviews 2023 (McAuley Lab, UCSD): the review files for every category (text, rating, helpful votes from other shoppers, user ID, time) and the item metadata without images. Source: https://amazon-reviews-2023.github.io/ and its datarepo.eng.ucsd.edu links. Up to 1 TiB.
   c. Scruples from AllenAI (https://github.com/allenai/scruples): the Anecdotes (about 32,000 first-person accounts of something the writer did or might do, each with the community's distribution of judgments of who was in the wrong) and the Dilemmas. Also Social Chemistry 101, Moral Stories, and the ETHICS dataset (Hendrycks et al.) from their official pages. These are audience valuations of described acts, the Respect question at scale.
   d. Census addition: other public sets where an audience scores each text (votes, ratings, judgments) and authors have several texts.

3. Throughput.
   - Two transfers may run at once when they come from different hosts and each is a large file. Keep one at a time for pulls of many small files.
   - While heavy transfers run, keep at least 2 TiB free (up from 100 GiB).
   - Everything else in the standing rules is unchanged.

4. Coming into the inbox from me: hcp-groupavg (two more zips), hcp-csv, hcp-task-maps (per-person EMOTION, SOCIAL and GAMBLING level-2 maps for about 1,100 people) and hcp-ya-behavioral. Verify, card and register. Card the HCP Open Access terms, and assign the R48 class from them.

5. Requests I've sent (add them to the waiting list): eRisk 2019 to 2021 (signed agreements to the collection's contact), the WASSA 2024 data (to its organizers, because CodaLab's verification email never came), and the Dezutter and Dewitte meaning study. You contact no one.

6. Report as usual: five lines per batch, then the paste line.
```

---

## Step 2. Send the three emails waiting in your Gmail drafts (5 minutes)

All three are written and addressed. Read each, then send it, or delete it if you've changed your mind.

1. Open Gmail and click **Drafts** on the left.
2. **"eRisk 2019, 2020 and 2021 collections: signed user agreements"** (to Ezra Aragón). The three signed forms couldn't be attached from my side, so they're on your Desktop in a folder called **eRisk agreements**. Drag the three PDFs into the open draft, check they show at the bottom, and click **Send**. Each form has your address, phone, the date and your signature.
3. **"WASSA 2024 empathy shared task data: CodaLab verification email never arrives"** (to the organizers' address). Click **Send**. If CodaLab's email does turn up later, use it instead: sign in, **Participate** tab, **Get Data**, save everything to `_inbox\wassa-2024`.
4. **"Data request: sources of meaning in late life"** (to Dezutter, copying Dewitte). Send it, or delete it if you'd rather not ask. Expect a "no" more often than a "yes": the participants include older people in residential care.

---

## Step 3. HCP: the behavioural table (10 minutes)

The brain files mean little without each person's scores: personality (NEO-FFI), the NIH Toolbox emotion battery (including meaning and purpose, self-efficacy and loneliness) and emotion recognition. "All Columns" needs restricted access, so you pick the open columns.

1. Open https://balsa.wustl.edu/project?project=HCP_YA and sign in if asked.
2. Find the **Selected Subjects** table.
3. Click **Column Selector**.
4. Tick every column group that isn't marked restricted. The ones that matter most: **Emotion**, **Personality**, **Cognition**. Add **Alertness**, **Motor** and **Sensory** if they're there, and age range and gender under demographics.
5. Close the selector, click **Export CSV**, and choose **Selected Columns**.
6. Open PowerShell and paste this to move the file into the inbox:

```powershell
$d = New-Item -ItemType Directory -Force "$env:SOUNDING_LINE_DATA_ROOT\_inbox\hcp-ya-behavioral"
Get-ChildItem "$env:USERPROFILE\Downloads\*.csv" | Sort-Object LastWriteTime | Select-Object -Last 1 | Move-Item -Destination $d
```

If the selector shows hundreds of single columns with no groups, stop and send me a screenshot.

---

## Step 4. HCP: per-person brain files (5 minutes to start, then hours unattended)

Your listing came through (I read it from your Desktop). This copies the per-person connectivity matrices (11.7 GiB) and the per-person network maps (67 GiB). It then loops through every person and takes the level-2 maps for three tasks: EMOTION (faces against shapes), SOCIAL (minds against random motion) and GAMBLING (reward against loss). Expect tens of GB for the task maps and a few hours of running. Leave the window open.

1. Open a **new** PowerShell window and paste these five lines. It asks for your HCP key ID, then the secret, which shows as dots:

```powershell
$env:AWS_ACCESS_KEY_ID = Read-Host "HCP access key ID"
$sec = Read-Host "HCP secret access key" -AsSecureString
$env:AWS_SECRET_ACCESS_KEY = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec))
$env:AWS_DEFAULT_REGION = "us-east-1"
Clear-Host
```

2. Paste the group files and the CSV folder:

```powershell
$root = "$env:SOUNDING_LINE_DATA_ROOT\_inbox"
$g = New-Item -ItemType Directory -Force "$root\hcp-groupavg"
aws s3 cp s3://hcp-openaccess/HCP_Resources/GroupAvg/HCP1200_Parcellation_Timeseries_Netmats.zip "$g\HCP1200_Parcellation_Timeseries_Netmats.zip"
aws s3 cp s3://hcp-openaccess/HCP_Resources/GroupAvg/HCP_S1200_PTNmaps_d15_25_50_100.zip "$g\HCP_S1200_PTNmaps_d15_25_50_100.zip"
$c = New-Item -ItemType Directory -Force "$root\hcp-csv"
aws s3 cp s3://hcp-openaccess/HCP_Resources/CSV/ "$c" --recursive
```

3. Paste the per-person loop. The first line prints how many people it found (about 1,100 is right):

```powershell
$t = New-Item -ItemType Directory -Force "$root\hcp-task-maps"
$subs = aws s3 ls s3://hcp-openaccess/HCP_1200/ | ForEach-Object { if ($_ -match 'PRE (\d{6})/') { $Matches[1] } }
"$($subs.Count) people found"
$i = 0
foreach ($s in $subs) {
  $i++
  Write-Progress -Activity "HCP task maps" -Status "$s ($i of $($subs.Count))" -PercentComplete (100 * $i / $subs.Count)
  foreach ($task in "EMOTION", "SOCIAL", "GAMBLING") {
    aws s3 cp "s3://hcp-openaccess/HCP_1200/$s/MNINonLinear/Results/tfMRI_$task/" "$t\$s\tfMRI_$task" --recursive --exclude "*" --include "*level2*GrayordinatesStats*" --only-show-errors
  }
}
"done"
```

4. After five minutes, open `_inbox\hcp-task-maps`. If the first person's folders hold files ending in `.dtseries.nii`, it's working: leave it. If they're empty, press **Ctrl+C** and tell me. The file pattern is from HCP's documented layout, not from a listing, so I can't promise it matches.

Nothing to attach afterwards. The agent picks it all up from the inbox.

---

## Step 5. FACED on Synapse: EEG while 123 people felt nine kinds of feeling (10 minutes, then the downloads)

Each person watched 28 clips chosen for amusement, inspiration, joy, tenderness, anger, fear, disgust, sadness or neutral, with 32-channel EEG running, and rated what they felt after each one.

1. Go to https://www.synapse.org/ and register for a free account. Google sign-in works.
2. Open https://www.synapse.org/Synapse:syn50614194 and click the **Files** tab.
3. Download, in this order: `Readme.md`, `Dataset_description.md`, `DataStructureOfBehaviouralData.xlsx`, `Recording_info.csv`, `Stimuli_info.xlsx`, `Task_event.xlsx`, `Electrode_Location.xlsx`, `EEG_Features.zip`, `Processed_data.zip`, then `Data.zip` (the raw recordings). Leave `Code.zip`.
4. Save everything to `_inbox\faced`.

If the browser stalls on `Data.zip`:

1. In Synapse, open your profile menu, then **Account Settings**, then **Personal Access Tokens**. Create one with **view** and **download** ticked, and copy it.
2. In PowerShell, paste this. The token shows as dots:

```powershell
py -m pip install --user --upgrade synapseclient
$tok = Read-Host "Synapse token" -AsSecureString
$env:SYNAPSE_AUTH_TOKEN = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($tok))
Clear-Host
cd "$env:SOUNDING_LINE_DATA_ROOT\_inbox\faced"
py -m synapseclient get syn50614821
```

If a page asks you to validate your profile or pass a certification quiz, stop and tell me.

---

## Step 6. World Values Survey, wave 7 (5 minutes)

97,220 people in 66 countries, 2017 to 2022: values, trust, happiness, life satisfaction, religion and work.

1. Go to https://www.worldvaluessurvey.org/WVSDocumentationWV7.jsp
2. In the file list, click the data file (Stata or CSV), then the codebook and the questionnaire.
3. If a box asks who you are: name `Abraham Haskins`, email `abrahamhaskins@gmail.com`, organisation `Independent researcher (no institutional affiliation)`, country `United States`, purpose `Research`. If it wants a sentence:

```text
Non-commercial research: how values hang together across societies, compared with the European Social Survey's human values scale.
```

4. Tick the terms box if there is one, and download.
5. Same site, left menu: **Timeseries (1981-2022)**, for the trend file.
6. Save to `_inbox\wvs-wave7`.

---

## Step 7. UK Data Service: Understanding Society, UK Time Use 2014-15, ELSA (20 minutes)

About 40,000 UK households followed yearly with life satisfaction, loneliness and life events; a day's diary with enjoyment rated for every activity; and later life with control, autonomy and self-realisation (CASP-19).

**Finish registering (3 minutes).**

1. In Gmail, open "UK Data Service: Complete your registration" (23 November) and click its link.
2. Sign in with the username printed in that email (not your email address) and the password you chose.
3. Tick the boxes it asks for (you're not in the UK; you agree to the End User Licence), then click **Register**.

**Get the data.**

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

---

## Step 8 (optional). Stack Exchange data dump (10 minutes)

Every post on the Stack Exchange sites, with votes from other users on each one and each user's whole history. The personal-advice sites (Interpersonal Skills, The Workplace, Parenting, Academia) are first-person accounts scored by an audience, many per author. Stack Exchange now hands the dump out only to signed-in users who accept its terms (no AI training, no passing it on), so this is yours, not the agent's.

1. Sign in at https://stackexchange.com (create a free account if you don't have one).
2. Open your profile on any site, then **Settings**, then **Data dump access** (the name may differ slightly).
3. Read and accept the terms.
4. If it offers one file for everything, take it. If it offers sites one by one, take Interpersonal Skills, The Workplace, Parenting, Academia, and Personal Finance & Money.
5. Save to `_inbox\stackexchange`.

The page names come from Stack Exchange's announcement, not from seeing the page. Tell me if they differ.

---

## More optional steps, when you have time

**DREAMER (3 minutes).** 23 people, EEG and heart during film clips, each rating valence, arousal and dominance. Go to https://zenodo.org/records/546113, sign in to Zenodo, and click **Request access**. Institution `Independent researcher (no institutional affiliation)`; position `Independent researcher (Ph.D.)`; reason:

```text
Non-commercial research on whether people's own ratings of feelings to shared film clips line up with EEG and heart measures across people, compared with other open sets. Data stay on local, password-protected storage; aggregate results only; no redistribution.
```

Save to `_inbox\dreamer` when it arrives.

**ArtEmis (2 minutes).** 454,684 times, someone picked the feeling an artwork gave them and wrote why. Form: https://forms.gle/7eqiRgb764uTuexd7. First name, last name, affiliation `Independent researcher (no institutional affiliation)`, email, tick the terms, submit. Links come by email after approval.

**HRS and PSID (20 minutes).** Older Americans' loneliness, purpose, optimism, Big Five and affect; time diaries with how each activity felt. HRS: https://hrsdata.isr.umich.edu/ then **Register**. PSID: https://simba.isr.umich.edu/default.aspx then **Register**. Both refused my workspace, so tell me where you get stuck.

**ICPSR.** Add Health, public use (ICPSR 21600) and DonorsChoose (ICPSR 37898), with your usual ICPSR sign-in. Save to `_inbox\add-health` and `_inbox\donorschoose`.

**K-EmoPhone, only with an email address that isn't Gmail.** https://zenodo.org/records/7606611 refuses personal addresses.

---
---

# The record: where things stand (28 November, 18:30 Pacific)

## What landed today

The agent ran this morning's block in full.

| Source | What it gives |
|---|---|
| Need-support writing (osf.io/uxneu, CC0) | Studies 1 and 2: participants' own writing about a recalled episode beside autonomy, competence and relatedness scores for that episode. Use pooled or per-study files, not both |
| Need diary (osf.io/bwr2a, CC BY 4.0) | five strivings in each person's words beside need strength; seven days of need satisfaction; `ID` links them all |
| Neubauer need diary (osf.io/ewhvs, CC BY 4.0) | daily need satisfaction and dissatisfaction with daily affect; no text |
| CoSoWELL release 2 (CC BY-NC-SA 4.0) | life narratives (four prompts) joinable to loneliness, contact and social-network fields |
| Real World Worry Waves (osf.io/9b85r, CC BY 4.0) | 1,152 people wrote a long and a short text in all three yearly waves, each beside worry and emotion ratings |
| Sznycer pride and shame tables | four supplements and a checked 989-row CSV; pride 2017 gives 400 rows, 25 items in each of 16 countries |
| RAVDESS | acted speech and song from 24 actors with published validation ratings |
| Held-set count of texts per person | filed; of 63 openESM members, one (0076) has open text fields |
| PANDORA's three checks | the delivery's documents leave key uniqueness, the CSV time format and missing-value tokens unspecified (10,295 profile rows against the paper's 10,288 users) |

## Your side

| Item | State |
|---|---|
| HCP | group averages (1.8 GiB) in the inbox; your listing read; behavioural table and per-person files are steps 3 and 4 |
| eRisk | forms filled and signed; draft ready; the PDFs sit on your Desktop to attach (step 2) |
| WASSA | CodaLab's verification never arrived (nothing from CodaLab in your Gmail in two days); draft to the organizers ready (step 2) |
| Meaning study (Dezutter, Dewitte) | draft ready (step 2) |
| UK Data Service | registration link from 23 November still to click (step 7) |
| Waiting on others | SEND (form receipt only), Basel (sent 27 November), EMOTE (two requests), Münster, Kreiss and Schnell, Vent, the TILES agreement, K-EmoCon media: nothing new as of this evening |

## The five needs from results and alignment (28 November)

| # | Need | Now |
|---|---|---|
| 1 | Need scores beside text | met twice: need-support writing (episode-level) and the need diary's strivings (person-level) |
| 2 | Many texts per person, any score | Worry Waves (three waves); eRisk once approved; the heavy and wide wave in step 1 (Seamless, ConvoKit, Amazon reviews) |
| 3 | PANDORA's three checks | the provider is silent on all three; in-seal checks are the implementation thread's (note filed today) |
| 4 | Meaning score beside text | nothing held; Kreiss and Schnell unanswered; the Dezutter email is in your drafts |
| 5 | Pride item tables | held as a CSV; a skill rating per item still has to be made before the regression |

## What could go wrong

All real objections.

1. **Space isn't the limit; admission is.** The free disk has gone unused because the high-value sets (text beside scores) are megabytes, and the agent runs one transfer at a time with checks on every file. Step 1 fills the disk with the heavy sets, but the last two rounds were limited by admitted data and questions, not storage. More terabytes don't raise the rate at which anything gets read.
2. **Audience votes aren't respect for a person.** Helpful votes rate a review's usefulness; Reddit and ConvoKit scores track timing and visibility as much as worth. They're the right shape for many texts per author with an outside score, and the wrong thing to read as a person's standing without a control for exposure.
3. **The trait null is partly a measurement ceiling.** An observed correlation is capped by both measures' reliability: $r_{obs} = r_{true}\sqrt{\rho_{tags}\,\rho_{trait}}$. Averaging $k$ events gives $\rho_k = k\rho_1/(1+(k-1)\rho_1)$. With an assumed one-event reliability of 0.10, three events let a true 0.20 show as about 0.089, right at the bar. That's why many texts per person is the second priority.
4. **"Need score" names two targets.** Episode ratings say how much one event met a need; the diary's baseline scales say how strongly a person wants something. Which one a need reading predicts should be registered first.
5. **The pride regression is thin.** The unit is 25 items, not 400 country-items; pride and valuation correlate about 0.82 in that paper; the items weren't chosen to vary skill independently. A null for skill is weak evidence.
6. **Signatures and keys.** Your signature image was used only for the three eRisk forms. My working copies are deleted, it isn't saved in the Project, memory or the NAS, and the signed PDFs are on your Desktop. The copy in this chat stays as long as the chat does.

## What nobody checked

- How Seamless's size splits across audio, features and video.
- The total size of ConvoKit's Reddit corpus; the exact terms text for Amazon Reviews 2023 and the AllenAI sets.
- The contents of HCP's CSV folder, and whether the level-2 file pattern in step 4 matches.
- Stack Exchange's current settings page.
- Whether Laura Dewitte is still at KU Leuven and holds a doctorate.
- How many BDI users each eRisk year holds.
