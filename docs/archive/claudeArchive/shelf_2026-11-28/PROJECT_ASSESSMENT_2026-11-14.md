# Project assessment, 14 November 2026

*Claude's level set for Abraham across the three repos, written in the theory thread. You asked for "a high level look at where we are". It follows the 9 November assessment and keeps its scoreboard. The theory's current picture is `claude/THEORY_PICTURE_2026-11-14.html`, and the theory itself is in the state file, `claude/THEORY_THREAD_STATE_2026-11-04.md`.*

*Corrected on the evening of 14 November (Round 18): the wording of the pause result, and the removal of the workshop recommendation and the decision date. Each change is marked where it sits. Round 18's trace of why the theory hasn't reached the engine is in `claude/THEORY_HANDOFF_2026-11-14_R18.md`, section 3.*

*Read this morning, read-only: Sounding Line at `08519a301` (14 November, 08:40 Pacific), Ghost at `2962c7098` (05:13), ToMpathy's engine branch at `d49be5f` (02:33) and its main branch at `29728fa`. Three helper agents on a cheaper model surveyed the repos, and I opened the source file behind every number in the tables. I can only see what's been pushed. "Built worlds" are Ghost's simulations: they show what a reader could tell apart in a world we constructed, and nothing about people.*

## Where we are

- **The machinery is sound and the records are honest about their limits.** What's been shown about people is narrow, and it's holding.
- **The engine moved.** On 9 November I wrote that it hadn't moved since 18 October. It has three commits since 11 November and its first measured scores: one clear pass, one near miss, and word matching is still the thing to beat.
- **Two results on people landed on 13 November and belong together.** How much a player's happiness moves with luck is a stable property of the player. The player's next choice follows where they stand more than how their luck has just run. No file in the repo joins the two.
- **The theory has outrun its test bed.** The parts that moved fastest in this thread (free energy, the marketplace, the kith index) have no human data source in any repo. That's the main gap now.
- **Ghost's maps are ahead of anything people's data can check,** and its original crash claim doesn't stand as written.

## The scoreboard

The 9 November table, with what's changed since that read. A row changes only when a primary on people lands or a built-world result replicates.

| Claim | Evidence now | Standing | Change |
|---|---|---|---|
| A writer is identifiable from how she produces | typing rhythm picks her out of 45 writers 98% of the time; 82% in galleries of 30 | holds, in one corpus and one interface | none; not re-read this round |
| Her choices carry little of her | a stable lean worth about a tenth of the variance | holds | none; not re-read |
| Model readers don't forecast individuals | lost to base rates even with her history; no improvement in nineteen families of per-writer models | holds for the open models tried | stronger. An encoder read stated motivations worse than word matching by 0.35, in two versions. In the engine, adding her history moved two scores by 0.001 and 0.003 |
| Pauses mark departures from autopilot | 0.038 [0.027, 0.052] across 35 writers | an association | none. A matched stranger's history carries a larger coefficient (0.103), which the record says "does not establish that donor history predicts better" |
| A revision's purpose can be read | 0.477 against a text-blind control at 0.232 on 616 revisions, then 0.4805 in the gated rerun. Chance with four options is 0.25 | holds, and it's narrow. Surface features of the edit read it better | none |
| The field's benchmarks leak | about a sixth of one task's validation pairs sit in the prior year's training data | holds | none; not re-read |
| Watching can't separate some accounts of a person, and a designed probe can | built worlds, exact readers | holds in its worlds | wider. A rule shows only under offers. A value that froze shows only after a breach. Low concern against low belief in control shows only once control arrives |
| Choosing what to look at next by expected information beats a fixed order | 0.065 nats per case | holds in its worlds | none |
| Generated content is "legible and empty" | no randomly built reader reproduces it | built worlds only | survives. The wider crash claim doesn't (see Ghost, below) |
| A real maker's goals or values can be read | never recovered | not shown | none. Both value readers failed their entry checks, and the engine's goal reader never ran |
| **New row.** A channel's trigger fit goes with how strong the reported emotion was | pooled 0.171 against a bar of 0.1, on 2,190 reports. RAGE 0.273 and DISGUST 0.205 clear. FEAR 0.028 doesn't | holds for two channels, on prompted self-report | new on the scoreboard |
| **New row.** A body set point moves with the world | the temperature people call neutral follows outdoor temperature more in naturally ventilated buildings: 0.305 [0.241, 0.371] against a bar of 0.1 | holds, observational | new on the scoreboard |
| **New row.** People defend a reference from below | first plays of a phone game: less risk the further below the starting score (0.260 [0.241, 0.280]); a surplus doesn't raise risk | holds on first plays. On repeat plays the pattern depends on which reference is used | new on the scoreboard |
| **New row.** How much feeling moves with luck is stable per person | 0.73 [0.65, 0.91] against a bar of 0.5; 15,463 people | holds under its measurement model | landed 13 November |
| **New row.** The next choice follows the level more than the slope | distance from the starting score beats recent luck by 0.091 [0.074, 0.111]; 5,167 people | holds as a comparison of coefficients | landed 13 November |
| **New row.** Typed against accepted, word by word | 0.806 against a baseline of 0.600 | cleared, for one 2021 suggestion model | the engine's first passing score |
| The five needs, the marketplace, Stress, Freedom, CARE and the kith index | no source. The mood instrument built to reach a need failed its planted-answer check | not shown on people | none |

## The theory against its tests

| Part of the theory | On people (Sounding Line) | In built worlds (Ghost) | In the engine (ToMpathy) |
|---|---|---|---|
| Channels and triggers | self-reports: RAGE and DISGUST clear their bars, FEAR doesn't. Shame against guilt is inconclusive (0.625 against a bar of 0.60) | trigger tables are told apart in about 4 events | an empty slot |
| Needs and set points | the five needs: nothing. The body: the thermal result. A game score: defended from below on first plays | band edge against centre works. A moving set point failed three repairs and a redesign | an empty slot |
| The marketplace | process only: pauses and typing. Values: both readers failed their entry checks | a rule shows only under offers and breaches | nothing |
| Stress and Freedom | nothing direct | count against total can't be told apart. The outlook shows only once control arrives | an empty slot |
| CARE and the kith index | nothing. No local source has closeness ratings | nothing | nothing |
| Attention | not tested as such | attention events add information | 0.568 against 0.551, just under its bar |
| Reading a maker's goals | word matching beat an encoder by 0.35, twice. Simple features of an edit beat the prior at naming its stated reason | probes beat watching | only the word-matching score exists (65% of 40) |

**A correction to the message I sent this morning.** Its version of this table said "nothing" for set points on people. That was wrong by omission: the thermal result and the first-play result were already in your record. The row above is the right one.

## Sounding Line: people's data

- **Stage 15, Week 5,** cutoff 15 November. One job is live, the chess scorer, about a fifth through. No chess estimate exists yet.
- **New on 13 November.**
  - Reactivity to luck: each play's twelve happiness ratings were fitted on recent luck, and a person's sensitivity was compared across plays. Stability 0.73 [0.65, 0.91] against a bar of 0.5, corrected for estimation noise, after three planted-answer worlds came back right.
  - The next choice: recent luck does steer it (0.047 [0.038, 0.057]), and distance above the starting score steers it more (0.139 in size [0.126, 0.153]). The difference is 0.091 [0.074, 0.111], past the bar of 0.05. Distance below the start did nothing in this cohort.
- **Already there, and it bears on those two.** An earlier card asked whether the accumulated level adds to the ratings. It improved held-out error by 0.93% [0.70%, 1.19%], just under its own 1% bar, so it reads inconclusive. The game's authors had ratings following recent expectations and prediction errors ([Rutledge 2014](https://doi.org/10.1073/pnas.1407535111)).
- **So:** feelings follow the slope and acts follow the level (*mine*). Four cards point that way and no file joins them. The level's share in feeling is small, and it isn't zero.
- **Failed or inconclusive this fortnight.** The encoder against word matching (failed, twice). Stance against event errors (0.007 against a bar of 0.1). Shame against guilt (inconclusive). Shared language and joining a laugh (inconclusive). The mood instrument's follow-up (failed its planted-answer check; a third repair was refused).
- **Under-attended.**
  1. Shame reports were rated more sudden than guilt reports (0.31 points [0.07, 0.55]), the one item of six that clears zero, and the direction a drop below forecast predicts. Nothing followed it up.
  2. On pauses, a matched stranger's history carries a larger coefficient than the writer's own (0.103 against 0.038). The record says this "does not establish that donor history predicts better", and no prediction comparison was run. Follow-up work has stayed inside the same corpus. *(Corrected 14 November, Round 18. This line first read "fits a writer's pauses better than her own", which overstated it.)*
  3. FEAR is the channel that keeps not clearing. Round 17's reading gives a reason to split the reports first: a drawn-out fear is leftover bound in FEAR's shape, and only a sudden one is the channel.
- **Health.** 1,467 records, 1,161 of them infrastructure by an agent's count. The repo's own reviewed scoreboard, new on 11 November, covers 12. The README says "no one outside this project has re-run these numbers".

## Ghost: built worlds

| The question | What came back |
|---|---|
| Can a reader tell a rule from a large price? | only with offers. At one buy offer in ten, a median of 330 steps. With none, never |
| A value that froze, or a rule held from the start? | arriving late: all 200 worlds unresolved. After a first breach: about 16 to 21 records |
| Low concern, or low belief in control? | right 13% of the time after an uncontrollable episode, 85% after one of each kind |
| Does a maker's own history help? | only when habits carry over. At three-quarters carry-over or more, always. At a quarter, never |
| Stress as a count of open gaps, or their total? | 74.5% of worlds unresolved |
| Does a partner who can see inside trust a rule-holder more than a high-price holder? | no: 99.65% against 99.60% |

- **V29 is closed** and nothing is running.
- **The original crash claim doesn't stand as written.** Readers disengage from content with no goal behind it. From content with a goal they can't reconstruct, they keep paying and get nowhere. The claim that damage compounds across generations was withheld three times, because its own zero check failed. What survives is "legible and empty".
- **Closed as failures:** a learned model of one maker beat nothing, in two versions. Reading a moving set point failed three repairs and a redesign.
- **Under-attended:** the last row of the table. A rule buys nothing extra unless the partner can't see in, which bears on your reading of a refusal as a claim on reputation.

## ToMpathy: the product

- **Released:** version 0.2.0, from 14 October. A hand-written demo of the three panels. No inference.
- **On the engine branch,** unreleased, seven commits ahead of main and three of them since 11 November:

| What the engine was asked | Score | Against its bar |
|---|---|---|
| Per word, was this typed or an accepted suggestion? | 0.806 against a baseline of 0.600 | cleared, for one 2021 suggestion model |
| Where does the writer's attention stop? | 0.568 against 0.551 | missed. It needed to beat the baseline by 0.02 and managed 0.0165 |
| Does adding her history help either? | by 0.001 and 0.003 | missed |
| Which proposal does this stated purpose belong to? | word matching gets 65% of 40 | the goal reader never ran. The machine ran out of memory |
| Why was this edit made? | 0.258, where a plain feature classifier got 0.479 | stopped at 472 of 1,000 |
| 3,000 words in 15 seconds | 55 to 62 seconds | missed |

- **The bottom box** exists as an empty container: five set points (one still named `tending`), three body needs, two readings, nine channels, and `hub` as a bare string. Nothing fills it.
- Nothing is admitted to production. The extension doesn't read a channel or a set point from text.

## Against the 9 November assessment

I found no reply from you to that assessment in the record, so I don't know which parts you took. What the repos and the record show:

- **"the engine hasn't moved".** It has now, and it reports its misses as plainly as its pass.
- **Freeze the theory for four weeks.** Not taken. This thread has run eight rounds since, and packets went out on 11 and 12 November. You said this round that you want "more of a consolidating down", and I think that's the right instinct.
- **Stop the keep-busy machinery.** Partly. Ghost's V29 ran to a finite end and nothing is running, and Sounding Line has one live job. Inside V29 the follow-on maps still outweigh the primaries: 582,800 worlds against 235,200.
- **Fly first on a logged writer.** Half done: the engine's first scores are on logged writers. Nobody has been shown a panel, as far as the pushed record goes.
- **Two pages for the workshop.** Withdrawn. You don't write up or present negative results, and you'd said so before this assessment was written. *(Corrected 14 November, Round 18.)*
- **A decision date of 13 December.** Withdrawn. You declined to set one, and this line shouldn't have treated it as live. *(Corrected 14 November, Round 18.)*
- **A correction to that assessment.** I wrote that Sounding Line's commits "fell from 82 a week to 15". The 15 was counted at a head from early on 7 November. The full week had 57, and there have been 60 since. The pace didn't collapse.

## What I'd do next

1. **One registered comparison in the phone game, across both outcomes, on the same people.** Ratings should load on recent luck more than on distance from the start, and choices on distance more than on recent luck. Its pieces already exist as separate cards. If it holds, that's your first result on people for slopes against levels, and it's a prediction that can fail.
2. **One packet that only looks for data:** a source with closeness ratings, and a source with offers and refusals. Without them the kith index and the marketplace stay built-world ideas.
3. **For Ghost, one variant:** does a refusal earn less when the partner can already see inside? The 99.65% against 99.60% result says it should.
4. **For the product,** a first panel that can be honest today: per-word authorship, and attention with its near miss stated.
5. *(Removed 14 November, Round 18.)* This item recommended two pages on a negative result by a workshop deadline. You'd already ruled that out.
6. **No marketplace tests yet.** The theory there is still moving, and built-world maps are already ahead of what people's data can check.

## What would make this picture wrong

- **The two phone-game results may not survive one model.** Recent luck and distance from the start correlate at about 0.28 in the pooled rows, and the record itself names overlapping task information as a rival.
- **Per-word authorship may be a property of one old suggestion model.** A robustness run on a public detection benchmark was still scoring when I read.
- **The attention bar may be the wrong bar,** or word stops the wrong target. The score beat its baseline with an interval clear of zero, and still missed.
- **Open data with closeness ratings may not exist** in a usable form. Then the kith index needs a study of its own.
- **Real objection, carried from 9 November:** a values reading of a named author is an inference about beliefs, and the privacy point made then still applies. I'm not a lawyer.

## Dissent

- **From philosophy of science** (carried). This round the theory met three pieces of counter-evidence by reclassifying: expressions became acts, a rule became a tile priced in another currency, and the backlog became "which loops are running". Each move is defensible. Together they're the pattern you named on 17 October: "If everything becomes calibration, the theory can't lose." Item 1 above is the cure, because it can come out against you.
- **From psychometrics.** The 0.73 is a correlation corrected for estimation noise under one noise model, and its interval reaches 0.91. It passed its planted-answer checks. It isn't a raw repeat correlation and shouldn't be quoted as one.
- **From behavioral economics** (stress test). A game that shows a running score makes distance from the start easy to see. Reference dependence is that literature's home ground, so "acts follow the level" may hold best where the level is on display. A text has no score on display.

## Three things I can't see

- what came back from the IHFES talk;
- whether any targeted asks went out;
- whether there's work that hasn't been pushed.

## Appendix: counts, and where they come from

- **Sounding Line** (origin/main `08519a301`, 14 November 08:40 Pacific).
  - `SCOREBOARD.md`: 1,467 records retained, 12 reviewed, 1,455 unreviewed. The 1,161 infrastructure count is an agent's tally of `docs/records/RECORDS.json`.
  - Revision purpose: `README.md` (0.477, 0.232, 616 events, 0.4805 in the confirmatory battery).
  - Pauses: `results/phase_2_4_stage_15/DRIVE/D33_CALIBRATION_SUPPORTED_FULL_20261029.md` (own 0.0384 [0.0273, 0.0522]; donor 0.1028; 35 writers).
  - Under `results/phase_2_4_stage_15/WEEK5/`: `IN1_PRIMARY.md` (trigger fit); `IN9_ITEMS_COMPLETE_20261113.md` (shame against guilt; 273 and 274 reports); `IN7_BACK_HALF_20261111.md`; `GO1_R4_PRIMARY_20261112.md` and `GO1_D_R4_COMPLETE_20261112.md` (encoder against word matching: worse by 0.354 and 0.341); `SP1_h2_PRIMARY.md` (thermal); `MD3_PRIMARY.md` (first plays; repeat plays against the play's start give 0.00 below and 0.17 in size above); `MD12_PRIMARY.md` (level in ratings); `MD3_M_POSITIVE_GATE_FAILURE_V4_20261110.md` (the failed instrument); `TR1_COMPLETE_20261113.md` (15,463 people, 59,291 plays, 711,492 rating occasions); `RR3_COMPLETE_20261113.md` (5,167 people, 898,652 choices; recent error and distance correlate at 0.28 and 0.29); `THEORY_RETURN.md` ("Choices are not feelings"; no closeness ratings in local sources).
  - The phone-game source is the Great Brain Experiment archive, Dryad DOI 10.5061/dryad.prr4xgxkk.
  - Chess scorer: about 19% through, by an agent's arithmetic from `HEALTH_20261114_0830.md` and `CH1_N_SCORING_ADMISSION_20261112.md`.
  - Commits: 57 in the week of 2 to 8 November, 60 from 9 November to this read.
- **Ghost** (origin/main `2962c7098`, 14 November 05:13 Pacific).
  - Under `docs/versions/v29-above-the-loops/`: `reports/X1.md` (rule against price), the X2 reports (frozen value against rule), `reports/Q2.md` (13.3%, 58.7%, 85.0%), `reports/G1b.md` (history and carry-over), `reports/X3.md` (99.65% against 99.60%), `TELLS_TABLE.md` and `THEORY_RETURN.md` (Q3: 74.5% unresolved).
  - `QUEUE_REPORT_2026-11-14.md`: 235,200 primary worlds and 582,800 continuation worlds, under a 60 CPU-hour total.
  - `results/v29/CURRENT_STATUS.json`: controllers at a finite end, zero workers. By an agent's read of the coverage file: eleven primary maps, 35 continuation maps and six repaired maps verified.
  - The crash claim: `docs/theory/READING_INTENT.md`, `docs/HISTORY.md` and `FINDINGS.md` (E1, E8, E20).
  - The scheduler result: `docs/versions/v25-pieces-and-ends/N16_ROBUSTNESS_FINAL_REPORT.md`, by an agent's read.
  - Commits: 83 in the week of 2 to 8 November, 23 from 9 November to this read.
- **ToMpathy.** Main at `29728fa` (14 October), version 0.2.0. Engine branch `codex/0.3-engine` at `d49be5f` (14 November 02:33 Pacific): 7 commits ahead of main, 781 files changed, 92,954 lines added.
  - `docs/ENGINE_SCOREBOARD.md` and `docs/ENGINE_TWO_DAY_2026-11-14.md`: authorship 0.80551 against 0.60023; attention 0.56767 against 0.55116, an improvement of 0.01651 [0.00807, 0.02414] against a bar of 0.02; improvements from history of 0.00100 and 0.00276; edit reasons 0.258 against 0.479 on 472 edits; 55.4 to 62.4 seconds per 3,000 words.
  - `engine/validation/goals-motivation-pilot-2026-11.json`: word matching 65% of 40 proposals.
  - `engine/tompathy_engine/packet/bottom_box.py`: the `bottom-box-0` schema.
- **The workshop:** its page was checked on 14 November. The recommendation it supported is removed, so the dates are dropped here.
- **How this was checked:** three agents on a cheaper model wrote the surveys. I opened the source files behind the numbers in the tables, about twenty-five in all. No independent reader checked it this round.
