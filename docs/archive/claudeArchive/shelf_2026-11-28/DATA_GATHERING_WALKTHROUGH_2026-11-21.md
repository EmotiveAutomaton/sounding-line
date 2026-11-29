# Data gathering walkthrough (21 November 2026, early morning)

*From the theory thread, for the curator. This is the "you" half of the data gathering guide of 19 and 20 November, rewritten as click-by-click steps with text to paste. The agent's half (its paste block) is unchanged and already sent. Everything you need tonight is in this file; nothing points back to an older guide.*

**How far to trust it.** I opened every page below tonight, in your built-in browser or through a fetch tool, between 01:40 and 03:00 Pacific. Forms that sit behind a login were not seen: the EMOTE request form, the ESS profile step, the DataverseNL request box, and TILES after signup. Where I couldn't see a field, the step says so and the block is written to fit whatever the box asks. ICPSR showed a bot check and I didn't push past it, so the ICPSR steps are from the earlier MIDUS download, not from tonight. Nothing was submitted, no account was made, and nothing was downloaded to your computer. I downloaded two public files from the Münster OSF project into my own workspace to pre-fill them for you. Where a live page disagrees with this file, the page wins.

## What changed since the 20 November guide

1. **The "Leuven archive" is EMOTE, and it's run from Melbourne.** Its contact address is at unimelb.edu.au; KU Leuven is a partner. The question the guide wanted you to ask ("which sets carry a trait score?") is answered: **33 of its datasets carry Neuroticism items**, and many of them have 7 to 10 prompts a day. Three fit leg N1 best (stop 2).
2. **Prior art for leg N1, loudly.** [Kalokerinos and others (2020, PNAS)](https://doi.org/10.1073/pnas.1919934117) used all three of those datasets. They found a medium-sized link between Neuroticism and negative emotional variability that *disappeared* once mean negative emotion was corrected for. A [reply by Wenzel and Kubiak](https://doi.org/10.1073/pnas.2017910117) argues it survives a different correction. A follow-up from the same group is titled "Neuroticism is best defined by mean levels of negative emotion, not emotional variability." So "first reaction or what's left afterwards" has to be tested with mean level controlled, or it reruns that paper and may find nothing but the mean. The request text in stop 2 is built that way.
3. **First hit for "a diary where a second person rates the same moment":** EMOTE's *Leuven couples study 2014*, where each partner rated their own emotions and their partner's ten times a day for a week. Optional second request in stop 2.
4. **Münster (Date me for Science) has a request form, and it has no box for audio.** It offers questionnaires, photo ratings and coded video ratings. The voice question goes in the comments. I've filled the form and the variable script for you. Each date is rated by both people, with meta-perception ("my partner finds me appealing"), which is a second partial fill for the missing item in point 3.
5. **DEAP is closed to you.** Its page: "only a person with a permanent position at an academic/research institute (the user) can apply", with an institutional email. **AMIGOS** returned "503 Service Unavailable" tonight; try later.
6. **Licences read tonight on OSF's own records:** the couples diary of Rauers and Riediger (osf.io/vzd5m) is **CC BY 4.0**, so the agent can go. Johnson's IPIP-NEO repository (osf.io/tbmh5) and the Münster project carry **no licence** on their records. **DreamBank** now states **CC BY-NC-SA 4.0**.
7. **The DataverseNL couples diary** (94 couples, arousal with feelings) holds three files, all restricted under GDPR. You request; the depositor decides; an agreement follows.

## Order

| # | Stop | Your time | What it gets the theory |
|---|---|---|---|
| 1 | ORCID iD (skip if you have one) | 5 min | the login EMOTE needs |
| 2 | EMOTE request | 20 min | leg N1: Neuroticism, reaction against recovery, at 7 to 10 prompts a day |
| 3 | European Social Survey | 5 min, then a large download | values across 39 countries and 11 rounds |
| 4 | Münster speed dating | 10 min: sign, attach, send | LUST and two lenses in first meetings; the voice question |
| 5 | DataverseNL couples arousal diary | 10 min | LUST beside other channels, both partners, same moments |
| 6 | TalkBank login | 5 min | CallFriend, CallHome, CHILDES laughing and crying |
| 7 | Check Vent and K-EmoCon on Zenodo | 2 min | requests from 15 November |
| 8 | Email: meaningful-activities diary | 3 min | Meaning against pleasure, per activity |
| 9 | Email: DreamBank | 3 min | feeling words with no audience |
| 10 | MIDUS 1 daily diary, twins | 5 min | inheritance of thresholds (lower priority since 20 November) |
| 11 | TILES-2018 | 5 min | Stress beside a record of work |
| 12 | Understanding Society | 10 min now, then a 3-day wait | need losses that last years |

## Part 0. Once, before you start

**0.1 Where files go.** Request-only or agreement data goes under `private/` on the NAS (EMOTE, Münster, DataverseNL, MIDUS, TILES, Understanding Society). Open data goes under `open/` (ESS, TalkBank). Keep the archive as downloaded; don't rename it. Put this note beside each download as `TERMS_NOTE.md`:

```text
Source:
Downloaded from (URL):
Date:
Obtained by: the curator, by hand
Terms shown at download (copied word for word):

What I did to get it: (nothing asked / clicked accept / sent a request form / emailed the authors)
Limits I noticed: (research only / no redistribution / no upload to AI services / other)
Files and sizes:
```

**0.2 Your blocks.** Each is true as written. Delete any word that isn't.

Block A, affiliation or institution:

```text
Independent researcher (no institutional affiliation)
```

Block B, about you:

```text
Abraham Haskins, Ph.D. (Human Factors and Industrial/Organizational Psychology, Wright State University, 2021). Independent researcher. This is a personal, unfunded research project with no institutional affiliation. Preprint of the project's first paper: https://doi.org/10.5281/zenodo.19407789
```

Block C, purpose in one line:

```text
Non-commercial research on how accurately a reader, human or model, can recover what people report about themselves (feelings, appraisals, values) from what they wrote, said or did.
```

Block D, data handling (any box about storage, security or conditions):

```text
Raw records stay on local, password-protected storage that only I can access. Analysis is done by scripts on my own machine. Raw records are not redistributed, not shown publicly, and not uploaded to cloud storage or to hosted AI services. I will not try to identify or contact anyone in the data. Results are reported only as aggregates. Use is non-commercial. I will delete the data whenever you ask.
```

Block E, research area:

```text
Emotion and social cognition; motivation; inferring feelings, needs and values from text, speech and behaviour; human factors.
```

## Stop 1. ORCID iD (skip if you have one)

1. Go to https://orcid.org/register
2. Type your first name, last name and `abrahamhaskins@gmail.com`. Choose a password. Leave visibility at the default. Tick the terms. Click **Register**.
3. Open the confirmation email ORCID sends and click its link.

## Stop 2. EMOTE (the Neuroticism test)

**Why.** Leg N1 needs several reports a day, events, and a Neuroticism score per person. These three sets have all of it:

| Set | Page | Prompts | People | What makes it fit |
|---|---|---|---|---|
| Exam results study (Belgium, 2017) | https://emotedatabase.com/datasets/2 | 10 a day, 2 days before and 7 after grades arrive | 101 | one shared bad-news moment with a known time; BFI Neuroticism; "to what extent can you cope with the emotions caused by your grades?" at each prompt |
| Emotional events in daily life (Belgium, 2016) | https://emotedatabase.com/datasets/27 | 7 a day for 14 days | 104 | at each prompt, whether a negative event happened, with control and coping ratings; BFI Neuroticism |
| Negative events diary (USA, 2015) | https://emotedatabase.com/datasets/12 | 1 a day for 7 days | 121 | sampled in six bands of Neuroticism on purpose; "to what extent is this situation likely to be ongoing?" |

**Do.**

1. Go to https://emotedatabase.com/accounts/login/?next=/transfers/request and click **REGISTER OR CONNECT YOUR ORCID ID**. Sign in to ORCID and click **Authorize**.
2. Open https://emotedatabase.com/datasets/2 . Click the **Variables** tab, then **Select all**, then **Add to cart**. (I checked: **Select all** takes every row, not only the 50 on screen.)
3. Do the same on https://emotedatabase.com/datasets/27 and https://emotedatabase.com/datasets/12 .
4. Click the cart icon in the black bar at the top (it shows a number). Tick every variable, then click **Request these variables**. The form opens; the attached variables show in green above the heading "privacy collection notice".
5. Fill the form with the blocks below. I couldn't see its fields, so match each block to the box that asks for it. There's a **Save** button if you need to stop.
6. Accept the Terms & Conditions and click **Submit**. EMOTE aims to answer by email within three weeks.

**Watch for.** EMOTE won't approve two applications on the same question, and the 2020 paper above is the obvious overlap; the hypotheses say how this differs. Their terms: research and teaching only, no commercial use, no sharing with anyone not named on the form, cite EMOTE and each dataset, and put your request number in any paper.

Project title:

```text
Reactivity or recovery: where Neuroticism shows up in emotion episodes after negative events
```

Research question and hypotheses:

```text
Neuroticism is usually described as stronger negative emotional reactions to everyday problems. Two accounts place it at different points in an episode. If it lies in the first reaction, people higher in Neuroticism should show a larger rise in negative affect at the first report after a negative event or bad news. If it lies in what is left afterwards, the first rise should be similar and the return toward each person's own baseline should be slower, together with appraisals that the situation is ongoing and lower coping potential.

H1. After a negative event (Emotional events in daily life; Negative events diary) and after exam grades arrive (Exam results study), Neuroticism predicts the speed of recovery of negative affect more strongly than the size of the first reaction.
H2. Appraisals that the situation is ongoing, and lower coping potential, carry part of the recovery effect.
H3. Both effects survive control for each person's mean negative affect. Kalokerinos et al. (2020, PNAS) used these datasets and found that the link between Neuroticism and emotional variability disappeared once mean negative emotion was corrected for. My question differs: it concerns event-locked reactivity and recovery rather than overall variability, and it adopts their correction as a requirement.
```

Analysis plan:

```text
Multilevel models with prompts nested in days nested in persons. Reactivity: the change in negative affect from the last report before an event (or before grades arrive) to the first report after it. Recovery: the slope of negative affect back toward the person's own mean over the following reports, and the carry-over of negative affect from one prompt to the next after an event. Neuroticism enters as a person-level moderator of reactivity and recovery, with person-mean negative affect as a covariate and relative variability indices as a robustness check. Appraisal items (ongoing, coping potential, control) enter as event-level mediators. For the Exam results study, piecewise growth models around the day grades were received. Results are reported in aggregate only.
```

Why these variables:

```text
I request all variables from these three datasets because the analysis needs the momentary affect items, the event and appraisal items, the timing variables and the baseline Neuroticism items together, and the item sets differ between datasets. If a narrower request is preferred, the variables I can't do without are: all ESM affect items; all event, appraisal and coping items; Date_Local and Time_Local; and the baseline Big Five or TIPI Neuroticism items with age and sex.
```

Storage, security and sharing: Block D, then add:

```text
The data will be used only for the project described on this form, and I will cite the EMOTE database and the original citation for each dataset, with my data request number.
```

Co-authors: `None`. About you, or any background box: Block B.

**Optional second request, same night (5 minutes).** For the two-lens question, add https://emotedatabase.com/datasets/6 (*Leuven couples study 2014*: 100 people, 10 prompts a day for 7 days, own and partner emotions) to an empty cart the same way and submit a second form:

```text
Title: Two views of one moment: own and partner-perceived emotion in couples' daily life

Research question and hypotheses: How closely does each partner's rating of the other's emotion at a prompt track what the other reported at the same prompt, which emotions are read most accurately, and does accuracy depend on the reader's or the target's Neuroticism? H1: a partner's perception tracks the reader's own emotion (projection) as well as the partner's report (accuracy). H2: negative emotions are read with more projection than positive ones.

Analysis plan: Truth and bias models (West and Kenny, 2011) in dyadic multilevel models, prompts nested in persons nested in couples, separating accuracy, projection and mean-level bias for each emotion item; TIPI Neuroticism as a moderator at the reader and target levels. Aggregate results only.
```

## Stop 3. European Social Survey

**Why.** The 21-item human values scale in every round, for comparing how values hang together society by society.

1. Open this link. It is the ESS file builder with every round (1 to 11, plus 10SC) and every country already ticked, and no variables picked, which means all variables:
   https://ess.sikt.no/en/data-builder/?rounds=0+1+2+3+4+5+6+7+8+9+10+11&seriesVersion=987&tab=download
2. Click the red **Download (Requires login)** button.
3. The login page is in Norwegian. **"Logg inn med Google"** means log in with Google; use `abrahamhaskins@gmail.com`. (**"Opprett en her"** means create an account here, if you'd rather not use Google.)
4. If it asks for organisation or purpose: Block A, then Block C. If it asks for a file format, take Stata or SPSS, which keep the value labels.
5. Save under `open/ess/`. Terms note: "free of charge for non-commercial use", as the ESS site says.

**If the file is too large,** go back one step in the builder ("2. Select variables") and tick only the groups **Human values scale**, **Gender, age and household composition** and **Administrative variables**. I didn't check which group holds the weights.

## Stop 4. Münster speed dating (Date me for Science)

**Why.** 400 people in 42 events, every three-minute date recorded, and after each date each person's ratings of romantic, short-term and long-term appeal, the meta-perception of each, and yes or no to contact. The form offers coded video ratings, not recordings, so the voice marker is a question in the comments.

**Do.**

1. Take the two files I've sent with this walkthrough:
   - `datemeforscience_data_request_Haskins.docx`: their form, filled in. Option B (independent project) is ticked. Pre-event questionnaire, start-of-event questionnaire, post-date questionnaire, photo ratings and video ratings are ticked.
   - `datemeforscience_variableselection_Haskins.R`: their own script with 727 variables switched on and your name in the save line. Nothing else in it is changed.
2. Open the form. Replace `[WRITE YOUR POSTAL ADDRESS HERE]`. Read the hypotheses and analysis plan: they're my draft in your name, so change anything that isn't what you'd ask.
3. Sign at the bottom of page 2 (Place, Date, Signature), by printing and scanning or with a signature image. Save as PDF.
4. Email, with the PDF and the `.R` file attached:

To: `mitja.back@wwu.de` (the address the OSF page gives; the university now uses uni-muenster.de, so if it bounces, try the same name there; I haven't confirmed that address)

```text
Subject: Date me for Science: data request (independent project, Option B)

Dear Professor Back,

Please find attached a signed data request for the Date me for Science study (Option B, an independent project) and the adapted variable selection script.

I'm an independent researcher (Ph.D., Human Factors and Industrial/Organizational Psychology, Wright State University, 2021) working on a personal, unfunded project on how well a person's own reported states can be read by a partner, by observers and from behaviour. Your study is the only one I've found where every first meeting is rated by both people, with meta-perceptions, beside coded behaviour.

One question, also on the form: are audio recordings of the dates, or acoustic features computed from them, available under any conditions? I understand that voices identify people and will accept a no.

Preprint of the project's first paper: https://doi.org/10.5281/zenodo.19407789

Cheers,
Abraham Haskins, PhD
abrahamhaskins.org
```

**What I left out of the variable script, so you can add it back:** health, income and dating history; narcissism, the Dark Triad, self-concept and deliberate thinking; partner preferences (ideal values and importance); end-of-event questions; all follow-ups; and the open-text answers after each date. The script's own instructions are at its top if you change it.

## Stop 5. DataverseNL couples arousal diary

**Why.** Pawlowska, Janssen and Dewitte: 94 cohabiting couples, six prompts a day, each partner's sexual arousal beside affect and satisfaction. LUST beside other channels in the same moments.

1. Make a local account (no institution needed): https://dataverse.nl/dataverseuser.xhtml?editMode=CREATE&redirectPage=%2Floginpage.xhtml . A "Making sure you're not a bot" screen may count for a few seconds first; let it finish.
   - Username: `abrahamhaskins`
   - Password: at least 16 characters, with a letter and a number, and no more than 4 numbers in a row
   - Given Name: `Abraham`; Family Name: `Haskins`; Email: `abrahamhaskins@gmail.com`
   - Affiliation: Block A; Position: `Independent researcher`
   - Tick the General Terms of Use and create the account.
2. Open https://dataverse.nl/dataset.xhtml?persistentId=doi:10.34894/AUESHE and click **Access Dataset**, then **Request Access**. If a box asks why, paste Block B, Block D, then:

```text
Specific use: whether each partner's momentary sexual arousal moves with their own and their partner's affect at the same prompt, as part of a model of motivational systems (sexual desire beside care, fear and play). I need data.sav and demographics.sav; the analysis script would also help.
```

3. The depositor is told and may write to you. If they agree, they'll send an agreement to sign.

**Watch for.** The record's own words: the data are restricted "because the data is pseudonymous and therefore subject to the EU GDPR privacy regulations", and "an agreement needs to be signed."

## Stop 6. TalkBank login

1. Open https://media.talkbank.org/ca/CallFriend/ . A login box appears.
2. Click **New User**. Type first name, last name, `abrahamhaskins@gmail.com`, and a password you don't use elsewhere. Click **Submit**.
3. Open the verification email and click its link. Then log in on the same page. The same login opens CABank (CallFriend, CallHome) and the rest of TalkBank.

Its terms page says the data "are open to all, but users need to sign in and register." Save under `open/talkbank/`.

## Stop 7. Check Vent and K-EmoCon (requested 15 November)

1. Go to https://zenodo.org/me/requests and log in.
2. Look for the requests on records 2537982 (Vent) and 3931963 (K-EmoCon). If either has no answer, paste this into its comment box:

```text
Following up on my access request of 15 November. I'm glad to answer questions or sign an agreement. For Vent, a random sample of a few million posts with their emotion tags would be plenty.
```

## Stop 8. Email: the meaningful-activities diary

Kreiss and Schnell (2022): 62 students, five prompts a day for a week, the current activity from 13 categories, rated for pleasantness and meaningfulness. The paper's statement: "The raw data supporting the conclusions of this article will be made available by the authors, without undue reservation."

To: `christoph.kreiss@student.uibk.ac.at` (the corresponding address in the paper; it's a 2022 student address and may bounce). Cc: Tatjana Schnell, with the address copied from her staff page https://www.uibk.ac.at/de/psychologie/mitarbeiter/schnell/ or her MF page https://mf.no/en/node/6902 .

```text
Subject: Data request: Have a good day! (Kreiss & Schnell, 2022, Frontiers in Psychology)

Dear Mr Kreiss and Professor Schnell,

I'm an independent researcher (Ph.D., Human Factors and Industrial/Organizational Psychology, Wright State University, 2021) working on a personal, unfunded project on motivational systems in daily life, including how meaning and pleasure come apart by activity. Your paper's data statement says the raw data will be made available by the authors. Could I have the experience-sampling file (activity category, pleasantness and meaningfulness per prompt) with the SoMe meaningfulness scores?

I would use it for offline, non-commercial analysis on one local machine. Nothing would be redistributed or uploaded to cloud or hosted AI services, nobody would be identified, and results would be reported only in aggregate. I'm glad to sign a data use agreement, and I'll delete the data whenever you ask.

Preprint of the project's first paper: https://doi.org/10.5281/zenodo.19407789

Cheers,
Abraham Haskins, PhD
abrahamhaskins.org
```

## Stop 9. Email: DreamBank

The contact page asks you to read the FAQ and the "Info for Research Papers" page first (both linked from https://dreambank.net/ ) and to use a meaningful subject line. The site licenses its data under CC BY-NC-SA 4.0 but offers search, not bulk download.

To: `dreams@dreamresearch.net`

```text
Subject: Research request: bulk copy of DreamBank reports for offline word-level analysis

Dear Professor Domhoff and Mr Schneider,

I'm an independent researcher (Ph.D., Human Factors and Industrial/Organizational Psychology, Wright State University, 2021). I've read your FAQ and research information page. I study feeling words in first-person reports written with nobody watching, and DreamBank is the largest collection of that kind I know of.

Under the CC BY-NC-SA 4.0 licence on the site, could I have a bulk copy of the dream reports with their series, sex and age fields, or would you prefer that I work only through the search interface? Use would be non-commercial and offline, with attribution to dreambank.net, and results reported only in aggregate.

Cheers,
Abraham Haskins, PhD
abrahamhaskins.org
```

## Stop 10. MIDUS 1 daily diary with twins (ICPSR 3725)

Lower priority since 20 November. Skip it if the agent's check 3a finds twin identifiers in the MIDUS 2 diary you already hold.

1. Go to https://www.icpsr.umich.edu/web/ICPSR/studies/3725 . A security check may appear first; it's yours to click.
2. Click **Download**, pick a format (Stata or SPSS keep labels), sign in with the ICPSR account you used on 15 November, and agree to the terms.
3. Save under `private/midus/raw/3725/`. The page says: "Access does not require affiliation with an ICPSR member institution."

**Terms, unchanged:** MIDUS data never go into a hosted AI platform; no redistribution; non-commercial; no table cell under 10 people.

## Stop 11. TILES-2018

1. Go to https://tiles-data.isi.edu/signup . Fields:
   - Username: `abrahamhaskins`; Email: `abrahamhaskins@gmail.com`; First name, Last name
   - Affiliation: Block A
   - For profit institution: leave unticked
   - Research purpose (a one-line box):

```text
Non-commercial personal research on stress in daily life: whether self-reported stress and affect track work context and physiology over weeks. Independent researcher; data kept offline on local storage.
```

   - Password twice, then the "I'm not a robot" box (yours to do), then **SIGN UP**.
2. Sign in and go to https://tiles-data.isi.edu/download . If an agreement appears, read it before accepting; I couldn't see past the login. Save under `private/tiles/`.

## Stop 12. Understanding Society (UK Data Service)

1. Go to https://beta.ukdataservice.ac.uk/myaccount/credentials . Type `abrahamhaskins@gmail.com`, click **Send code**, and type the one-time code from the email.
2. Create a password. Under organisation, tick that your organisation isn't listed (a university library guide describes this box; I didn't see past the code step). Agree to the terms and submit.
3. Your username arrives by email within three working days. Follow its link to finish registering. Later logins: choose "UK Data Archive" as your organisation.
4. Then open study 6614, *Understanding Society: Waves 1-15, 2009-2024 and Harmonised BHPS*: https://datacatalogue.ukdataservice.ac.uk/studies/study/6614 . Its page: "available to UK Data Service registered users subject to the End User Licence Agreement." Commercial use isn't permitted. Save under `private/understanding_society/`.

## Not tonight

- **DEAP:** closed (permanent academic position and an institutional email required).
- **AMIGOS:** its page was down tonight. If it turns out to have DEAP's rule, it's closed too.
- **DonorsChoose (ICPSR 37898):** public files when a CARE-as-giving test is carded; the need statements need a restricted-use agreement.
- **The van Tuijl desire diary:** the agent's check 3c reads its licence first.

## For the data agent (paste when convenient)

```text
Curator note, 21 November. No reply needed.
1. Licences read on the OSF API records: osf.io/vzd5m (Rauers and Riediger couples diary) is "CC-By Attribution 4.0 International", so fetch it. osf.io/tbmh5 (Johnson's IPIP-NEO) has no licence on its record: record "none stated; tests only". The Münster dating project (osf.io/n7dw9) has none either; I've requested it.
2. EMOTE: I've requested the Exam results study, Emotional events in daily life and the Negative events diary (and possibly the Leuven couples study 2014). When you answer check 3d, say whether any of these four studies is already among the openESM members we hold, so we don't hold two copies.
3. DreamBank's site now states CC BY-NC-SA 4.0 for its data. Still no bulk copy without the owners' answer.
4. DEAP is closed to me; remove it from my list.
```

## What nobody checked

- The EMOTE request form's fields, the ESS registration step after Google login, the DataverseNL request box, and anything past the TILES login.
- Whether ESS's full all-rounds file downloads in one piece, and its size.
- ICPSR tonight (bot check). The steps are from the earlier MIDUS download.
- Mitja Back's current address beyond the one on the OSF page; Tatjana Schnell's address.
- Whether AMIGOS applies DEAP's permanent-position rule.
- The full text of Kalokerinos and others (2020): what's above is from its abstract and the published reply.
