# Data gathering guide, 1 December 2026

*From Theory and Research, for the data collection thread, at his ask of 1 December: "So yeah, do an extensive data collection search to see what kinds of data we could use to help drive this forward." It carries forward `claude/NOTE_TO_DATA_COLLECTION_2026-11-30.md` (the smell sets and the RIASEC set).*

*Every page named here was read through search on 1 December 2026; where a live page disagrees, the page wins. The repositories weren't read, so check the registry before fetching. The inventory of 15 November already held Change My View, the speed-dating set, NetHealth, Hippocorpus, openESM and ISEAR among others, and listed CANDOR as pending.*

## Rules

- Sections 1 and 2 are open data. Section 3 needs his own application or signature: stop there and leave it to him. Fill no form, accept no licence and make no account on his behalf.
- Anything that turns out to need a login or a request is stopped and reported, not fetched.
- Request-only data never goes into chat or to a remote model.
- Report for each set: what landed, the licence as read, the size, the variables the claim needs, and anything that blocked it.

## 1. Fetch now (open), in this order

### 1.1 Hormone diaries (Jones, DeBruine and colleagues, OSF)

- **Claim.** His: "the thing that would drive it is testosterone increases more than anything. In both".
  - Print so far cuts against it in women. In 375 women, desire fell with progesterone and didn't track testosterone or cortisol (Jones and others 2018, *Psychoneuroendocrinology*). In daily samples, estradiol raised desire and progesterone lowered it, with no testosterone effect (Roney and Simmons 2013).
- **What's in it.** Weekly saliva estradiol, progesterone, testosterone and cortisol from young women, with face-preference tasks.
  - The masculinity-preference paper (*Psychological Science* 2018) carries an open-data badge and points to osf.io/9b4y7.
  - The desire paper used the same study; its files may sit in that project or a linked one.
  - A related paper's data (hormones and pathogen disgust) are at osf.io/93n2d.
- **Report.** The variables per session, whether desire items are included, the numbers of women and sessions, and the licence.
- **Also check.** The same lab's men's study (Stern and others 2019): 61 men tested weekly, up to five times, for testosterone, cortisol, desire and sociosexuality. Is its data open?

### 1.2 PowerWash Simulator research edition (Vuorre and others 2023, *Scientific Data*)

- **Claim.** His: "people play video games after a stressful day at work", and PLAY fires on a steady level of Stress (his switch of 26 November).
- **What's in it.** 11,080 players in 39 countries over 222 days. It pairs play telemetry (15.8 million gameplay events) with in-game pop-up answers on well-being and motivation (726,316 item responses). Data and codebook are under CC0.
- **Access.** The data record linked from the paper, doi:10.1038/s41597-023-02530-3.
- **Report.** Which mood or stress items come at the start of a session, the time stamps, and session lengths.
- **Test it allows** (the thread's): within a player, worse mood or more stress at the start of a session predicts a longer session, and mood rises during play.

### 1.3 Three ConvoKit corpora (Cornell)

- **Claim.** His: mirroring is a schema, "Just running your own internal schemas backwards on someone else's sensory output."
  - The thread's addition: that schema is tuned by Respect, so people mirror upward. The corpora's own paper found that linguistic coordination tracks power (Danescu-Niculescu-Mizil and others 2012).
  - The derailment corpus is for the disgust gate, his label on the map.
- **What's in it.**
  - `supreme-corpus`: U.S. Supreme Court oral arguments, about 1.8 million utterances in 8,300 transcripts.
  - `wiki-corpus`: Wikipedia editors' talk pages, 38,462 speakers, CC BY 4.0, distributed with the power paper.
  - `conversations-gone-awry-corpus`: Wikipedia talk conversations that derail into personal attacks, labelled by crowdworkers.
- **Don't refetch** `winning-args-corpus` (Change My View): it's already held.
- **Report.** Sizes, the speaker metadata (role, admin status), and licences.

### 1.4 MFQ-2 data (Atari and others 2023, *JPSP*)

- **Claim.** His: "It's really hard not to view this as liberal and Democratic or as neurodivergent and neurotypical on top of male and female." and "This drive towards association and autonomy is key." (The thread decodes this as liberal and conservative.)
- **What's in it.** The Moral Foundations Questionnaire 2 across 25 populations: care, equality, proportionality, loyalty, authority and purity, with demographics including gender and political ideology. All data, materials and code are public at osf.io/srtxn.
- **Report.** The item and demographic variables per sample, and which samples carry ideology and gender.

### 1.5 Receptor atlas (Hansen and others 2022, *Nature Neuroscience*)

- **Claim.** The thread's placements on the neuromodulator loops. Low priority: it's for checking the picture's fit.
- **What's in it.** PET maps of 19 receptors and transporters across nine systems, from over 1,200 healthy people, at github.com/netneurolab/hansen_receptors.
- **Report.** The parcellations available, and the licence.

### 1.6 Carried from 30 November

- Pyrfume, with Keller and Vosshall 2016 inside it (smell; proposal 53).
- The open RIASEC set (made things against self-expression; proposal 54).

## 2. Open, but read the data statement first

### 2.1 Fundamental social motives across 42 cultures (Pick and others 2022, *Scientific Data*)

- **Claim.** His two strategies, "association and autonomy", and LUST and CARE by sex.
- **What's in it.** 15,915 people in 42 countries over two waves; the paper says its code is on OSF. As far as the thread recalls, the inventory scores affiliation and independence apart, along with status, mate seeking, mate retention and kin care (from memory: check the codebook).
- **Report.** Where the data sit, the subscales, and the licence.

### 2.2 Blind-date physiology (Prochazkova and others 2022, *Nature Human Behaviour*)

- **Claim.** His: LUST checks a partner's alignment across channels, "visual musculoskeletal nasal". In this study, attraction rose and fell with heart-rate and skin-conductance synchrony.
- **Access.** DataverseNL, doi:10.34894/RFUGGD. Fetch only if the files are open; if they're restricted, stop and report.

### 2.3 Kama muta across 19 nations (Zickfeld and others 2019, *Emotion*; 3,542 people)

- **Claim.** Tears and being moved: CARE reflected (his reading) against a rise in Belonging (the thread's earlier reading). The scale's items on tenderness and closeness would separate the two. Look for the data statement.

### 2.4 Mate preferences across 45 countries (Walter and others 2020, *Psychological Science*; 14,399 people)

- **Claim.** His walk-back: LUST tracks status, which includes resources, more than competence. Ratings of good financial prospects against intelligence, by sex, would test it. Look for the data statement.

### 2.5 Open Psychometrics

- List the raw-data page and report any scale bearing on his two weightings (people against things), such as empathizing, systemizing or temperament sets, before fetching anything.

## 3. Needs his own application or signature (stop here)

- **pairfam, the German Family Panel** (GESIS ZA5678; waves 2008 to 2022).
  - It holds anchor and partner questionnaires, Big Five, and sexual frequency and satisfaction.
  - Researchers get the scientific use file only after signing a data use agreement; the campus use files are for teaching.
  - Claim: his question, "We would wonder whether those couples that were high in similarity did indeed have successful long-term sex lives".
- **CANDOR corpus.**
  - 1,656 video conversations between strangers, with surveys before and after, including how much each liked the other.
  - It's free, but every user applies through BetterUp. It has been on the registry's pending list since 15 November.
  - Claims: his compatibility guess, and mirroring as liking.
- **NSHAP** (older couples and their sexual lives; from memory, through ICPSR with a login). Check the page before listing it for him.

## 4. Not for this thread

Tests on data already held go to the results thread, in `claude/NOTE_TO_RESULTS_AND_ALIGNMENT_2026-12-01.md`: speed dating, Change My View, NetHealth, openESM and the emotion-labelled text sets.

## Paste block (open sets only; check the registry first)

```
# Theory and Research data guide, 1 December 2026. Open sets only. Skip anything the registry already holds.
pip install osfclient convokit
osf -p 9b4y7 clone hormones_9b4y7        # 1.1
osf -p 93n2d clone hormones_93n2d        # 1.1, the pathogen-disgust paper's data
osf -p srtxn clone mfq2_srtxn            # 1.4
git clone https://github.com/netneurolab/hansen_receptors   # 1.5
python -c "from convokit import download; [print(download(n)) for n in ['supreme-corpus','wiki-corpus','conversations-gone-awry-corpus']]"   # 1.3, large
# 1.2: follow the data record in doi:10.1038/s41597-023-02530-3 (CC0).
# Section 2: read each data statement first; fetch only what is open without a login.
```
