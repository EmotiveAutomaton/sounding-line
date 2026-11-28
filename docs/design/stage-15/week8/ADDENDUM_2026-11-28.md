# Sounding Line, Stage 15, Week 8: addendum of 28 November 2026 (one more day of studies)

*From the implementation thread, for Sounding Line's agent. It adds rows to the open week. It turns the results and alignment thread's handoff of 28 November (Round 38) into rows, and corrects four things in Week 8's record. Syntheses marked "the analyst's" are the implementation thread's and are not the curator's rulings. Nothing here asks the curator a question: his approvals are in the message that delivers this addendum. Read at this repository's head `cbf8f1fbe`.*

## 0. Read first

- **What this is.** Fourteen rows for the open week: the handoff's S1 to S4 as nine rows, and five the analyst adds. Week 8's 21 rows all landed in its first eleven hours, and the queue has been empty since.
- **The aim.** The curator, on 28 November: "we're crafting another day's worth of studies".
- **What changed from the handoff, and why.** Each is the analyst's, from the made worlds in `PREFLIGHT_2026-11-28_SL.zip`.
  - S1's faults are repaired by rule inside the trait job, so it starts without a second round (amendment DP). Its first invocation counts the faults by author, for the record. The source module raises code 22 in five places and the bundle's receiver in a sixth, not in three.
  - S1's run on a tenth of the set becomes a rule for every sealed reader job: ten parts, each all or nothing, inside the limits the seal already has (amendment DQ). TMP3 ended at about its CPU reservation. A memory kill gives the same exit code, so part 0 is also the test of which it was.
  - S2's first question is read from a run's third day against a floor of 0.10, because the plain form called a rise where nothing accumulates. It cannot show "holds", and it cannot tell a running total from one whose reference moves (`pf_steady.py`).
  - S2's second question is not read from raw slopes or from slopes in standard units. Where play and interest fell alike, both forms called a difference in most made runs. It is read from a comparison set against anxious, and the answer holds only relative to anxious (`pf_switch.py`).
  - S3 uses other raters' ratings of a partner. With the rater's own ratings, a made halo called ambition and intelligence a draw where neither was. Liking is not held in the form that carries the verdict, because holding it took away about two thirds of a true effect. The form cannot tell the Theory and Research thread's cue reading from intelligence alone (`pf_rank.py`).
  - S3's bend is fitted beside a curve that can bend, on consensus ratings.
  - S4's equal window needs a fixed stretch after it and the laugh's length. An equal window by itself was fooled the other way. No form removes a funnier moment (`pf_window.py`).
  - S4's described moments need three clauses changed, which amendment DR does with the curator's approval.
- **Corrections to Week 8.** The first three are the analyst's errors in the packet. The fourth is wording in a report.
  - Its rulings table numbered a line of the curator's as R48 ("Set points fall slowly") and another as R49 ("PLAY's switch"). R48 is the ruling on reports, issued the same morning, and nothing else. The set-point ruling is R50 below, in the curator's words of 27 November, which replaced the line of 25 November that rows SLD5, SLD7 and ADP1 cited. R49 is withdrawn: PLAY's switch is the curator's open question, not a ruling, and row RML1 tested a stated guess. `PACKET.md` itself is not edited, because the gear pins its hash. This section is its correction, and row REC1 corrects the records the gear does not pin.
  - Row DRV1 flagged the top three tenths of anxiety ratings. Most ratings sit at the scale's floor, so every report was flagged and the row could test nothing. Row DRV2 repairs it.
  - Row LGH6 measured a joined laugh's voicing only up to the join, which the packet's own limit sentence named and its design did not prevent. Row LGH8 repairs it.
  - Row MNG1's report labels its two counts of episodes as matched and eligible. The eligible episodes are a subset of the matched ones, and the labels read the other way. Row REC1 relabels them.
- **Sizing, from what was measured.** Week 8 landed 21 rows in 10.97 hours, 1.91 rows an hour, each with a new module, and used about five cores' worth of CPU while it did. At that rate the fourteen rows here are about 7 hours of builds, and amendment DT's nulls and replays add perhaps half again. The sealed lane runs one job at a time, and an invocation at its full cap takes about 2.8 hours on two threads, so about eight such invocations fit before the freeze. Rows TMP5 and TMP6 will most likely cover a few tenths of their people, and their reports say how many. This does not fill a day of the agent's own work. The limit is admitted data and questions, as it was on 23 and 27 November.
- **The gear.** Its card list and the packet's hash are fixed, so amendment DO opens it for this addendum. The freeze, the drain and the final time stand: Sunday 29 November at 08:00, 10:00 and 11:00 PT.
- **Files.** This addendum as `docs/design/stage-15/week8/ADDENDUM_2026-11-28.md`. The handoff beside the earlier handoffs as `THEORY_HANDOFF_R38.md`. The bundle as `docs/design/stage-15/week8/PREFLIGHT_2026-11-28_SL.zip`. The return goes on in `docs/exchange/WEEK8_RETURN.md`.

## 1. Terms added

- **Run.** A stretch of three or more consecutive days on which a person's reported shortfall stays at or above a level and near where it started (row SAD1).
- **Part.** One of ten groups of people, by a hash of each person's key (amendment DQ).
- **Consensus rating.** The mean of the other raters' ratings of a partner, leaving the rater out (row GAT3).
- **Equal window.** The same stretch from a laugh's start for every laugh, joined or not (row LGH8).
- **Described moment.** One laugh in a public recording, described without its words (amendment DR).
- **Shuffle null.** The row's own point estimate on data shuffled inside the person, the rater or the laugher, 200 times (amendment DT).

## 2. Rulings and amendments

**The curator's words this addendum rests on.**

| Id | Ruling | His words |
|---|---|---|
| R50 | Set points: a default for each need, and her own rates | "I'd say each one has probably a default variable preference and the person has their own rates and adjusts it based upon their attention." (27 November, as the Theory and Research thread's ledger records it, item 35) |
| R51 | One more day of studies | "we're crafting another day's worth of studies" |

R48 is the ruling on reports (amendment DN). R49 is withdrawn.

**Amendments (the analyst's; the curator's approval of DO to DT is in the message that delivers this addendum).**

| Id | What | Text |
|---|---|---|
| DO | The addendum opens | The gear takes this addendum's fourteen rows beside the 21, and pins this file's hash beside the packet's. The packet's own pin does not change. CPU allowances, each a ceiling: 150,000 seconds for SAD1; 60,000 each for ATL3, PBK2, NKY1 and LGH9; 40,000 for ADM3; 30,000 for LGH8; 20,000 for every other row that is not sealed. A sealed row has 20,000 an invocation, which is the installed maximum: one invocation for TMP4, three for TMP5 and three for TMP6. The ceiling of 2,000,000 stands. Of the thirteen sealed invocations left of the week's thirty, this addendum may use eleven: those seven, and up to four rehearsals on the sealed route under rule DK. The nine left of ruling R48's ten are not used |
| DP | Sealed source faults are counted and repaired by rule | Inside the seal, a fault in a row of the trait set's files no longer stops a job with code 22 or code 24. It is counted and repaired, in the source module and in the bundle's receiver alike, before either makes its own count. An author with several profile rows that agree on all five traits to within one point keeps one row, and an author whose rows disagree is dropped. A comment's time is read as Unix seconds, whole or with a fraction, as Unix milliseconds where the value is a thousand times too large for seconds, or as an ISO date. A comment with an empty author, community or id, with an author of `[deleted]` or `[removed]`, or with a time that reads as none of these, is dropped. A repeated comment id keeps its first row. A trait value that is not a number and not in the runner's missing set, or that lies outside 0 to 100, counts as missing. An absent or doubled column still stops the job, and so does rule DJ's check of the scale: a trait with no values, or with fewer than one value in ten above 1, stops it with code 24. This amends rule DJ's steps 2 and 3 and the runner's own checks. Step 1 stands |
| DQ | Sealed reader jobs run in parts | People are split into ten parts by the first four bytes of SHA-256 of their key, read as a big-endian number, modulo ten. An entry names the parts its invocation does, in order. A part is all or nothing: a person's readings enter the tables only when her whole part is done, and an invocation's tables cover the people of the parts it finished. After each part the job reads its own CPU time and stops itself cleanly, with those tables, if what is left of its cap is under one and a half times its slowest part so far. It keeps the same margin against its wall alarm. The installed limits stand: 20,000 CPU-seconds an invocation, two threads, the alarm, and the launcher's receipt as it is. A job's first invocation is part 0 alone. The launcher's elapsed time for it, times two, bounds a part's CPU cost, and the next invocation names as many parts as fit in two thirds of the cap at that cost. If part 0 ends without its tables in less elapsed time than the cap allows on two threads, CPU was not the cause: the row reports that and stops. Each invocation's tables go through the gate as now, with ruling R48 section 4's three forms. Outside the seal, invocations are pooled only where the gate released them in the same form: by Fisher's z with weights of n minus 3, and each rotated set the same way, with the same rotated sets in every invocation by the bundle's seed rule. A released figure that is not a correlation is not pooled: it is reported for each invocation. The sealed lane runs one job at a time, in this order: TMP4; TMP5's part 0; TMP6's part 0; then further invocations of TMP5 and TMP6 in turn, each started only if it can finish before the drain |
| DR | A described moment | For row LGH9's described moments and nothing else, this changes three clauses, with the curator's approval: amendment CO's "Only tables over groups of laughs leave a sealed job", amendment DM's "No table keyed by speaker leaves a job", and the clause of ruling R48's class P under which "rows and texts are not copied into the record". A laugh in a public meeting recording may be described by times in seconds, counts, acoustic measures and who did what, with speakers named A, B and C inside the moment. No word that was spoken, no speaker code, no name and no meeting id is in a description. At most two moments for each sound group and set leave a job |
| DS | Sound for two more rows | Sound is opened for rows LGH8 and LGH9 on the two meeting sets, under amendment CO's terms as DR changes them, as DM opened it for LGH6 and RML1 |
| DT | A null and a replay beside every new row | Each row here that returns an estimate files its shuffle null beside it: the row's point estimate, with no interval, on 200 shuffles. What is shuffled is the outcome: a person's values across her days (SAD1, PBK2, NKY1, DRV2), a rater's decisions across her dates (GAT3, GAT4), a laugher's joined marks across her laughs (LGH8). Each such row is replayed independently before it lands, as row LAG2 was. A sealed row's null is the rotated-heads row its bundle already makes, and it has no other |

## 3. Rows

Every row lands with a report in ruling R48's seven parts. No row reads a demographic column, and no analysis by sex is made.

### TMP4. The checks, counted by author (the handoff's S1, first part; amendment DP)

- **Build.** A new entry beside `week8_tmp2_counts_dn.py`, under the staged alias for the two archives. It never stops on a fault in a row. It applies DP's repairs and counts authors.
- **Counts returned.** Only counts of authors, each through the gate under rule DJ's step 6 as it stands. A count the gate withholds is reported as withheld. No count of rows, no band, no year and no date leaves the seal.
  1. Authors in the profile table.
  2. Authors with more than one profile row.
  3. Authors with a comment whose time reads as Unix seconds; as milliseconds; as a date; as none of these (four counts).
  4. Authors with a repeated comment id.
  5. Authors with a trait value that is not a number and not in the runner's missing set; authors with a trait value outside 0 to 100 (two counts).
  6. After the repairs: authors with all five traits.
  7. After the repairs: authors that rule DJ's step 5 keeps.
- **What it is for.** The record of what DP repaired, and the three checks the handoff named: keys, times and missing values. The data collection thread's note of 28 November has what the provider says in public on each, and none of it settles them. Row TMP5 does not read these counts: its go rule is inside the seal. TMP5's part 0 starts when this row exits with code 0.
- **Sealed runs.** One, under the installed cap. The earlier count job stopped at code 22 before it could show its cost.
- **Limit sentence.** The counts say what the files hold and not why. The source has no readme. A withheld count says only that the gate withheld it.
- **Prior art.** The set's paper counts 10,288 authors in one place and 10,228 in another, and its data page shows 10,295 profile rows. It reports Big Five scores for 1,608 authors where one of its own tables has 1,652, and the data page's counts for single traits run from 1,588 to 1,608 (Gjurković and others 2021). Repeated rows are the likely cause (the analyst's inference), which is the fault at the second of the five places the source module raises code 22.

### TMP5. The sealed trait job on the repaired files (S1, second part; rule DJ, amendments DP and DQ)

- **As row TMP2 registers it**, with the engine's second bundle and a rotated-heads row in every table, on the files as DP repairs them, in parts.
- **Its first step, inside the seal.** After the repairs the job counts the authors that rule DJ's step 5 keeps, over all ten parts. If there are fewer than 300 (the analyst's threshold), it stops with a code of its own that the runner does not yet use, and the row is void.
- **Added, as a description.** Inside the seal, for each output, the reliability of an author's mean: her kept comments are split in two by the parity of a hash of the comment id, the two half means are correlated across the authors with two or more kept comments, and the figure is stepped up by Spearman-Brown. One number for each output leaves the seal. Outside, each cell gets its ceiling under an assumed trait reliability of 0.80, stated as an assumption, and its bound (the upper end of its interval over its ceiling). This split-half form was not tried in a made world. The engine's card TP81 answers the same question for the recalled-event writers with a different form, because those writers have two or three reports each.
- **Registered.** As TMP2.
- **Sealed runs.** Part 0, then at most two more invocations.
- **Limit sentence.** As TMP2's: the scores are people's own reports of several tests, mapped to percentiles, from people who chose to post them, and a rule can miss a community.

### TMP6. The conversation job, in parts (S1, third part; row TMP3 as registered; amendment DQ)

- **Why.** TMP3 ended with exit 137 after 9,009 seconds on two threads, which is about its reservation of 18,000 CPU-seconds. The likely cause is the CPU limit (the analyst's reading; the receipts name none). A memory kill gives the same exit code.
- **Part 0 first.** If it ends with its tables, the later parts follow as DQ has it. If it ends without them in less elapsed time than the cap allows, the cause was not CPU, and that is this row's report.
- **Registered.** As TMP3.
- **Sealed runs.** At most three.
- **Limit sentence.** As TMP3's: the reader was taught on writing, and these are spoken turns as a machine wrote them down.

### SAD1. Sadness while a shortfall holds steady (S2, first question)

- **Data.** Every admitted diary whose days can be put in order, by date or by study day, with a sadness item (sad, down, depressed, gloomy) and a rated shortfall item in one of these families. Belonging: lonely, excluded; connected and part of the company, reversed. Competence: failure; mastered challenges, good at this, productive and useful, reversed. Autonomy: against own will; own way and chose doing, reversed. Respect: respected, admired and appreciated, reversed. From the record, 0063, 0060, 0056 and 0057 can enter now. 0070 and 0072 enter only if row ADM3 finds an order of days in their files, which the record does not show. Every diary ADM3 binds enters by the same rule.
- **Not in the test.** Days marked only by a yes or no stressor (0003, 0060 and 0072 hold such fields). A run of such days was not tried in a made world, so those runs are filed as a description.
- **Days.** Where a diary asks several times a day, a day's value is the mean of its prompts, and a day needs two or more.
- **Runs and the operator.** A run is three or more consecutive days on which the shortfall item, standardized inside the person, is 0.5 or more above her own mean, with every day within 0.75 of the run's first day. On run days, sadness (standardized inside the person, with each study day's mean taken away) is fitted with a term for each run, the day's shortfall, and steps for the second day, the third day, and the fourth day or later. Intervals come from 2,000 whole-person draws.
- **Pooling.** One estimate for each diary and item pair with 100 runs or more, filed as a description. Pairs are pooled by family and then over all families, by inverse variance, from 2,000 whole-person draws, as PBK1 was pooled.
- **Guesses.** His: sadness is a running total ("Doesn't sadness have to have an integral?"), so it rises across the days of a run. The Theory and Research thread's: it rises and then fades as the reference comes down. Rivals: it holds; it fades.
- **How it is read.** From the pool over all families, by the third day's step. A rise is called only if its interval lies wholly above 0.10, and a fade only if it lies wholly below minus 0.10. Anything else is undecided: the made worlds never showed "holds". A rise is his guess and the first half of the Theory and Research thread's, because this row cannot tell a running total from one whose reference moves. The family pools are filed beside the verdict and say where it comes from. The fade after a rise is filed as a description, from runs of five days or more in diaries of twenty days or more.
- **Pre-flight.** Every range here covers all four settings tried: with and without a fall in reports over a diary's first days, and with and without noise shared between the two items. In made diaries where sadness only follows the day's shortfall, the plain rule (the third day's step clears zero) called a rise in 5 to 13 of 100 runs, because picking runs on a noisy report makes a run's first day read low. Asking the step to clear 0.10 brought a rise or a fade to 0 to 2 of 100. Under that rule a running total was called a rise in 100 of 100 runs, a running total with a moving reference in 95 to 97 (eight days a person) and 67 to 74 (thirty days), and a fade with no running total was called a fade in 98 to 100. "Holds" was called in 0 runs of any world: the step's half width was 0.11 to 0.17 against a margin of 0.10. A fade after a rise was seen in 58 to 73 of 100 runs with thirty days a person and in 0 with eight, where a run of five days is rare. With thirty days it was also called in 4 to 10 of 100 runs where sadness only follows the day's shortfall, which is why the row files it as a description. The made diary of 1,500 people and eight days gave about 242 runs (`pf_steady.py`).
- **Limit sentence.** A report that holds steady is not a need held steady: the report has its own noise, and people choose what to report. Bad feeling reads higher on the first days of any diary. The floor of 0.10 was set on made diaries, and a noisier report could give a larger false step.
- **Prior art.** In 166 couples over six weeks, bad mood faded by the second day of most stressors, though not of arguments (Bolger and others 1989, read through a summary). A week's pile-up of stressors added to a day's bad feeling beyond that day's own (Schilling and Diehl 2014). First reports of bad states run high (Shrout and others 2018).
- **What changes in the engine.** Whether SADNESS's row carries a running total.

### PBK2. Interest beside play as sadness rises (S2, second question)

- **Data.** Diaries with a sadness item, an anxious item, an interest item and a play item on one answer scale: 0057 and 0056 (the appraisals of intellectual stimulation and of fun), and 0070 (enthusiastic; the silly event; nervous stands in for anxious, and the row says so). 0072 is filed as a description, since its nearest item is lively. Every diary row ADM3 binds with all four.
- **The operator.** Each item is centred on the person's own mean and left in its own units. Each of play and interest is fitted on sadness and anxious together, with one weight for all people, as the made world did it. Filed for each diary and pooled as PBK1 pooled: play's anxious weight minus its sadness weight (PBK1's statistic, in PBK1's own form); the same for interest; and the comparison, which is play's sadness weight times interest's anxious weight, minus interest's sadness weight times play's anxious weight. With all four weights negative, a comparison above zero means that play's fall with sadness, set against its fall with anxious, is larger than interest's.
- **Guesses.** His switch: play falls more than interest. The Theory and Research thread's rival: both fall alike.
- **How it is read.** By the comparison's sign and interval, and only where both outcomes' anxious weights clear zero and are negative. Where they do not, the diary cannot answer and is filed so. Above zero: relative to its fall with anxious, play's fall with sadness is larger than interest's. That is his switch in the only form these diaries can show. Below zero: the reverse, in the same relative sense. Neither says which item falls more in plain units. An interval across zero is undecided, since "alike" has no margin here. Raw slopes and slopes in standard units are not read.
- **Pre-flight.** In made diaries where play and interest fall alike with sadness but the play item is narrower, noisier or often at its floor, the difference of raw slopes called a difference in 99 to 100 of 100 runs and the difference of slopes in standard units in 20 to 100. The registered comparison did so in 3 to 10 of 100, and in 3 to 6 where neither item falls with anxious. It found a planted larger fall for play (0.45 against 0.15) in 99 to 100 of 100 runs, and a small one (0.35 against 0.25) in 39 to 63. Where neither item falls with anxious it found the larger planted difference in 1 to 4, which is no power. It answers only relative to anxious. Where play was made to fall three times as steeply with anxious as interest does: with both falling alike with sadness it read interest as falling more in 100 of 100 runs; with the small switch truly there it read the same wrong way in 92 to 100; and with the larger switch truly there it called play in only 1 to 6 (`pf_switch.py`).
- **Limit sentence.** One item stands for interest and one for play, and in two of the diaries both are appraisals of a single meeting with someone. The comparison is relative to how each item falls with anxious, and it reads the wrong way if play answers anxious much more steeply than interest does.
- **Prior art.** No study was found that compares the slopes of interest and of amusement on sadness inside people. In daily life, anhedonic patients showed a lower level of good feeling and not a changed response to events (Heininga and others 2019).
- **What changes in the engine.** PLAY's switch.

### NKY1. Which feeling answers which need, in diaries (the analyst's; the people's side of the engine's card TP82)

- **Data.** A diary can rank needs only if it binds two or more need families. From the record those are 0072 (two items a need: mastered challenges and failure; own way and against own will; connected and excluded) and 0063 (good at this, chose doing, appreciated, part of the company). Every diary row ADM3 binds with two or more families enters. 0070 (Competence only), 0056 and 0057 (Respect only) and 0060 (lonely; its intellect and duty items rate the situation and have no family) are filed as single weights, a description. Feelings: sad or down; angry; afraid, anxious or nervous; interested (enthusiastic, inspired, curious).
- **The operator.** Inside a person, with everything standardized, each feeling is fitted on all the bound need items at once (an item is reversed where a higher answer means the need is met). Where a need has two items (0072), the two are averaged, the weights are corrected for the items' noise from their correlation inside the person, and then scaled back by the square root of each need's reliability. Intervals come from 2,000 whole-person draws. Diaries are pooled by need family, by inverse variance.
- **Guesses.** His: sadness answers every need alike ("But sadness cares about drops in anything."). His: interest answers Competence alone ("It is exclusively focused on competence."). Print's: sadness answers relatedness most and anger answers autonomy most (Pirrone and others 2023, 141 couples).
- **How it is read.** A need is a feeling's key in a diary if its weight is the largest and its gap to the next clears zero. If no need leads, the row says so and no more: weights that look alike are what a bad day alone gives, so "alike" and "alone" cannot be shown here. Print's line on sadness holds if relatedness leads. His can only lose here: it loses if any one need leads, and if none does it stands unshown. His line on interest holds if Competence leads, and the word "alone" in it cannot be scored.
- **Pre-flight.** In made diaries where a bad day lifts every shortfall and every feeling and no feeling answers any need, the registered forms called a lead for some need in at most 9 of 100 runs. But they called the weights equal in 88 to 100 and never called them all zero (0), so "alike" cannot be told from no key at all. Where sadness answered three needs alike and the competence item was the noisier, the form with one item a need called a false lead in 5 to 6 of 100 runs. With two items a need, the plain correction for noise overcorrected the noisier need and called it the lead in up to 25; scaled back by the square root of each need's reliability it did so in at most 1. Where anger answered autonomy alone it was found in 100 of 100 runs, and where sadness answered relatedness most, in 93 to 100 (`pf_needkeys.py`).
- **Limit sentence.** Need items and feeling items are answered in one sitting, and a bad day lifts them all. A noisier need item gets a smaller weight. Two diaries carry the ranking.
- **Prior art.** Daily competence, autonomy and relatedness each predicted daily well-being over two weeks (Reis and others 2000). Most need diaries score good and bad feeling as two sums, so they cannot say which feeling answers which need.
- **What changes in the engine.** A check from people for the keys-on column the engine's card TP82 proposes.

### GAT3. Ambition and intelligence, by what other raters saw (S3, first part)

- **Data.** GAT2's source. Bind the partner's id and, if the keyed file holds it, the liking rating. As far as the analyst knows the set's public file names them `pid` and `like`; the keyed file decides. If the file holds no partner id, consensus ratings cannot be made, and rows GAT3 and GAT4 are void and say so.
- **The operator.** For each partner and each of ambition, intelligence and attractiveness, the consensus rating. A linear probability of yes with a term for each rater, on the three consensus ratings together (model B). Model L, a description: B plus the rater's own liking rating. Intervals from 2,000 whole-rater draws, and again from 2,000 whole-partner draws. A term is clear only if both intervals exclude zero.
- **Guesses.** His: rank draws ("Lust cares about status, and pride cares about competence."), so ambition's weight is clear and positive. The Theory and Research thread's: status is read as a cue to competence, so intelligence is clear and ambition is not. The results thread's: neither draws beyond liking. Here that is scored as neither clear in model B, without liking held, because holding liking took away about two thirds of a true weight in the made world.
- **How it is read.** By model B. Ambition clear and positive: his. Intelligence clear and ambition not: the cue reading, or intelligence alone, which this form cannot tell apart. Neither clear: the results thread's. Model L is not read for a verdict.
- **Pre-flight.** In made speed dates where only looks and chemistry drew a yes, and a rater who liked a partner rated her higher on everything, the rater's own ratings called both ambition and intelligence a draw in 100 of 100 runs. Consensus ratings, with and without that halo, called a given one of the two clear of zero in 2 to 6 of 100 runs from whole-rater draws and in 2 to 6 from whole-partner draws, about what such intervals give by chance; the row asks for both kinds, which can only call fewer. Where one of the two did draw a yes, consensus ratings found it in 100 of 100 runs under either kind of draw. Holding the rater's own liking cut a true weight from 0.032 to 0.011 for intelligence and from 0.033 to 0.011 for ambition, so a form with liking held is read as a description. Where ambition counted only as a sign of intelligence, the form gave ambition 0.002 and intelligence 0.033; where intelligence alone drew a yes it gave 0.001 and 0.032. The two made worlds look the same in this form, so it cannot tell a cue from no weight at all. In the cue world ambition was still called a draw in 5 to 15 of 100 runs, which is the rate at which his reading can be called when it is false in that way (`pf_rank.py`).
- **Limit sentence.** Ambition as four minutes show it is not rank. A consensus rating is what a partner showed to everyone, so a draw that depends on the pair is missed.
- **Prior art.** The set's own paper fits its models by sex and without the liking rating, so it has no pooled figure to match (Fisman and others 2006).
- **What changes in the engine.** LUST's key, which the engine's own output cannot test.

### GAT4. The bend again, with a curve that can bend (S3, second part)

- **GAT2's form, for the record.** One logistic fit over all dates, of yes on the rater's own rating of the partner in standard units, its square, a hinge scaled the same way, and the rater's yes rate on her other dates (`week7_gat2.py`).
- **The operator.** A linear probability of yes with a term for each rater, on a natural cubic spline (four degrees of freedom; knots at the lowest value, the quartiles and the highest) in the consensus rating of the partner's ambition, plus the edge: the larger of zero and that rating minus the rater's rating of herself. A second fit does the same for intelligence. Intervals as in GAT3, and an edge is clear only if both exclude zero.
- **Beside it, as descriptions.** The same fit with the rater's own rating of the partner in place of the consensus. And GAT2's own logistic fit with the spline in place of its square, which was not tried in a made world.
- **Guess (the analyst's).** Under the curve the edge no longer clears zero, for ambition or for intelligence. Rival: it stays clear and negative.
- **Pre-flight.** In made dates where a partner's ambition had plain diminishing returns and no edge mattered, a straight line with a hinge at the rater's own level (a linear probability with a term for each rater; simpler than GAT2's own fit, which was not rebuilt in a made world) called an edge in 17 to 77 of 100 runs. With a curve that can bend, the hinge was called in 5 to 6 of 100 runs on the rater's own ratings and in 1 to 9 on consensus ratings. Where a planted edge was disliked, the consensus form found it in 96 to 99 of 100 runs and the own-rating form in 66 to 75. Each range covers both halo settings and both kinds of draw (`pf_rank.py`).
- **Limit sentence.** The edge compares other people's rating of a partner with a rater's rating of herself, on scales that people use differently.
- **Prior art.** A squared term can call a bend that is not there, which is why two-line and flexible forms are used (Simonsohn 2018). With a term for each rater, the two-line test is the same fit as a straight line with a hinge, so it is not run.

### LGH8. Voicing and joiners with equal windows (S4, first part; amendment DS)

- **Data.** LGH6's laughs and held-out speakers on both meeting sets.
- **The operator.** For every laugh, the voiced share is measured on the first half second from its start, with LGH6's frames and pitch rule. A laugh is kept if it lasts half a second or more and no other speaker's laugh starts in that half second. The outcome is whether another speaker's laugh starts in the second and a half after the window. The model is LGH6's, inside a laugher, with the laugh's length added. The same with a window of 0.3 seconds is filed beside it. LGH6's three held-out models are kept.
- **Guesses.** The results thread's: with equal windows the sign returns to zero or to positive. Rival: voiced laughs do draw fewer joiners.
- **How it is read.** A clear negative estimate at half a second in both sets stands: voiced laughs draw fewer joiners, and the windows did not make LGH6's result. A zero or a positive estimate means that LGH6's result is not shown. It says no more than that, because a funnier moment pushes every form upward.
- **Pre-flight.** In made laughs where voicing changes nothing, a window's first 150 milliseconds read as unvoiced and joiners come in about half a second after the start, LGH6's form read minus 0.035 with 52 laughers and minus 0.039 with 184, and called voiced laughs worse at drawing joiners in 95 and 99 of 100 runs. Where joins come at any time it was not fooled (1 and 0 of 100). An equal window by itself was fooled the other way in that second world, because voiced laughs last longer and so have longer to be joined: it called them better in 14 to 43 of 100 runs. With a fixed stretch after the window in which a join counts, and the laugh's length held, the form was wrong in 3 to 12 of 100 runs across both worlds, both sizes and both windows. With early joins and a window of half a second it kept 78% of the laughs and saw a planted effect in 100 of 100 runs when voiced laughs drew more joiners and in 90 to 99 when they drew fewer; at 0.3 seconds the second figure fell to 54 to 77. Where a funnier moment raised both voicing and joining and nothing else was planted, the registered form at half a second still called voiced laughs better in 37 to 78 of 100 runs (`pf_window.py`).
- **Limit sentence.** A funnier moment makes a laugh more voiced and more joined, and no window removes that. Only laughs still alone at the window's end are in the study.
- **Prior art.** Laughs that overlap are longer and more voiced, more so the more people join, and joiners come in about half a second after the start (Truong and Trouvain 2012, abstract). So voicing measured after a join is partly its result.
- **What changes in the engine.** What the laughter rows can claim.

### LGH9. The sound groups, each with two described moments (S4, second part; amendments DR and DS)

- **Build.** LGH1's acoustic profile again on both meeting sets, with every component's share and profile in the report (class P). This also rebuilds the grouping tables that the pass over held results found missing for LGH1 on the second set and for LGH5.
- **Moments.** For each component, the two laughs with the highest membership that come from different meetings. Each is described by DR: minutes into the meeting; who held the floor in the ten seconds before, as A, B or C; whether the laugher was that person; the laugh's length, bursts and voiced share; how many others laughed within three seconds, and after how many milliseconds each; whether speech ran over it.
- **Registered.** Nothing. It is a description the curator asked for: "You need to be more descriptive about the laughs".
- **Limit sentence.** Two moments show what a group can look like, not what it usually looks like.

### DRV2. The gates, with a rating that varies (repairs DRV1)

- DRV1's form on both status diaries, with each rating itself, centred on the person, in place of the flag for its top three tenths. This form was not tried in a made world, so the row is filed as a description and scores no guess. The limit sentence is DRV1's, with one more: most anxiety ratings sit at the floor.

### ADM3. Bind the prospective diaries (the analyst's)

- For each of the seventeen diaries the atlas routes list with one example pair: the full list of feeling items, need items and event fields, each put in a family; people; days a person and prompts a day (medians); whether its days can be put in order, and by what; and the number of runs row SAD1 would find. The same figures for every diary already bound, which the record lacks. Each newly bound diary enters the lattices of SAD1, PBK2 and NKY1 by their own data rules.

### ATL3. The rest of the atlas (the analyst's)

- ATL2 replayed 416 of its 970 registered cells before its allowance ran out, and 141 of those agreed in eight or more of ten splits. This row runs the 554 it did not reach, in ATL2's order and form, as far as its allowance goes, and says how many it reached.
- **Added, as a description.** For each source: across its cells, the correlation between the two halves' estimates, averaged over the ten splits and stepped up by Spearman-Brown. It is given for the cells this row runs, and for ATL2's cells where its checkpoints hold the half estimates. No verdict rests on it.
- **Limit sentence.** ATL2's, with one more: the figure across cells can be high because cells differ in scale.

### REC1. The record (the analyst's)

- **Ruling numbers.** `PACKET.md` is not edited. In `CLAIMS.md` and every other record the gear does not pin, a cite of R48 for a set point becomes *the curator's line of 25 November on set points (superseded by ruling R50)*, and a cite of R49 becomes *the curator's question of 26 November on PLAY's switch*. Rows SLD5, SLD7 and ADP1 tested the line of 25 November and are not relabelled as tests of R50.
- **LGH7's class.** LGH7's result on the second meeting set is class P. These lines call it internal or restricted and are corrected: `FINDINGS.md` lines 189 and 191; `TODO.md` line 39; `docs/STATE.md` line 39; `results/phase_2_4_stage_15/CLAIMS.md` line 2182; the Week 8 results `README.md` line 39; `OPS_LOG` line 43; `LGH7_MEETING_ROLE_RETURN.md` line 5; the week's `LGH7.md`; `docs/records/UNCLASSIFIED.md` line 1455; and any other line a search for either word beside LGH7 finds. Where the week's `LGH6.md` and `RML1.md` say the set keeps restricted handling, they add that this is amendment CO's handling of sound and that the result's class is P.
- **MNG1.** Its two counts are relabelled: episodes joined, and of those the episodes with a valid rating and weight.
- **A tag.** `CLAIMS.md` tags the TMP2 source rehearsal with LGH6's lane. It is the handoff's S1.
- **DRV1.** Its report says that its anxiety flag was constant.

## 4. Opens when (counted as zero hours)

| What | Waits on | Owner |
|---|---|---|
| SAD1 and NKY1 on a diary built for needs (1,102 people, ten days, open data) | admission of the set of Neubauer and others 2020, and only if its files hold a sadness item and not only sums | the data collection thread |
| The first check of a need reading against a need score | admission of the need-support set the source list already names, which the data collection thread has in progress | the data collection thread |
| NKY1 and SAD1 on a diary with seven daily need ratings | admission of the set the data collection thread added on 28 November (osf.io/bwr2a) | the data collection thread |
| BMP1 again | the provider's crosswalk of planes | the data collection thread |
| LGH7 on the first meeting set | a role binding | the data collection thread |
| TMP5 with the provider's own account of the faults | the held delivery's own documents, which the data agent is quoting in a hand-off of 28 November | the data collection thread |
| SAD1 on yes or no stressor days, and on the long panel's daily diaries | a made world for that form of a run | the implementation thread |
| DRV2 as a test | a made world for its rating form | the implementation thread |

## 5. Order, the standing queue, and what to drop

1. At once: amendment DO's gear and DP's review; then ADM3 and REC1.
2. The sealed lane, one job at a time, in DQ's order: TMP4; TMP5's part 0; TMP6's part 0; then further invocations in turn.
3. Builds, in this order: LGH8, GAT3, GAT4, SAD1, PBK2, NKY1, DRV2, LGH9.
4. ATL3 behind everything else, in free slots.

**The standing queue.** Every row above is on it. A free slot beside a row that can run is a fault, written in the return's first line. An empty queue is reported in that line with the hour it emptied. Nothing here waits on a question to the curator. Where the addendum leaves a choice open, take the reading that claims less and write the choice in the row.

**If time runs short, drop in this order:** ATL3's cells past its allowance; LGH9's second set; DRV2.

## 6. Guesses before data

The analyst's. Each is a direction with its rival.

| Row | Guess | Rival |
|---|---|---|
| TMP5 | No cell passes its rotated bar in part 0; the pooled run has at most five | More than five |
| SAD1 | In the pool over families, neither a rise nor a fade clears the floor | A rise or a fade is clear |
| PBK2 | Where a diary can answer, the comparison is above zero | Below zero, or undecided |
| NKY1 | Anger answers autonomy most where both are bound; sadness answers Belonging most | No need leads |
| GAT3 | Intelligence is clear and ambition is not | Ambition is clear |
| GAT4 | The edge no longer clears zero | It stays clear and negative |
| LGH8 | At half a second the estimate does not clear zero on the negative side in the second set | It is clear and negative in both sets |

## 7. The return

`docs/exchange/WEEK8_RETURN.md`, pushed when a row lands and at least every six hours.

1. The first line: whether the ready list is empty beside a free slot, and why; and the hour the queue emptied, if it has.
2. One line a row: its verdict word, its numbers, its limit sentence, its report's path.
3. A table of row status: landed, running, can run, or blocked and on whom.
4. TMP4's counts as the gate released them, with each withheld count named as withheld.
5. For each sealed invocation: the parts it named and the parts it finished, the launcher's elapsed time, its exit code, and what the gate released.
6. ADM3's table of days, prompts, order of days and runs for every diary.
7. The digest of held results, with this addendum's sealed rows added.

## 8. Limits of this addendum

- A sealed part's cost is unknown until each part 0 has run, and the sealed lane runs one job at a time. The pooled runs will most likely be short of ten parts, and each report says how many it has.
- The diary rows rest on single items. Row ADM3's table is the first place the record will say how many days and prompts each diary has, so the count of runs is not known before it.
- Nothing here can separate a funnier moment from a voiced laugh, ambition from rank, or a cue to intelligence from intelligence alone. PBK2 answers only relative to anxious.
- Five forms are filed as descriptions because no made world tried them: DRV2's rating form, SAD1's yes or no stressor days, GAT4's logistic fit with a spline, TMP5's split-half ceiling, and ATL3's figure across cells.
- This addendum does not fill a day of the agent's work. More rows need more admitted data, which is section 4.
