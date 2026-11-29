# Corrections log, addition of 22 November 2026 (implementation thread)

*Filed as its own document, as on the last three days: two threads write the shared log, so the theory thread merges this addition into `claude/CORRECTIONS_LOG.md` at its next round. Until then this file is the entry.*

## 22 November 2026, implementation thread (the engine's week; Sounding Line's Week 7)

*Written by the implementation thread. Helpers on a cheaper model: two digests of the repositories since 21 November, one lookup of older legs in the earlier handoffs and spec sheets, two writers of fixture code from the analyst's specifications (one of them over three rounds), two independent checkers, and one helper that confirmed the fixes. The analyst read first-hand the Round 35 handoff, the curator's turn of 22 November in the theory thread in full, and every fixture table. The repositories' records were read through the digests, with two spot checks. The pre-flight is made worlds only (`PREFLIGHT_2026-11-22.zip`). Every quotation of the curator was checked by script against the saved text of his turn.*

**Corrected after delivery (the spec sheets and addenda of 21 November, found by the programs' records or by this packet's pre-flight).**

| Document | Topic | Corrected to | Class | How found |
|---|---|---|---|---|
| Engine second addendum, card TP43 | Cleared each tag of style and subject post by post, and registered that tags add beyond style and topic | That clearing removes almost nothing when one post's readings are noisy. Tags that were only a second reading of a writer's style passed the Tags step in 76 to 100 of every 100 made worlds, wherever the baseline left room. TP43 showed that the tags repeat across days and add to matching, and no more. Amendment CP | design | This packet's pre-flight |
| Sounding Line second addendum | Sized for a night, with a guess of three of six diaries admitted by morning | Five were through in two and a half hours and the sixth in part, on about 100 CPU-seconds | scope | The digest |
| Sounding Line second addendum, member 0010 | A family rule that needed the codebook to give a midpoint for the event rating | The codebook gives none and the diary's event rows were void. Row TRX1 uses a fixed cut that needs no midpoint | design | The digest |
| Sounding Line second addendum, member 0049 | Said effort is not how good the event was, and did not say on which prompts an effort slope is fitted | The agent held it for the curator. This packet proposes the prompts that endorse helping, as a description, with his approval in the delivering message | scope | The digest; the checker |
| Sounding Line second addendum, row PST9 | A pool by inverse variance over diaries | One diary carried 36 to nearly all of the weight. The row said it was a picture first; it is not more than that | design | The digest |
| Both of yesterday's first addenda | Sized for a day | Sounding Line's ran in under two hours | scope | The curator |

**Found in other threads' documents while reading for this delivery.**

| Document | Topic | Corrected to | Class |
|---|---|---|---|
| Round 35 handoff, section 1 | "The model's own numbers found a person beyond style and topic, across dates." | Not shown, for the reason in the first row above. What was found is a reading that repeats across dates | design |
| Round 35 handoff, leg PA1 | Registers that the step grows with the number of posts read | In made worlds with tags that were a writer's own, the step rose and then fell to zero as the baseline neared certainty, and never grew from 5 posts to 40. Read only where the baseline is far from full | design |
| Round 35 handoff, leg PA4 | Asks for the product of a trait with an event | The plain product was above zero in 100 of 100 made worlds with nothing planted and the feeling at the bottom of its scale. With the person's own level as a covariate, 3 to 100. Row TRX1 takes the level between halves | design |
| Round 35 handoff, leg TG4 | Playfulness after stress has fallen, against her usual | Above zero in 100 of 100 made worlds with no rebound. The row holds the stress of the moment | design |
| Round 35 handoff, leg GM2 | A person who refuses one item refuses many, as a mark of a rule | True in every made world, with a rule or without | design |
| Round 35 handoff, legs PA5, GM1 to GM3 and CU2 | Marked phase 0 | Their sources are on the bulk store and not in the temporary root. They open when the store is back. One of them has rights recorded as unresolved | data |
| Round 35 handoff, leg VO1 | Counts the meeting recordings among the sound in hand | The repository holds their marks and not their sound | data |
| Round 35 handoff, leg DS6 | A teacher qualifies at the level two readers agree with each other | A sentence mark cannot agree with a rating as two ratings agree. The bar is set at half the human figure, and that reading is the analyst's | scope |

**Caught before delivery, by pre-flight or in the analyst's own review.**
- **An adjustment that adjusts nothing.** The first repair for card TP45 took principal components of style and topic and let a component in only if it repeated between halves. With few posts none entered, nothing was adjusted, and the bar was met in every null world. With 10 or 20 components of 50, 37 to 71% of the variance was left in every world (design).
- **A second repair that also failed, and a wrong conclusion drawn from it.** Composites of all 357 readings, built three ways, left 0.36 to 0.62 with nothing planted, and the analyst wrote that no adjustment could do the job at this size. The checker wrote one that left 0.00 to 0.06 at nothing in the same worlds. It is exact only where readings do not correlate: in the checker's later worlds, where they do, it left about minus 3.1 at nothing. The nearest of three further corrections, a factor fit, left minus 0.045 to 0.141 at nothing at 20 posts and 0.065 to 0.133 at 40. The card runs both as a description and registers nothing on them (design).
- **A step on leftover tags that was below zero everywhere.** Dropped with the adjustment (design).
- **Halves of a claim that cannot be counted.** Row SCR1's second half (design).
- **A product term made by a ceiling.** Row GAT1's first form found a product where there was none, in 17 to 100 of 100 worlds with ratings piled at the top. The bar now holds the squares (design).
- **Two tests for kinds that failed, and one test that could not fail.** The first asked for a dip between every pair of fitted groups and found no kinds in a world built with three. The second joined groups without a dip and found the three in 0 to 2 of 55, because uncommon kinds near a common one leave no dip. The first held-out test was above zero in every world where the mixture always found two or more groups. Row LGH1 files both counts, scores the held-out facts against shuffles, and gives no verdict on kinds (design).
- **A table in a form its fixture did not test.** Card TP45's Table 6 asked for a share for each tag. Both of the checker's scripts pool over the nineteen tags. The pooled share is now the one filed first, and single tags beside it (design).
- **Figures written from memory of a table.** Four in the Sounding Line sheet were corrected against the saved tables before the check (arithmetic).

**Independent check before delivery.** Two checkers on a cheaper model, one for each spec sheet, with no network, 65 and 79 tool calls. Between them they compared 385 fixture numbers with the saved tables (384 matched), read every fixture script, wrote breaking worlds of their own for three operators, checked 66 claims about the repositories (45 held, 15 failed, 6 could not be verified), every quotation of the curator (18 of 18 found) and every leg of the handoff. They returned 36 findings: 13 errors, 13 weaknesses and 10 groups of small items. All were fixed before filing but one, which the table names. A third helper then checked the fixes against the two reports and the saved tables, found 15 items left or new, and those were fixed too. After its report the engine sheet's checker ran four corrections in worlds with correlated readings (`chk_beyond2.py`). That table changed card TP45's Table 6 and is in the pre-flight summary.

| Finding | Class | Fix |
|---|---|---|
| The engine sheet said that no adjustment can show a reading beyond style and topic at this size. The checker wrote one that left 0.00 to 0.06 at nothing and 0.19 to 0.23 at a planted 0.2, where readings do not correlate | design | The conclusion is withdrawn. In the checker's later worlds with correlated readings that correction left about minus 3.1 at nothing, and a factor fit came nearest. Both run as a description and nothing is registered |
| The row for PRIDE and SHAME would have called one dial two. With answers that wander a step above the lowest value, or a dial that moves within the hour, it read two in 88 to 100 of 100 worlds with one dial | design | The bar is at two or more steps above lowest, where it read one in 100 of 100 in four of five such worlds |
| The trait operator reads clear below zero where less stable people truly swing more, in 42 and 77 of 100 worlds | design | A reading below zero is not interpreted, and the row says a true effect under about 0.1 can be hidden |
| The rebound row's one diary asks about stress once a day | data | Not used. The row runs on the inventory's diaries or is declared blind |
| The sealed conversation set does not mark laughs, its laughter field is a survey answer, and it has no rating of interest | data | The sealed halves wait on a check for marks. Enjoyment stands in for interest, and the row says so |
| The item read as time alone asks whether she has had an interaction since the last prompt | data | The row is restated on what the item asks |
| Member 0010 is a trial in two short periods, and its rating was voided as an event for a second reason | data | First period only, labelled an appraisal, as a small first run |
| Four bars a null could pass (a fifth, the tenth in the value survey, is now a marker and not a bar): the need with the most tags loses the most by count; not below for the standing words' tags; the same amount in every channel, at low power; a relative term that cannot be told from the rater's own rating | design | Each restated: against a placebo of the same size; above zero; inside a stated margin; as the part above her own rating |
| Two cards ordered before the outputs they need. A job given a new number that should keep its old one. A second build allowed to qualify at a gate | design | Reordered; the old number kept; the second build filed beside and barred |
| The week's bounds dropped the limits on threads, and did not lift the 19 November limit on opening sound | scope | Carried over, and lifted for three rows with the curator's approval in his message |
| The fixture for the four numbers of pride and shame was not in the row's own form | design | Said so. That row does not carry the verdict |
| Forms changed from the handoff's without saying so: the size of a need's drop in the news card; interest in the conversation set | scope | Each said in place, as the analyst's |
| Small: the reader behind one recorded speed is not named; a count and two names from memory; a register row said to be missing that exists; folders that are per wave; a machine name inside a quotation; drop lists with rows missing; a letter with two texts | mixed | Each corrected |
| Not changed: the price fixture fits steps of price and not log euros, and pairs odd items' refusals with even items' prices | design | Named in the row as a limit |
| Two scripts had no saved second run | arithmetic | The analyst ran both again; the tables were identical |

**What this says.**
- Clearing a reading of a noisy covariate does not clear it. With hundreds of noisy covariates the composites failed, and of the corrections that came near, one is exact only for uncorrelated readings and the other held at one number of posts and not at another. Say what was shown, which is that the reading repeats, and look for the rest in a design: a subject that is assigned, or an outside score.
- What a new reading adds to a strong baseline goes to zero as the baseline fills. It cannot carry a claim about growth.
- Check where a source sits before giving its leg a phase.
- Size from what limits the work. For Sounding Line that is tools it lacks, the store and sealed runs. For the engine it is one prompted reader.
- A form that reads above zero in every made world with nothing in it is not a weak test. It is no test, and the row should say so before it runs.
- Do not write that something cannot be done because three tries failed, nor that it can because a fourth worked in one kind of made world. The checker's fourth read zero where the readings were uncorrelated and minus 3 where they were not.
- A fixture whose zero is built in proves nothing about the zero. One dial read as never meeting itself because the made cuts could not overlap.
- Read the item's question, not its name. Three items today were not what their names said: alone, stressed, laughter.
