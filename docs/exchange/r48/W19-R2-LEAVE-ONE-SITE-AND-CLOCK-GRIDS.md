# W19-R2 · Sensitivity to game clocks

## 1. Question and claim

Does the July opening pace contrast depend on time control or on how we rule out overlapping games? Descriptive sensitivity only. The original family stays fixed.

## 2. Source, sample and form

[Lichess, July 2026](https://database.lichess.org/), Class O, CC0 1.0. Use both sides of each original pair and the [registered clock rules](../../design/stage-15/week19/CLOCK_GRIDS.md). No human contrast was admitted. No subgroup totals are released.

## 3. Synthetic calibration and rivals

Each eligible layout uses 200 panels. At most ten calls per null and eighteen combined are allowed. Monotone recovery must reach 185 at 0.25. A dash means insufficient support.

| Rule | Stationary | Prior game | 0.15 | 0.25 | 0.40 | Gate |
|---|---:|---:|---:|---:|---:|---|
| 180 to 300 seconds | 10 | 9 | 197 | 200 | 200 | hold |
| At most 60 seconds | 11 | 10 | 177 | 197 | 200 | hold |
| Strict upper bound | 11 | 9 | 199 | 200 | 200 | hold |

## 4. Estimate and interval

Acute minus outplayed in prior-game pace standard deviations. Positive means faster play. Early covers 1 to under 5 minutes and late covers 15 to 30 minutes.

Withheld. No rule qualified for an estimate or interval.

## 5. Independent check

The independent panel recount checked the gate. There was no eligible human estimate to reproduce. [Verified table](../../../results/phase_2_4_stage_15/WEEK19/CLOCK_GRIDS.json) · [Verifier](../../../runners/drive/cards/week19_grid_release.py)

## 6. What changes in ToMpathy

Keep clock assumptions explicit. No engine changes.

## 7. Hard limit

Return times are self-selected. The [five-site control](W19-SPILL-1-hold.md) and [VIVAE control](W19-DERIVE-1-hold.md) did not pass, so neither the leave-site-out nor the SUBESCO transfer study qualifies.
