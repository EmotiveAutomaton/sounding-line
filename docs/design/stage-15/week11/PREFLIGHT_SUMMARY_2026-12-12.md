# Pre-flight summary, 12 December 2026 (Round 43 top-up)

*What was built and run before the two top-up sheets were written, and what each made world showed. Every figure below is read from a saved table in the two bundles (`PREFLIGHT_2026-12-12_SL.zip`, `PREFLIGHT_2026-12-12.zip`) by the same script that builds the sheets. Each made world was run twice; the two tables are identical byte for byte. Each operator has a selftest, and all pass.*

## The seven made worlds

| Made world | For | Shape run here | Margin with nothing planted | Smallest planted thing found | What it caught |
|---|---|---|---|---|---|
| `pf_weights.py` | T21, T23, T81 (her own weights, with shrinkage) | 2,100 people, 18 interactions, 8 days; and 320, 55, 19 | split 0.022, gain 0.0012, drop 0.021 | a spread of personal weights a quarter the size of a typical common weight (17 of 20 diaries) | by the rule with no margin, a pile of answers at the top of the slider reads as a dial in 20 of 20 diaries with nothing planted; and the operator's first form read a strong dial as her own weights (10 of 20 diaries with a dial alone; the form shipped, 0 of 20) |
| `pf_held.py` | T31 (a link inside persons, plain and with things held) | 8,000 people, three episodes | in-family link 0.022; caring lift 0.018 | a feed of 0.1 from stress into meaning (20 of 20 surveys); a caring feed of 0.1 | with happy held a link of 0.15 from nothing; across people 0.36 from scale use; a plain link of 0.08 from the activity alone; a lift of 0.25 points where caring episodes are only better |
| `pf_sort.py` | T42 (the bar against the sort) | 1,490 people, 18 interactions, a quarter unpleasant, 77.5 per cent at the floor | minus 0.22 to 0.20 | a slope of a half downward (19 of 20 and 18 of 20); upward only 12 of 20 and 16 of 20 | the scale-free rank measure links to the bar with only the bar moving, below zero in all six bar-alone cells; by the handoff's own rule that voids the line in the handoff's form |
| `pf_rank.py` | T91 (two dimensions, or more) | 2,100 people, 18 interactions, twelve feelings; and 320, 55 | share beyond two patterns 0.041 | a third thing at size 0.4 (11 of 12 diaries) | the conditioning arm reads a gain in 12 of 12 diaries with two dimensions only, at a slider reliability of 0.7 |
| `pf_adds.py` | TP173 (the add beside a meter) | 1,000 writers, agreement 0.75; 20 data sets in each cell with nothing planted, 5 in each planted cell | add 0.054 | a median add of 0.111 | the rule with no margin passes in 5 of 20 data sets where the readers are less reliable than measured and the reading is nearly noiseless; a score unrelated to anything gives adds up to 0.060 |
| `pf_diff.py` | TP174 (a difference between two feelings' events; which rating separates a pair better) | 2,400 writers, about 416 events a feeling | difference 0.137 standard units; gap between two ratings 0.189 | at the margin, 0.3 (39 of 40 corpora); 0.2 in 30 of 40; a gap of 0.3 between two ratings in 33 of 40 | nothing read from nothing: by the rule with no margin, "higher" in 0 of 40 corpora and "lower" in 2 of 40. It did show that a column built from several ratings is read less often (30 of 40 at 0.3) |
| `pf_events.py` | TP175 (need tags at the level of one event, on a source where every writer recalls one event for each of the same feelings) | 1,096 writers, seven feelings, five short scores | the floor of .010 from R42-TP161 and the rotated band; with nothing in the need part the rule was met in at most 1 of 20 data sets | a need part of size 0.05, a mean gain of 0.022 (17 of 20 data sets) | without the rotated band, a score that follows something in the text along no named tag passes in 20 of 20; and with a small need part truly there the operator said missed in 6 of 20, so a miss is weak under a gain of about 0.06 |

## Forms that changed after their first tables

- `op_weights`. The split was first taken as the part of one shrunk departure that lies off the common direction. Its own cells with a dial alone showed that form reading a dial as a split (the figures above). The split is now fitted on its own, after the common part's fitted values are taken out of her rows. The first form and its table are in `superseded/` of the Sounding Line bundle, for the record and not for use.
- T31. The registered link was first the plain link inside persons. The cell where work is both more stressful and more meaningful read it above zero in 20 of 20 surveys with no feed, so the registered link now holds the activity family and has its own margin. The caring margin is now the largest over every cell with no caring feed, and the registered caring rule is printed with both of its conditions.
- After the independent check, each rerun twice with identical output: `op_diff` takes column names and a margin for the pair and returns missed as well as met, and `pf_diff.py` prints its shares at the margins; `op_held` stacks a list of held columns and refuses an array of the wrong shape; `pf_held.py` can make a yes or no outcome (`PF_YES`), with its table unchanged where that is unset; `pf_rank.py` runs the 20 shuffles the row runs.
- After the confirming pass: `pf_events.py` was added for card TP175, whose registered level moved from the respondent to the event, and was run twice with identical output. Two sizes of planted need part (0.03 and 0.05) were added after its first table showed the smallest size then run gave more than twice last week's gain; the earlier table is not in the bundle. No other script or operator changed.

## What the calibration units do

The shapes above are stand-ins. Each row or card has a calibration unit that reruns its made world at the source's own counts, floors and reader agreement, and the margins used in a report are those. `pf_adds.py` in particular was run here at one illustrative shape; the engine runs it nine times at the sources' own.

## Not built

- TP178 (the lead at the next wave). Neither the operator for the difference of two leads nor its made panel is in the bundle. TP178-build is the engine agent's, by the card's recipe, and TP178-cal decides whether the real panel is read.
- T51's comparison of forms: T51-forms-cal plants two forms on the made game of 9 December, and the real responders are read only if each is picked in 16 of 20 worlds.
- T74's second test takes the difference of two slopes in the unit's own loop; no made world was built, and it is a description.
- T73's margin is a stand-in: `pf_held.py` at the raters' counts and share of yes, holding a kind of activity where the row holds a partner's attractiveness.
- T23's lattice diaries are not the made diary's form (six features and a slider), so their margins are stand-ins and their results descriptions.
- TP180 uses `op_cotravel` as qualified on 3 December. Its made world was not rerun at this card's shape; the card cites that table and says how the shapes differ.
- No operator for the review's three-day averages, uneven slopes or matched pairs.
- Nothing for the simulation's repository.

## Checks

- **Selftests.** All eight operators pass in the staged bundles: `op_weights`, `op_held`, `op_sort`, `op_rank` and `op_model_compare` (Sounding Line); `op_lead`, `op_diff` and `op_blocks` (engine).
- **Two runs.** Each of the seven made worlds was run twice and the two tables are identical byte for byte. `build_bundle43.py` checks that again when it stages a bundle.
- **Replay.** `tools43/replay.py --selftests` and `--all` were run on both staged bundles, as units T20-qualify and TP182-qualify will run them. The engine bundle's replay finished: three selftests passed and 3 of 3 tables came back identical (about eleven minutes on four processes). On the Sounding Line bundle the five selftests passed, and its four tables were still replaying when this was filed. Every one of the seven was run twice before that, and those pairs are identical; the agents' qualify units run the same replay on their own machines.
- **Figures.** Every made-world and sizing figure in the five built documents is a marker filled from a saved table or from `sizes43.txt`: 112 in the Sounding Line sheet, 84 in the engine packet, 48 in this summary, 24 in the delivery note and 6 in the corrections addition. None failed.
- **Lint.** No em or en dash, no Unicode minus, no banned word and no placeholder in any of the seven filed documents.
- **Quotations.** Every passage in quotation marks in the seven documents was found in saved text by `quotes43.py`. None is missing.
- **Independent check, first pass.** One checker for each sheet on a cheaper model: 33 findings, each checked against the record. Thirty-two were faults or gaps and were fixed; one was the checker lacking the print notes, since filed.
- **Confirming pass.** Two more checkers found every first fix in place, matched about 155 figures against the raw tables and the ledgers with none wrong, and ran each operator call as the sheets write it. They raised about thirty further points, most of them wording, labels and run order, and two faults: card TP175's calibration and level, and the held columns of row T31's caring call. Each was verified against the record and fixed by the analyst.
- **Not checked by a second party.** The fixes that followed the confirming pass, `pf_events.py`, and card TP175's new form were read by the analyst alone.
