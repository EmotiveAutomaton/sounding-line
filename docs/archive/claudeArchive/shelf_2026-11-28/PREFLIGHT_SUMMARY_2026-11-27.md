# Pre-flight summary, 27 November 2026 (Round 37, two days of rapid studies)

*Written by the implementation thread. Every figure below is built by `summary37.py` from the tables in `PREFLIGHT_2026-11-27.zip`, through the same code that fills the two sheets (`fill37.py`). Each script was run twice with identical output. A made world is a small invented data set in which the answer is known because it was planted.*

## What the made worlds changed

### pf_heads.py (Engine; card TP61, amendment CU)

Made worlds of 500 authors, forty runs each, at five and at twenty posts a half. Where authors differ only in style and no need is planted, the trained heads' match led the ISO band in 24 of 40 runs at five posts and the ROT band in none; where that style is strong along a few directions, in 10 of 40 and none. So a band of plain random heads calls a lead with nothing there, and the verdict is read against the ROT band (amendment CU). In those worlds the trained heads' repeat sat below both bands' medians (0.55 against 0.57), because heads that read content pick up what changes from post to post. Where style alone lay along the trained heads, with no need planted, the repeat led both bands in every run and the match led the ROT band in every run at five posts: a lead over ROT shows that the heads read what differs between writers, not that it is a need. With needs planted, the repeat led both bands in every run and the match led the ROT band in 39 of 40 at five posts. At twenty posts the match was at its ceiling (0.9995) and led nothing, so the match is read at the smallest k. The repeat of the highest need led in only 4 to 6 of 40 runs with needs planted, and in 13 to 19 when style alone lay along the heads: a tie on ask (a) is weak, and a lead on it would not show a need (the made world had six need groups; the card uses TP46's seven). For ask (d), a head tied to the outcome at 0.6 beat every one of 3,800 ISO null slopes in 39 of 40 runs, and a head with no tie sat near the 10th percentile of them.

**In the sheet:** The verdict is read against rotated copies of the trained heads. Plain random heads are filed beside them. Match is read at the smallest k. A tie on the highest-need repeat is weak.

### pf_content.py (Engine; card TP62)

Made worlds of 400 writers and 32 words, twelve runs a world with twenty null sets of each kind. Where the heads carry what the words differ in, and writers' style lies anywhere, the thread's pattern appeared in every run: the word was named from the trained outputs at 0.22 against 0.15 from rotated copies, and the writer at 0.20 against 0.23. Where the words differ only in directions the heads do not carry, the trained outputs named the word at chance (0.03) and the pattern never appeared. Where writers' style lies along the heads, the trained outputs beat the rotated copies on the writer in every run (0.54 against 0.41) and the pattern never appeared. So the two columns together tell the three worlds apart.

**In the sheet:** The card is kept as the handoff wrote it, read against rotated copies.

### pf_outside.py (Engine; card TP63)

Made worlds of 2,400 writers with a few short reports each and scores of reliability 0.5, forty runs a world. With nothing planted, the cell under test cleared the family bar in no run and its own interval left zero in 2 of 40. With a link of about 0.25 planted through one head, that cell cleared both bars and led its row and its column in every run. When a trait went with a part of style that no trained head carries, the cell read 0.00 and the null heads picked the trait up, which raised the family bar from 0.071 to 0.129. So the bars ask whether a head does better than a random direction, which is the question amendment CU puts, and a cell can clear zero without clearing them. The made world's bars came from plain random heads only. With nothing planted, some other cell of the table cleared the family bar in 3 of 40 runs.

**In the sheet:** Two bars from the null heads, a family bar and a cell bar, and the reading is against them.

### pf_marks.py (Engine; card TP65, amendment CW)

Made reports of two to fifteen sentences, marked by two readers who are each right four times in five; their kappa came to 0.46 to 0.47, which amendment CW calls weak. Forty runs a world. With nothing planted, an interval left zero in 2 to 3 of 40 runs. When the classes and the outputs both drift along a report and nothing else is planted, the contrast read as an effect in 15 to 24 of 40 runs without the sentence's place, and in 1 to 5 with the place held. A planted difference of 0.30 was found in every run, but it read 0.130 to 0.206, because wrong marks blur the classes. On sentences where both readers agree it read 0.265 to 0.293. So the place is held, a weak mark can still find an effect, and its size is read from the sentences both readers agree on.

**In the sheet:** The sentence's place in the report is held. The size is read on sentences where two readers agree.

### pf_order.py (Engine; card TP66)

Made texts at two lengths (two or three sentences; four to twelve), 1,500 loss texts and 1,500 others, forty runs a world. With nothing planted the registered quantity cleared zero in 1 of 40 runs at the short length and 0 at the long. With FEAR early and SADNESS late planted in loss texts it did so in every run at both lengths, so two or three sentences are enough for this operator when the order is there. When SADNESS rises along every text more steeply than FEAR does, loss or not, SADNESS's centre less FEAR's cleared zero by itself in every run, and the registered difference from other texts did so in 0 of 40 at the short length and 3 at the long. A shuffle of the sentences inside each text is not a fair null in that world: at the long length, the share of loss texts with FEAR highest in the first third and SADNESS highest in the last was 0.121, against 0.108 under the shuffle and 0.120 in other texts. So the comparison is with other texts, and the shuffle is filed as a description.

**In the sheet:** The registered quantity is the difference from other texts. The short arm runs on two or more sentences. The shuffle is a description.

### pf_blend.py, pf_blend2.py (Engine; card TP68)

Made worlds of 500 writers and 32 words in which every word also has subject matter of its own (thirty runs for the handoff's form; twenty runs a cell for the others). Where embarrassed was a pure blend, the handoff's bar still went against his claim in every run: the dedicated head beat the mix of the two outputs by 0.19. Two forms held up. The unfitted sum of SHAME and PLAY ranked first of the 45 pairs in 18 to 20 of 20 runs where the word held the blend, and in no run where it did not. With heavier subject matter it ranked first in 5 to 9 of 20 blend runs, and still in none of the others: first place supports the blend, and a lower place does not rule it out. The dedicated head's gain over the 29 outputs was above every covered word's gain in every run where the word had a direction of its own, with the blend or without it, and in 3 to 5 of 20 runs where it had none. The made world had five covered words, which gives one run in six by chance; the card's list is about three times as long. The made world's yardstick used a default penalty and not the PRIDE head's. A plain difference in level between two words on one output cleared zero in 8 to 12 of 20 runs with nothing planted on that output, so no such difference is read. A change inside a text, as in ask (a), takes each word's own level out.

**In the sheet:** The handoff's bar is filed as a description. His claim is scored on whether the unfitted pair ranks first of 45, and the engine's question on a yardstick of ten words the outputs already cover.

### pf_groups.py, pf_groups2.py (Engine; card TP70)

Made worlds of 800 authors with 25 texts each, twenty runs a world: heads alike by construction or not, and texts that hold three groups or none. Pairs of tags read one at a time drew at least one false pair in 55% of runs or more in every world and under either null, so pairs are a description. With heads alike by construction and no groups in the text, plain random heads read 2.60 to 2.70 components and called the true grouping in every run. Rotated copies read 0.05 to 0.15 components there, and called the true grouping in 0 to 1 of 20 runs; in the plain world with no groups, in 1. With three groups planted in the text, the grouping's statistic lay above its ROT band in 20 and 18 of 20 runs for texts and in 14 and 19 for author means, and a wrong grouping of the same sizes did so in 1 to 3 of 20 across all worlds. A partly wrong grouping, with two of the three planted groups merged, also lay above its band in 10 to 20 of 20 runs where groups were planted. So a grouping above its band holds some of the structure and is not thereby the right one, and which grouping is right is read from the comparison between them. The count against rotated copies read 1.35 to 1.55 where three groups were planted, so it is a floor. The reading of which tags go together from the kept components agreed with the planted groups at 0.58 to 0.70 on the adjusted Rand index when the heads were alike, and at 0.27 or less when they were not, so it is a description.

**In the sheet:** The count is by components against rotated copies, each named grouping gets one statistic, and pairs are a description.

### pf_loss.py, pf_loss2.py, pf_loss3.py (Sounding Line; rows SLD5 and SLD7)

Made panels with a comparison group and a score whose stable part is about a third of its variance (assumed; the record gives no reliability for the three items), 200 runs a world, at the death group's size (80 people) and at the pooled size (207), everyone at all three waves. With nothing planted the rule said "falls and stays" in 0% and 1.5% of runs. With a lasting drop of 0.30 planted, about the size row SLD2 reported for a spouse's death, it said so in 40.5% of runs at the death group's size and 82.5% at the pooled size. With a drop that comes back it said "comes back" in 40.5% and 82.5%, and "falls and stays" in 1.5% and 0.5%. So for the death group alone the rule misses a real lasting drop more often than it finds one, and the pooled groups carry the test. The second form read minus 0.17 and minus 0.17 where the loss groups had only been lower all along, clear of zero in 34% and 61.5% of runs, while the registered form read 0.00 and 0.01 there. That is why the second form is a description. When a dip came before the loss and nothing after, the registered form read a rise of 0.22 and 0.20. The check before the loss caught that dip in 29% and 58% of runs when the later-loss group was as large as the loss group, and in 16.5% and 12.5% when it had 30 people. When a dip came before a lasting drop, the registered form saw only 0.10 of the 0.30. So the three figures are read together, and a small later-loss group makes the check weak.

**In the sheet:** A new verdict rule, the two loss groups pooled beside each, the second form demoted to a description, and the check before the loss kept.

### pf_kind.py, pf_kind2.py (Sounding Line; row SLD6)

Made diaries of 1,800 people and eight days with a floor under the feeling score, 100 runs a world, by SLD3's operator on the days named above. With nothing planted an effect cleared zero in 0 to 7 of 100 runs and a contrast in 2 to 3. A simpler form, the slope on the trait with her level held, cleared zero in 52 of 100 runs for a trait that also raises her level, which is why SLD3's operator is kept. With a trait that also raises her level, and raises the response to every kind by a quarter of its mean size for each standard deviation of the true trait, the operator found it in 29 of 100 runs for conflict (about 480 people supported), 8 for overload (about 180) and 5 for something that happened to someone close (about 54). With a trait that leaves her level alone and does so for conflict only, it found the effect on conflict in 71 of 100 runs and the contrast in 13. So the contrast that would tell the map from print is close to blind at this size.

**In the sheet:** SLD3's operator is kept and the row is filed as estimates. The first diary is pooled in if row SLD8 binds it.

### pf_gap.py, pf_gap2.py (Sounding Line; rows LKG1 and LKG2)

Made worlds of about 770 speakers with two or more conversations, 200 runs a world; that count follows the set's own paper, in which over half of the speakers had two or more. With no gauge bias, and people who differ in how they use the scale and in how likable they are, the gap's repeat read 0.17 and cleared zero in every run. With her own liking held it read 0.07 and cleared zero in 82.5% of runs. With no differences in scale use either, the repeat still cleared zero in 52.5% of runs, because how likable she is enters every one of her gaps. A planted gauge bias moved the repeat only from 0.17 to 0.24. So a repeat is needed for the thread's guess and cannot confirm it. The moment estimate was run at assumed weights of 0.25, 0.5 and 0.75 where the true weight was 0.5. With nothing planted it cleared zero in 3.5% of runs at most. Against a planted spread of 0.16 it read 0.11 to 0.16, and cleared zero in 34.5% to 53% of runs. So a wrong weight moves it little, and it misses a real bias about as often as it finds one.

**In the sheet:** A repeat is scored as needed and not as shown. A moment estimate is filed as a description at three assumed weights.

### pf_join.py (Sounding Line; row LGH6)

Made meetings (60 meetings of about 110 laughs, 100 runs a world). With nothing planted the weight cleared zero in 1 to 2 of 100 runs. When voicing draws joiners it did so in every run. When a laugh only becomes more voiced once others have joined, a whole-laugh measure cleared zero in every run and the measure before a join in 2 to 5 of 100, which is why voicing is measured before a join. When the mood of the meeting or the funniness of the moment raises both voicing and joining, and voicing itself does nothing, the weight still cleared zero in every run, with level and earlier laughs held or not. So this row can speak against the claim and cannot confirm it.

**In the sheet:** Voicing is measured before anyone joins. The row is read as able to speak against the claim only.

### pf_room.py (Sounding Line; row RML1)

Made meetings (60 meetings of an hour in half minutes, 100 runs a world), each read with a clean level and with a level that laughter leaks into. With nothing planted a weight cleared zero in 2 to 7 of 100 runs. His switch, planted, was found in 97 to 99 of 100 runs, and the weight on the level, planted beside it, in 100. The relief rival, planted, was found in 87 to 100 of 100 runs, and his weight then cleared zero in at most 5. When laughs only come in runs and leak into the level, his weight cleared zero in 9 of 100 runs with the count of earlier laughs held, and the weight on the level read 0.046 without that count and 0.018 with it where nothing was planted, which works against the thread's guess and not for it. So the count of earlier laughs stays in the model, laughs are left out of the level, and a weight that clears zero only narrowly is filed as unresolved.

**In the sheet:** The count of earlier laughs is held and laughs are left out of the level.

### pf_accel.py, pf_accel2.py (Sounding Line; rows ACC1 and ADP1)

Made plays (3,000 players, thirty trials and twelve ratings each, 100 runs a world). With the standard model true and nothing added, the added term cleared zero in 4 of 100 runs, and in 5 when the fading was slow. A planted term of 0.02 was found in every run and read 0.019. A second form was tried and failed: free weights on the last three surprises showed the pattern plus, minus twice, plus in every run of the plain world, because any fading curve bends that way. It is the trap the addendum of 25 November warned of, and that form is not used. When good and bad surprises fade at different rates and the scale has a ceiling, the added term rose above zero in 15 of 100 runs with nothing planted (9 with different rates alone, 7 with a ceiling alone). In a second set of runs the same fit gave 16, 10 and 8, and the term fitted inside the two-rate model gave 10, 3 and 8 of 100, and still found the planted term in every run (`pf_accel2.py`). So the second fit takes out what different rates add, and a ceiling still leaves the term a little too easy to find. That is why the row asks for all three fits.

**In the sheet:** The free-weights form is dropped. The added term is fitted in the standard model and again inside the two-rate model.

### pf_accel.py (Sounding Line; row ADP1)

In the same made plays the two-rate model read no difference where there was none: it cleared zero in 0 of 100 runs with one rate, and in 0 with one rate and a ceiling on the scale. A planted difference of 0.35 between the two rates was found in every run, with or without the ceiling, and read 0.34.

**In the sheet:** The two-rate model is used as designed.

### pf_deriv.py (Sounding Line; row DRV1)

Made diaries of 1,500 people with six prompts a day for fourteen days and a standing rating of reliability 0.5, 100 runs a world. With nothing planted the quantity cleared zero in 5 of 100 runs, and in 7 when both feelings simply follow the size of the fall. With the gates planted it was found in 83 of 100 runs, but it read 0.025 where a rating with no noise read 0.51. The two status diaries are far smaller than the made one, so the row is filed as an estimate, and a null in it is not evidence.

**In the sheet:** The row is filed as an estimate and is first on the list of rows to drop after the two descriptions.

## The engine queue's hours

From `queue37.py`: counts of texts times seconds a text, with the speeds the engine's repository has recorded and four guesses of the analyst's (a standing mark by B and by C, one answer about a long opening, one about a long story).

| Job | Texts | Hours |
|---|---|---|
| Q27 | 43,021 | 10.8 |
| Q28 | 6,600 | 2.0 |
| Q32 | 3,500 | 2.0 |
| Q29 | 26,000 | 3.0 |
| Q31 | 76,000 | 9.8 |
| Q30 | 74,100 | 9.9 |
| G15 | 56,700 | 21.6 |
| The Spark's six sized jobs together | | 37.5 |

Jobs Q26 and Q34 are under an hour each and Q33 is timed on its first 1,000; none of the three is in the sum. G15 is the workstation's filler. Every job counts its texts and times its first 100 before it is sized, so these are a floor.

## What was not pre-flighted, and why

- Engine cards TP64, TP67, TP69 and TP74: operators already qualified (TP48's area under the curve) or plain differences of means.
- Engine cards TP73, TP75, TP76 and TP77: earlier registered forms, or agreement tables.
- Engine card TP79: its null is made from the data, by dealing the administrator flag at random among speakers.
- Sounding Line rows TMP2 and TMP3: the bundle's own rehearsal on invented histories is their fixture.
- Sounding Line rows LKG2, SLD8, SLD9, MNG1, LGH7, ATL2, LAG2, TWO3, ADM2 and BMP1: tables, rank correlations, nulls dealt from the data, or operators already qualified. TWO3 and BMP1 register no guess.
