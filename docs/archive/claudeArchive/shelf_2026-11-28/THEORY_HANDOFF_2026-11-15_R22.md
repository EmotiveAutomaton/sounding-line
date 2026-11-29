# Theory handoff, Round 22 (15 November 2026)

*From the theory thread to the implementation thread. A delta on `claude/THEORY_HANDOFF_2026-11-15_R21.md` (the same day). The full record is `claude/THEORY_THREAD_STATE_2026-11-04.md`; the picture is `claude/THEORY_PICTURE_2026-11-15.html`, replaced this round; the data side is `claude/DATA_COLLECTION_PACKET_2026-11-15.md`.*

*Nothing here launches anything. Codex owns the workspaces. Every card is a proposal for a packet, and some wait on Abraham's rulings (section 5).*

## 0. What this round changes for you

1. **Both compute programs were stopped when I read the repositories (about 13:45 PST).** Sounding Line at `fce119e0a`: the chess scoring run paused at 13:04 with 19.867 GiB free against a 20 GiB floor; nothing running; Week 6 cannot start until it drains. Ghost at `5e7f5e4e9`: V30's reserve is spent (36,568 of 36,000 CPU seconds), 2,925 prepared jobs are held, and a proposal to move 20 unused CPU-hours (12 to the reserve, 8 to the hidden-state map) waits on him. I suggested yes. A packet that adds work to either before these clear will sit.
2. **The engine branch has no commit since 14 November.** Nothing from the readers packet is pushed.
3. **I advised him to pick three tests and let the other cards wait** (section 4). He has not answered. Until he does, the nineteen cards of Rounds 20 and 21 are a menu, not a queue.
4. **Three rulings unblock cards** (section 2): comparison is how some needs are read (G8); a fluency has at least two numbers and an effect (G5); leftover is colored (S11, restated).
5. **CANDOR and ValueEval are approved.** S10 can be carded, within the limits in section 6.
6. **The Hugging Face copy of part of PANDORA is ruled out by him.** Withdraw the note under E9 in the Round 21 handoff. He is to request the official set by email.
7. **The data agent's boundary is in force.** The Sounding Line owner recorded it at 12:52 and admitted the agent's first delivery, a metadata-only helper (`tools/external_data_store.py`). Data requests reach the repository as builder-style deliveries.
8. **No errata this round either.** Version 2 is still not applied. Held wording is in section 3.

## 1. What he asked for, in his words

- "I actually want another packet from you that looks at all the different data sets I can try to collect."
- "Go ahead and take a look at the repos. They've been doing stuff."
- "It does feel like we're converging on something now".
- On the picture: "the body set point, the big one above the three little ones, doesn't need to be there".

## 2. Safe to build on (his rulings this round)

| Subject | Ruling | His words |
|---|---|---|
| Comparison | how some needs are read, not a slot of the appraisal. The two visible needs are read as rank among the people around a person; Knowledge and the body against the world | "On Disagree 4, you are correct." |
| Leftover | colored: it carries into the next thing; a model's sampling noise is white | "Our temperature is colored, theirs is not." |
| Attention | schema swapping | "it feels like schema swapping" |
| Neuromodulators | they change the appraisal: which answers are primed and how long one lingers | "like it changes the appraisals that's how I would phrase it" |
| Fluency | at least two numbers, readiness and price, and an effect | "fluencies have more than two numbers. They also do something" |
| Memory search | a walk along associations with a schema swapped in | "All we're doing is really just injecting a random schema to guide the walk one by one." |
| Extraversion | a level: happier in general | "extroverts just to be happier in general" |
| The appraisal's timing | kept, provisionally | "I'm okay with keeping that as an appraisal piece for now" |
| The third-party PANDORA copy | not to be used | "we won't be using the third-party Pandora copy" |

His expectation, not yet a result: Neuroticism is "one dial regardless", with "we'll let the data speak".

## 3. Corrections that touch packets already written

- **Language areas.** Use no region-by-region assignment. If a packet needs one, the supported split is by job: the back of the language areas holds meanings, their words and a sentence's skeleton, for both speaking and understanding; the front turns that into an ordered string to say ([Matchin and Hickok 2019](https://doi.org/10.31234/osf.io/6394f), a preprint). He proposed the reverse and has not ruled on my objection.
- **Two different second passes.** A check that I said what I meant, and a later check that this listener will get it. Round 21's handoff ran them together under E11. E11 is about the second only.
- **Neuromodulators** belong with the channels and Stress. Round 21's note placing them behind attention's pointer is withdrawn.
- **The walkthrough's line about sets already carded.** Of the eight sets it names, six are in your engine readers packet and download into the engine repository's local folder; CoAuthor and KLiCKe are in Sounding Line. The data agent has been told to register the engine's sets without fetching them again.
- **Held for the next errata**, added to Round 21's list: comparison as how the visible needs are read; leftover as colored; a fluency's two numbers and effect; the neuromodulators changing the appraisal.

## 4. Cards

**The three I suggested go first** (awaiting his answer)

1. **S11, restated as the colored remainder** (*mine*, on his point). For each page, the feeling read on it less what the page's own triggers predict. Test: within a maker, is that remainder correlated between pages written close together, fading with the gap? Published timing puts the window at an hour or two ("[positive and negative emotions last approximately 1.25 and 1.5 h, respectively, from onset to evanescence](https://doi.org/10.1038/s41562-018-0490-5)"), and expressing the feeling shortens it. First data: the Enron email set, which has send times; second look: the Blog Authorship Corpus by day. Expect a small effect: words carry little of the moment's feeling ("[were not significantly associated with self-reports of state emotion experience](https://doi.org/10.31234/osf.io/8fpjn)"), so the reading must come from triggers and appraisals, not feeling words. The model half comes later and tests makers with many timestamped pages, never single pages. This needs the trigger reader first.
2. **The page reader on the event reports** (your R1 in the engine's readers packet). Everything above stands on it.
3. **S8, one dial or two.** It waits on a trait set, which is why PANDORA matters. Its question now: do the drop channels' readinesses move together across people with nothing left over, or do fear and anger separate as his six-factor table has them? One clean factor in an inventory cannot answer it.

**Unblocked by rulings**

- **G5. Two numbers and an effect per fluency.** Readiness (how many of its cues are present, and how often and how lately it has been used), price, and what it lights up or summons.
- **G8. Needs read by rank.** The two visible needs as rank among neighbours; Knowledge and the body against the world. Nest and Belonging are undecided.
- **S10. CANDOR.** Belief about being liked against the partner's own report; voice features per second beside the words. The tabular version only.

**Refined**

- **E6.** The formal home for reading absent moves is the rational speech act family ([Degen 2023](https://doi.org/10.1146/annurev-linguistics-031220-010811)). Its known weak spot is ours: someone supplies the list of alternatives. Take it from the maker's own pages.
- **E10, voice.** Count errors of form (slips, repairs, halting) apart from errors of content (wrong word, tangled sense); they have separate tissue ([Mirman 2015](https://doi.org/10.1038/ncomms7762)). On CANDOR, pitch, loudness and timing are allowed; anything that recognizes a speaker is not.
- **E11, fit to the reader.** The Colors in Context game (speaker, listener, three difficulty levels, message times) is a clean place to start; it is on the data agent's list.
- **G4.** A weak extra arm (*mine*): a maker whose visible needs are read less from other people loses the who's-watching source and keeps the Knowledge source.

**Parked ideas, not cards**

- The swap under load: in listing from memory, switching between groups drops under divided attention while the walk within a group holds ([Troyer 1997](https://doi.org/10.1037//0894-4105.11.1.138)). A writing log could show the same.
- SEEKING's two halves and CARE's two halves against traits. The empathic-reactions essays may carry the fields for CARE (from memory; to be confirmed by whoever cards it).

**Not cards**

- Brain rhythms and neuromodulators: explained to him in section 4 of the round; nothing in them can be read from text.
- His account of attention in autistic people: recorded; evidence is mixed; no labelled data and none to be sought.
- The watch and recording at home: his own decisions, outside the three repositories.

## 5. Awaiting his ruling (don't build as settled)

1. **The front packages and the back generates** in language. He proposed the reverse.
2. **Colored leftover catches makers, not pages.** He said "catching AI seems much easier now".
3. **One clean factor does not show one dial.**
4. **Which three tests go first**, and whether the Ghost hours move.

## 6. Data

- **CANDOR** (approved). The licence, as read through the dataset page: no redistribution, including "by making its content available through any service or system"; no "face prints, voiceprints, or other biometric identifiers" and no system that recognizes identity; no linking participants to outside data; a removals log, after which "you must delete all copies of the removed conversation's data" within 30 days; citation in anything public. So: agents work from structure only, no rows into a session, no speaker embeddings, and a weekly check of the removals log.
- **ValueEval** (approved): value-detection research only; "The dataset may not be redistributed or shared in part or full with any third party."; no released model.
- **PANDORA:** by email. He was advised to ask whether the comments carry posting times; S11 and S8 both care.
- **Three stores, no single list:** Sounding Line's pinned sources; the data agent's root on the NAS (9 sources registered at 12:49); the engine repository's local folder. The data packet's paste block asks the agent to register all three.
- **New sources handed to the agent** (each read on its page today): LifeSnaps, MMASH, the Enron email set, Colors in Context. To be checked by the agent first: the Stack Exchange dump, WESAD, the AMI corpus.
- **The workstation's disk is the binding limit.** Nothing data-related should land on it.

## 7. Housekeeping

- Repos read: Sounding Line `fce119e0a`; Ghost `5e7f5e4e9`; the engine branch `d49be5f`; wristwork `a3dc3d5`.
- Ghost's new maps (F complete; K's finer map admitted; L, P and V partial) are all descriptive constructed results; their files say they are not evidence about people.
- No helper agents this round.
- Read status is at the end of the state file.
