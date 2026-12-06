# Handoff for the implementation thread, 29 November 2026: the week's research tree (results and alignment, Round 39)

*A week of studies, Sunday 29 November to Sunday 6 December, at the curator's word of 29 November: "We're making downstream packets that last the full week." Ranked by what changes in the engine. No hours and no questions. Written after reading both repositories through digests at 04:38 PT (engine at e27ec7341a, Sounding Line at 0fc11dea80), your pre-flight summary and corrections of 28 November, the Theory and Research thread's note of 28 November and the data thread's note and guide of 28 November. The implementing agent may change during the week, so every sheet has to stand alone.*

## 0. How the week runs: his ruling on queues

His words: "set up such that the systems build out six hours in advance, insofar as it's possible, and then set themselves to wake only after that long queue has been completed, or at the end of six hours." And why: "can't maintain our current week schedule throughout the week". The machines can run all week. The agents can't be woken at each landing.

What that asks of the sheets, set against the mechanics you documented on 28 November:

1. **Six-hour blocks, numbered per machine.** A block is a queue built in advance. The agent wakes once a block: when its queue is done, or at six hours, whichever comes first.
2. **One return a block.** No push at each landing. The block's return lists what landed, what stopped and why, and what the next block starts with.
3. **An idle slot is no longer a fault.** Nothing can fix it before the wake. Each queue carries a named filler staged behind it, and idle time becomes one line of the block's return.
4. **Size from your measured rates, not from mine.** Week 8 landed 21 rows in 10.97 hours against a size of 16 to 20 hours. Fill a block to what those rates say six hours hold, then put the filler behind it.
5. **A chain sits in one block or the next.** A study that needs another's output is queued after it in the same block or at the head of the next, never beside it.
6. **Handoffs between jobs are armed when the queue is built**: the yield files, the priority marker, the memory gate.
7. **Each block has its own drop order and cutoff.** One freeze, drain and final a day becomes one a block.
8. **Branch rules are written now** (Section 4), so no lane waits on a person inside the week.
9. **Sheets stand alone.** An agent with no memory of this week runs a block from its sheet: full paths, commands, expected outputs, stop rules, the report's form. Nothing is left to "as before".
10. **The wake setting in each repository's agent file changes to match.** Sounding Line's is three hours of owner inactivity. The owner of each workspace makes that change, by your sheet.

R48 stands: every study returns a report, and each repository's digest takes one line a study. The week ends with one table of every lane and its state.

## 1. What the week is for

Three aims, in this order.

1. **Ground truth from the writer.** Every need reading so far was scored against another reader. Two sets with the writer's own need scores beside her text are held and unused.
2. **The person as settings.** A writer's average readings turned out to be her subject matter (TP80). The things about a person that have held were settings measured where the events were known. The week tries that in order: a made world, the phone game, diaries, then text.
3. **The shape of the needs.** His new shape of 29 November pairs Respect with Competence and Belonging with Meaning, with the body feeding the first pair only. The long panel can test it on questionnaires.

Then what each channel keys on, with the arms that stopped for memory run where there is memory, and the film ratings when they land.

Not wanted this week: new word recipes; tables of one head against another as evidence (your lesson 1); a trait sweep of 145 cells.

## 2. The lanes

Every guess is a direction with a null beside it. Where a size is needed for "no better" or "no difference", the made world sets it, and without one the line can only lose (your lesson 4). Every person-level number goes against the rotated band. Tag directions come out before a reader's mark counts as a second instrument. Each design is tried on a made world first and the sheet says what that showed.

### A. Ground truth from the writer (engine)

| # | Study | Data | Guesses registered | What moves |
|---|---|---|---|---|
| A1 | A need reading against the writer's own need rating for the episode. Rank correlation of each tag group with her rating, own cell against cross cells | need-support writing, osf.io/uxneu (CC0), Studies 1 and 2: a recalled episode in her words beside her autonomy, competence and relatedness scores. Pooled or per-study files, not both | this thread's: relatedness with the Belonging group is positive, above the rotated band and above its cross cells. Competence with the curiosity tag is inside its band. Null: inside the band | the first outside score for a need reader. If the Belonging cell is inside its band, TP88 was two readers agreeing with each other |
| A2 | Her strivings against her need strength. Mean group score over her five strivings against her score, with the noise ceiling beside each cell (TP81's method) | need diary, osf.io/bwr2a (CC BY 4.0). Sounding Line found its additions to SAD1 and NKY1 void on this edition: find out why first | this thread's: every cell inside its band at five short texts a person. Rival: Belonging clears | whether weights on needs can be read from what she says she is striving for, or have to come from her reactions (lane D) |
| A3 | Feelings against her own ratings, in three waves. (i) Each channel against her rating of that feeling. (ii) Her wave-1 reading against her wave-2 rating with her wave-1 rating held. (iii) Whether the gap between reading and rating repeats inside a person | Real World Worry Waves, osf.io/9b85r (CC BY 4.0): 1,152 people, a long and a short text in each of three yearly waves beside worry and emotion ratings. Read the codebook for the prompt and the rated feelings first | this thread's: (i) FEAR, SADNESS, RAGE and the worry score above band, each highest on its own rating. (ii) inside the band. (iii) the gap repeats above the band | the first check of the channels against the writer on free text, and the price of the gap between what she writes and what she says she felt |
| A4 | The event reader against every appraisal the writer rated, per reader, with reader-to-reader agreement beside it. Fix the two scales one reader appears to reverse (standards, social norms) first | recalled events; saved marks | this thread's: pleasantness and responsibility lead, suddenness and norms trail | which event features lane D may use as events |
| A5 | Belonging as nearness or as a bond. The Belonging group's reading in a life narrative against contact and network size, and against loneliness | CoSoWELL release 2 (CC BY-NC-SA 4.0) | his reading ("I think it's being near similar people. It's family."): contact and network at least as large as loneliness. Print's and this thread's: loneliness larger. No guess on the sign for loneliness | weak either way. Descriptive unless A1 holds |

### B. A second instrument (engine)

| # | Study | Data | Guesses registered | What moves |
|---|---|---|---|---|
| B1 | A validated automatic coder for three motives beside the tags: affiliation with the Belonging group, power with the Respect group, achievement with the Competence tag, each against its cross cells; at text level, and at author level with topics held | the coder of https://doi.org/10.1037/pspp0000544 (on record since Round 18), run locally with no remote call, after a check of its licence; public-class texts first | this thread's: affiliation with Belonging and power with Respect above band with a positive margin; achievement with curiosity inside | a second instrument for two needs that shares no reader with the tags, and a second try at the person with topics held |
| B2 | Label meaning against head correlations. Embed the definitions of the ten channels and nineteen tags, and set that similarity matrix against the saved head-to-head matrices | saved matrices; the definitions | this thread's: rank correlation above 0.5. Null: under 0.2 | above 0.5, tables of one head against another stay out of evidence for good |

### C. What each channel keys on (engine)

| # | Study | Data | Guesses registered | What moves |
|---|---|---|---|---|
| C1 | The two arms that stopped for memory (TP82 marks, TP84 marks), as registered, on the machine that has the memory. Add rows for PLAY, CARE and DISGUST | chat, recalled events | as registered on 28 November. Added, this thread's: no need's mark lifts PLAY, CARE or DISGUST | each channel's key on the display |
| C2 | Keys that carry. For each channel fit weights on chat three ways: one need; several needs; no need, only which way and coming or landed. Score each on recalled events and on stories without refitting | reader marks for need, direction and timing; saved outputs | his ("they can always key on gradients of several."): several needs beats one need and beats no need, out of source, for every channel. This thread's: for PLAY, CARE and DISGUST several needs does not beat no need | the key column of the channel table: one need, several, or none |
| C3 | One more marking pass with three fields: an audience present or expected; the outcome her own choice or not; a loss named or not. Then four comparisons | chat, recalled events, stories | (a) PRIDE on a success still ahead with an audience expected, against a landed success with no audience. His ("assuming that it works off of a future prediction of status is far more interesting."): the first is higher. This thread's: both are raised, as in TP83. (b) SEEKING on reported progress with and without an audience. This thread's: the audience adds to PRIDE and not to SEEKING. (c) Anxious texts that name a loss against those that don't. His ("anxiety isn't fear. Anxiety is a mix of sadness and fear."): more SADNESS where a loss is named. (d) SADNESS on a loss that was her own choice against one that wasn't. His ("sadness is probably hunting for the specific decision that can be changed internally"): higher on her own choice. Print's rival: no higher | PRIDE's two terms; whether Competence's slope is read without an audience; anxiety's trigger; SADNESS's search |

### D. The person as settings

| # | Study | Data | Guesses registered | What moves |
|---|---|---|---|---|
| D1 | Recovery in a made world. Write a person as a simulator from the catalog's lines (E2, E3, E4, E5, E7, E11 with two rates). Settings: one dial on every need's error, shares for the needs, two fading rates, a baseline. Simulate at the counts we hold: the game's ratings a play and plays a player; diaries of 7, 14, 30 and 56 days; text with 5, 12, 30 and 100 placed events and the readers' measured error. Fit two ways: per-person slopes with pooling, and the model inverted. Report recovery, how far the posterior narrows, and which settings trade off. Include outliers and a scale with ends | none | this thread's: at the game's counts the dial and the baseline pass and the fading rates fail. At 14 diary days only the dial and the baseline pass. Shares for two needs pass at 56 days | the number of events a person at which the engine may say anything about her. A setting under 0.7 at a count is not fitted on real people at that count |
| D2 | The phone game. For settings that passed D1: repeat within a play and across plays; her own settings against a stranger's on held-out ratings; three forward models on held-out ratings (level only; recent prediction errors; level, slope and slope of slope) | Sounding Line's game set (12,715 first plays; 15,463 in the across-plays study) | this thread's: the dial repeats (0.73 is on record), her own settings beat a stranger's by a small clear margin, and the fourth term of E3 does not repeat per person | the first step. If her own settings don't beat a stranger's where the events are logged, the panel shows states only |
| D3 | Diaries. Each person's slope of each feeling on each need's shortfall, odd and even days, her own against a stranger's, only at counts D1 passed | the held diaries with events and feelings; osf.io/ewhvs; the seven days of osf.io/bwr2a | this thread's: fails at 7 days. In the longest diaries the dial and one need's share pass | whether his "relative weightings" can be recovered from a person's own reports |
| D4 | Text, only if D2 or D3 leaves a setting standing. The dial from her ratings against the dial from her texts' readings, same people | Worry Waves | none until D2 and D3 report | the third step |

### E. The shape of the needs (Sounding Line, under the seal; counts and aggregates only)

| # | Study | Data | Guesses registered | What moves |
|---|---|---|---|---|
| E1 | Field check, counts only: which scales can stand in for the body (health, sleep), Belonging as a bond (relations, support) and as nearness (contact, community), Respect (standing), Competence (mastery, control), Meaning (purpose), and the five traits, at each wave | the long panel's three survey waves. The trait composites and a purpose score are known to bind; the rest is from memory of that survey and the check decides | none | which of E2 to E5 can run. A need with no stand-in is dropped and said so |
| E2 | Trait labels. For each need's stand-in, the trait with the largest partial rank correlation, the other four held | as E1 | the map's: Respect with Extraversion, Belonging with Agreeableness, Competence with Openness, Meaning with Conscientiousness. Print's rival: Neuroticism reversed leads every row | the trait labels on the map |
| E3 | The pairs. Respect with Competence and Belonging with Meaning against the two cross pairs, with and without the first shared component, since TP87's lead rested on it | as E1 | his ("Maybe respect is a social identity of competence, and belonging is a social identity of meaning."): the two pairs exceed the cross pairs. Null: differences inside the made world's margin | the rows of his shape |
| E4 | The arrows. Cross-lagged across waves, both directions, for each pair | as E1 | print's: Meaning leads Belonging more than the reverse. This thread's: mastery leads standing more than the reverse | what an arrow between tiers means; the question is with him |
| E5 | The body's path. With Respect and Belonging held, the body's link to Competence and to Meaning | as E1 | his ("That means your body indicators would not predict competence and meaning directly because they couldn't."): both fall inside the margin. This thread's: the link to Competence stays | the body tier |
| E6 | E2 and E3 again on a second database | the HCP behavioural table, if the curator exports it (step 3 of the data guide) | as E2 and E3 | two databases are his bar for a number on a line of the map |
| E7 | Two rates on standing. Does shame after criticism fade more slowly than pride after admiration? | the status diaries | his (set points rise fast and fall slowly): yes | the note beside E11 |

### F. The film ratings (when the set lands; ratings first, scans as filler)

| # | Study | Data | Guesses registered | What moves |
|---|---|---|---|---|
| F1 | Order in rated time. On the raters' curves: lead and lag between fear, anger and sadness around scenes of loss; whether interest and wanting lead an event and sadness, anger and pride follow it | Emo-FilM's annotations (fifty items; agreement between raters 0.38) | this thread's: sadness lags anger and fear. His chain's first link: no guess | time order on rated time, which sentence order couldn't give |
| F2 | The engine against the raters, if the release has dialogue or scene text | as F1 | none | a ground truth over time for the channels |
| F3 | The scans. Three feature sets compared across films: the map's (which need, coming or landed, whose doing); pleasant and aroused; feeling labels | the imaging, when it lands | none | filler only, after F1 |

### G. The sealed trait job, cut to five cells (filler, in parts)

Five registered cells in place of 145: Extraversion with the Respect group, Agreeableness with the Belonging group, Openness with the curiosity tag, Conscientiousness with the Meaning group, Neuroticism with the worry score. 868 usable authors. Parts sized under two thirds of the cap. The verdict sets each observed cell against print's range for traits from text (0.2 to 0.3), with the noise ceiling beside it. This thread's guess: all five under 0.1.

### H. LUST's band, stated so it can lose (Sounding Line, light)

His: "you want someone with a lot of competence and an equivalent amount of status." In the speed-dating set, with the room's ratings for the partner and the rater's own ratings for the rater: a yes rises with the partner's rated intelligence, falls with the distance between the partner's rated ambition and the rater's own, and rises where the partner's intelligence sits above what their ambition would predict (his misshelved partner). Null: each term inside the made world's margin. No analysis by sex, by the rule this thread works under.

## 3. What became of the Theory and Research thread's eight inputs

1 (anxiety) is C3(c). 2 (PRIDE as a forecast) is C3(a). 3 (LUST's band by the rater's sex) is not taken: this thread works under his rule of no analysis by sex, and H states the band without it. 4 (meaning upstream) is E4, on questionnaires, since no meaning score beside text is held. 5 (two rates) is E7. 6 (SADNESS's search) is C3(d). 7 (the film set) is F. 8 is print only.

## 4. Branch rules, written now

- A1's Belonging cell inside its band: A5 is dropped, and the need groups are named as tags in every later sheet.
- B2 above 0.5: no later sheet reports one head against another, even as description.
- D1 passes no setting at a count: the lanes that need that count don't run, and their slots go to F.
- D2: her own settings don't beat a stranger's: D4 is dropped and the week's table says the person was not recoverable at these counts.
- E1 finds no stand-in for a need: E2 to E5 run on the rest and say which is missing.
- C1 stops for memory again: its reader moves behind the memory gate as a filler and C2 uses the marks already saved.
- A sealed part ends with no table: one retry in the next block, then the lane closes with its disposition.

## 5. Carried from 28 November

Yours to place in the first blocks: TP91 (unfiled; no display change is asked until its table is read), TP75, TP67 and TP74 on events and forum, TP79's court arm, the blog sentence arm, the running filler. The court arm and the laughter lanes rank last.

## 6. Rules that still bind

- One scoring process at a time on the workstation, with its memory gate. Sealed sets run through the sealed runner and return gated totals. No paid or remote model calls. Request-only data never leaves the machines.
- No studies with human participants.
- A result earns a change to the display only against the rotated band or a score from outside the text.
- Every sheet carries the rotated-band row beside each person-level number and the limit sentence beside each number. Display labels stay as they are.
- Your nine lessons of 28 November are taken as rules for this tree. The three that shaped it most: heads on one vector are one instrument; no verdict of "no difference" without a size; a guess is written in the units of the rule that scores it.

## 7. What opens when

- The film set lands: lane F, ratings first.
- The curator exports the behavioural table: E6, and with it a second database for any number on a line.
- Posting histories with dated posts are approved: his chain inside a loss, at its own scale of weeks.
- A meaning score beside text is held: a Meaning reader, if he rules Meaning needs one.
- He answers what an arrow between tiers means and whether the sociometer tile stays: the map's labels, and then display labels for the body tags.
