# W20-EXT-DICES-ANCHOR · Can we distinguish stable preference from sensitivity when the items lean one way?

**Registered prediction.** A change in sensitivity alone should rarely look like a stable preference. Independent planted effects should be detected together, even on skewed items.

**Source and sample.** Class P. Google LLC, Aroyo et al., [DICES (2023), CC BY 4.0](https://github.com/google-research-datasets/dices-dataset/tree/b5596d9edd585361967991a591abc7b11fb1f7a3). The study used the local projection of assignments. All responses were simulated. All assignments contribute to the peer reference. The target gives equal weight to rater codes covering at least 100 distinct item groups in each of two disjoint halves. Each comparison uses 200 simulated panels. We reused the random draws across conditions within each panel. The shared zero in the balanced mix makes the two slope origins identical there.

**Registered quantities.** Peers means an item score from the other simulated raters. External means a simulated measurement of item strength with independent noise of standard deviation 0.25. We fit a level and a slope separately in each half. We test how strongly each recurs across halves and remove the contribution of a detected slope from the level. Preference here means the remaining recurring tendency to endorse. Sensitivity means a recurring change in response with item strength. We divided the strength scale into five bands and fit a weighted line to the difference between each simulated response curve and its peer reference. We tested each readout with 499 sign reversals and a two-way uncertainty estimate accounting for shared codes and item groups. Lower and higher shift the normal item distribution one standard deviation. Left and right skew use opposite asymmetric distributions with the same respective shifts. Each row identifies the reference, mix, planted condition and what the test detected. Item alone and item with context omit rater effects. Neutral width varies only the middle category. Both combines independent effects of size 0.25. Proportional makes the apparent preference exactly equivalent to moving the reference point of the slope. The estimate counts detections. Size and observations count the same panels. Brackets give separate 95% Wilson intervals for the expected number of detections per 200 panels, rounded to two decimals. Do not pool conditions. Allow at most 10 errors per null or isolated rival and 18 for each registered pair of controls. Recovery must never fall with dose, with at least 170 detections at the middle dose, in each joint challenge and for sensitivity under proportional effects. At most 10 separate preference calls are allowed under proportional effects. An axis has to pass every mix. [Registration](../../design/stage-15/week20/DICES_ANCHOR.md).

External · Right skew · Proportional · detected preference: 23 [15.57, 33.33] (200 simulated panels).

<details><summary>All 450 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Peers · Lower · Item alone · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Peers · Lower · Item alone · detected sensitivity | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Peers · Lower · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Peers · Lower · Item and context · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Peers · Lower · Item and context · detected sensitivity | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Peers · Lower · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Peers · Lower · Neutral width · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Peers · Lower · Neutral width · detected sensitivity | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| Peers · Lower · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Peers · Lower · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Lower · Preference 0.15 · detected sensitivity | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Peers · Lower · Preference 0.15 · detected both | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Peers · Lower · Preference 0.25 · detected preference | 199 [194.45, 199.82] | 200 simulated panels | 200 | Control |
| Peers · Lower · Preference 0.25 · detected sensitivity | 15 [9.19, 24.01] | 200 simulated panels | 200 | Control |
| Peers · Lower · Preference 0.25 · detected both | 14 [8.43, 22.81] | 200 simulated panels | 200 | Control |
| Peers · Lower · Preference 0.40 · detected preference | 169 [157.68, 177.72] | 200 simulated panels | 200 | Control |
| Peers · Lower · Preference 0.40 · detected sensitivity | 65 [52.78, 78.54] | 200 simulated panels | 200 | Control |
| Peers · Lower · Preference 0.40 · detected both | 34 [24.86, 45.63] | 200 simulated panels | 200 | Control |
| Peers · Lower · Sensitivity about mix mean 0.15 · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Peers · Lower · Sensitivity about mix mean 0.15 · detected sensitivity | 181 [171.28, 187.67] | 200 simulated panels | 200 | Control |
| Peers · Lower · Sensitivity about mix mean 0.15 · detected both | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Peers · Lower · Sensitivity about mix mean 0.25 · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Peers · Lower · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Lower · Sensitivity about mix mean 0.25 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Peers · Lower · Sensitivity about mix mean 0.40 · detected preference | 33 [23.99, 44.53] | 200 simulated panels | 200 | Control |
| Peers · Lower · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Lower · Sensitivity about mix mean 0.40 · detected both | 33 [23.99, 44.53] | 200 simulated panels | 200 | Control |
| Peers · Lower · Sensitivity about fixed zero 0.15 · detected preference | 83 [69.79, 96.85] | 200 simulated panels | 200 | Control |
| Peers · Lower · Sensitivity about fixed zero 0.15 · detected sensitivity | 128 [114.28, 140.66] | 200 simulated panels | 200 | Control |
| Peers · Lower · Sensitivity about fixed zero 0.15 · detected both | 11 [6.2, 19.16] | 200 simulated panels | 200 | Control |
| Peers · Lower · Sensitivity about fixed zero 0.25 · detected preference | 16 [9.97, 25.2] | 200 simulated panels | 200 | Control |
| Peers · Lower · Sensitivity about fixed zero 0.25 · detected sensitivity | 199 [194.45, 199.82] | 200 simulated panels | 200 | Control |
| Peers · Lower · Sensitivity about fixed zero 0.25 · detected both | 15 [9.19, 24.01] | 200 simulated panels | 200 | Control |
| Peers · Lower · Sensitivity about fixed zero 0.40 · detected preference | 63 [50.92, 76.47] | 200 simulated panels | 200 | Control |
| Peers · Lower · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Lower · Sensitivity about fixed zero 0.40 · detected both | 63 [50.92, 76.47] | 200 simulated panels | 200 | Control |
| Peers · Lower · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Lower · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Lower · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Lower · Both about fixed zero · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Lower · Both about fixed zero · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Lower · Both about fixed zero · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Lower · Proportional · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Peers · Lower · Proportional · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Lower · Proportional · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Item alone · detected preference | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Item alone · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Item and context · detected preference | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Item and context · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Neutral width · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Neutral width · detected sensitivity | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Preference 0.15 · detected sensitivity | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Preference 0.15 · detected both | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Preference 0.25 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Preference 0.25 · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Preference 0.25 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Preference 0.40 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Preference 0.40 · detected sensitivity | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Preference 0.40 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Sensitivity about mix mean 0.15 · detected preference | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Sensitivity about mix mean 0.15 · detected sensitivity | 184 [174.8, 190.03] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Sensitivity about mix mean 0.15 · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Sensitivity about mix mean 0.25 · detected preference | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Sensitivity about mix mean 0.25 · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Sensitivity about mix mean 0.40 · detected preference | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Sensitivity about mix mean 0.40 · detected both | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Sensitivity about fixed zero 0.15 · detected preference | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Sensitivity about fixed zero 0.15 · detected sensitivity | 184 [174.8, 190.03] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Sensitivity about fixed zero 0.15 · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Sensitivity about fixed zero 0.25 · detected preference | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Sensitivity about fixed zero 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Sensitivity about fixed zero 0.25 · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Sensitivity about fixed zero 0.40 · detected preference | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Sensitivity about fixed zero 0.40 · detected both | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Both about fixed zero · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Both about fixed zero · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Both about fixed zero · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Proportional · detected preference | 14 [8.43, 22.81] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Proportional · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Balanced · Proportional · detected both | 14 [8.43, 22.81] | 200 simulated panels | 200 | Control |
| Peers · Higher · Item alone · detected preference | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| Peers · Higher · Item alone · detected sensitivity | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Peers · Higher · Item alone · detected both | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| Peers · Higher · Item and context · detected preference | 9 [4.77, 16.66] | 200 simulated panels | 200 | Control |
| Peers · Higher · Item and context · detected sensitivity | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| Peers · Higher · Item and context · detected both | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| Peers · Higher · Neutral width · detected preference | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Peers · Higher · Neutral width · detected sensitivity | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Peers · Higher · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Peers · Higher · Preference 0.15 · detected preference | 199 [194.45, 199.82] | 200 simulated panels | 200 | Control |
| Peers · Higher · Preference 0.15 · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Peers · Higher · Preference 0.15 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Peers · Higher · Preference 0.25 · detected preference | 199 [194.45, 199.82] | 200 simulated panels | 200 | Control |
| Peers · Higher · Preference 0.25 · detected sensitivity | 13 [7.68, 21.6] | 200 simulated panels | 200 | Control |
| Peers · Higher · Preference 0.25 · detected both | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| Peers · Higher · Preference 0.40 · detected preference | 170 [158.79, 178.57] | 200 simulated panels | 200 | Control |
| Peers · Higher · Preference 0.40 · detected sensitivity | 62 [50, 75.43] | 200 simulated panels | 200 | Control |
| Peers · Higher · Preference 0.40 · detected both | 32 [23.13, 43.43] | 200 simulated panels | 200 | Control |
| Peers · Higher · Sensitivity about mix mean 0.15 · detected preference | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| Peers · Higher · Sensitivity about mix mean 0.15 · detected sensitivity | 183 [173.62, 189.25] | 200 simulated panels | 200 | Control |
| Peers · Higher · Sensitivity about mix mean 0.15 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Peers · Higher · Sensitivity about mix mean 0.25 · detected preference | 13 [7.68, 21.6] | 200 simulated panels | 200 | Control |
| Peers · Higher · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Higher · Sensitivity about mix mean 0.25 · detected both | 13 [7.68, 21.6] | 200 simulated panels | 200 | Control |
| Peers · Higher · Sensitivity about mix mean 0.40 · detected preference | 32 [23.13, 43.43] | 200 simulated panels | 200 | Control |
| Peers · Higher · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Higher · Sensitivity about mix mean 0.40 · detected both | 32 [23.13, 43.43] | 200 simulated panels | 200 | Control |
| Peers · Higher · Sensitivity about fixed zero 0.15 · detected preference | 75 [62.17, 88.77] | 200 simulated panels | 200 | Control |
| Peers · Higher · Sensitivity about fixed zero 0.15 · detected sensitivity | 137 [123.53, 149.08] | 200 simulated panels | 200 | Control |
| Peers · Higher · Sensitivity about fixed zero 0.15 · detected both | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| Peers · Higher · Sensitivity about fixed zero 0.25 · detected preference | 18 [11.54, 27.55] | 200 simulated panels | 200 | Control |
| Peers · Higher · Sensitivity about fixed zero 0.25 · detected sensitivity | 199 [194.45, 199.82] | 200 simulated panels | 200 | Control |
| Peers · Higher · Sensitivity about fixed zero 0.25 · detected both | 17 [10.75, 26.38] | 200 simulated panels | 200 | Control |
| Peers · Higher · Sensitivity about fixed zero 0.40 · detected preference | 62 [50, 75.43] | 200 simulated panels | 200 | Control |
| Peers · Higher · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Higher · Sensitivity about fixed zero 0.40 · detected both | 62 [50, 75.43] | 200 simulated panels | 200 | Control |
| Peers · Higher · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Higher · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Higher · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Higher · Both about fixed zero · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Higher · Both about fixed zero · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Higher · Both about fixed zero · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Higher · Proportional · detected preference | 135 [121.46, 147.22] | 200 simulated panels | 200 | Control |
| Peers · Higher · Proportional · detected sensitivity | 183 [173.62, 189.25] | 200 simulated panels | 200 | Control |
| Peers · Higher · Proportional · detected both | 118 [104.15, 131.17] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Item alone · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Item alone · detected sensitivity | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Item and context · detected preference | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Item and context · detected sensitivity | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Neutral width · detected preference | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Neutral width · detected sensitivity | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Preference 0.15 · detected sensitivity | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Preference 0.15 · detected both | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Preference 0.25 · detected preference | 196 [189.94, 198.44] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Preference 0.25 · detected sensitivity | 19 [12.33, 28.72] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Preference 0.25 · detected both | 15 [9.19, 24.01] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Preference 0.40 · detected preference | 143 [129.77, 154.61] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Preference 0.40 · detected sensitivity | 94 [80.41, 107.82] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Preference 0.40 · detected both | 37 [27.46, 48.91] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Sensitivity about mix mean 0.15 · detected preference | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Sensitivity about mix mean 0.15 · detected sensitivity | 163 [151.09, 172.54] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Sensitivity about mix mean 0.15 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Sensitivity about mix mean 0.25 · detected preference | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Sensitivity about mix mean 0.25 · detected both | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Sensitivity about mix mean 0.40 · detected preference | 96 [82.36, 109.79] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Sensitivity about mix mean 0.40 · detected both | 96 [82.36, 109.79] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Sensitivity about fixed zero 0.15 · detected preference | 121 [107.18, 134.03] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Sensitivity about fixed zero 0.15 · detected sensitivity | 87 [73.63, 100.86] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Sensitivity about fixed zero 0.15 · detected both | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Sensitivity about fixed zero 0.25 · detected preference | 25 [17.22, 35.6] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Sensitivity about fixed zero 0.25 · detected sensitivity | 190 [182.08, 194.52] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Sensitivity about fixed zero 0.25 · detected both | 15 [9.19, 24.01] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Sensitivity about fixed zero 0.40 · detected preference | 63 [50.92, 76.47] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Sensitivity about fixed zero 0.40 · detected both | 63 [50.92, 76.47] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Both about fixed zero · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Both about fixed zero · detected sensitivity | 196 [189.94, 198.44] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Both about fixed zero · detected both | 196 [189.94, 198.44] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Proportional · detected preference | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Proportional · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Left skew · Proportional · detected both | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Item alone · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Item alone · detected sensitivity | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Item and context · detected preference | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Item and context · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Neutral width · detected preference | 9 [4.77, 16.66] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Neutral width · detected sensitivity | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Preference 0.15 · detected sensitivity | 9 [4.77, 16.66] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Preference 0.15 · detected both | 9 [4.77, 16.66] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Preference 0.25 · detected preference | 196 [189.94, 198.44] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Preference 0.25 · detected sensitivity | 24 [16.4, 34.47] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Preference 0.25 · detected both | 20 [13.13, 29.88] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Preference 0.40 · detected preference | 158 [145.67, 168.14] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Preference 0.40 · detected sensitivity | 83 [69.79, 96.85] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Preference 0.40 · detected both | 41 [30.97, 53.25] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Sensitivity about mix mean 0.15 · detected preference | 13 [7.68, 21.6] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Sensitivity about mix mean 0.15 · detected sensitivity | 157 [144.6, 167.26] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Sensitivity about mix mean 0.15 · detected both | 9 [4.77, 16.66] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Sensitivity about mix mean 0.25 · detected preference | 16 [9.97, 25.2] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Sensitivity about mix mean 0.25 · detected both | 16 [9.97, 25.2] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Sensitivity about mix mean 0.40 · detected preference | 99 [85.29, 112.75] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Sensitivity about mix mean 0.40 · detected both | 99 [85.29, 112.75] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Sensitivity about fixed zero 0.15 · detected preference | 123 [109.2, 135.93] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Sensitivity about fixed zero 0.15 · detected sensitivity | 97 [83.33, 110.78] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Sensitivity about fixed zero 0.15 · detected both | 20 [13.13, 29.88] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Sensitivity about fixed zero 0.25 · detected preference | 22 [14.75, 32.19] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Sensitivity about fixed zero 0.25 · detected sensitivity | 193 [185.91, 196.59] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Sensitivity about fixed zero 0.25 · detected both | 15 [9.19, 24.01] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Sensitivity about fixed zero 0.40 · detected preference | 57 [45.39, 70.23] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Sensitivity about fixed zero 0.40 · detected both | 57 [45.39, 70.23] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Both about fixed zero · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Both about fixed zero · detected sensitivity | 197 [191.37, 198.98] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Both about fixed zero · detected both | 197 [191.37, 198.98] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Proportional · detected preference | 169 [157.68, 177.72] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Proportional · detected sensitivity | 144 [130.82, 155.53] | 200 simulated panels | 200 | Control |
| Peers · Right skew · Proportional · detected both | 113 [99.14, 126.37] | 200 simulated panels | 200 | Control |
| External · Lower · Item alone · detected preference | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| External · Lower · Item alone · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| External · Lower · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| External · Lower · Item and context · detected preference | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| External · Lower · Item and context · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| External · Lower · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| External · Lower · Neutral width · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| External · Lower · Neutral width · detected sensitivity | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| External · Lower · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| External · Lower · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Lower · Preference 0.15 · detected sensitivity | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| External · Lower · Preference 0.15 · detected both | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| External · Lower · Preference 0.25 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Lower · Preference 0.25 · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| External · Lower · Preference 0.25 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| External · Lower · Preference 0.40 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Lower · Preference 0.40 · detected sensitivity | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| External · Lower · Preference 0.40 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| External · Lower · Sensitivity about mix mean 0.15 · detected preference | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| External · Lower · Sensitivity about mix mean 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Lower · Sensitivity about mix mean 0.15 · detected both | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| External · Lower · Sensitivity about mix mean 0.25 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| External · Lower · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Lower · Sensitivity about mix mean 0.25 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| External · Lower · Sensitivity about mix mean 0.40 · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| External · Lower · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Lower · Sensitivity about mix mean 0.40 · detected both | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| External · Lower · Sensitivity about fixed zero 0.15 · detected preference | 9 [4.77, 16.66] | 200 simulated panels | 200 | Control |
| External · Lower · Sensitivity about fixed zero 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Lower · Sensitivity about fixed zero 0.15 · detected both | 9 [4.77, 16.66] | 200 simulated panels | 200 | Control |
| External · Lower · Sensitivity about fixed zero 0.25 · detected preference | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| External · Lower · Sensitivity about fixed zero 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Lower · Sensitivity about fixed zero 0.25 · detected both | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| External · Lower · Sensitivity about fixed zero 0.40 · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| External · Lower · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Lower · Sensitivity about fixed zero 0.40 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| External · Lower · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Lower · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Lower · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Lower · Both about fixed zero · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Lower · Both about fixed zero · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Lower · Both about fixed zero · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Lower · Proportional · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| External · Lower · Proportional · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Lower · Proportional · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| External · Balanced · Item alone · detected preference | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| External · Balanced · Item alone · detected sensitivity | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| External · Balanced · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| External · Balanced · Item and context · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| External · Balanced · Item and context · detected sensitivity | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| External · Balanced · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| External · Balanced · Neutral width · detected preference | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| External · Balanced · Neutral width · detected sensitivity | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| External · Balanced · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| External · Balanced · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Balanced · Preference 0.15 · detected sensitivity | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| External · Balanced · Preference 0.15 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| External · Balanced · Preference 0.25 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Balanced · Preference 0.25 · detected sensitivity | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| External · Balanced · Preference 0.25 · detected both | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| External · Balanced · Preference 0.40 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Balanced · Preference 0.40 · detected sensitivity | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| External · Balanced · Preference 0.40 · detected both | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| External · Balanced · Sensitivity about mix mean 0.15 · detected preference | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| External · Balanced · Sensitivity about mix mean 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Balanced · Sensitivity about mix mean 0.15 · detected both | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| External · Balanced · Sensitivity about mix mean 0.25 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| External · Balanced · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Balanced · Sensitivity about mix mean 0.25 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| External · Balanced · Sensitivity about mix mean 0.40 · detected preference | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| External · Balanced · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Balanced · Sensitivity about mix mean 0.40 · detected both | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| External · Balanced · Sensitivity about fixed zero 0.15 · detected preference | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| External · Balanced · Sensitivity about fixed zero 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Balanced · Sensitivity about fixed zero 0.15 · detected both | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| External · Balanced · Sensitivity about fixed zero 0.25 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| External · Balanced · Sensitivity about fixed zero 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Balanced · Sensitivity about fixed zero 0.25 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| External · Balanced · Sensitivity about fixed zero 0.40 · detected preference | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| External · Balanced · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Balanced · Sensitivity about fixed zero 0.40 · detected both | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| External · Balanced · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Balanced · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Balanced · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Balanced · Both about fixed zero · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Balanced · Both about fixed zero · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Balanced · Both about fixed zero · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Balanced · Proportional · detected preference | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| External · Balanced · Proportional · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Balanced · Proportional · detected both | 2 [0.55, 7.14] | 200 simulated panels | 200 | Control |
| External · Higher · Item alone · detected preference | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| External · Higher · Item alone · detected sensitivity | 1 [0.18, 5.55] | 200 simulated panels | 200 | Control |
| External · Higher · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| External · Higher · Item and context · detected preference | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| External · Higher · Item and context · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| External · Higher · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| External · Higher · Neutral width · detected preference | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| External · Higher · Neutral width · detected sensitivity | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| External · Higher · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| External · Higher · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Higher · Preference 0.15 · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| External · Higher · Preference 0.15 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| External · Higher · Preference 0.25 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Higher · Preference 0.25 · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| External · Higher · Preference 0.25 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| External · Higher · Preference 0.40 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Higher · Preference 0.40 · detected sensitivity | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| External · Higher · Preference 0.40 · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| External · Higher · Sensitivity about mix mean 0.15 · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| External · Higher · Sensitivity about mix mean 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Higher · Sensitivity about mix mean 0.15 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| External · Higher · Sensitivity about mix mean 0.25 · detected preference | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| External · Higher · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Higher · Sensitivity about mix mean 0.25 · detected both | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| External · Higher · Sensitivity about mix mean 0.40 · detected preference | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| External · Higher · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Higher · Sensitivity about mix mean 0.40 · detected both | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| External · Higher · Sensitivity about fixed zero 0.15 · detected preference | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| External · Higher · Sensitivity about fixed zero 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Higher · Sensitivity about fixed zero 0.15 · detected both | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| External · Higher · Sensitivity about fixed zero 0.25 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| External · Higher · Sensitivity about fixed zero 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Higher · Sensitivity about fixed zero 0.25 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| External · Higher · Sensitivity about fixed zero 0.40 · detected preference | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| External · Higher · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Higher · Sensitivity about fixed zero 0.40 · detected both | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| External · Higher · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Higher · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Higher · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Higher · Both about fixed zero · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Higher · Both about fixed zero · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Higher · Both about fixed zero · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Higher · Proportional · detected preference | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| External · Higher · Proportional · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Higher · Proportional · detected both | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| External · Left skew · Item alone · detected preference | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| External · Left skew · Item alone · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| External · Left skew · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| External · Left skew · Item and context · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| External · Left skew · Item and context · detected sensitivity | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| External · Left skew · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| External · Left skew · Neutral width · detected preference | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| External · Left skew · Neutral width · detected sensitivity | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| External · Left skew · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| External · Left skew · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Left skew · Preference 0.15 · detected sensitivity | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| External · Left skew · Preference 0.15 · detected both | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| External · Left skew · Preference 0.25 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Left skew · Preference 0.25 · detected sensitivity | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| External · Left skew · Preference 0.25 · detected both | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| External · Left skew · Preference 0.40 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Left skew · Preference 0.40 · detected sensitivity | 10 [5.48, 17.92] | 200 simulated panels | 200 | Control |
| External · Left skew · Preference 0.40 · detected both | 10 [5.48, 17.92] | 200 simulated panels | 200 | Control |
| External · Left skew · Sensitivity about mix mean 0.15 · detected preference | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| External · Left skew · Sensitivity about mix mean 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Left skew · Sensitivity about mix mean 0.15 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| External · Left skew · Sensitivity about mix mean 0.25 · detected preference | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| External · Left skew · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Left skew · Sensitivity about mix mean 0.25 · detected both | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| External · Left skew · Sensitivity about mix mean 0.40 · detected preference | 10 [5.48, 17.92] | 200 simulated panels | 200 | Control |
| External · Left skew · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Left skew · Sensitivity about mix mean 0.40 · detected both | 10 [5.48, 17.92] | 200 simulated panels | 200 | Control |
| External · Left skew · Sensitivity about fixed zero 0.15 · detected preference | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| External · Left skew · Sensitivity about fixed zero 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Left skew · Sensitivity about fixed zero 0.15 · detected both | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| External · Left skew · Sensitivity about fixed zero 0.25 · detected preference | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| External · Left skew · Sensitivity about fixed zero 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Left skew · Sensitivity about fixed zero 0.25 · detected both | 7 [3.41, 14.09] | 200 simulated panels | 200 | Control |
| External · Left skew · Sensitivity about fixed zero 0.40 · detected preference | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| External · Left skew · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Left skew · Sensitivity about fixed zero 0.40 · detected both | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| External · Left skew · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Left skew · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Left skew · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Left skew · Both about fixed zero · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Left skew · Both about fixed zero · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Left skew · Both about fixed zero · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Left skew · Proportional · detected preference | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| External · Left skew · Proportional · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Left skew · Proportional · detected both | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| External · Right skew · Item alone · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| External · Right skew · Item alone · detected sensitivity | 3 [1.02, 8.63] | 200 simulated panels | 200 | Control |
| External · Right skew · Item alone · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| External · Right skew · Item and context · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| External · Right skew · Item and context · detected sensitivity | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| External · Right skew · Item and context · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| External · Right skew · Neutral width · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| External · Right skew · Neutral width · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| External · Right skew · Neutral width · detected both | 0 [0, 3.77] | 200 simulated panels | 200 | Control |
| External · Right skew · Preference 0.15 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Right skew · Preference 0.15 · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| External · Right skew · Preference 0.15 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| External · Right skew · Preference 0.25 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Right skew · Preference 0.25 · detected sensitivity | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| External · Right skew · Preference 0.25 · detected both | 5 [2.14, 11.44] | 200 simulated panels | 200 | Control |
| External · Right skew · Preference 0.40 · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Right skew · Preference 0.40 · detected sensitivity | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| External · Right skew · Preference 0.40 · detected both | 6 [2.76, 12.78] | 200 simulated panels | 200 | Control |
| External · Right skew · Sensitivity about mix mean 0.15 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| External · Right skew · Sensitivity about mix mean 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Right skew · Sensitivity about mix mean 0.15 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| External · Right skew · Sensitivity about mix mean 0.25 · detected preference | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| External · Right skew · Sensitivity about mix mean 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Right skew · Sensitivity about mix mean 0.25 · detected both | 8 [4.08, 15.39] | 200 simulated panels | 200 | Control |
| External · Right skew · Sensitivity about mix mean 0.40 · detected preference | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| External · Right skew · Sensitivity about mix mean 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Right skew · Sensitivity about mix mean 0.40 · detected both | 12 [6.93, 20.39] | 200 simulated panels | 200 | Control |
| External · Right skew · Sensitivity about fixed zero 0.15 · detected preference | 9 [4.77, 16.66] | 200 simulated panels | 200 | Control |
| External · Right skew · Sensitivity about fixed zero 0.15 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Right skew · Sensitivity about fixed zero 0.15 · detected both | 9 [4.77, 16.66] | 200 simulated panels | 200 | Control |
| External · Right skew · Sensitivity about fixed zero 0.25 · detected preference | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| External · Right skew · Sensitivity about fixed zero 0.25 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Right skew · Sensitivity about fixed zero 0.25 · detected both | 4 [1.56, 10.06] | 200 simulated panels | 200 | Control |
| External · Right skew · Sensitivity about fixed zero 0.40 · detected preference | 11 [6.2, 19.16] | 200 simulated panels | 200 | Control |
| External · Right skew · Sensitivity about fixed zero 0.40 · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Right skew · Sensitivity about fixed zero 0.40 · detected both | 11 [6.2, 19.16] | 200 simulated panels | 200 | Control |
| External · Right skew · Both about mix mean · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Right skew · Both about mix mean · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Right skew · Both about mix mean · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Right skew · Both about fixed zero · detected preference | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Right skew · Both about fixed zero · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Right skew · Both about fixed zero · detected both | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Right skew · Proportional · detected preference | 23 [15.57, 33.33] | 200 simulated panels | 200 | Control |
| External · Right skew · Proportional · detected sensitivity | 200 [196.23, 200] | 200 simulated panels | 200 | Control |
| External · Right skew · Proportional · detected both | 23 [15.57, 33.33] | 200 simulated panels | 200 | Control |

</details>

**Verdict — Neither reference qualified across the five mixes.** Both versions recovered independent effects together in at least 196 of 200 panels in every mix. Under right skew, weak sensitivity about fixed zero triggered 123 false preference calls using peers. The external measure brought that count to 9, but produced 23 false preference calls in the proportional case and 12 under strong sensitivity about the mean. Its left-skew false calls also reached 12 under strong sensitivity about zero. Its higher mix failed the proportional test. Peers failed at least one check in every mix. The implementations agreed on all 60,000 decisions.

**Limit.** The hypothetical external reference reduced several errors. Neither approach reliably identified a distinct preference across the tested conditions.

**Withholding and release condition.** All reported counts describe constructed panels. Neither reader used human answers. A human study would require a separate registration, verified contributor identities, disclosure review and a suitable measure. The [DICES guide](https://github.com/google-research-datasets/dices-dataset/blob/b5596d9edd585361967991a591abc7b11fb1f7a3/990/README.md#L35-L58) describes expert harm categories. The material reviewed supplies no calibrated continuous reference with demonstrated reliability. Both original coverage stops stand.

[Released table](W20-EXT-DICES-ANCHOR.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK20/DICES_ANCHOR_AUDIT.json)
