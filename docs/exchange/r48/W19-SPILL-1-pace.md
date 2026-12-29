# W19-SPILL-1 · Opening pace against another opponent

## 1. Question and claim

After losing from an even or better position, does a player move faster against another opponent than after losing from far behind? The registered prediction requires a positive difference of at least 0.020 standard deviations and decay with time. This report covers pace only. The family decision belongs to the five-test Holm calculation.

## 2. Source, sample and whole-universe form

[Lichess open database](https://database.lichess.org/), July 2026, CC0 1.0, Class O. Both readers covered 89,288,421 games. Each contrast averages over all 1,930,851 player accounts. An account with no eligible match contributes zero. This measures a population shift and includes the probability of having a match.

We oriented the evaluation to the losing side. Acute losses ended normally at or above −50 centipawns before the loss or by flag while ahead. Controls ended normally at or below −300. We matched within player, time control, pregame rating decile and elapsed band without reusing losses. Consecutive starts had to be untied, on the same UTC day for the loss and return, against different opponents, with base times of at most 300 seconds. We subtracted elapsed play reconstructed from both final clocks and increments. The strict sensitivity additionally requires the start gap to exceed the maximum playable duration.

## 3. Synthetic calibration and confound rivals

Calls per 200 panels on the matched chronology. The first simulation preserves serial dependence, player differences and diurnal variation. The second tests the prior game. Recovery requires a decreasing pattern across the three lags with an eight-minute decay time. Limits are 10 calls per null, 18 combined and at least 185 recoveries at 0.25 with monotone power.

| Stationary | Prior game | 0.15 | 0.25 | 0.40 |
|---:|---:|---:|---:|---:|
| 8 | 6 | 199 | 200 | 200 |

## 4. Estimates and 95% intervals

Acute minus outplayed, in units of the preceding games’ standard deviation. Pace is minus the natural log of one plus mean seconds spent on the focal player's second through fifth moves, correcting for increments. A positive contrast means faster play. Intervals use 2,000 whole-player bootstrap draws. The lead rule requires a two-sided significant difference exceeding one quarter of the absolute subsequent contrast. The prior-game check triggered subtraction of the previous difference from the subsequent one. The three point estimates decrease in order.

| Whole-roster contrast | Estimate | 95% interval |
|---|---:|---:|
| Opening pace after 1 to under 5 minutes | +0.00027718714 | [+5.5663953e-05, +0.00049440194] |
| Early minus 15 to 30 minutes | +0.00025708638 | [+9.5031022e-06, +0.00048939513] |
| Early pace with both elapsed bounds met | +0.00014464468 | [+2.0145955e-05, +0.00027190168] |
| Previous game placebo across lags | -0.00032244045 | [-0.00050148077, -0.00014128313] |

## 5. Independent check

A second tokenizer reread the original game file and reproduced every opening clock used. A separate reader rebuilt eligibility, chronological matches and estimates. All matched loss identities agreed. Signs, test statistics and interval endpoints agreed within 0.00000001. Two release implementations agreed on the whole-roster form. [Table](../../../results/phase_2_4_stage_15/WEEK19/SPILL_PACE.json) · [Verifier](../../../runners/drive/cards/week19_chess_release.py)

## 6. What changes in ToMpathy

No parameter change. Opening speed alone does not establish aggression, emotion or an intention to resign.

## 7. Hard limit

The opponent changes, but the player chooses whether to return. The adjusted clock estimates elapsed time. The strict comparison bounds overlap. Neither distinguishes selection from a continuing state. A minimum in White’s perspective cannot recover both players’ evaluation paths, and normal termination does not identify a voluntary resignation. The intervening-win question needs a separate three-game design. The [other sources](W19-SPILL-1-hold.md) have their own tests.
