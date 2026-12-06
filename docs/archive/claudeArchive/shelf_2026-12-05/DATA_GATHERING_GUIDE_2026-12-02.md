# Data gathering guide (ninth edition, 2 December 2026, afternoon)

Do the steps in order. Each one stands alone. Save every download into the agent's inbox, one folder per source. The record of where things stand is at the bottom.

Whenever a step says "the inbox", open it with this:

```powershell
explorer "$env:SOUNDING_LINE_DATA_ROOT\_inbox"
```

**Done since this morning:** the agent block is pasted; the three emails are sent; Add Health is requested; the WVS application is in; FACED and the HCP per-person loop are downloading; eRisk has answered with download links.

---

## Step 1. Save the eRisk data (10 minutes)

Ezra Aragón replied at 11:47 with three Dropbox links: 2020 training data, 2020 test data, and 2021. These are the posting histories with each user's own depression-inventory answers. The data is under a signed agreement, so it stays sealed. Don't open the posts, paste them anywhere, or upload them.

1. Make the folder. Paste this in PowerShell:

```powershell
New-Item -ItemType Directory -Force "$env:SOUNDING_LINE_DATA_ROOT\_inbox\erisk" | Out-Null
explorer "$env:SOUNDING_LINE_DATA_ROOT\_inbox\erisk"
```

2. In Gmail, open **"Re: eRisk 2019, 2020 and 2021 collections"** (from ARAGON SAENZPARDO MARIO EZRA).
3. Click the first link (`eRisk2020_T2_TRAINING_DATA.ZIP`). Dropbox opens in your browser.
4. Click **Download** at the top right. If Dropbox asks you to sign in, look for the small **Continue with download only** or **No thanks** link instead.
5. When it finishes, move the zip from your Downloads folder into the `erisk` folder you just opened.
6. Do the same for the other two links (`eRisk2020_T2.ZIP` and `eRisk2021_T3.ZIP`).
7. Back in Gmail, open **Drafts**. There's a short reply to Ezra waiting: it thanks him and asks for the 2019 set, which wasn't in his email. Send it.

---

## Step 2. UK Data Service: try the reset email that arrived (5 minutes)

A real reset email came in at 10:45, **"UK Data Service: Password Reset"**, after you'd hit the loop. It may get you out.

1. In Gmail, open **"UK Data Service: Password Reset"**.
2. Click the long link that starts `https://idp.data-archive.ac.uk/Shibboleth/resetPW`.
3. Choose a new password and save it in your password manager.
4. Go to https://ukdataservice.ac.uk and click **Log in**. Use the **username** from your first registration email (23 November), not your email address, and the new password.
5. **If it works:** open Gmail **Drafts** and delete the draft to the help desk ("Account registration stuck..."). Then go to step 6 of the morning's list: https://datacatalogue.ukdataservice.ac.uk/studies/study/6614, **Access data**, and the project blocks below.
6. **If it still fails:** open the help-desk draft in Gmail **Drafts** and send it. Then move on; nothing else is waiting on this.

Project title:
```text
Well-being, time use and life events across adulthood
```

Project description:
```text
Non-commercial, unfunded personal research by an independent researcher (Ph.D.). I will study how life satisfaction, loneliness and the enjoyment of everyday activities change with life events such as job loss, bereavement and partnership change, and with age, as part of a model of motivational needs. Data stay on local, password-protected storage; no redistribution; no upload to cloud storage or hosted AI services; aggregate results only; no attempt to identify anyone.
```

Type of use: personal research, non-commercial. Download studies 6614, 8128 and 5050 into `_inbox\understanding-society`, `_inbox\uk-time-use-2014` and `_inbox\elsa`.

---

## Step 3. Keep the HCP download alive (2 minutes now, a check tonight)

At person 30 of 1,113, the loop is going to take most of a day. Two things stop it: the computer sleeping, and the PowerShell window closing.

1. Stop the computer from sleeping while it runs. Paste this in a **different** PowerShell window (not the one downloading):

```powershell
powercfg /change standby-timeout-ac 0
```

2. Leave the downloading window open. Minimizing it is fine.
3. **If it stops partway** (a restart, a crash, an error), don't rerun the old loop: it would download everyone again from the start. Instead open a new window, do the five-line key block from this morning, then paste this version. It uses `sync`, which skips everything already saved:

```powershell
$root = "$env:SOUNDING_LINE_DATA_ROOT\_inbox"
$t = "$root\hcp-task-maps"
$subs = aws s3 ls s3://hcp-openaccess/HCP_1200/ | ForEach-Object { if ($_ -match 'PRE (\d{6})/') { $Matches[1] } }
$i = 0
foreach ($s in $subs) {
  $i++
  Write-Progress -Activity "HCP task maps (resume)" -Status "$s ($i of $($subs.Count))" -PercentComplete (100 * $i / $subs.Count)
  foreach ($task in "EMOTION", "SOCIAL", "GAMBLING") {
    aws s3 sync "s3://hcp-openaccess/HCP_1200/$s/MNINonLinear/Results/tfMRI_$task/" "$t\$s\tfMRI_$task" --exclude "*" --include "*level2*GrayordinatesStats*" --only-show-errors
  }
}
"done"
```

4. When it prints `done`, put sleep back to normal (30 minutes here; use whatever you had):

```powershell
powercfg /change standby-timeout-ac 30
```

---

## Step 4. Finish what's in flight (whenever each one is ready)

- **FACED:** when the downloads finish, check `_inbox\faced` holds all ten files from this morning's list, `Data.zip` included. If `Data.zip` stalled, use the token method from this morning's step 4.
- **World Values Survey:** watch Gmail for their reply. When the download link comes, save the data file, codebook, questionnaire and the time-series file to `_inbox\wvs-wave7`.
- **Add Health:** watch Gmail for ICPSR's approval, then download into `_inbox\add-health`.
- **NSHAP:** if you haven't done rounds 1 to 4 yet, they're at https://www.icpsr.umich.edu/web/NACDA/studies/20541, `.../34921`, `.../36873` and `.../39511`. For each: **Download**, a format, public-use datasets only, save to `_inbox\nshap-round1` to `nshap-round4`.

---

## Step 5. Paste this short block to the data agent (1 minute)

It tells the agent what's landing in the inbox and how to handle the sealed set.

```text
Curator additions, 2 December 2026, afternoon. New in the inbox or arriving over the next day; verify, card and register each:
- erisk: three zips (2020 Task 2 training and test, 2021 Task 3), obtained under signed user agreements. Class S under R48 and sealed for remote models. Structure only: file lists, counts of users and posts, the questionnaire file's layout, date fields. No post text in any report, receipt or card. The 2019 set has been requested.
- hcp-groupavg (netmats and PTN maps zips), hcp-csv (two session-summary zips), hcp-task-maps (per-person level-2 maps for EMOTION, SOCIAL, GAMBLING; still downloading, so wait until the curator says it's done before verifying). Card under the HCP open-access terms.
- faced, wvs-wave7, add-health, nshap-round1 to 4, and later understanding-society, uk-time-use-2014, elsa, as they land.
- stackexchange, if it lands: per-site 7z dumps. Community archivists report that dumps since 2025-06-30 carry planted watermark entries; note that on the card.
Report as usual: five lines per batch, then the paste line.
```

---

## Optional steps, explained

### Stack Exchange data dump (10 minutes per site)

**What it is.** Every question and answer on a Stack Exchange site, with the votes other users gave each post and each user's full history. The personal-advice sites hold first-person accounts that an audience scored, many per author.

**Why you couldn't find Settings.** The data dump lives on each **site's own** profile page, not on the stackexchange.com network page. You also have to be a member of that site first.

1. Go to https://interpersonal.stackexchange.com
2. Click **Log in** at the top right and sign in with your Stack Exchange account. Google works; if you have no account, click **Sign up** first.
3. If the top bar shows a **Join this community** button, click it. That creates your profile on this site.
4. Click your small profile picture at the top right. Your profile page for this site opens.
5. Near the top of the profile page, click the **Settings** tab.
6. In the menu on the left, find the **Access** heading and click **Data dump access** under it.
7. Read the terms, tick the box to accept, and click the download button. The file is a `.7z` archive for that one site.
8. Save it to `_inbox\stackexchange`.
9. Repeat steps 1 to 8 on each of these, joining each one: https://workplace.stackexchange.com, https://parenting.stackexchange.com, https://academia.stackexchange.com, https://money.stackexchange.com

### DREAMER (3 minutes, then wait for approval)

**What it is.** 23 people watched film clips while EEG and heart rate were recorded, and rated how each clip made them feel.

1. Go to https://zenodo.org/records/546113
2. Click **Log in** at the top right. Sign in with GitHub, ORCID, or a Zenodo account (sign up if needed).
3. Back on the record, click **Request access**.
4. Fill in: institution `Independent researcher (no institutional affiliation)`; position `Independent researcher (Ph.D.)`; reason:

```text
Non-commercial research on whether people's own ratings of feelings to shared film clips line up with EEG and heart measures across people, compared with other open sets. Data stay on local, password-protected storage; aggregate results only; no redistribution.
```

5. Submit. When the approval email comes, open the record again, download every file, and save to `_inbox\dreamer`.

### ArtEmis (2 minutes, then wait for approval)

**What it is.** 454,684 times, someone looked at an artwork, picked the feeling it gave them, and wrote a sentence about why.

1. Open https://forms.gle/7eqiRgb764uTuexd7
2. Fill in first name, last name, email `abrahamhaskins@gmail.com`, and affiliation `Independent researcher (no institutional affiliation)`.
3. Tick the terms box and submit.
4. When the email with links arrives, download the files to `_inbox\artemis`.

### HRS, the Health and Retirement Study (15 minutes)

**What it is.** About 20,000 older Americans every two years, with loneliness, purpose in life, optimism, the Big Five and recent feelings in its leave-behind questionnaire.

1. Go to https://hrsdata.isr.umich.edu/ and click **Register** (top right).
2. Fill in name, email and a password. For organisation use `Independent researcher (no institutional affiliation)`. For the research purpose, paste:

```text
Non-commercial research on how loneliness, purpose and well-being in later life relate to life events and social ties, as part of a model of motivational needs. Aggregate results only; no attempt to identify anyone.
```

3. Click the confirmation link in the email HRS sends.
4. Sign in, open **Data Products**, and download the **RAND HRS Longitudinal File** (the cleaned file covering every wave) in Stata format. If you want more, add the **Psychosocial and Lifestyle Questionnaire** files.
5. Save to `_inbox\hrs`.

### PSID, the Panel Study of Income Dynamics (15 minutes)

**What it is.** American families followed since 1968. Its time-diary supplements record what people did through a day and how each activity felt.

1. Go to https://simba.isr.umich.edu/default.aspx and click **New User? Register**.
2. Fill in the form. Organisation `Independent researcher (no institutional affiliation)`; purpose, paste the HRS block above.
3. Confirm by email, then sign in.
4. Open **Data**, then **Packaged Data**, and look for the supplements on time use and well-being. As far as I know they include **Disability and Use of Time** and **Well-Being and Daily Life**. Download each in Stata format.
5. Save to `_inbox\psid`.

### K-EmoPhone (only with an email address that isn't Gmail)

**What it is.** 77 students for a week, answering up to 16 mood prompts a day, with phone and watch sensing. Zenodo refuses personal addresses for this one. If you have an address at `abrahamhaskins.org`, request access at https://zenodo.org/records/7606611 the same way as DREAMER, with that address on your Zenodo account. Otherwise skip it.

---
---

# The record: where things stand (2 December 2026, 12:30 Pacific)

| Item | State |
|---|---|
| Agent block (2 December, morning) | pasted |
| eRisk | links received at 11:47 for 2020 (training and test) and 2021; 2019 asked for in a draft reply. Class S, sealed |
| WASSA | email sent; no reply yet |
| Meaning study | email reached Dezutter. Dewitte is on maternity leave until May 2027, per her auto-reply. No reply from Dezutter yet |
| Add Health | requested (independent-researcher answers); waiting on ICPSR |
| DonorsChoose | not found at ICPSR 37898; dropped |
| NSHAP | rounds 1 to 4 public-use; state not confirmed |
| FACED | downloading (Synapse account made, two-factor on) |
| World Values Survey | application submitted; waiting |
| UK Data Service | stuck registration; a reset email arrived at 10:45 (step 2); help-desk email drafted as a fallback |
| HCP | group averages, session summaries and behavioural table held or landed; per-person task maps downloading, at person 30 of 1,113 at about 12:10 |
| Stack Exchange | not yet; step explained above |
| Waiting on others, older | SEND, Basel, EMOTE, Münster, Kreiss and Schnell, Vent, TILES, K-EmoCon media: nothing new |

## What could go wrong

1. **The threads disagree about sex.** Results and alignment's standing line is no analysis by sex; Theory and Research's RIASEC, MFQ-2 and mate-preference tests are sex differences. Which rule governs a test is your call.
2. **HCP families.** The open export has no family ID, and the sample includes twins and siblings. Tests on it overstate their certainty unless reported with that limit.
3. **eRisk is small and heavy.** About 170 users, recruited where depression is discussed, with one questionnaire beside years of posts. It can test whether many posts per person rescue a reading; it can't speak for people in general.
4. **Stack Exchange watermarks.** Dumps since mid-2025 may contain planted fake entries, so card it and treat any oddity with suspicion.
5. **Space still isn't the limit.** What's admitted and turned into questions sets the pace.

## What nobody checked

- Whether Dropbox serves the eRisk files without a Dropbox sign-in.
- Whether the UK Data Service reset link works with your original username.
- The HRS and PSID menu names (from memory), and PSID's supplement names.
- How long the HCP loop will take; the estimate comes from 30 people in its first stretch.
