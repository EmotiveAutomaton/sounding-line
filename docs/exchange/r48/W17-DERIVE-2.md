# W17-DERIVE-2 · Which forecasts improve on simple alternatives within each measurement setting?

**Registered prediction.** Fast changes should matter for individual traces. Shared dynamics should matter for interacting groups. The separate annotation task tests whether a mixture predicts another judgment better.

**Source and sample.** Class P. [RAVDESS](https://zenodo.org/records/1188976) under CC BY-NC 4.0, Emo-FilM under the archived research terms and GoEmotions under Apache 2.0. Only aggregate comparisons appear. People count actors for speech and judges for annotation. Observations count spoken clips or retained votes. The annotation analysis screened 211,225 ballots and retained 207,682 votes on 57,877 comments. A comment needs another marked vote.

**Registered quantities.** Positive differences in held log score favor the candidate. Forecast speech spectra one second ahead. Compare each method with both rivals on identical clips and rank within outcome by gain over smooth drift, retaining ties. For annotation, compare a mixture with a single latent label and a marginal prior. Give comments equal weight. The first vote draw is primary and four more check sensitivity. Brackets span the central 95% of 2,000 resamples of actors, comments or judges. See the [registered methods](../../design/stage-15/week17/SHEET_2026-12-23.md).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| RAVDESS speech rank 1 M6 vs drift | 0.00794975 [0.00342056, 0.0130756] | 24 people | 1440 | Descriptive |
| RAVDESS speech rank 1 M6 vs two axes | 0.00778896 [0.0035743, 0.0126202] | 24 people | 1440 | Descriptive |
| Primary M11 vs single category by comment | -0.0522597 [-0.0566704, -0.047916] | 82 people | 207682 | Descriptive |
| Primary M11 vs single category by rater | -0.0522597 [-0.0782541, -0.0279567] | 82 people | 207682 | Descriptive |
| Primary M11 vs marginal prior by comment | 0.487743 [0.477432, 0.498019] | 82 people | 207682 | Descriptive |
| Primary M11 vs marginal prior by rater | 0.487743 [0.425307, 0.551551] | 82 people | 207682 | Descriptive |
| Sensitivity 1 M11 vs single category by comment | -0.054065 [-0.0583586, -0.0497205] | 82 people | 207682 | Descriptive |
| Sensitivity 1 M11 vs single category by rater | -0.054065 [-0.0806916, -0.0299228] | 82 people | 207682 | Descriptive |
| Sensitivity 1 M11 vs marginal prior by comment | 0.481599 [0.47143, 0.49202] | 82 people | 207682 | Descriptive |
| Sensitivity 1 M11 vs marginal prior by rater | 0.481599 [0.419287, 0.545613] | 82 people | 207682 | Descriptive |
| Sensitivity 2 M11 vs single category by comment | -0.0527925 [-0.0572587, -0.0485687] | 82 people | 207682 | Descriptive |
| Sensitivity 2 M11 vs single category by rater | -0.0527925 [-0.0796793, -0.0276975] | 82 people | 207682 | Descriptive |
| Sensitivity 2 M11 vs marginal prior by comment | 0.486247 [0.476008, 0.49595] | 82 people | 207682 | Descriptive |
| Sensitivity 2 M11 vs marginal prior by rater | 0.486247 [0.424024, 0.55086] | 82 people | 207682 | Descriptive |
| Sensitivity 3 M11 vs single category by comment | -0.051265 [-0.055909, -0.0469481] | 82 people | 207682 | Descriptive |
| Sensitivity 3 M11 vs single category by rater | -0.051265 [-0.0769149, -0.0271358] | 82 people | 207682 | Descriptive |
| Sensitivity 3 M11 vs marginal prior by comment | 0.48667 [0.476054, 0.496794] | 82 people | 207682 | Descriptive |
| Sensitivity 3 M11 vs marginal prior by rater | 0.48667 [0.425426, 0.550267] | 82 people | 207682 | Descriptive |
| Sensitivity 4 M11 vs single category by comment | -0.0540172 [-0.0582658, -0.0497737] | 82 people | 207682 | Descriptive |
| Sensitivity 4 M11 vs single category by rater | -0.0540172 [-0.080216, -0.0302117] | 82 people | 207682 | Descriptive |
| Sensitivity 4 M11 vs marginal prior by comment | 0.483151 [0.472161, 0.49291] | 82 people | 207682 | Descriptive |
| Sensitivity 4 M11 vs marginal prior by rater | 0.483151 [0.422416, 0.545434] | 82 people | 207682 | Descriptive |

**Verdict — Descriptive.** For speech the interval relative to smooth drift lies above zero and the interval relative to the two-axis rival lies above zero. For judgments, the primary interval against one category lies below zero with comment resampling and lies below zero with judge resampling.

**Limit.** Intervals condition on the fitted models. The annotation task measures agreement about comments. These tasks cannot establish a common ranking across time scales.

**Withholding and release condition.** The film rating panel did not clear the contributor partition check. The film stimulus panel for physiology did not clear the contributor partition check. R48 requires at least eleven people per nonempty intersection and complement. Song and the paired registers leave small complements. Flat intervals have no rank. Therapy sessions and meeting counts do not establish unique people. Connected speech and diary subsets need historical membership checks. Private calls require a separate approved disclosure on the workstation. A verified roster with safe partitions would permit reporting eligible comparisons.

[Released table](W17-DERIVE-2.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK17/DERIVE-2.json)
