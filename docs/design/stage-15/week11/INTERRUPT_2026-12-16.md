# Sounding Line, Stage 15, Week 11: interrupt sheet of 16 December 2026 (rows AQ2 and AQ3)

Written by the analyst on 16 December 2026, early morning Pacific. The sheet of 15 December (`SOUNDING_LINE_STAGE15_WEEK11_SHEET_2026-12-15.md`) stays the current sheet, with its addendum of the same day. This file adds two rows that run ahead of the queue, and is read beside them. It carries no questions for the curator. Syntheses marked "the analyst's" are the implementation thread's. Read at this repository's head `d5b54f4d6`.

## 0. Read first

**Why this exists.** An outside reader who works in active inference has put a question to the curator. In the results thread's paraphrase: two agents are equally badly off overall and differ in which need is unmet. What does each do next, would a model that tracks all five needs and keeps one number for valence choose the same, and what in human data would tell the two accounts apart? The results thread answered with three lines (`THEORY_HANDOFF_2026-12-16_ADDENDUM.md`, lines AQ1 to AQ3). Two are this repository's: AQ2, her next interaction in diary 0057, and AQ3, what she did next in the time-use diary. AQ1 is a made world and goes to the simulation repository as its version V33.

**The curator's words.** To the results thread on 16 December, 01:15 Pacific, as that note saves them: "kind of jumping the line, quickly running something, and then coming back with results". To this thread at 01:55 Pacific: "kind of just interrupt wherever we are currently and run this real quick".

**What is on record and is not rerun.** W11-RGE1-table-0057 (which feelings go with being criticised and with being ignored at the same interaction), W11-T91-rank-0057 (strength beyond two patterns), W11-U28-after and W11-U28-mirror (comfort and the next sadness rating), W11-U13-0057 and W11-U13-0056 (links within a need against links across needs), W11-U31-bind (the time-use join). The results note lists their figures. Nothing on record reads what she did next, and nothing reads the next interaction's feelings on the earlier interaction's six features.

**Sizing, in hours.** Six units, all CPU. No reader job, no new source, no change to the bundle: the one operator used, `ops/op_pairs.py`, is in the bundle and qualified. At the last leg's measured pace of 2.47 reports an hour, six reports are about two and a half hours of sessions. Compute is small: W11-U28-mirror, the nearest form on record, cost 35.6 CPU-seconds for two feelings. The fits here hold twelve columns where that one held two, and the analyst has not timed them.

**What was not done for this sheet.** No made world was built by the analyst and no fixture number appears here. Both rows are descriptions and return no word of support. Row AQ2's reading rule is wired through a small fixture inside its runner (section 3), which shows the wiring and not the rule's error rate. The error rate at the diary's size is the simulation's family D, which reads the level shares that AQ2-bind prints.

**Prior art.** No search was made for this sheet. Neither row is called new.

## 1. Amendment IG: the interrupt

1. The unit in hand finishes and files its report. No running process is stopped and no half-written report is dropped.
2. Then the six units of this sheet run ahead of every unit not yet started, fillers included, in the order of section 5.
3. Each report is committed when it lands and is not held for the set. AQ2-bind runs first because it is short and two things wait on its counts. The report wanted soonest after it is W11-AQ2-all.
4. If two CPU lanes are free, the AQ2 chain and the AQ3 chain run side by side. Reader lanes are not touched.
5. Then the queue of 15 December resumes where it stood. Its closing table of Friday 18 December, 20:00 Pacific, stands. The interrupt takes about two and a half hours out of that queue, and what falls off the far end falls off in the sheet's own drop order.
6. Reports are named W11-AQ2-bind and so on. If the registry needs a row id that starts with U, the agent uses UAQ2 and UAQ3 and says so in the first return.

## 2. Terms

- **Earlier report, later report.** The two interaction reports of one adjacent same-day pair, in the answered order (W11-U10-clock: "Answers date reports, not the underlying events.").
- **The six features.** `status_respected`, `comfort`, `status_criticised`, `status_sidelined`, `status_ignored`, `status_upstaged`, as `FEATURES` lists them in `week11_topup_diary.py`. The four unpleasant ones are the last four.
- **Floor.** The lowest level answered on a column.
- **Forward.** A feeling at the later report read on the six features of the earlier report, with the six features of the later report held. The feeling at the earlier report is not held.
- **Mirror.** The same fit with time reversed: a feeling at the earlier report read on the six features of the later report, with the six features of the earlier report held.
- **Forward less mirror.** The forward figure minus the mirror figure, with its interval from 200 paired draws of whole people, the same draws for both directions and separate strata for repeated copies, as `compare` does in `week11_r44_u28.py`.
- **Leg.** One half of the reading rule of row AQ2.

## 3. Row AQ2: her next interaction (diary 0057)

**Claim, the results note's.** The leftover keeps the shape of its source: after a criticism her next interaction leans to anger, and after being ignored or sidelined to feeling excluded or lonely, whichever event was the more unpleasant.

**Data.** Diary 0057, the adjacent same-day interaction pairs of row U28 on the answered clock. W11-U28-mirror counts 20,905 pairs from 1,678 people for comfort and sadness. The count for the twelve feature columns may differ and is printed, not forced.

**The call.** The runner extends `adjacent` in `week11_r44_u28.py` from comfort and two feelings to the six features and the fourteen feelings, pairs made before completeness is tested, as that function's comment says. For a feeling F:

- forward: `operator.run(b_F, X, person, x_names=NAMES, contrasts=LEGS, linear=True)`, where X holds the six features of the earlier report and then the six of the later report;
- mirror: `operator.run(a_F, X, person, x_names=NAMES, contrasts=LEGS, linear=True)`, where X holds the six features of the later report and then the six of the earlier report;
- `NAMES` are `src_respected`, `src_comfort`, `src_criticised`, `src_sidelined`, `src_ignored`, `src_upstaged`, then the same six with `held_` in front;
- `LEGS = {'criticised_less_ignored': {'src_criticised': 1, 'src_ignored': -1}, 'criticised_less_sidelined': {'src_criticised': 1, 'src_sidelined': -1}}`.

The ordered form is read. The straight-line form is printed beside it for the size, as the operator's own note has it, and is never read for the rule.

**A new compare.** `compare` in `week11_r44_u28.py` reads one coefficient, `comfort`, and cannot be used as it is. The runner writes its own on the same plan. The ordered figure for a contrast is the operator's `contrast` entry. The operator returns no contrast for the straight-line form, so that figure is the difference of the two straight-line coefficients. Forward less mirror, in both forms, takes its interval from the 200 paired draws through the runner's `interval` helper, as U28-mirror does.

**When a leg cannot be read.** If the ordered fit comes back void for a feeling, or if any of the 200 paired draws is void (the rule `compare` already keeps: no interval is released from an incomplete set), that leg gets the words not estimable. The report then gives the operator's reason, how many draws completed, and the straight-line form, marked as not read. The straight-line form is not promoted to decide a leg.

**Reading rule.** The results note fixes it: "What counts is a double reversal in forward less mirror: criticised above ignored on next anger, and ignored or sidelined above criticised on next exclusion or loneliness. One leg alone does not count, since one number that carries would give it." This sheet pins it to figures (the pinning is the analyst's):

- Leg 1 holds when forward less mirror of `criticised_less_ignored` on `int_angry` has its whole interval above zero.
- Leg 2 holds when forward less mirror of `criticised_less_ignored` on `int_excluded` has its whole interval below zero.
- Three other forms of leg 2 are printed and marked secondary: the same contrast on `int_lonely`, and `criticised_less_sidelined` on `int_excluded` and on `int_lonely`. They do not count toward the rule, since four chances at a second leg are not one. If only a secondary form holds, the report says so in those words.
- The report gives one reading for each cut: double reversal, leg 1 only, leg 2 only, neither, or not estimable with the leg named. It gives no word of support for any account.

**Units.**

- **AQ2-bind.** Counts, no fit. (1) Adjacent same-day pairs with all six features answered at both reports, and the people. (2) For each of the fourteen feelings, the pairs that also hold that feeling at both reports. (3) For each of the six features and for `int_angry`, `int_excluded` and `int_lonely`, the share of answers at each level, and the floor. These shares are printed in full, since the simulation's made diaries are built from them. (4) The count for AQ2-clean: pairs whose later report has all four unpleasant features at the floor, and pairs whose earlier report has. (5) The count for AQ2-other: among the same-day adjacent pairs, those in which both reports name a kind of partner (the first answered of `diary.PARTNERS`, as `clock.pairs` reads the kind), split into same kind and different kind. No such count is on record: the 15,360 pairs of W11-U10-clock are pairs of the same kind inside a window of one day.
- **AQ2-all.** The call above on all pairs. Point fits, forward and mirror, for all fourteen feelings, as one table. The 200 paired draws for `int_angry`, `int_excluded` and `int_lonely` only. The reading.
- **AQ2-clean.** The same on the pairs in which the report whose feeling is read has none of the four unpleasant features above its floor: the later report for the forward fit, the earlier report for the mirror. The four columns that are constant in the held set are left out of it. The reflected cut for the mirror is the analyst's: the note's cut, taken on the later report for both directions, would leave the mirror with no source, since its four source columns would sit at the floor. The two directions then rest on different pairs and different held columns: the forward fit holds `held_respected` and `held_comfort` of the later report, and the mirror holds the same two of the earlier report. The runner keeps the two sets of rows apart and draws the same people for both. A drawn person with rows in one set only gives rows to that direction only. The report prints both counts.
- **AQ2-other.** The same as AQ2-all on the pairs whose two reports name different kinds of partner. It runs only if AQ2-bind counts at least 3,000 such pairs with all twelve columns answered (the threshold is the analyst's). Otherwise the report gives the count and stops.

**Fixture in the runner.** Three made frames of 400 people by 12 reports on one day each, seed 0, 40 paired draws. Each feature is a five-level answer with 60% at the floor, drawn independently in (i) and (ii). A feeling is a hidden line cut into five levels, with half of the answers at the floor for anger and 70% for feeling excluded. The hidden line is 0.8 times the report's own unpleasantness (the level of criticism plus 0.3 times the level of being ignored), plus what carries, plus standard normal noise. (i) One number carries: 0.5 times the earlier report's unpleasantness, into both feelings. (ii) Typed: 0.5 times the earlier level of criticism into anger, and 0.5 times the earlier level of being ignored into feeling excluded. (iii) Nothing carries, and each feature repeats across adjacent reports at a correlation of .5. The reading must come out leg 1 only in (i) and double reversal in (ii), and must not come out double reversal in (iii). If it does not, the unit stops and reports the three tables. The agent does not tune the made frames until they pass.

**Guess, the results thread's.** One leg: the first near .06, the second under .01.

**Limit sentence, in every AQ2 report.** Both occasions are self-reported, and answers date reports, not the underlying events. A double reversal would say that something typed carries from one interaction to the next. It would not part the theory from an account that tracks five needs, since that account predicts a typed leftover too. One leg is what one carried number gives. No made world calibrated this description when it ran. AQ2-other adds: the diary records the kind of partner and not who, so two different friends count as the same partner.

**What changes in the engine, the results note's.** A double reversal means the state kept between turns must hold which channel is open. One leg or none leaves that state as it is.

## 4. Row AQ3: what she did next (the time-use diary)

**Why, the results note's.** The question asks what each would do next, and this is the one held source that logs it.

**Data.** The rated episodes of `episodes()` in `week11_r44_survey.py`: 121,644 episodes from 41,295 people (W11-U31-bind), each rated 0 to 6 on happy, sad, stress, pain, tired and meaning, with the kinds that row U31 codes (company, alone, skilled, television, body). The Activity file gives every activity of her diary day in order.

**Units.**

- **AQ3-bind.** Counts, no fit. The next activity of a rated episode is the row of the same case and year whose `TUACTIVITY_N` is one higher, and the activity before is the row one lower. (1) Rated episodes with a next activity held, and with an activity before held. (2) Of those, the ones whose next activity has companions that `classify` can read, by the family of the next activity, since the Who file is empty for some families. The same for the activity before. (3) Whether the Activity file holds a start time for each rated episode, and under which field name. (4) The matched pairs: inside one person, pairs of rated episodes with the same happy rating in which one has the higher sad rating and the other the higher stress rating. Pairs and people, and then the pairs in which both episodes have a next activity with readable companions. The same for the activity before. (5) People with two or more rated episodes that have a next activity held.
 Decision: if the next activity is held with its code, companions and start time, the files bind. If the matched pairs of count (4), forward, number 500 or more, AQ3-next runs both of its forms. If the files bind and the pairs number under 500, AQ3-next runs form B alone and says that form A lacked support. If a file does not bind, the unit names it, stops, and the need goes to the data collection thread. The figure of 500 is the analyst's.
- **AQ3-next.** A description in two forms. No direction is registered.
 Form A, the matched pairs, raw. In the pairs of count (4): the share next with other people after the sadder episode, minus that share after the more stressed episode. The same for each of the other four kinds of next activity. The band is 1,000 shuffles of the six ratings, as one row, across her own rated episodes, with the pairs formed again each time, read at the 2.5th and 97.5th percentiles. The mirror is the same on the activity before. Form A holds the happy rating and nothing else. The note asks for the current activity's family and the clock hour to be held in those pairs; too few pairs would be left if they were matched on both, so the holding is done in form B. That split is the analyst's.
 Form B, the fit inside the person, with the note's holding. For each of the five kinds: `operator.run(y, X, person, x_names=NAMES, contrasts={'sad_less_stress': {'sad': 1, 'stress': -1}}, linear=True)`, where y is 1 if the next activity is of that kind and 0 if not. X holds, in this order: the six ratings of the current episode, named `happy`, `sad`, `stress`, `tired`, `pain`, `meaning`; the current episode's `company_now` and `alone_now`; one indicator column for each family of the current activity but the most common one, which is the reference (families under 500 rated episodes pooled into one column); and the clock hour of the current episode's start in six bands of four hours, the first band left out as the reference. The current episode's skilled, television and body kinds are not entered, since they are read off the activity code and the family columns carry them. Before any fit the runner takes the differences inside the person, checks their rank, and drops any column that is constant or a copy of others, naming it in the report. A yes or no outcome is two ordered levels, which the operator takes. The band is 200 shuffles of the six rating columns together across her own episodes, the held columns and y staying. The runner does this shuffle itself: the operator's own `n_shuffle` moves every column of X and is not used. The mirror takes y from the activity before.
 Each form prints, for each kind: forward, mirror, forward less mirror, the band, and the words inside the band or outside the band. Next with other people is the kind the note names first and is printed first. With five kinds, one outside its band by chance alone is expected in about one run in four, and the report says so.

**Reading, the results note's.** One number says equal happiness, same next step. Shape says the kind of bad feeling goes with the kind of next step.

**Limit sentence, in every AQ3 report.** Feelings were rated the next day. A feeling can be about what is coming, which the mirror answers only in part. Sad and stressed are kinds of feeling, not needs. A day's schedule scripts much of what follows. Unknown or conflicting companions are missing, and the figures describe the rated sample, unweighted.

## 5. Order, and what drops

Order: AQ2-bind, AQ2-all, AQ3-bind, AQ2-clean, AQ2-other, AQ3-next. With two CPU lanes free: AQ2-bind, AQ2-all, AQ2-clean and AQ2-other in one, AQ3-bind and AQ3-next in the other.

If the interrupt must be cut short, the results note's order applies: AQ3-next goes first (AQ3-bind stays), then AQ2's second and third cuts. Between those two the sheet drops AQ2-other before AQ2-clean, which is the analyst's order. AQ2-bind and AQ2-all are never dropped.

Opens when: AQ2-other, when AQ2-bind counts 3,000 pairs. AQ3-next, when AQ3-bind binds. Both belong to this repository and neither waits on anyone else.

## 6. Before data

- AQ2, the results thread's guess: one leg. The first leg near .06, the second under .01.
- AQ3: no direction is registered by anyone.
- The analyst registers nothing further.

## 7. The return

With the first report: a status table of the six units (landed, running, runnable, or blocked with its owner), and the row ids used.

With each report as it lands, a block of at most twelve lines in plain words that could be sent to an outside reader as it stands: what was counted and on how many pairs and people; for AQ2 the two legs with their intervals in both forms, and the reading; for AQ3 the forward less mirror for next with other people against its band; and the limit sentence in full. No name of a person outside the project, and no machine, network or storage name, appears in any report.

## 8. Limits

- These are descriptions on self-reports. Neither row has a made world at its own size, so neither can say how often its pattern appears with nothing there. The simulation's family D is built to answer that for AQ2 and has not run.
- Row AQ2 reads features of an interaction, which stand in for needs. The record's own limit on W11-U13: "Features stand in for needs."
- Neither row separates the theory from an account that tracks five needs and keeps one number for valence. They separate one number carrying forward from something typed carrying forward. A choice that bears on no need is what would separate the first two, and no held diary guarantees one.
- The threshold of 3,000 pairs, the figure of 500 matched pairs, the choice of the primary second leg and the reflected cut of AQ2-clean are the analyst's, and the curator may strike any of them.
