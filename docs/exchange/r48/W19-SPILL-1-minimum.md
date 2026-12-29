# W19-SPILL-1 · Variation in annotated minimum evaluations

## 1. Question and claim

Is play after an acute loss more variable than after being outplayed? We checked whether the available game summary could detect this change.

## 2. Source, sample and form

Class O. [Lichess open database](https://database.lichess.org/), July 2026, CC0 1.0. We retained the complete account roster, the original loss matches, and the observation mask. Both previous and subsequent games had to have annotations and the same focal color across both sides of each pair. We read availability without scoring the recorded minima.

## 3. Calibration and confound rivals

Calls per 200 synthetic panels. The proposed measure was the squared deviation of the game minimum from the pre-event center, in units of pre-event dispersion. The simulation maintained player effects, serial dependence, time of day and the observed availability pattern. Recovery requires decreasing lag estimates, at least 185 calls at 0.25 and monotone power. Limits are 10 per null and 18 combined.

| Stationary | Lead | 0.15 | 0.25 | 0.40 |
|---:|---:|---:|---:|---:|
| 10 | 10 | 123 | 164 | 180 |

## 4. Estimate and interval

**Withheld.** The calibration failed. There is no measured human contrast or interval for this endpoint.

## 5. Independent check

A second calculation checked the original match indices and annotation support across all three lags and recounted the saved test statistics. No human score was eligible for replay. [Table](../../../results/phase_2_4_stage_15/WEEK19/SPILL_MINIMUM.json) · [Verifier](../../../runners/drive/cards/week19_minimum_release.py)

## 6. What changes in ToMpathy

No risk parameter update. The [pace comparison](W19-SPILL-1-pace.md) has its own controls.

## 7. Hard limit

The minimum is recorded from White’s perspective. It cannot reconstruct the trajectory of advantages for both players. Annotation coverage also selects games. A definition based on game minima alone requires its own successful control bank.
