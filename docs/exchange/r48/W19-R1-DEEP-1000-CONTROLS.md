# W19-R1 · Extended measurement checks

## 1. Question and claim

Do the original passing banks still meet their numerical requirements after 800 fresh panels?

## 2. Sources and form

These results concern simulations only. We retained the original masks on W and used only dimensions and fresh simulated values for the balanced pupil checks on Spark B. No new human cell or subgroup was released.

## 3. Synthetic calibration and rivals

Counts per 1,000 panels after appending to the original 200. The null limits are 50 separately and 90 together. Require monotone recovery and the original source minimum multiplied by five. The [registration](../../design/stage-15/week19/REGISTRATION.json) identifies the ordered doses by source. [Reserve protocol](../../design/stage-15/week19/RESERVE_1.md).

| Measurement | Null 1 | Null 2 | Low | Middle | High | Result |
|---|---:|---:|---:|---:|---:|---|
| AMI ideal labels | 0 | 1 | 1000 | 1000 | 1000 | pass |
| SAPA | 0 | 24 | 1000 | 1000 | 1000 | pass |
| July pace | 50 | 38 | 997 | 1000 | 1000 | pass |
| C1 interaction | 40 | 49 | 1000 | 1000 | 1000 | pass |
| Urai interaction | 55 | 47 | 1000 | 1000 | 1000 | hold |
| C1 direct tonic | 44 | 46 | 1000 | 1000 | 1000 | pass |
| C1 direct serial | 40 | 56 | 1000 | 1000 | 1000 | hold |
| Urai direct decision | 49 | 52 | 1000 | 1000 | 1000 | hold |
| Urai direct carry | 47 | 45 | 1000 | 1000 | 1000 | hold |
| Balanced C1 | 76 | 60 | 1000 | 1000 | 1000 | hold |
| Balanced Urai | 55 | 43 | 1000 | 1000 | 1000 | hold |

## 4. Estimate and interval

The table reports the finite bank census. No human contrast or sampling interval was calculated for these synthetic checks.

## 5. Independent check

Each source's original gate and the 800 added indices were verified separately. A second calculation counted threshold crossings or recorded bootstrap decisions from the saved panels, then checked the combined totals. [Record](../../../results/phase_2_4_stage_15/WEEK19/DEEP.json) · [Verifier](../../../runners/drive/cards/week19_deep_check.py)

## 6. What changes in ToMpathy

No parameter changes. Keep numerical sensitivity distinct from an observed difference.

## 7. Hard limit

No later pass can clear an unavailable measurement or an invalid disclosure partition. A later failure bars dependent reserve tests. The earlier family record stays fixed.
