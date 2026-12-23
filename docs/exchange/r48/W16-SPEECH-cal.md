# W16-SPEECH-cal · Can an apparent vocal contribution arise from speaker timbre alone?

**Registered prediction.** A null must stay within its false-call allowance. Test dose recovery where registered.

**Source and sample.** Class P. [Calibration registration](../../design/stage-15/week16/CALIBRATION.md). Local controls only. Each arm has its own complete panel set. Timing probes are excluded.

**Registered quantities.** On the first-party component layout, residualize sixteen centered acoustic terms against the training transcript basis. Add the residuals and their interactions with transcript valence. Tune ridge by whole-component validation and compare held Gaussian log scores.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| transcript and noise detections | 1 | 200 panels | — | Control |
| transcript and noise mean statistic | -0.0436125 | 200 panels | — | Control |
| transcript and noise maximum allowed | 10 | 200 panels | — | Control |
| timbre detections | 1 | 200 panels | — | Control |
| timbre mean statistic | -0.03348 | 200 panels | — | Control |
| timbre maximum allowed | 10 | 200 panels | — | Control |
| correlated errors detections | 1 | 200 panels | — | Control |
| correlated errors mean statistic | -0.0407795 | 200 panels | — | Control |
| correlated errors maximum allowed | 10 | 200 panels | — | Control |
| smooth covariance detections | 2 | 200 panels | — | Control |
| smooth covariance mean statistic | -0.0360255 | 200 panels | — | Control |
| smooth covariance maximum allowed | 10 | 200 panels | — | Control |
| plant .10 detections | 0 | 200 panels | — | Control |
| plant .10 mean statistic | -0.0411511 | 200 panels | — | Control |
| plant .25 detections | 0 | 200 panels | — | Control |
| plant .25 mean statistic | -0.0278393 | 200 panels | — | Control |
| plant .45 detections | 24 | 200 panels | — | Control |
| plant .45 mean statistic | 0.0041672 | 200 panels | — | Control |

**Verdict — calibration.** At least one calibration screen failed. Hold the dependent interpretation. None of the planted doses reached the recovery mark. Pursuit STALLED. Warrant DESCRIPTIVE ONLY. Exposure is limited to control panels. This checks a measurement before its use in Art or ToMpathy.

**Limit.** Invented signals test the channel comparison on a fixed layout. They do not validate a decoder of private speech or the annotation target.

**Withholding and release condition.** No human outcome contrast, private key or panel-level data is released.

[Released table](W16-SPEECH-cal.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK16/SPEECH-cal.json)
