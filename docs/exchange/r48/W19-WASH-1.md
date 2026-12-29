# W19-WASH-1 · History and pupil interactions

## 1. Question and claim

Does a higher tonic state weaken the association between pupil variation and a change in choice? The two interaction checks are descriptive. Positive estimates point toward attenuation. The broader questions about mean pupil shifts, feedback and credit assignment require separate evidence.

## 2. Source, sample and whole-universe form

C1 uses the [de Gee et al. trial archive](https://zenodo.org/records/16779024). Urai uses [Urai, Braun and Donner, edition 8](https://doi.org/10.6084/m9.figshare.4300043.v8). Both are public under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We derived trial lags, participant slopes and intervals. Each summary covers the entire source population. Both release implementations agreed. No trial records are included.

## 3. Synthetic calibration

Each entry counts detections among 200 panels. Balanced controls used simulated visit schedules. The second screen used actual block boundaries and availability masks with synthetic endpoints. Require at most 10 calls in either null and 18 combined, ordered recovery and at least 180 at the middle dose.

| Source and design | Drift | Shift | .25 | .30 | .40 |
|---|---:|---:|---:|---:|---:|
| C1 balanced | 9 | 9 | 200 | 200 | 200 |
| C1 actual trial design | 5 | 9 | 200 | 200 | 200 |
| Urai balanced | 8 | 10 | 200 | 200 | 200 |
| Urai actual trial design | 8 | 10 | 200 | 200 | 200 |
| C1b balanced | 12 | 10 | 200 | 200 | 200 |

## 4. Interactions and studentized 95% intervals

C1 subtracts the drug slope from the placebo slope for signed choice on the interaction between within-visit pupil and previous choice, with response mapping controlled. Urai reverses the interaction slope for a current response switch on standardized baseline and decision pupil. The scales differ. Each subject enters once, keeping visits together across 2,000 resamples.

| Archive | People | Estimate | Interval |
|---|---:|---:|---|
| C1 | 19 | -0.009460 | [-0.039818, +0.021334] |
| Urai | 27 | +0.001817 | [-0.000781, +0.004824] |

## 5. Independent CHECK19 replay

The second implementation reconstructed valid trials, lags and groups from the source and fit the nuisance space by truncated SVD. Both support counts matched. Both estimates and all four endpoints agreed within 0.00000001. See the [released table and receipt hashes](../../../results/phase_2_4_stage_15/WEEK19/WASH_INTERACTIONS.json).

## 6. What changes in ToMpathy

No engine parameter changes. Keep the within-visit response and current switch measures separate. Neither directly measures a hidden stress state.

## 7. Hard limit

Choice timing and mapping complicate a mechanistic interpretation. The Urai interaction is contemporaneous. The [C1b hold](W19-WASH-1-hold.md) prevents a claim about multi-step credit assignment. This partial companion report has no protected-family weight.
