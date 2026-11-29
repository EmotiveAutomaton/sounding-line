# Pre-flight summary, 21 November 2026 (implementation thread)

*What was run before the two spec sheets of 21 November were filed, what it changed, and what it did not cover. The scripts and their saved tables are in `PREFLIGHT_2026-11-21.zip`.*

## What was run

Two scripts, on made worlds only. No data was read.

| Script | For | Size | Run time |
|---|---|---|---|
| `pf_slopes.py` | Sounding Line's section 4, rows PST1 to PST3 | 5 made worlds at 2 diary sizes, 100 worlds a cell, 300 draws a world | under a minute |
| `pf_ident.py` | The engine's card TP39 | 4 cases, 100 worlds of 600 writers each, 300 draws | about 15 seconds |

Each ran twice with identical output. A helper wrote the code from the analyst's specification. The analyst read the tables and not the code. The independent checker read the code.

## What it changed, in three rounds

1. **A shared error.** The first level adjustment regressed each half's slope on the other half's level and spread. A slope is the mean at event prompts minus the mean at the others, so half 1's slope contains its own baseline with a minus sign, and half 2's adjusted slope subtracts a multiple of that same baseline. The two then share an error. With a feeling at the bottom of its scale and nothing planted, that form met the bar in 12 of 20 short worlds (the helper's report; that run's file was not kept).
2. **A matrix near singular.** The second form used only covariances between halves, which share no error. It met the bar in 2 of 100 worlds with nothing planted. Where people did not differ in spread it turned to noise, and it met the bar in only a fifth to two fifths of worlds where differences were planted. Those figures are from the helper's report of a run whose file was then overwritten.
3. **A distance that trusted noise.** Ranking by a squared distance weighted by each reading's correlation between halves lowered the first-ten rate whenever any set was added, in every world. A first version had also compared a weighted arm with an unweighted one, and read plus 0.10 to plus 0.41 with nothing in the slopes (the helper's report; file not kept).

The final design: spread enters the adjustment only when it repeats between halves at 0.30 or more, and matching is by a likelihood score.

## Final tables

**`pf_slopes.py`.** Counts are worlds out of 100, short diary then long. Short: 2,272 people, 14 prompts a half, about 710 with the slope in both halves. Long: 199 people, 80 prompts a half. Planted differences are half the mean slope.

| Made world | Raw variance above zero | Adjusted above zero (PST1's bar) | Flat call | Dial verdict (PST3) | PST2's bar met |
|---|---|---|---|---|---|
| Nothing personal in the slopes | 6, 3 | 5, 3 | 92, 93 | none 99, 100 | 0, 1 |
| Nothing personal, feeling at the bottom of its scale | 54, 96 | 2, 2 | 61, 91 | none 100, 100 | 0, 0 |
| One dial | 100, 100 | 100, 100 | 0, 0 | one 100, 100 | 12, 0 |
| Two dials | 99, 100 | 99, 100 | 1, 0 | several 89, 100 | 14, 3 |
| One dial, feeling at the bottom of its scale | 100, 100 | 82, 98 | 0, 2 | one 54, 98 | 3, 4 |

**`pf_ident.py`.** Counts are worlds out of 100.

| Case | Tags' split-half correlation | First bar met (stable) | Second bar met (adds to style) | Mean of what tags add to the first-ten rate | The same with a plain equal-weight distance |
|---|---|---|---|---|---|
| Nothing of the writer in the tags | 0.00 | 0 | 0 | minus 0.001 | minus 0.26 |
| Tags repeat weakly, independent of style | 0.29 | 100 | 31 | plus 0.014 | minus 0.10 |
| Tags repeat well, independent of style | 0.56 | 100 | 100 | plus 0.061 | plus 0.06 |
| Tags repeat well, redundant with style | 0.55 | 100 | 4 | plus 0.002 | minus 0.04 |

## What this says about the day's rows

- **PST1** holds its error rate with and without a floor, and sees differences of half the mean slope in 82 to 100 worlds of 100. The raw variance does not hold its error rate under a floor, so it carries no verdict.
- **PST3** gave no wrong verdict in any cell. In the short diary with a floor it gave no verdict 42 times and an undecided reading 4 times in 100.
- **PST2** is close to powerless at these diary lengths. It stays because the handoff asks for it and it costs little once the operator exists. A miss is not evidence.
- **TP39's** first bar is sharp. Its second bar sees a writer's tags only when they repeat well above 0.3.

## Not covered

- Every other row and card of the two spec sheets: the temporary data root, the sealed job's repair, the small diary rows, the writing-log rows, card TP40 and the two repairs.
- Within the fixtures: 300 draws and not 2,000; two slopes and not more; one event rate; ratings skewed in other ways than a floor; a style baseline of unknown real strength.

## Independent check

One checker on a cheaper model, with no network, compared 166 fixture numbers in the documents with the saved tables. 163 matched, and the others were one rounding in two places and a run time. It read both scripts and wrote worlds of its own (`chk_worlds.py`, saved table `chk_worlds.txt`). Counts are worlds of 100 with nothing personal in the slopes, short diary then long.

| The checker's world | Halves | PST1's bar met | PST3 read one |
|---|---|---|---|
| The chance of an event rises with a person's level, with a floor | first and second | 0, 1 | 0, 0 |
| Five-point ratings with a floor and a ceiling | first and second | 3, 1 | 0, 0 |
| A level that drifts over the diary, with a floor | first and second | 3, 1 | 0, 0 |
| The same | odd and even days | 1, 2 | 0, 0 |
| People differ only in how bad their events are | first and second | 45, 88 | 7, 45 |
| Slopes run in spells of several days | first and second | 28, 8 | 0, 0 |
| The same | odd and even days | 52, 37 | 0, 0 |

Two of these changed the packet. Halves are now split in time, because interleaved days share any state that lasts. And a person's slope cannot be told from how bad her events are, which the outcome sentences now say. In a further world with event severity and independent slopes together, the bar was met in every world, as it should be, and the dial read one in 0 and 3 of 100.

The checker also found that the share divided by the mean slope, so a slope whose mean is below zero always read flat. The script and the packet now use the absolute mean, and the saved table did not change.
