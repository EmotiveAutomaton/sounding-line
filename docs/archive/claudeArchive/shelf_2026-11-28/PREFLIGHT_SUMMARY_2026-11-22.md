# Pre-flight summary, 22 November 2026 (implementation thread)

*What was run before the two week-long spec sheets of 22 November were filed, what it changed, and what it did not cover. The scripts and their saved tables are in `PREFLIGHT_2026-11-22.zip`. Made worlds only. No data was read.*

## What was run

| Script | For | Size |
|---|---|---|
| `pf_curve.py` | The engine's card TP45 (the handoff's leg PA1) | five worlds, two baselines, four values of k, 50 worlds a cell |
| `pf_beyond.py` | Amendment CP and card TP45 | four worlds at the real count of 357 style and topic readings, 30 worlds a cell |
| `pf_trait.py` | Sounding Line's rows TRX1 and SLD3 (leg PA4) | six worlds, three diary shapes, 100 a cell |
| `pf_dial.py` | Rows PSD1 and PSD2 (leg TG1) | four worlds, 100 each |
| `pf_rebound.py` | Row RBD1 (leg TG4) | four worlds, three sizes, 100 a cell |
| `pf_price.py` | Row SCR1 (leg GM2) | four worlds, 100 each |
| `pf_gate.py` | Row GAT1 (leg GM3) | seven worlds, 100 each |
| `pf_cluster.py` | Row LGH1 (leg VO1) | eight worlds, 55 each |
| `chk_trait.py`, `chk_dial.py`, `chk_beyond.py`, `chk_beyond2.py` | The checkers' own breaking worlds for rows TRX1 and PSD2 and for card TP45 | 100, 100, 30 and 20 a cell |

Every script ran at least twice with identical output; for `pf_trait.py` and `pf_rebound.py` the second run was the analyst's. Two helpers wrote the code from the analyst's specifications. The analyst read the tables and not the code. The independent checkers read the code.

## What it changed

1. **A claim made for card TP43 is withdrawn.** TP43 cleared each tag of style and subject post by post. In made worlds where the tags were only a second noisy reading of a writer's style, the cleared tags repeated between two posts as much as tags that were a writer's own did, and the Tags step was above zero in 76 to 100 of every 100 worlds wherever the baseline's first-ten rate was under 0.85. So a step does not show that the tags carry something other than style.
2. **Adjusting for style and topic is not settled.** An adjustment on principal components leaves 37 to 71% of the tags' stable variance in place when it keeps 10 or 20 of 50 components, in every world, and adjusts nothing at all when no component repeats well enough to enter. With all 50 components entered it read minus 0.006 to 0.009 with nothing planted and near the planted share otherwise, but that needs every component to repeat well enough to enter, and it was not tried at 357 readings. Composites of all 357 readings, built three ways, left 0.36 to 0.62 with nothing planted. The checker then wrote a correction for each reading's own reliability that left 0.00 to 0.06 at nothing and 0.19 to 0.23 at a planted 0.2, in worlds whose readings are uncorrelated by construction. In the checker's later worlds, where the readings were made to correlate, it left about minus 3.1 at nothing. Of three further corrections the nearest, a factor fit, left minus 0.045 to 0.141 at nothing at 20 posts and 0.065 to 0.133 at 40. So none is registered. Card TP45 carries a learning curve, the step as the theory asked for it, a placebo, and two corrections as a description.
3. **The step cannot grow near a full baseline.** With tags that were a writer's own, the step was 0.023, 0.030, 0.002 and 0.000 at 5, 10, 20 and 40 posts, as the baseline went from 0.40 to 1.00. Card TP45's first bar is read only where the baseline is under 0.90.
4. **A trait's product with an event needs the level taken between halves.** The plain covariance of trait and slope was above zero in 100 of 100 worlds with nothing planted, whenever the feeling sat at the bottom of its scale. Adding the person's own level as a covariate was above zero in 3 to 100. The operator of row TRX1 was at 0 to 4, and 9 in one case.
5. **The handoff's wording for the rebound is not a test.** Playfulness after stress has fallen, against her usual, was above zero in 100 of 100 worlds with no rebound. Row RBD1 holds the stress of the moment.
6. **A person who refuses one item refuses many, in every world.** Counts of refusals were more spread than chance with a rule and without one. Row SCR1 files that half as a description.
7. **Ratings with a ceiling make a product term.** With a reason and a gate that only add, and ratings piled at the top of a seven-point scale, a linear fit found a product in 100 of 100 worlds and a logistic fit in 17. Holding the square of each rating brought that to 6. Row GAT1's bar is the product in that guarded fit.
8. **Groups of laughs are found whether or not there are kinds.** A penalized mixture found about three groups in one skewed continuum, stable across halves (0.78) and alike across two corpora (0.995). Joining groups with no dip between them read one group in every continuum, and also in a world of three true kinds where two were uncommon and close, because there is no dip there to find. The analyst's first held-out test, the largest difference between any two groups, was above zero in every world where the mixture always found two or more groups, and was replaced by shuffles. Row LGH1 files both counts and gives no verdict on kinds this week.

## Final tables

Counts are made worlds out of 100 unless a line says otherwise.

**`pf_curve.py` (50 worlds a cell; the stronger baseline, then the weaker).** Posts in a half: 5, 10, 20, 40.

| Made world | Tags' correlation between halves | Baseline first-ten rate | Step | Step above zero, in every 100 |
|---|---|---|---|---|
| Nothing personal in the tags | 0.00 to 0.01 | 0.40, 0.84, 1.00, 1.00 | about zero throughout | 0 to 4 |
| Tags a writer's own | 0.12, 0.21, 0.34, 0.51 | the same | 0.023, 0.030, 0.002, 0.000 | 86, 100, 16, 0 |
| The same, weaker baseline | 0.11, 0.20, 0.34, 0.51 | 0.13, 0.38, 0.82, 1.00 | 0.022, 0.078, 0.081, 0.004 | 90, 100, 100, 80 |
| Tags a second reading of her style | 0.11, 0.21, 0.34, 0.51 | 0.40, 0.84, 1.00, 1.00 | 0.019, 0.017, 0.001, 0.000 | 78, 76, 2, 0 |
| The same, weaker baseline | 0.11, 0.20, 0.34, 0.51 | 0.13, 0.38, 0.82, 1.00 | 0.019, 0.058, 0.049, 0.003 | 78, 100, 100, 42 |
| Tags her own, drifting between halves | 0.08, 0.14, 0.24, 0.36 | 0.40, 0.84, 1.00, 1.00 | 0.010, 0.014, 0.001, 0.000 | 28, 78, 6, 0 |

**`pf_beyond.py` (30 worlds a cell).** The share of the tags' stable variance left after adjustment, at 10, 20 and 40 posts a half.

| Planted share beyond style and topic | One composite, fitted on outside authors | Two composites | One composite, fitted on the other fold |
|---|---|---|---|
| 0 | 0.52, 0.53, 0.53 | 0.39, 0.40, 0.40 | 0.56, 0.44, 0.36 |
| 0, with style and topic drifting | 0.55, 0.56, 0.56 | 0.45, 0.46, 0.46 | 0.62, 0.49, 0.39 |
| 0.2 | 0.64, 0.64, 0.64 | 0.54, 0.55, 0.55 | 0.68, 0.58, 0.50 |
| 0.5 | 0.79, 0.79, 0.79 | 0.74, 0.75, 0.75 | 0.83, 0.77, 0.72 |

**`pf_trait.py`.** Bar met, for the long diary, the short diary and daily reports.

| Made world | Plain covariance | Own level as a covariate | Row TRX1's operator |
|---|---|---|---|
| Nothing planted | 2, 5, 1 | 7, 85, 100 | 2, 4, 2 |
| Nothing planted, feeling at the bottom of its scale | 100, 100, 100 | 21, 100, 100 | 1, 4, 9 |
| Nothing planted, less stable people answer more noisily | 100, 100, 100 | 3, 100, 100 | 0, 0, 2 |
| Nothing planted, five points with a ceiling | 0, 0, 0 | 5, 79, 100 | 4, 2, 2 |
| An effect of 0.30 | 100, 100, 100 | 100, 100, 100 | 100, 100, 100 |
| The same, feeling at the bottom of its scale | 100, 100, 100 | 100, 100, 100 | 100, 100, 85 |

**`pf_dial.py`.**

| Made world | Proud on admired, on criticised | Shame on admired, on criticised | Co-occurrence | Falls of proud and of shame |
|---|---|---|---|---|
| One two-ended dial | 0.74, minus 0.46 | minus 0.25, 0.68 | 0.00 | minus 0.48, minus 0.24 |
| Two dials | 0.74, 0.00 | 0.00, 0.64 | 1.00 | 0.00, 0.00 |
| Two dials, her two levels opposed | 0.74, 0.00 | 0.00, 0.63 | 1.00 | 0.00, 0.00 |
| Two dials that cross weakly | 0.74, minus 0.14 | minus 0.09, 0.65 | 0.96 | minus 0.14, minus 0.08 |

**`pf_rebound.py`.** Bar met, at 200 people with 60 prompts, 130 with 200, and 800 with 35.

| Made world | The handoff's wording | Row RBD1's form |
|---|---|---|
| No rebound | 100, 100, 100 | 0, 0, 0 |
| No rebound, play at the bottom of its scale | 100, 100, 100 | 0, 0, 0 |
| A rebound of 0.15 | 100, 100, 100 | 70, 95, 93 |
| The same, play at the bottom of its scale | 100, 100, 100 | 81, 99, 97 |

**`pf_price.py`.**

| Made world | Excess refusal above zero | A dip at the top price | Refusal counts more spread than chance |
|---|---|---|---|
| Prices only, normal | 3 | 0 | 100 |
| Prices only, heavy tails | 0 | 0 | 100 |
| A rule, consistent within a person | 100 | 100 | 100 |
| A rule, not consistent within a person | 100 | 100 | 100 |

**`pf_gate.py`.** The product term above zero.

| Made world | Linear fit | Logistic fit | Logistic fit with the squares held (row GAT1's bar) | Logistic fit on rank scores |
|---|---|---|---|---|
| The two only add | 2 | 2 | 2 | 2 |
| The same, another link | 2 | 3 | 3 | 1 |
| The same, liking colours both ratings | 2 | 1 | 1 | 1 |
| The same, ratings piled at the top | 100 | 17 | 6 | 6 |
| The same, ratings piled at the bottom | 0 | 0 | 0 | 2 |
| A true gate | 100 | 100 | 100 | 100 |
| A true gate, ratings piled at the top | 100 | 100 | 100 | 100 |

**`pf_cluster.py` (55 worlds each).**

| Made world | The mixture's groups, on average | Groups after joining by dips | Worlds in 55 with the true number |
|---|---|---|---|
| One cloud | 1.0 | 1.0 | 55 |
| One skewed continuum | 3.1 | 1.0 | 55 |
| The same, with the held-out facts following it | 3.2 | 1.0 | 55 |
| Three kinds, two uncommon and close | 2.6 | 1.2 | 0 |
| The same, with a shift between the corpora | 2.7 | 1.3 | 2 |
| Three kinds, closer still | 1.1 | 1.0 | 0 |
| Three kinds of equal size | 3.1 | 2.1 | 15 |
| Two kinds, one of them 8% of laughs | 1.9 | 1.1 | 3 |

At the true centres of the three kinds the density at the midpoint was 0.90 to 1.83 of the smaller centre's, so no dip of the kind the rule looks for exists there.

## Not covered

- Every card and row not named in the first table.
- Within the fixtures: 300 draws a world where the rows use 2,000; one event rate; made style, topic and tags with random structure, where the real ones have structure the fixture cannot know; six measures of a laugh drawn from simple shapes.
- The engine's cards on saved outputs (TP46 to TP57) reuse operators pre-flighted earlier or are simple contrasts, and were not run on made worlds.

## Independent check

Two checkers on a cheaper model, one for each spec sheet, with no network. Between them they compared 385 fixture numbers in the documents with the saved tables (384 matched), read every fixture script, and wrote worlds of their own. Their tables are in the bundle.

**`chk_trait.py`: row TRX1's operator with nothing planted and the feeling at the bottom of its scale.** Worlds of 100 in which the bar was met, then in which the effect was clear below zero, for the long diary, the short diary and daily reports.

| The checker's world | Bar met | Clear below zero |
|---|---|---|
| The trait raises how often events come | 4, 7, 4 | 2, 1, 0 |
| Less stable people truly swing more | 0, 0, 3 | 77, 42, 3 |
| A person's level drifts between halves, and the trait goes with the drift | 2, 4, 10 | 7, 7, 0 |
| A higher trait score goes with answering fewer prompts | 2, 6, 3 | 3, 1, 0 |
| Drift and event rate together | 2, 7, 2 | 6, 2, 4 |

**`chk_dial.py`: row PSD2's co-occurrence with one two-ended dial.** Worlds of 100 that read two, then one.

| The checker's world | At one step above lowest | At two or more steps |
|---|---|---|
| One dial, nothing else | 0, 100 | 0, 100 |
| A tenth of answers one step up with nothing felt | 0, 0 | 0, 100 |
| The same, with shame felt at 5% of prompts | 88, 0 | 0, 100 |
| A fifth of answers one step up | 97, 0 | 0, 100 |
| The dial moves a little within the hour | 0, 100 | 0, 100 |
| The dial moves a good deal within the hour | 100, 0 | 0, 0 |

**`chk_beyond.py`: the share of the tags' stable variance left by a correction for each reading's own reliability,** at 10, 20 and 40 posts a half, in `pf_beyond.py`'s worlds.

| Planted share | Share left |
|---|---|
| 0 | 0.04, 0.00, 0.00 |
| 0, with style and topic drifting | 0.06, 0.00, 0.00 |
| 0.2 | 0.23, 0.20, 0.19 |
| 0.5 | 0.47, 0.49, 0.50 |

**`chk_beyond2.py`: the same share where the made readings correlate with one another.** The stable parts of the 57 Style readings share one factor (correlated 0.3), those of the 300 Topic readings sit in 30 blocks (correlated 0.5 within a block), and each tag rests on 10 Style and 20 Topic readings; reliabilities as in `pf_beyond.py`. The share is pooled over the 19 tags, as in `chk_beyond.py`. Each cell gives the mean of 20 worlds at 2,000 authors and then at 5,400. For the factor fit the number in brackets is how many of the 20 worlds had an interval above zero. This script was written and run after the two checkers' reports.

| Planted share | Posts a half | (a) Reading by reading | (b) Factor fit |
|---|---|---|---|
| 0 | 20 | minus 3.116, minus 3.154 | 0.044 (0), 0.014 (0) |
| 0 | 40 | minus 3.096, minus 3.149 | 0.114 (6), 0.114 (19) |
| 0, with style and topic drifting | 20 | minus 3.109, minus 3.142 | 0.141 (0), minus 0.045 (0) |
| 0, with style and topic drifting | 40 | minus 3.164, minus 3.128 | 0.133 (5), 0.065 (5) |
| 0.2 | 20 | minus 2.289, minus 2.328 | 0.247 (12), 0.207 (20) |
| 0.2 | 40 | minus 2.321, minus 2.314 | 0.289 (20), 0.287 (20) |
| 0.5 | 20 | minus 1.098, minus 1.080 | 0.545 (20), 0.504 (20) |
| 0.5 | 40 | minus 1.115, minus 1.069 | 0.564 (20), 0.558 (20) |

Two other corrections, which keep only the largest directions of the readings' covariance, left 0.56 to 0.74 with nothing planted, and their intervals were above zero in every world. Reading by reading, the interval was above zero in no world of any cell. For the factor fit at 20 posts with nothing planted, the 95th percentile over worlds reached 0.247 at 2,000 authors and 0.062 at 5,400. The intervals hold the fitted matrix fixed, so they are somewhat too narrow. The two runs took 18 minutes 50 seconds with the cores shared and 3 minutes 57 seconds with them free, and gave the same bytes. From the checker's report, with no saved table: the factor fit's rule for the number of factors chose 39 where the made world had 31, and a lower cut and two ridge forms of the other corrections, tried in three worlds each, left 0.17 to 0.5.

These changed the documents. Row PSD2's bar moved to two steps. Row TRX1 does not read an effect below zero and says what it can hide. Card TP45 no longer says that no adjustment can work, and its Table 6 files the factor fit at 20 posts beside the sum taken reading by reading. The other findings are in the corrections addition.
