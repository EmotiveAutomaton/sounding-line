# W16-SPEECH-3-cal · Can floor censoring and correlated reporting error produce a false extra component in anxiety reports?

**Registered prediction.** A null must stay within its false-call allowance. Test dose recovery where registered.

**Source and sample.** Class P. [Calibration registration](../../design/stage-15/week16/CALIBRATION.md). Local controls only. Each arm has its own complete panel set. Timing probes are excluded.

**Registered quantities.** Generate smooth repeated diaries with a person intercept, a latent mood or fear driver and a four-fifths reporting floor. Compare the five-component model with each focal component removed in the same person folds. Count a false positive if either removal costs held log score and the paired lower bound clears zero. [Numerical recovery and checkpoint checks](../../design/stage-15/week16/SPEECH_3_RECOVERY.md).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| smooth general mood detections | 200 | 200 panels | — | Control |
| smooth general mood mean statistic | 0.0728604 | 200 panels | — | Control |
| smooth general mood maximum allowed | 10 | 200 panels | — | Control |
| correlated general mood detections | 200 | 200 panels | — | Control |
| correlated general mood mean statistic | 0.0645965 | 200 panels | — | Control |
| correlated general mood maximum allowed | 10 | 200 panels | — | Control |
| correlated fear only detections | 0 | 200 panels | — | Control |
| correlated fear only mean statistic | 0.000255381 | 200 panels | — | Control |
| correlated fear only maximum allowed | 10 | 200 panels | — | Control |

**Verdict — calibration.** At least one calibration screen failed. Hold the dependent interpretation. Pursuit STALLED. Warrant DESCRIPTIVE ONLY. Exposure is limited to control panels. This checks a measurement before its use in Art or ToMpathy.

**Limit.** The null panels test two spurious component claims. No model of concurrent self-reports establishes a causal mixture.

**Withholding and release condition.** No human outcome contrast, private key or panel-level data is released.

[Released table](W16-SPEECH-3-cal.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK16/SPEECH-3-cal.json)
