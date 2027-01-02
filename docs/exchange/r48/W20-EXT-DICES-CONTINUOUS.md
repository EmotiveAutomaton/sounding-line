# W20-EXT-DICES-CONTINUOUS · Can a continuous scale distinguish preference from sensitivity on skewed items?

**Registered prediction.** A change in sensitivity should seldom register as a separate preference, even on skewed items. The two effects should both be detected when present independently.

**Source and sample.** Class P. Google LLC, Aroyo et al., [DICES (2023), CC BY 4.0](https://github.com/google-research-datasets/dices-dataset/tree/b5596d9edd585361967991a591abc7b11fb1f7a3). The study used the local projection of assignments. All responses were simulated. All assignments contribute to the peer reference. The target gives equal weight to rater codes covering at least 100 distinct item groups in each of two disjoint halves. Each comparison uses 200 simulated panels. We reused the random draws across conditions within each panel. The shared zero in the balanced mix makes the two slope origins identical there.

**Registered quantities.** Peers means an item score from the other simulated raters. External means a simulated measurement of item strength with independent noise of standard deviation 0.25. We fit a level and a slope separately in each half. We test how strongly each recurs across halves and remove the contribution of a detected slope from the level. Preference here means the remaining recurring tendency to endorse. Sensitivity means a recurring change in response with item strength. We fit a continuous normal response curve in four bounded updates, scoring the middle answer halfway between the extremes. The joint screen guards the two outputs together using a Bonferroni adjustment. Each call requires more than 1.96 standard errors and a two-sided sign reversal probability at most 0.025. The marginal screen uses the original 0.05 limit on the same fitted values and is diagnostic only. Both screens use 499 sign reversals. This exploratory follow-up also changes how shared effects enter the curve, so differences from the [earlier fit](W20-EXT-DICES-ANCHOR.md) cannot isolate the effect of binning. Lower and higher shift the normal item distribution one standard deviation. Left and right skew use opposite asymmetric distributions with the same respective shifts. Each row identifies the reference, mix, planted condition and what the test detected. Item alone and item with context omit rater effects. Neutral width varies only the middle category. Both combines independent effects of size 0.25. Proportional makes the apparent preference exactly equivalent to moving the reference point of the slope. The estimate counts detections. Size and observations count the same panels. Brackets give separate 95% Wilson intervals for the expected number of detections per 200 panels, rounded to two decimals. Do not pool conditions. Allow at most 10 errors per null or isolated rival and 18 for each registered pair of controls. Recovery must never fall with dose, with at least 170 detections at the middle dose, in each joint challenge and for sensitivity under proportional effects. At most 10 separate preference calls are allowed under proportional effects. An axis has to pass every mix. [Registration](../../design/stage-15/week20/DICES_CONTINUOUS.md).

Joint screen · External · Right skew · Preference 0.40 · detected sensitivity: 14 [8.43, 22.81] (200 simulated panels).

<details><summary>All 900 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Joint screen · Peers · Lower · Item alone · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Item alone · detected sensitivity | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Item and context · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Item and context · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Neutral width · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Neutral width · detected sensitivity | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Preference 0.15 · detected sensitivity | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Preference 0.15 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Preference 0.25 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Preference 0.25 · detected sensitivity | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Preference 0.25 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Preference 0.40 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Preference 0.40 · detected sensitivity | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Preference 0.40 · detected both | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Sensitivity about mix mean 0.15 · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Sensitivity about mix mean 0.15 · detected sensitivity | 195 [188.56, 197.86] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Sensitivity about mix mean 0.15 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Sensitivity about mix mean 0.25 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Sensitivity about mix mean 0.25 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Sensitivity about mix mean 0.40 · detected preference | 18 [11.54, 27.55] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Sensitivity about mix mean 0.40 · detected both | 18 [11.54, 27.55] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Sensitivity about fixed zero 0.15 · detected preference | 24 [16.4, 34.47] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Sensitivity about fixed zero 0.15 · detected sensitivity | 175 [164.4, 182.78] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Sensitivity about fixed zero 0.15 · detected both | 10 [5.48, 17.92] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Sensitivity about fixed zero 0.25 · detected preference | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Sensitivity about fixed zero 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Sensitivity about fixed zero 0.25 · detected both | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Sensitivity about fixed zero 0.40 · detected preference | 15 [9.19, 24.01] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Sensitivity about fixed zero 0.40 · detected both | 15 [9.19, 24.01] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Both about fixed zero · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Both about fixed zero · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Both about fixed zero · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Proportional · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Proportional · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Lower · Proportional · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Item alone · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Item alone · detected sensitivity | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Item and context · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Item and context · detected sensitivity | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Neutral width · detected preference | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Neutral width · detected sensitivity | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Preference 0.15 · detected sensitivity | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Preference 0.15 · detected both | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Preference 0.25 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Preference 0.25 · detected sensitivity | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Preference 0.25 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Preference 0.40 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Preference 0.40 · detected sensitivity | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Preference 0.40 · detected both | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Sensitivity about mix mean 0.15 · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Sensitivity about mix mean 0.15 · detected sensitivity | 196 [189.94, 198.44] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Sensitivity about mix mean 0.15 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Sensitivity about mix mean 0.25 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Sensitivity about mix mean 0.25 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Sensitivity about mix mean 0.40 · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Sensitivity about mix mean 0.40 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Sensitivity about fixed zero 0.15 · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Sensitivity about fixed zero 0.15 · detected sensitivity | 196 [189.94, 198.44] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Sensitivity about fixed zero 0.15 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Sensitivity about fixed zero 0.25 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Sensitivity about fixed zero 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Sensitivity about fixed zero 0.25 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Sensitivity about fixed zero 0.40 · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Sensitivity about fixed zero 0.40 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Both about fixed zero · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Both about fixed zero · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Both about fixed zero · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Proportional · detected preference | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Proportional · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Balanced · Proportional · detected both | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Item alone · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Item alone · detected sensitivity | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Item and context · detected preference | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Item and context · detected sensitivity | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Neutral width · detected preference | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Neutral width · detected sensitivity | 9 [4.77, 16.66] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Preference 0.15 · detected sensitivity | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Preference 0.15 · detected both | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Preference 0.25 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Preference 0.25 · detected sensitivity | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Preference 0.25 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Preference 0.40 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Preference 0.40 · detected sensitivity | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Preference 0.40 · detected both | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Sensitivity about mix mean 0.15 · detected preference | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Sensitivity about mix mean 0.15 · detected sensitivity | 192 [184.61, 195.92] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Sensitivity about mix mean 0.15 · detected both | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Sensitivity about mix mean 0.25 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Sensitivity about mix mean 0.25 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Sensitivity about mix mean 0.40 · detected preference | 13 [7.68, 21.6] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Sensitivity about mix mean 0.40 · detected both | 13 [7.68, 21.6] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Sensitivity about fixed zero 0.15 · detected preference | 25 [17.22, 35.6] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Sensitivity about fixed zero 0.15 · detected sensitivity | 171 [159.9, 179.42] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Sensitivity about fixed zero 0.15 · detected both | 9 [4.77, 16.66] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Sensitivity about fixed zero 0.25 · detected preference | 9 [4.77, 16.66] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Sensitivity about fixed zero 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Sensitivity about fixed zero 0.25 · detected both | 9 [4.77, 16.66] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Sensitivity about fixed zero 0.40 · detected preference | 13 [7.68, 21.6] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Sensitivity about fixed zero 0.40 · detected both | 13 [7.68, 21.6] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Both about fixed zero · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Both about fixed zero · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Both about fixed zero · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Proportional · detected preference | 17 [10.75, 26.38] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Proportional · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Higher · Proportional · detected both | 17 [10.75, 26.38] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Item alone · detected preference | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Item alone · detected sensitivity | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Item and context · detected preference | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Item and context · detected sensitivity | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Neutral width · detected preference | 10 [5.48, 17.92] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Neutral width · detected sensitivity | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Preference 0.15 · detected sensitivity | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Preference 0.15 · detected both | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Preference 0.25 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Preference 0.25 · detected sensitivity | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Preference 0.25 · detected both | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Preference 0.40 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Preference 0.40 · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Preference 0.40 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Sensitivity about mix mean 0.15 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Sensitivity about mix mean 0.15 · detected sensitivity | 163 [151.09, 172.54] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Sensitivity about mix mean 0.15 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Sensitivity about mix mean 0.25 · detected preference | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Sensitivity about mix mean 0.25 · detected both | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Sensitivity about mix mean 0.40 · detected preference | 61 [49.07, 74.4] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Sensitivity about mix mean 0.40 · detected both | 61 [49.07, 74.4] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Sensitivity about fixed zero 0.15 · detected preference | 56 [44.47, 69.18] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Sensitivity about fixed zero 0.15 · detected sensitivity | 128 [114.28, 140.66] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Sensitivity about fixed zero 0.15 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Sensitivity about fixed zero 0.25 · detected preference | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Sensitivity about fixed zero 0.25 · detected sensitivity | 198 [192.86, 199.45] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Sensitivity about fixed zero 0.25 · detected both | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Sensitivity about fixed zero 0.40 · detected preference | 13 [7.68, 21.6] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Sensitivity about fixed zero 0.40 · detected both | 13 [7.68, 21.6] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Both about fixed zero · detected preference | 199 [194.45, 199.82] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Both about fixed zero · detected sensitivity | 198 [192.86, 199.45] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Both about fixed zero · detected both | 197 [191.37, 198.98] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Proportional · detected preference | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Proportional · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Left skew · Proportional · detected both | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Item alone · detected preference | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Item alone · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Item and context · detected preference | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Item and context · detected sensitivity | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Neutral width · detected preference | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Neutral width · detected sensitivity | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Preference 0.15 · detected sensitivity | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Preference 0.15 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Preference 0.25 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Preference 0.25 · detected sensitivity | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Preference 0.25 · detected both | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Preference 0.40 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Preference 0.40 · detected sensitivity | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Preference 0.40 · detected both | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Sensitivity about mix mean 0.15 · detected preference | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Sensitivity about mix mean 0.15 · detected sensitivity | 161 [148.91, 170.79] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Sensitivity about mix mean 0.15 · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Sensitivity about mix mean 0.25 · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Sensitivity about mix mean 0.25 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Sensitivity about mix mean 0.40 · detected preference | 58 [46.31, 71.27] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Sensitivity about mix mean 0.40 · detected both | 58 [46.31, 71.27] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Sensitivity about fixed zero 0.15 · detected preference | 72 [59.34, 85.72] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Sensitivity about fixed zero 0.15 · detected sensitivity | 125 [111.23, 137.83] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Sensitivity about fixed zero 0.15 · detected both | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Sensitivity about fixed zero 0.25 · detected preference | 10 [5.48, 17.92] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Sensitivity about fixed zero 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Sensitivity about fixed zero 0.25 · detected both | 10 [5.48, 17.92] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Sensitivity about fixed zero 0.40 · detected preference | 17 [10.75, 26.38] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Sensitivity about fixed zero 0.40 · detected both | 17 [10.75, 26.38] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Both about fixed zero · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Both about fixed zero · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Both about fixed zero · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Proportional · detected preference | 46 [35.42, 58.62] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Proportional · detected sensitivity | 182 [172.45, 188.46] | 200 simulated panels | 200 | Control |
| Joint screen · Peers · Right skew · Proportional · detected both | 32 [23.13, 43.43] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Item alone · detected preference | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Item alone · detected sensitivity | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Item and context · detected preference | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Item and context · detected sensitivity | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Neutral width · detected preference | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Neutral width · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Preference 0.15 · detected sensitivity | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Preference 0.15 · detected both | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Preference 0.25 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Preference 0.25 · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Preference 0.25 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Preference 0.40 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Preference 0.40 · detected sensitivity | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Preference 0.40 · detected both | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Sensitivity about mix mean 0.15 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Sensitivity about mix mean 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Sensitivity about mix mean 0.15 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Sensitivity about mix mean 0.25 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Sensitivity about mix mean 0.25 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Sensitivity about mix mean 0.40 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Sensitivity about mix mean 0.40 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Sensitivity about fixed zero 0.15 · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Sensitivity about fixed zero 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Sensitivity about fixed zero 0.15 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Sensitivity about fixed zero 0.25 · detected preference | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Sensitivity about fixed zero 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Sensitivity about fixed zero 0.25 · detected both | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Sensitivity about fixed zero 0.40 · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Sensitivity about fixed zero 0.40 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Both about fixed zero · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Both about fixed zero · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Both about fixed zero · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Proportional · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Proportional · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Lower · Proportional · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Item alone · detected preference | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Item alone · detected sensitivity | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Item and context · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Item and context · detected sensitivity | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Neutral width · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Neutral width · detected sensitivity | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Preference 0.15 · detected sensitivity | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Preference 0.15 · detected both | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Preference 0.25 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Preference 0.25 · detected sensitivity | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Preference 0.25 · detected both | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Preference 0.40 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Preference 0.40 · detected sensitivity | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Preference 0.40 · detected both | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Sensitivity about mix mean 0.15 · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Sensitivity about mix mean 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Sensitivity about mix mean 0.15 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Sensitivity about mix mean 0.25 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Sensitivity about mix mean 0.25 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Sensitivity about mix mean 0.40 · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Sensitivity about mix mean 0.40 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Sensitivity about fixed zero 0.15 · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Sensitivity about fixed zero 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Sensitivity about fixed zero 0.15 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Sensitivity about fixed zero 0.25 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Sensitivity about fixed zero 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Sensitivity about fixed zero 0.25 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Sensitivity about fixed zero 0.40 · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Sensitivity about fixed zero 0.40 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Both about fixed zero · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Both about fixed zero · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Both about fixed zero · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Proportional · detected preference | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Proportional · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Balanced · Proportional · detected both | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Item alone · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Item alone · detected sensitivity | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Item and context · detected preference | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Item and context · detected sensitivity | 9 [4.77, 16.66] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Neutral width · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Neutral width · detected sensitivity | 10 [5.48, 17.92] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Preference 0.15 · detected sensitivity | 10 [5.48, 17.92] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Preference 0.15 · detected both | 10 [5.48, 17.92] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Preference 0.25 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Preference 0.25 · detected sensitivity | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Preference 0.25 · detected both | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Preference 0.40 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Preference 0.40 · detected sensitivity | 9 [4.77, 16.66] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Preference 0.40 · detected both | 9 [4.77, 16.66] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Sensitivity about mix mean 0.15 · detected preference | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Sensitivity about mix mean 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Sensitivity about mix mean 0.15 · detected both | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Sensitivity about mix mean 0.25 · detected preference | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Sensitivity about mix mean 0.25 · detected both | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Sensitivity about mix mean 0.40 · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Sensitivity about mix mean 0.40 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Sensitivity about fixed zero 0.15 · detected preference | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Sensitivity about fixed zero 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Sensitivity about fixed zero 0.15 · detected both | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Sensitivity about fixed zero 0.25 · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Sensitivity about fixed zero 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Sensitivity about fixed zero 0.25 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Sensitivity about fixed zero 0.40 · detected preference | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Sensitivity about fixed zero 0.40 · detected both | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Both about fixed zero · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Both about fixed zero · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Both about fixed zero · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Proportional · detected preference | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Proportional · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Higher · Proportional · detected both | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Item alone · detected preference | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Item alone · detected sensitivity | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Item and context · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Item and context · detected sensitivity | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Neutral width · detected preference | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Neutral width · detected sensitivity | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Preference 0.15 · detected sensitivity | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Preference 0.15 · detected both | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Preference 0.25 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Preference 0.25 · detected sensitivity | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Preference 0.25 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Preference 0.40 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Preference 0.40 · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Preference 0.40 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Sensitivity about mix mean 0.15 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Sensitivity about mix mean 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Sensitivity about mix mean 0.15 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Sensitivity about mix mean 0.25 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Sensitivity about mix mean 0.25 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Sensitivity about mix mean 0.40 · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Sensitivity about mix mean 0.40 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Sensitivity about fixed zero 0.15 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Sensitivity about fixed zero 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Sensitivity about fixed zero 0.15 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Sensitivity about fixed zero 0.25 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Sensitivity about fixed zero 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Sensitivity about fixed zero 0.25 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Sensitivity about fixed zero 0.40 · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Sensitivity about fixed zero 0.40 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Both about fixed zero · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Both about fixed zero · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Both about fixed zero · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Proportional · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Proportional · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Left skew · Proportional · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Item alone · detected preference | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Item alone · detected sensitivity | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Item and context · detected preference | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Item and context · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Neutral width · detected preference | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Neutral width · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Preference 0.15 · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Preference 0.15 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Preference 0.25 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Preference 0.25 · detected sensitivity | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Preference 0.25 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Preference 0.40 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Preference 0.40 · detected sensitivity | 14 [8.43, 22.81] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Preference 0.40 · detected both | 14 [8.43, 22.81] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Sensitivity about mix mean 0.15 · detected preference | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Sensitivity about mix mean 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Sensitivity about mix mean 0.15 · detected both | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Sensitivity about mix mean 0.25 · detected preference | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Sensitivity about mix mean 0.25 · detected both | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Sensitivity about mix mean 0.40 · detected preference | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Sensitivity about mix mean 0.40 · detected both | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Sensitivity about fixed zero 0.15 · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Sensitivity about fixed zero 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Sensitivity about fixed zero 0.15 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Sensitivity about fixed zero 0.25 · detected preference | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Sensitivity about fixed zero 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Sensitivity about fixed zero 0.25 · detected both | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Sensitivity about fixed zero 0.40 · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Sensitivity about fixed zero 0.40 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Both about fixed zero · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Both about fixed zero · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Both about fixed zero · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Proportional · detected preference | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Proportional · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Joint screen · External · Right skew · Proportional · detected both | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Item alone · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Item alone · detected sensitivity | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Item and context · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Item and context · detected sensitivity | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Neutral width · detected preference | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Neutral width · detected sensitivity | 15 [9.19, 24.01] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Neutral width · detected both | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Preference 0.15 · detected sensitivity | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Preference 0.15 · detected both | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Preference 0.25 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Preference 0.25 · detected sensitivity | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Preference 0.25 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Preference 0.40 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Preference 0.40 · detected sensitivity | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Preference 0.40 · detected both | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Sensitivity about mix mean 0.15 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Sensitivity about mix mean 0.15 · detected sensitivity | 196 [189.94, 198.44] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Sensitivity about mix mean 0.15 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Sensitivity about mix mean 0.25 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Sensitivity about mix mean 0.25 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Sensitivity about mix mean 0.40 · detected preference | 25 [17.22, 35.6] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Sensitivity about mix mean 0.40 · detected both | 25 [17.22, 35.6] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Sensitivity about fixed zero 0.15 · detected preference | 26 [18.06, 36.73] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Sensitivity about fixed zero 0.15 · detected sensitivity | 186 [177.19, 191.57] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Sensitivity about fixed zero 0.15 · detected both | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Sensitivity about fixed zero 0.25 · detected preference | 10 [5.48, 17.92] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Sensitivity about fixed zero 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Sensitivity about fixed zero 0.25 · detected both | 10 [5.48, 17.92] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Sensitivity about fixed zero 0.40 · detected preference | 18 [11.54, 27.55] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Sensitivity about fixed zero 0.40 · detected both | 18 [11.54, 27.55] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Both about fixed zero · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Both about fixed zero · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Both about fixed zero · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Proportional · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Proportional · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Lower · Proportional · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Item alone · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Item alone · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Item and context · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Item and context · detected sensitivity | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Neutral width · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Neutral width · detected sensitivity | 11 [6.2, 19.16] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Preference 0.15 · detected sensitivity | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Preference 0.15 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Preference 0.25 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Preference 0.25 · detected sensitivity | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Preference 0.25 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Preference 0.40 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Preference 0.40 · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Preference 0.40 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Sensitivity about mix mean 0.15 · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Sensitivity about mix mean 0.15 · detected sensitivity | 198 [192.86, 199.45] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Sensitivity about mix mean 0.15 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Sensitivity about mix mean 0.25 · detected preference | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Sensitivity about mix mean 0.25 · detected both | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Sensitivity about mix mean 0.40 · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Sensitivity about mix mean 0.40 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Sensitivity about fixed zero 0.15 · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Sensitivity about fixed zero 0.15 · detected sensitivity | 198 [192.86, 199.45] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Sensitivity about fixed zero 0.15 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Sensitivity about fixed zero 0.25 · detected preference | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Sensitivity about fixed zero 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Sensitivity about fixed zero 0.25 · detected both | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Sensitivity about fixed zero 0.40 · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Sensitivity about fixed zero 0.40 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Both about fixed zero · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Both about fixed zero · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Both about fixed zero · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Proportional · detected preference | 13 [7.68, 21.6] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Proportional · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Balanced · Proportional · detected both | 13 [7.68, 21.6] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Item alone · detected preference | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Item alone · detected sensitivity | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Item and context · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Item and context · detected sensitivity | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Neutral width · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Neutral width · detected sensitivity | 14 [8.43, 22.81] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Preference 0.15 · detected sensitivity | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Preference 0.15 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Preference 0.25 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Preference 0.25 · detected sensitivity | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Preference 0.25 · detected both | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Preference 0.40 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Preference 0.40 · detected sensitivity | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Preference 0.40 · detected both | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Sensitivity about mix mean 0.15 · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Sensitivity about mix mean 0.15 · detected sensitivity | 194 [187.22, 197.24] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Sensitivity about mix mean 0.15 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Sensitivity about mix mean 0.25 · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Sensitivity about mix mean 0.25 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Sensitivity about mix mean 0.40 · detected preference | 22 [14.75, 32.19] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Sensitivity about mix mean 0.40 · detected both | 22 [14.75, 32.19] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Sensitivity about fixed zero 0.15 · detected preference | 27 [18.89, 37.86] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Sensitivity about fixed zero 0.15 · detected sensitivity | 184 [174.8, 190.03] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Sensitivity about fixed zero 0.15 · detected both | 11 [6.2, 19.16] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Sensitivity about fixed zero 0.25 · detected preference | 10 [5.48, 17.92] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Sensitivity about fixed zero 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Sensitivity about fixed zero 0.25 · detected both | 10 [5.48, 17.92] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Sensitivity about fixed zero 0.40 · detected preference | 22 [14.75, 32.19] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Sensitivity about fixed zero 0.40 · detected both | 22 [14.75, 32.19] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Both about fixed zero · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Both about fixed zero · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Both about fixed zero · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Proportional · detected preference | 23 [15.57, 33.33] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Proportional · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Higher · Proportional · detected both | 23 [15.57, 33.33] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Item alone · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Item alone · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Item and context · detected preference | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Item and context · detected sensitivity | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Neutral width · detected preference | 14 [8.43, 22.81] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Neutral width · detected sensitivity | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Preference 0.15 · detected sensitivity | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Preference 0.15 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Preference 0.25 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Preference 0.25 · detected sensitivity | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Preference 0.25 · detected both | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Preference 0.40 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Preference 0.40 · detected sensitivity | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Preference 0.40 · detected both | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Sensitivity about mix mean 0.15 · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Sensitivity about mix mean 0.15 · detected sensitivity | 178 [167.81, 185.25] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Sensitivity about mix mean 0.15 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Sensitivity about mix mean 0.25 · detected preference | 15 [9.19, 24.01] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Sensitivity about mix mean 0.25 · detected both | 15 [9.19, 24.01] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Sensitivity about mix mean 0.40 · detected preference | 87 [73.63, 100.86] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Sensitivity about mix mean 0.40 · detected both | 87 [73.63, 100.86] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Sensitivity about fixed zero 0.15 · detected preference | 61 [49.07, 74.4] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Sensitivity about fixed zero 0.15 · detected sensitivity | 149 [136.07, 160.08] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Sensitivity about fixed zero 0.15 · detected both | 10 [5.48, 17.92] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Sensitivity about fixed zero 0.25 · detected preference | 13 [7.68, 21.6] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Sensitivity about fixed zero 0.25 · detected sensitivity | 198 [192.86, 199.45] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Sensitivity about fixed zero 0.25 · detected both | 11 [6.2, 19.16] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Sensitivity about fixed zero 0.40 · detected preference | 26 [18.06, 36.73] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Sensitivity about fixed zero 0.40 · detected both | 26 [18.06, 36.73] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Both about fixed zero · detected preference | 199 [194.45, 199.82] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Both about fixed zero · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Both about fixed zero · detected both | 199 [194.45, 199.82] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Proportional · detected preference | 15 [9.19, 24.01] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Proportional · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Left skew · Proportional · detected both | 15 [9.19, 24.01] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Item alone · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Item alone · detected sensitivity | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Item and context · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Item and context · detected sensitivity | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Neutral width · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Neutral width · detected sensitivity | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Preference 0.15 · detected sensitivity | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Preference 0.15 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Preference 0.25 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Preference 0.25 · detected sensitivity | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Preference 0.25 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Preference 0.40 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Preference 0.40 · detected sensitivity | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Preference 0.40 · detected both | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Sensitivity about mix mean 0.15 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Sensitivity about mix mean 0.15 · detected sensitivity | 172 [161.02, 180.27] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Sensitivity about mix mean 0.15 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Sensitivity about mix mean 0.25 · detected preference | 11 [6.2, 19.16] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Sensitivity about mix mean 0.25 · detected both | 11 [6.2, 19.16] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Sensitivity about mix mean 0.40 · detected preference | 76 [63.12, 89.79] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Sensitivity about mix mean 0.40 · detected both | 76 [63.12, 89.79] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Sensitivity about fixed zero 0.15 · detected preference | 74 [61.23, 87.75] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Sensitivity about fixed zero 0.15 · detected sensitivity | 140 [126.64, 151.85] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Sensitivity about fixed zero 0.15 · detected both | 14 [8.43, 22.81] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Sensitivity about fixed zero 0.25 · detected preference | 14 [8.43, 22.81] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Sensitivity about fixed zero 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Sensitivity about fixed zero 0.25 · detected both | 14 [8.43, 22.81] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Sensitivity about fixed zero 0.40 · detected preference | 28 [19.73, 38.98] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Sensitivity about fixed zero 0.40 · detected both | 28 [19.73, 38.98] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Both about fixed zero · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Both about fixed zero · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Both about fixed zero · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Proportional · detected preference | 56 [44.47, 69.18] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Proportional · detected sensitivity | 186 [177.19, 191.57] | 200 simulated panels | 200 | Control |
| Marginal screen · Peers · Right skew · Proportional · detected both | 42 [31.86, 54.33] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Item alone · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Item alone · detected sensitivity | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Item and context · detected preference | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Item and context · detected sensitivity | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Neutral width · detected preference | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Neutral width · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Preference 0.15 · detected sensitivity | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Preference 0.15 · detected both | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Preference 0.25 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Preference 0.25 · detected sensitivity | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Preference 0.25 · detected both | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Preference 0.40 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Preference 0.40 · detected sensitivity | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Preference 0.40 · detected both | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Sensitivity about mix mean 0.15 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Sensitivity about mix mean 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Sensitivity about mix mean 0.15 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Sensitivity about mix mean 0.25 · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Sensitivity about mix mean 0.25 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Sensitivity about mix mean 0.40 · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Sensitivity about mix mean 0.40 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Sensitivity about fixed zero 0.15 · detected preference | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Sensitivity about fixed zero 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Sensitivity about fixed zero 0.15 · detected both | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Sensitivity about fixed zero 0.25 · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Sensitivity about fixed zero 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Sensitivity about fixed zero 0.25 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Sensitivity about fixed zero 0.40 · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Sensitivity about fixed zero 0.40 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Both about fixed zero · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Both about fixed zero · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Both about fixed zero · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Proportional · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Proportional · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Lower · Proportional · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Item alone · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Item alone · detected sensitivity | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Item and context · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Item and context · detected sensitivity | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Neutral width · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Neutral width · detected sensitivity | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Preference 0.15 · detected sensitivity | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Preference 0.15 · detected both | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Preference 0.25 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Preference 0.25 · detected sensitivity | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Preference 0.25 · detected both | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Preference 0.40 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Preference 0.40 · detected sensitivity | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Preference 0.40 · detected both | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Sensitivity about mix mean 0.15 · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Sensitivity about mix mean 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Sensitivity about mix mean 0.15 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Sensitivity about mix mean 0.25 · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Sensitivity about mix mean 0.25 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Sensitivity about mix mean 0.40 · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Sensitivity about mix mean 0.40 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Sensitivity about fixed zero 0.15 · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Sensitivity about fixed zero 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Sensitivity about fixed zero 0.15 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Sensitivity about fixed zero 0.25 · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Sensitivity about fixed zero 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Sensitivity about fixed zero 0.25 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Sensitivity about fixed zero 0.40 · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Sensitivity about fixed zero 0.40 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Both about fixed zero · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Both about fixed zero · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Both about fixed zero · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Proportional · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Proportional · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Balanced · Proportional · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Item alone · detected preference | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Item alone · detected sensitivity | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Item and context · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Item and context · detected sensitivity | 9 [4.77, 16.66] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Neutral width · detected preference | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Neutral width · detected sensitivity | 10 [5.48, 17.92] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Preference 0.15 · detected sensitivity | 11 [6.2, 19.16] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Preference 0.15 · detected both | 11 [6.2, 19.16] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Preference 0.25 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Preference 0.25 · detected sensitivity | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Preference 0.25 · detected both | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Preference 0.40 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Preference 0.40 · detected sensitivity | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Preference 0.40 · detected both | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Sensitivity about mix mean 0.15 · detected preference | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Sensitivity about mix mean 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Sensitivity about mix mean 0.15 · detected both | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Sensitivity about mix mean 0.25 · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Sensitivity about mix mean 0.25 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Sensitivity about mix mean 0.40 · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Sensitivity about mix mean 0.40 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Sensitivity about fixed zero 0.15 · detected preference | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Sensitivity about fixed zero 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Sensitivity about fixed zero 0.15 · detected both | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Sensitivity about fixed zero 0.25 · detected preference | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Sensitivity about fixed zero 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Sensitivity about fixed zero 0.25 · detected both | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Sensitivity about fixed zero 0.40 · detected preference | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Sensitivity about fixed zero 0.40 · detected both | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Both about fixed zero · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Both about fixed zero · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Both about fixed zero · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Proportional · detected preference | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Proportional · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Higher · Proportional · detected both | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Item alone · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Item alone · detected sensitivity | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Item and context · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Item and context · detected sensitivity | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Neutral width · detected preference | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Neutral width · detected sensitivity | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Preference 0.15 · detected sensitivity | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Preference 0.15 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Preference 0.25 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Preference 0.25 · detected sensitivity | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Preference 0.25 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Preference 0.40 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Preference 0.40 · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Preference 0.40 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Sensitivity about mix mean 0.15 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Sensitivity about mix mean 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Sensitivity about mix mean 0.15 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Sensitivity about mix mean 0.25 · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Sensitivity about mix mean 0.25 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Sensitivity about mix mean 0.40 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Sensitivity about mix mean 0.40 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Sensitivity about fixed zero 0.15 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Sensitivity about fixed zero 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Sensitivity about fixed zero 0.15 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Sensitivity about fixed zero 0.25 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Sensitivity about fixed zero 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Sensitivity about fixed zero 0.25 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Sensitivity about fixed zero 0.40 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Sensitivity about fixed zero 0.40 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Both about fixed zero · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Both about fixed zero · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Both about fixed zero · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Proportional · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Proportional · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Left skew · Proportional · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Item alone · detected preference | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Item alone · detected sensitivity | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Item and context · detected preference | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Item and context · detected sensitivity | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Neutral width · detected preference | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Neutral width · detected sensitivity | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Preference 0.15 · detected sensitivity | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Preference 0.15 · detected both | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Preference 0.25 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Preference 0.25 · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Preference 0.25 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Preference 0.40 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Preference 0.40 · detected sensitivity | 15 [9.19, 24.01] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Preference 0.40 · detected both | 15 [9.19, 24.01] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Sensitivity about mix mean 0.15 · detected preference | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Sensitivity about mix mean 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Sensitivity about mix mean 0.15 · detected both | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Sensitivity about mix mean 0.25 · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Sensitivity about mix mean 0.25 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Sensitivity about mix mean 0.40 · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Sensitivity about mix mean 0.40 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Sensitivity about fixed zero 0.15 · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Sensitivity about fixed zero 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Sensitivity about fixed zero 0.15 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Sensitivity about fixed zero 0.25 · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Sensitivity about fixed zero 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Sensitivity about fixed zero 0.25 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Sensitivity about fixed zero 0.40 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Sensitivity about fixed zero 0.40 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Both about fixed zero · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Both about fixed zero · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Both about fixed zero · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Proportional · detected preference | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Proportional · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Marginal screen · External · Right skew · Proportional · detected both | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |

</details>

**Verdict — Separation missed the error limit.** With the simulated external reference the joint screen recovered both planted effects in 200 of 200 panels in every mix. Sensitivity alone triggered at most 7 preference calls. But preference alone produced 12 false sensitivity calls in the higher mix at the middle dose and 14 in the right-skewed mix at the high dose. The latter also produced 5 width calls, for 19 combined against a limit of 18. Peers passed only the balanced mix. Under right skew, weak sensitivity about zero produced 72 false preference calls and the proportional challenge produced 46. The marginal screen also disqualified both axes. Both implementations agreed on all 120,000 decisions across the two screens.

**Limit.** The external reference is hypothetical. Recovery when both effects are present cannot by itself rule out false detections when only one is present.

**Withholding and release condition.** All reported counts describe constructed panels. Neither reader used human answers. A human study would require a separate registration, verified contributor identities, disclosure review and a suitable measure. The [DICES guide](https://github.com/google-research-datasets/dices-dataset/blob/b5596d9edd585361967991a591abc7b11fb1f7a3/990/README.md#L35-L58) describes expert harm categories. The material reviewed supplies no calibrated continuous reference with demonstrated reliability. Both original coverage stops stand.

[Released table](W20-EXT-DICES-CONTINUOUS.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK20/DICES_CONTINUOUS_AUDIT.json)
