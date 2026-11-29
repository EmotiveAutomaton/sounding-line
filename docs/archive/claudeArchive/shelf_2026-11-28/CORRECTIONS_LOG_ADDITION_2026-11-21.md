# Corrections log, addition of 21 November 2026 (implementation thread)

*Filed as its own document, as on 19 and 20 November: two threads write the shared log, so the theory thread merges this addition into `claude/CORRECTIONS_LOG.md` at its next round. Until then this file is the entry.*

## 21 November 2026, implementation thread (the engine's person and teacher packet; Sounding Line's person rows)

*Written by the implementation thread. Five helpers on a cheaper model were used: two digests of the repositories since the last packets, one extract of the curator's turns in the theory thread, one writer of fixture code from the analyst's specification (three rounds), and one independent checker. A sixth, asked to save the handoff from the shelf to a file, had no access to the shelf and did nothing. The analyst read the Round 34 handoff first-hand. The curator's turns of 20 and 21 November were read through the helper's verbatim extract and the analyst's own searches of the saved text, and not in full. The repositories' records since 20 November were read through the two digests, with one spot check. The pre-flight is constructed worlds only (`PREFLIGHT_2026-11-21.zip`). Every quotation of the curator was checked by script against the saved text of his turns.*

**Corrected after delivery (the packets of 20 November, found by the programs' agents or by their records).**

| Document | Topic | Corrected to | Class | How found |
|---|---|---|---|---|
| Sounding Line packet, amendment AX | Put three tables in one sealed job. It said a table with a missing variable is skipped and said nothing of a table with too little support | Both runs on the joined folders ended with the study's exit 12 and released no table, so three legs of the handoff had no answer. Amendment BM: a failed table is dropped and named, the others are written, and each table family is its own job | design | Sounding Line's disposition record, through the digest |
| Engine packet, card TP31 | The known-group bar (change marked in 85% of reports collected as events) was written for whole reports. The list the same packet specified was built from single sentences | Reader B marked change in 72.1% and 68.7% of sentences and did not qualify to teach. Amendment BJ restates the check at the level of the text, with the words exempt from it fixed before any figure by word is seen | design | The engine's record; the handoff's leg 8 |
| Engine packet, card TP34 | The second table's quiet floor was the 95th percentile over neutral forum comments. An output with no stand-in there has a floor of zero | Every word tied. Amendment BK standardizes each output over the chat situations themselves | design | The engine's record |
| Engine packet, card TP33 | A lift check that needs several windows a page, on pages that mostly have one | The result was degenerate. Restated for pages with five or more windows | design | The engine's record |
| Sounding Line packet, row D3 | Asked for the same held-out split as the original choice code, which had none | Each player's last eligible repeat play is held out (amendment BE) | design | The agent's question of 20 November |
| Sounding Line packet, table D5.s | Gave a direction and left open whether the comparison is within a person | Within a person, with support counted and the all-reports comparison beside it (amendment BF) | design | The agent's question |
| Sounding Line packet, laughter rows | Left open whose laugh it is when two people are speaking | A laugh with two or more candidate targets is out of the primary, with counts filed (amendment BG) | design | The agent's question |
| Engine packet, workstation lane | Assumed the workstation's training library could use its GPU | It could not. The ladder moved to the Spark under the packet's own fallback | data | The engine's record |

**Found in other threads' documents while reading for this delivery.**

| Document | Topic | Corrected to | Class |
|---|---|---|---|
| Round 34 handoff, legs 2 and 3 | Ask for the stability of a person's slopes and a one-dial verdict without the repository's earlier record | The reactivity cards of 17 and 18 November found the same slopes unsupported at a fixed odd and even reliability floor on the large status diary, with no verdict. Today's rows use an estimator that needs no floor, run the long diary first, and say so | scope |
| Round 34 handoff, leg 2 | Registers that slopes add to means and spreads when picking a person out | In made worlds where slopes truly differed by half their mean, that row landed in at most 14 of 100. It is kept, and a miss is declared uninformative | design |
| Round 34 handoff, leg 1 | Registers that need-tag departures add to a style baseline | In made worlds the row sees tags only when they repeat between halves well above 0.3 | design |
| The facts sheet on the shelf | Still the edition of 19 November, 07:00 | Flagged again. The setup thread keeps that file | data |

**Caught before delivery, by pre-flight or in the analyst's own review.**
- **An adjustment that shared an error between its halves.** The first level-adjusted slope variance met its bar in 12 of 20 short worlds with a floor and nothing planted (the helper's report; that run's file was not kept). Each half's slope carries its own baseline with a minus sign, and the other half's adjusted slope subtracted a multiple of that same baseline (design).
- **A repair that lost its power.** The second form shared no error and was noise where people did not differ in spread, because it inverted a matrix that was near singular. Spread now enters only when it repeats (design).
- **A comparison of unlike arms.** The first ranking fixture compared a weighted arm with an unweighted one and read plus 0.10 to plus 0.41 with nothing in the slopes (the helper's report; file not kept). With like arms, a weighted distance lowered the rate whenever a set was added. Matching is now by a likelihood score (design).
- **A bar that moved with the number of slopes.** The one-dial bar was first written on the share the first factor carries. With two slopes and no correlation that share is already one half. The bar is now on the correlation (design).
- **A retyped table.** The helper's second report retyped its table and one cell was wrong, which showed because four shares summed to 1.04 (the helper's report; the saved file was right). Tables are now copied from the saved file, and the checker compared every figure with it (arithmetic).

**Independent check before delivery.** One checker on a cheaper model, 46 tool calls, no network. It compared 166 fixture numbers with the saved tables (163 matched; the others were one rounding in two places and a run time), read both fixture scripts, wrote and ran worlds of its own, checked 16 claims about the repositories (10 held, 5 failed, 1 could not be verified) and the handoff's eight legs against the packets. It returned 16 findings: 7 errors, 7 weaknesses and 2 groups of small items. All were fixed before filing but one, named last.

| Finding | Class | Fix |
|---|---|---|
| The packet said the two halves' errors are independent. That is false when a state lasts for days, and odd and even days share every such state. In the checker's world of slopes that run in spells, with nothing personal, the bar was met in 52 and 37 of 100 worlds on odd and even days and in 28 and 8 on first and second halves | design | Halves are split in time, with odd and even days beside. The limit travels with the row |
| People who differ only in how bad their events are met the bar in 45 and 88 of 100 worlds, and the dial read one in 7 and 45 | design | Nothing in these diaries separates the two. The outcome sentences now say so |
| The script's undecided reading had no branch in the packet | design | Added |
| The share divided by the mean slope, so a slope whose mean is below zero always read flat | arithmetic | The absolute mean, in the packet and the script. The saved table did not change |
| PLAY's pooled row: one of the two filed rows it meant to pool ran the other way round, one diary was counted twice, and one lists no fear or sadness item | data | The row says which filed estimate enters, which diary is run again and which is void |
| The writing logs' plain pause test was already in the repository and had not been detected | data | The earlier row is cited. The new row is the same question in a plainer form, read beside it, and the second writing-log row is a test only if the first lands |
| Three queue names in the engine packet were already in use | design | Renamed |
| The long student diary lists a general anxious item, and the packet used only the one about schoolwork | data | The general item is primary |
| The one-dial bar was restated on the correlation without saying so in the row. The pride row put two items in place of the handoff's without saying so. An inconclusive result was described as finding nothing | scope | Each said in place |
| The long made diary has more prompts a half than the long student diary lists | design | Stated as optimistic |
| The operator's text left out the script's fallbacks, the people and weights for a pair of slopes, the diaries' member numbers and what carries over from the earlier cards | design | Added |
| The engine's card did not say that style readings are departures | design | Added |
| The packet chose the temporary root's disk without saying it changed what the curator had suggested | scope | Said in the amendment |
| Four first-round figures here and in the summary had no saved file behind them | data | Marked as from the helper's reports |
| Small: a rounding in two places, a run time, a status line that read as a decision left with the curator, a drop list that named one job twice | mixed | Each corrected |
| Not changed: the checker read the engine packet's name for the second machine as a machine name. Yesterday's engine packet used the same words and was filed with them | scope | Left as it is, and named here |

**What this says.**
- A job that returns several things must say what happens to the rest when one fails.
- A bar's unit is part of the bar. Eighty-five percent of reports and 85% of sentences are different bars.
- Write out where each error term goes before trusting an estimator built on split halves. The fixture caught this one, and a line of algebra would have caught it sooner.
- Show that a registered row can land before registering it. One of today's cannot, and it is better to say so now than to read its miss as a result.
- A helper's retyped table is not the file.
- Split a diary in time when the claim is about a trait. Interleaved halves share every state that lasts a day.
- Look in the repository for an earlier row before writing a new one. Two of today's rows already existed in some form.
- A person's slope and how bad her events are cannot be told apart without a rating of the event. No estimator fixes that, so the result has to say it.

## 21 November 2026, afternoon (the two addenda)

*Three more helpers on a cheaper model: one digest of both repositories, the fixture writer again, and one independent checker. The analyst read the fixture's saved table and one section of Sounding Line's return first-hand.*

**Corrected after delivery (this morning's packets).**

| Document | Topic | Corrected to | Class | How found |
|---|---|---|---|---|
| Sounding Line packet, section 9 | Gave rows WLG1 and WLG2 an allowance and did not say where it sat against the spent writing-family budget | Amendment BO, by the curator: each row has its own 10,000 CPU-seconds | scope | The agent's question |
| Sounding Line packet, prediction for WLG1 | Guessed the plain pause ratio would miss its bar, as the earlier row had | It landed at 3.257 (interval 2.834 to 4.186). The earlier miss was its form | design | The return |
| Both packets, the teacher check | The analyst guessed the restated check would pass | Reader B missed it again, at 78.6% and 83.2% against 85% | design | The engine's record |
| Sounding Line packet, row PST3 | Limited to pairs of unpleasant slopes | No such pair qualified, and the stable slopes were mostly pleasant. Row PST6 describes those | scope | The return |

**Caught before delivery of the addenda, by the checker (12 findings, all fixed).** A card that split 32 words into two sides by a table that sorts only ten. A branch that needed a variance no record holds. Two jobs that broke the memory rule for the largest reader without amending it. A job reused under a name that already has a blocked receipt. A sentence that said a tried interval changed nothing when it raised one count by 13 in 100. A one-dial row without branches for undecided or no pair. A qualification tolerance tighter than the fixture's own noise.

**What this says.** The morning's rows went from packet to ledger in about four hours, so a day's packet is now too small for this repository by a wide margin. And real diaries gave intervals no made world produced, which the fixture cannot explain and a description row now goes to look at.

## 21 November 2026, second addendum

*Four more helpers on a cheaper model: a digest of both repositories, a scan of the open diary collection's public item lists, and one independent checker; the fixture writer's late report matched its saved table.*

**Corrected after delivery (the afternoon addenda).**

| Document | Topic | Corrected to | Class | How found |
|---|---|---|---|---|
| Both afternoon addenda | Sized to fill a day | Sounding Line's went from filing to commit in under two hours, on under 200 CPU-seconds. Building a row on an admitted diary is no longer what takes time; admitting a diary is, at about a day for six by the record | scope | The curator; the digest |
| Engine addendum, card TP42 | Guessed no saved source had 200 authors across two dates, and said nothing would be run on the count | The blog corpus has 5,530 such authors. Card TP43 runs on it | data | The engine's record |
| Engine addendum, card TP41 | Guessed could not say | It passed, at 0.188 (interval 0.141 to 0.227) | design | The engine's record |

**Caught before delivery by the checker (13 findings, all fixed).** A diary commissioned whose licence this repository records as unresolved. Files to be fetched from authors' pages that could never match the store's copies. A diary called the longest that is not, and whose two study periods a split in time would have straddled. Two items read as feelings that are about regulating a feeling, and a sadness item on a different time frame. A card that mixed two readers' features across authors. Three bars a null could pass: stability across days carried by a writer's subjects, stability across feelings carried by site and length, and a pool that counted slopes already held. An amendment letter and a job name already in use.

**What this says.** Size from what limits the work. For this repository that is now admission, not building or computing. And a public item list names an item without saying what it asks: three of the items chosen from lists were not what their names suggested.
