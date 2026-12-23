# W16-SPEECH-3 · How do reports of anxiety vary with other answers in social and task settings?

**Registered prediction.** A five-component description should add at least .005 nats per held person over simpler models and the weights should change between settings. The calibration failed.

**Source and sample.** Class P. [EMOTIONS](https://doi.org/10.5334/jopd.83) 0057 and 0056 under CC BY 4.0. [College Experience](https://doi.org/10.1145/3643501) 0040 under CC BY-NC-SA 4.0. [GoEmotions](https://github.com/google-research/google-research/tree/master/goemotions) under Apache 2.0. Require both settings within a diary. The route intersection in 0057 is 1,678 people. The planning count of 1,578 was used only for calibration. Diary 0056 contributes 307 people. Diary 0040 has 218 people with complete joint answers. The comment comparison pairs marked and unmarked ratings within 1,532 comments. Size counts raters. Each binary label contrast uses a Dirichlet prior of one half per category and a raw check.

**Registered quantities.** The [fallback design](../../design/stage-15/week16/SPEECH_3_DESCRIPTION.md) gives each mapping. Slopes are latent response steps per full predictor range in a left-censored model with a person intercept. Gains are nats per person across five held folds. Intervals use 2,000 whole-person or whole-comment draws with one-step slope updates. Control rows summarize 200 fixed-fit diagnostics each, with smooth covariance or reporting errors correlated at −.10. The common measures alone enter the task minus social difference.

0057 social · insecurity and shame: 4.71963 [4.35633, 5.06262] (1678 people).

<details><summary>All 203 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| 0057 social · insecurity and shame | 4.71963 [4.35633, 5.06262] | 1678 people | 37264 | Descriptive |
| 0057 social · sadness group | 2.9432 [2.6693, 3.19426] | 1678 people | 37264 | Descriptive |
| 0057 social · anger and resentment | -1.21761 [-1.47868, -0.9439] | 1678 people | 37264 | Descriptive |
| 0057 social · low relaxation | 1.28485 [1.10909, 1.45898] | 1678 people | 37264 | Descriptive |
| 0057 social · gain vs threat | 0.469464 [0.39435, 0.551089] | 1678 people | 37264 | Descriptive |
| 0057 social · gain vs stress | 1.36004 [1.21548, 1.50257] | 1678 people | 37264 | Descriptive |
| 0057 social · gain vs threat and sadness | 0.154241 [0.114919, 0.192883] | 1678 people | 37264 | Descriptive |
| 0057 task · insecurity and shame | 4.50501 [3.97044, 4.97479] | 1678 people | 24693 | Descriptive |
| 0057 task · sadness group | 2.98059 [2.71562, 3.22761] | 1678 people | 24693 | Descriptive |
| 0057 task · anger and resentment | 0.222057 [-0.123304, 0.55495] | 1678 people | 24693 | Descriptive |
| 0057 task · low relaxation | 1.31972 [1.15358, 1.48129] | 1678 people | 24693 | Descriptive |
| 0057 task · gain vs threat | 0.517567 [0.424952, 0.616495] | 1678 people | 24693 | Descriptive |
| 0057 task · gain vs stress | 1.30925 [1.16161, 1.45703] | 1678 people | 24693 | Descriptive |
| 0057 task · gain vs threat and sadness | 0.134882 [0.0995701, 0.170184] | 1678 people | 24693 | Descriptive |
| 0057 task expanded · insecurity and shame | 3.94374 [3.49126, 4.36238] | 1678 people | 24693 | Descriptive |
| 0057 task expanded · sadness group | 3.09042 [2.83475, 3.33604] | 1678 people | 24693 | Descriptive |
| 0057 task expanded · anger and resentment | 0.0108679 [-0.301626, 0.32601] | 1678 people | 24693 | Descriptive |
| 0057 task expanded · task scanning | 1.1355 [0.900367, 1.34781] | 1678 people | 24693 | Descriptive |
| 0057 task expanded · research code two minus one | -0.661149 [-0.780142, -0.537971] | 1678 people | 24693 | Descriptive |
| 0057 task expanded · overwhelm and low relaxation | 1.51897 [1.27974, 1.74906] | 1678 people | 24693 | Descriptive |
| 0057 task expanded · gain vs threat | 0.644962 [0.541559, 0.751102] | 1678 people | 24693 | Descriptive |
| 0057 task expanded · gain vs stress | 1.37247 [1.22661, 1.52356] | 1678 people | 24693 | Descriptive |
| 0057 task expanded · gain vs threat and sadness | 0.262277 [0.209544, 0.316277] | 1678 people | 24693 | Descriptive |
| 0057 task minus social · insecurity and shame | -0.214621 [-0.649541, 0.230976] | 1678 people | 61957 | Descriptive |
| 0057 task minus social · sadness group | 0.0373885 [-0.282467, 0.361761] | 1678 people | 61957 | Descriptive |
| 0057 task minus social · anger and resentment | 1.43967 [1.0464, 1.81353] | 1678 people | 61957 | Descriptive |
| 0057 task minus social · low relaxation | 0.0348702 [-0.153222, 0.220401] | 1678 people | 61957 | Descriptive |
| 0056 social · insecurity and shame | 3.96516 [3.43898, 4.47387] | 307 people | 17989 | Descriptive |
| 0056 social · sadness group | 2.32071 [1.96111, 2.67453] | 307 people | 17989 | Descriptive |
| 0056 social · anger and resentment | -0.66478 [-1.10475, -0.212342] | 307 people | 17989 | Descriptive |
| 0056 social · low relaxation | 1.54736 [1.24136, 1.8605] | 307 people | 17989 | Descriptive |
| 0056 social · gain vs threat | 1.45826 [1.11297, 1.82901] | 307 people | 17989 | Descriptive |
| 0056 social · gain vs stress | 3.14631 [2.47041, 3.85901] | 307 people | 17989 | Descriptive |
| 0056 social · gain vs threat and sadness | 0.467664 [0.304906, 0.639601] | 307 people | 17989 | Descriptive |
| 0056 task · insecurity and shame | 4.42567 [3.82195, 4.98687] | 307 people | 11471 | Descriptive |
| 0056 task · sadness group | 1.69026 [1.22284, 2.18133] | 307 people | 11471 | Descriptive |
| 0056 task · anger and resentment | -0.3069 [-0.93447, 0.352216] | 307 people | 11471 | Descriptive |
| 0056 task · low relaxation | 1.8329 [1.56058, 2.11319] | 307 people | 11471 | Descriptive |
| 0056 task · gain vs threat | 0.941224 [0.667922, 1.25071] | 307 people | 11471 | Descriptive |
| 0056 task · gain vs stress | 2.29914 [1.87376, 2.7654] | 307 people | 11471 | Descriptive |
| 0056 task · gain vs threat and sadness | 0.565558 [0.384174, 0.748395] | 307 people | 11471 | Descriptive |
| 0056 task expanded · insecurity and shame | 3.99967 [3.44634, 4.50971] | 307 people | 11471 | Descriptive |
| 0056 task expanded · sadness group | 2.03793 [1.56741, 2.53905] | 307 people | 11471 | Descriptive |
| 0056 task expanded · anger and resentment | -0.558892 [-1.21484, 0.096883] | 307 people | 11471 | Descriptive |
| 0056 task expanded · task scanning | 0.877242 [0.639122, 1.12576] | 307 people | 11471 | Descriptive |
| 0056 task expanded · overwhelm and low relaxation | 2.3572 [1.98568, 2.74384] | 307 people | 11471 | Descriptive |
| 0056 task expanded · gain vs threat | 1.30165 [0.994672, 1.63274] | 307 people | 11471 | Descriptive |
| 0056 task expanded · gain vs stress | 2.12603 [1.69213, 2.58267] | 307 people | 11471 | Descriptive |
| 0056 task expanded · gain vs threat and sadness | 0.925983 [0.679764, 1.16959] | 307 people | 11471 | Descriptive |
| 0056 task minus social · insecurity and shame | 0.460519 [-0.143918, 1.0754] | 307 people | 29460 | Descriptive |
| 0056 task minus social · sadness group | -0.630444 [-1.15206, -0.129629] | 307 people | 29460 | Descriptive |
| 0056 task minus social · anger and resentment | 0.35788 [-0.355841, 1.09489] | 307 people | 29460 | Descriptive |
| 0056 task minus social · low relaxation | 0.285539 [-0.0319762, 0.621529] | 307 people | 29460 | Descriptive |
| 0040 worrying · nervous | 2.41963 [2.22647, 2.61129] | 218 people | 35348 | Descriptive |
| 0040 worrying · depressed | 0.990785 [0.842202, 1.13563] | 218 people | 35348 | Descriptive |
| 0040 worrying · stressed | 0.567676 [0.502314, 0.631321] | 218 people | 35348 | Descriptive |
| 0040 worrying · gain vs nervous | 5.90163 [4.82633, 7.1511] | 218 people | 35348 | Descriptive |
| 0040 worrying · gain vs stressed | 27.3556 [22.9339, 32.2631] | 218 people | 35348 | Descriptive |
| 0040 worrying · gain vs nervous and depressed | 1.63229 [1.28729, 1.99332] | 218 people | 35348 | Descriptive |
| 0040 nervous · worrying | 2.02295 [1.86424, 2.19445] | 218 people | 35348 | Descriptive |
| 0040 nervous · depressed | 0.451868 [0.350709, 0.567814] | 218 people | 35348 | Descriptive |
| 0040 nervous · stressed | 0.616606 [0.54295, 0.689371] | 218 people | 35348 | Descriptive |
| 0040 nervous · gain vs worrying | 4.09977 [3.17791, 5.1545] | 218 people | 35348 | Descriptive |
| 0040 nervous · gain vs stressed | 24.0375 [19.6314, 28.9714] | 218 people | 35348 | Descriptive |
| 0040 nervous · gain vs worrying and depressed | 2.77395 [2.19984, 3.40562] | 218 people | 35348 | Descriptive |
| GoEmotions · Dirichlet fear | 0.166357 [0.153887, 0.179303] | 78 people | 1532 | Descriptive |
| GoEmotions · raw fear | 0.158616 [0.136577, 0.181413] | 78 people | 1532 | Descriptive |
| GoEmotions · Dirichlet sadness or grief | 0.0930102 [0.0835259, 0.102384] | 78 people | 1532 | Descriptive |
| GoEmotions · raw sadness or grief | 0.013762 [-0.00206837, 0.0298099] | 78 people | 1532 | Descriptive |
| GoEmotions · Dirichlet anger or annoyance | 0.0403884 [0.0313912, 0.0491786] | 78 people | 1532 | Descriptive |
| GoEmotions · raw anger or annoyance | -0.0727807 [-0.0862176, -0.0591805] | 78 people | 1532 | Descriptive |
| GoEmotions · Dirichlet curiosity or confusion | 0.0793897 [0.0719751, 0.0867496] | 78 people | 1532 | Descriptive |
| GoEmotions · raw curiosity or confusion | -0.0212685 [-0.0324195, -0.0098428] | 78 people | 1532 | Descriptive |
| 0057 social · insecurity and shame · smooth cloud | -0.158225 [-0.345723, 0.0373947] | 1678 people | 37264 | Control |
| 0057 social · insecurity and shame · correlated error | -1.00319 [-1.17246, -0.86257] | 1678 people | 37264 | Control |
| 0057 social · sadness group · smooth cloud | -0.292231 [-0.424086, -0.144554] | 1678 people | 37264 | Control |
| 0057 social · sadness group · correlated error | -0.908099 [-1.05769, -0.744972] | 1678 people | 37264 | Control |
| 0057 social · anger and resentment · smooth cloud | 0.672291 [0.535976, 0.819765] | 1678 people | 37264 | Control |
| 0057 social · anger and resentment · correlated error | 1.66272 [1.51061, 1.83957] | 1678 people | 37264 | Control |
| 0057 social · low relaxation · smooth cloud | -1.71549 [-1.84326, -1.59525] | 1678 people | 37264 | Control |
| 0057 social · low relaxation · correlated error | -1.91172 [-2.00033, -1.79157] | 1678 people | 37264 | Control |
| 0057 social · gain vs threat · smooth cloud | 0.737654 [0.70485, 0.772808] | 1678 people | 37264 | Control |
| 0057 social · gain vs threat · correlated error | 0.388894 [0.353519, 0.426576] | 1678 people | 37264 | Control |
| 0057 social · gain vs stress · smooth cloud | 3.18516 [3.11815, 3.24893] | 1678 people | 37264 | Control |
| 0057 social · gain vs stress · correlated error | 2.11476 [2.06488, 2.16521] | 1678 people | 37264 | Control |
| 0057 social · gain vs threat and sadness · smooth cloud | 0.0784138 [0.059037, 0.0990134] | 1678 people | 37264 | Control |
| 0057 social · gain vs threat and sadness · correlated error | -0.0580062 [-0.0773733, -0.0320978] | 1678 people | 37264 | Control |
| 0057 task · insecurity and shame · smooth cloud | 0.720606 [0.482986, 0.957727] | 1678 people | 24693 | Control |
| 0057 task · insecurity and shame · correlated error | 0.204828 [-0.0129054, 0.36278] | 1678 people | 24693 | Control |
| 0057 task · sadness group · smooth cloud | 0.224201 [0.0384296, 0.440424] | 1678 people | 24693 | Control |
| 0057 task · sadness group · correlated error | -0.740001 [-0.887886, -0.593801] | 1678 people | 24693 | Control |
| 0057 task · anger and resentment · smooth cloud | 0.214239 [0.0252775, 0.42144] | 1678 people | 24693 | Control |
| 0057 task · anger and resentment · correlated error | 0.98798 [0.829746, 1.16964] | 1678 people | 24693 | Control |
| 0057 task · low relaxation · smooth cloud | -1.80272 [-1.9556, -1.6419] | 1678 people | 24693 | Control |
| 0057 task · low relaxation · correlated error | -2.01138 [-2.12668, -1.88881] | 1678 people | 24693 | Control |
| 0057 task · gain vs threat · smooth cloud | 0.832014 [0.788582, 0.876812] | 1678 people | 24693 | Control |
| 0057 task · gain vs threat · correlated error | 0.390182 [0.349991, 0.437625] | 1678 people | 24693 | Control |
| 0057 task · gain vs stress · smooth cloud | 3.03301 [2.96312, 3.11666] | 1678 people | 24693 | Control |
| 0057 task · gain vs stress · correlated error | 2.00048 [1.94905, 2.04306] | 1678 people | 24693 | Control |
| 0057 task · gain vs threat and sadness · smooth cloud | 0.0372917 [0.012913, 0.0636382] | 1678 people | 24693 | Control |
| 0057 task · gain vs threat and sadness · correlated error | -0.0411628 [-0.0663162, -0.0163292] | 1678 people | 24693 | Control |
| 0057 task expanded · insecurity and shame · smooth cloud | 1.01036 [0.810917, 1.23653] | 1678 people | 24693 | Control |
| 0057 task expanded · insecurity and shame · correlated error | 0.520862 [0.331525, 0.707971] | 1678 people | 24693 | Control |
| 0057 task expanded · sadness group · smooth cloud | -0.0251829 [-0.221753, 0.155212] | 1678 people | 24693 | Control |
| 0057 task expanded · sadness group · correlated error | -1.12963 [-1.27672, -0.979165] | 1678 people | 24693 | Control |
| 0057 task expanded · anger and resentment · smooth cloud | 0.447868 [0.278251, 0.63431] | 1678 people | 24693 | Control |
| 0057 task expanded · anger and resentment · correlated error | 1.1353 [0.977801, 1.30482] | 1678 people | 24693 | Control |
| 0057 task expanded · task scanning · smooth cloud | -1.86595 [-2.03706, -1.68873] | 1678 people | 24693 | Control |
| 0057 task expanded · task scanning · correlated error | -1.97166 [-2.13358, -1.80923] | 1678 people | 24693 | Control |
| 0057 task expanded · research code two minus one · smooth cloud | -0.061722 [-0.138308, 0.0215786] | 1678 people | 24693 | Control |
| 0057 task expanded · research code two minus one · correlated error | -0.204295 [-0.273325, -0.139403] | 1678 people | 24693 | Control |
| 0057 task expanded · overwhelm and low relaxation · smooth cloud | -1.66297 [-1.87981, -1.45356] | 1678 people | 24693 | Control |
| 0057 task expanded · overwhelm and low relaxation · correlated error | -1.71851 [-1.90131, -1.56341] | 1678 people | 24693 | Control |
| 0057 task expanded · gain vs threat · smooth cloud | 0.988091 [0.939931, 1.03707] | 1678 people | 24693 | Control |
| 0057 task expanded · gain vs threat · correlated error | 0.503109 [0.459791, 0.548357] | 1678 people | 24693 | Control |
| 0057 task expanded · gain vs stress · smooth cloud | 2.89794 [2.8135, 2.98246] | 1678 people | 24693 | Control |
| 0057 task expanded · gain vs stress · correlated error | 1.81966 [1.76553, 1.87154] | 1678 people | 24693 | Control |
| 0057 task expanded · gain vs threat and sadness · smooth cloud | 0.196172 [0.159505, 0.224058] | 1678 people | 24693 | Control |
| 0057 task expanded · gain vs threat and sadness · correlated error | 0.0719403 [0.0426712, 0.0998153] | 1678 people | 24693 | Control |
| 0057 task minus social · insecurity and shame · smooth cloud | 0.878831 [0.539894, 1.16746] | 1678 people | 61957 | Control |
| 0057 task minus social · insecurity and shame · correlated error | 1.20802 [0.961618, 1.41902] | 1678 people | 61957 | Control |
| 0057 task minus social · sadness group · smooth cloud | 0.516432 [0.29497, 0.725678] | 1678 people | 61957 | Control |
| 0057 task minus social · sadness group · correlated error | 0.168098 [-0.0338995, 0.366073] | 1678 people | 61957 | Control |
| 0057 task minus social · anger and resentment · smooth cloud | -0.458052 [-0.67442, -0.21931] | 1678 people | 61957 | Control |
| 0057 task minus social · anger and resentment · correlated error | -0.674739 [-0.916065, -0.417054] | 1678 people | 61957 | Control |
| 0057 task minus social · low relaxation · smooth cloud | -0.0872308 [-0.285634, 0.103442] | 1678 people | 61957 | Control |
| 0057 task minus social · low relaxation · correlated error | -0.099657 [-0.237484, 0.0593627] | 1678 people | 61957 | Control |
| 0056 social · insecurity and shame · smooth cloud | -1.62095 [-1.95446, -1.29624] | 307 people | 17989 | Control |
| 0056 social · insecurity and shame · correlated error | -2.24469 [-2.41476, -2.07005] | 307 people | 17989 | Control |
| 0056 social · sadness group · smooth cloud | -0.088437 [-0.304008, 0.112571] | 307 people | 17989 | Control |
| 0056 social · sadness group · correlated error | -0.510298 [-0.648819, -0.387691] | 307 people | 17989 | Control |
| 0056 social · anger and resentment · smooth cloud | 0.444604 [0.220839, 0.688533] | 307 people | 17989 | Control |
| 0056 social · anger and resentment · correlated error | 1.09448 [0.915089, 1.28278] | 307 people | 17989 | Control |
| 0056 social · low relaxation · smooth cloud | -2.84758 [-3.06175, -2.64445] | 307 people | 17989 | Control |
| 0056 social · low relaxation · correlated error | -2.99272 [-3.15366, -2.81318] | 307 people | 17989 | Control |
| 0056 social · gain vs threat · smooth cloud | 2.51625 [2.34225, 2.68311] | 307 people | 17989 | Control |
| 0056 social · gain vs threat · correlated error | 1.41798 [1.28673, 1.53444] | 307 people | 17989 | Control |
| 0056 social · gain vs stress · smooth cloud | 7.85178 [7.59527, 8.10765] | 307 people | 17989 | Control |
| 0056 social · gain vs stress · correlated error | 5.20425 [5.02613, 5.36792] | 307 people | 17989 | Control |
| 0056 social · gain vs threat and sadness · smooth cloud | 0.0454103 [-0.0525038, 0.141544] | 307 people | 17989 | Control |
| 0056 social · gain vs threat and sadness · correlated error | -0.258011 [-0.356491, -0.167509] | 307 people | 17989 | Control |
| 0056 task · insecurity and shame · smooth cloud | -0.499795 [-0.858369, -0.127948] | 307 people | 11471 | Control |
| 0056 task · insecurity and shame · correlated error | -1.24502 [-1.47702, -1.02864] | 307 people | 11471 | Control |
| 0056 task · sadness group · smooth cloud | 0.182363 [-0.000265252, 0.386173] | 307 people | 11471 | Control |
| 0056 task · sadness group · correlated error | 0.0199464 [-0.113008, 0.1676] | 307 people | 11471 | Control |
| 0056 task · anger and resentment · smooth cloud | 1.17385 [0.80994, 1.47612] | 307 people | 11471 | Control |
| 0056 task · anger and resentment · correlated error | 1.73156 [1.44136, 2.00784] | 307 people | 11471 | Control |
| 0056 task · low relaxation · smooth cloud | -2.23761 [-2.44381, -1.9884] | 307 people | 11471 | Control |
| 0056 task · low relaxation · correlated error | -2.42351 [-2.62836, -2.22863] | 307 people | 11471 | Control |
| 0056 task · gain vs threat · smooth cloud | 0.999439 [0.859158, 1.13165] | 307 people | 11471 | Control |
| 0056 task · gain vs threat · correlated error | 0.390851 [0.266169, 0.520578] | 307 people | 11471 | Control |
| 0056 task · gain vs stress · smooth cloud | 4.5756 [4.35159, 4.78065] | 307 people | 11471 | Control |
| 0056 task · gain vs stress · correlated error | 2.97875 [2.81816, 3.14536] | 307 people | 11471 | Control |
| 0056 task · gain vs threat and sadness · smooth cloud | 0.177541 [0.0714261, 0.284373] | 307 people | 11471 | Control |
| 0056 task · gain vs threat and sadness · correlated error | -0.195161 [-0.314232, -0.0810227] | 307 people | 11471 | Control |
| 0056 task expanded · insecurity and shame · smooth cloud | -0.403499 [-0.729666, -0.0919745] | 307 people | 11471 | Control |
| 0056 task expanded · insecurity and shame · correlated error | -1.04755 [-1.26108, -0.807858] | 307 people | 11471 | Control |
| 0056 task expanded · sadness group · smooth cloud | -0.320117 [-0.540048, -0.0840788] | 307 people | 11471 | Control |
| 0056 task expanded · sadness group · correlated error | -0.60327 [-0.798774, -0.464331] | 307 people | 11471 | Control |
| 0056 task expanded · anger and resentment · smooth cloud | 1.29561 [0.975165, 1.56343] | 307 people | 11471 | Control |
| 0056 task expanded · anger and resentment · correlated error | 1.87395 [1.61331, 2.10533] | 307 people | 11471 | Control |
| 0056 task expanded · task scanning · smooth cloud | -1.2521 [-1.44624, -1.08023] | 307 people | 11471 | Control |
| 0056 task expanded · task scanning · correlated error | -1.25642 [-1.4326, -1.09357] | 307 people | 11471 | Control |
| 0056 task expanded · overwhelm and low relaxation · smooth cloud | -1.86899 [-2.14478, -1.6124] | 307 people | 11471 | Control |
| 0056 task expanded · overwhelm and low relaxation · correlated error | -2.03727 [-2.28568, -1.80511] | 307 people | 11471 | Control |
| 0056 task expanded · gain vs threat · smooth cloud | 1.38121 [1.22545, 1.55779] | 307 people | 11471 | Control |
| 0056 task expanded · gain vs threat · correlated error | 0.603009 [0.463797, 0.748521] | 307 people | 11471 | Control |
| 0056 task expanded · gain vs stress · smooth cloud | 3.86119 [3.68673, 4.03917] | 307 people | 11471 | Control |
| 0056 task expanded · gain vs stress · correlated error | 2.39117 [2.27573, 2.53937] | 307 people | 11471 | Control |
| 0056 task expanded · gain vs threat and sadness · smooth cloud | 0.556917 [0.427336, 0.693243] | 307 people | 11471 | Control |
| 0056 task expanded · gain vs threat and sadness · correlated error | 0.0192093 [-0.108382, 0.154776] | 307 people | 11471 | Control |
| 0056 task minus social · insecurity and shame · smooth cloud | 1.12115 [0.637923, 1.60081] | 307 people | 29460 | Control |
| 0056 task minus social · insecurity and shame · correlated error | 0.999668 [0.719761, 1.26387] | 307 people | 29460 | Control |
| 0056 task minus social · sadness group · smooth cloud | 0.2708 [-0.0119249, 0.520653] | 307 people | 29460 | Control |
| 0056 task minus social · sadness group · correlated error | 0.530245 [0.319858, 0.755827] | 307 people | 29460 | Control |
| 0056 task minus social · anger and resentment · smooth cloud | 0.729244 [0.26213, 1.0858] | 307 people | 29460 | Control |
| 0056 task minus social · anger and resentment · correlated error | 0.637074 [0.348738, 0.953353] | 307 people | 29460 | Control |
| 0056 task minus social · low relaxation · smooth cloud | 0.609976 [0.309495, 0.974443] | 307 people | 29460 | Control |
| 0056 task minus social · low relaxation · correlated error | 0.56921 [0.29318, 0.862784] | 307 people | 29460 | Control |
| 0040 worrying · nervous · smooth cloud | 1.09247 [1.02256, 1.17119] | 218 people | 35348 | Control |
| 0040 worrying · nervous · correlated error | 0.778045 [0.735673, 0.823135] | 218 people | 35348 | Control |
| 0040 worrying · depressed · smooth cloud | 0.718002 [0.678158, 0.751366] | 218 people | 35348 | Control |
| 0040 worrying · depressed · correlated error | 0.722743 [0.690481, 0.756311] | 218 people | 35348 | Control |
| 0040 worrying · stressed · smooth cloud | -0.0428736 [-0.082452, 0.00213525] | 218 people | 35348 | Control |
| 0040 worrying · stressed · correlated error | 0.120018 [0.0843026, 0.152103] | 218 people | 35348 | Control |
| 0040 worrying · gain vs nervous · smooth cloud | 8.52063 [8.17063, 8.83885] | 218 people | 35348 | Control |
| 0040 worrying · gain vs nervous · correlated error | 7.19759 [6.90625, 7.55382] | 218 people | 35348 | Control |
| 0040 worrying · gain vs stressed · smooth cloud | 40.76 [39.7592, 41.7983] | 218 people | 35348 | Control |
| 0040 worrying · gain vs stressed · correlated error | 24.9698 [24.2576, 25.6431] | 218 people | 35348 | Control |
| 0040 worrying · gain vs nervous and depressed · smooth cloud | 0.878175 [0.666722, 1.07502] | 218 people | 35348 | Control |
| 0040 worrying · gain vs nervous and depressed · correlated error | 1.04033 [0.853772, 1.22276] | 218 people | 35348 | Control |
| 0040 nervous · worrying · smooth cloud | 1.51175 [1.47021, 1.55454] | 218 people | 35348 | Control |
| 0040 nervous · worrying · correlated error | 1.18509 [1.15661, 1.21442] | 218 people | 35348 | Control |
| 0040 nervous · depressed · smooth cloud | 0.365247 [0.339513, 0.40133] | 218 people | 35348 | Control |
| 0040 nervous · depressed · correlated error | 0.481617 [0.451687, 0.511456] | 218 people | 35348 | Control |
| 0040 nervous · stressed · smooth cloud | 0.183013 [0.150107, 0.213379] | 218 people | 35348 | Control |
| 0040 nervous · stressed · correlated error | 0.288971 [0.266736, 0.313771] | 218 people | 35348 | Control |
| 0040 nervous · gain vs worrying · smooth cloud | 4.05216 [3.75686, 4.36077] | 218 people | 35348 | Control |
| 0040 nervous · gain vs worrying · correlated error | 4.28881 [4.01463, 4.57257] | 218 people | 35348 | Control |
| 0040 nervous · gain vs stressed · smooth cloud | 35.0466 [34.2834, 35.7614] | 218 people | 35348 | Control |
| 0040 nervous · gain vs stressed · correlated error | 22.9958 [22.5058, 23.5185] | 218 people | 35348 | Control |
| 0040 nervous · gain vs worrying and depressed · smooth cloud | 2.0592 [1.79599, 2.31067] | 218 people | 35348 | Control |
| 0040 nervous · gain vs worrying and depressed · correlated error | 2.00297 [1.816, 2.21955] | 218 people | 35348 | Control |

</details>

**Verdict — description.** The [calibration](W16-SPEECH-3-cal.md) failed. The social route has no scanning or overwhelm questions. Pursuit STALLED. Warrant DESCRIPTIVE ONLY. Prior exposure includes 0057. Art and ToMpathy cannot identify distinct drives from the fitted weights.

**Limit.** The calibration did not separate component effects from a common mood or reporting error. These are concurrent answers. Shared questions alone support the scene comparison. The college items mix time windows. Comment resampling is conditional on the rater pool.

**Withholding and release condition.** No individual ratings, text, cluster keys, predictions or respondent weights are released.

[Released table](W16-SPEECH-3.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK16/SPEECH-3.json)
