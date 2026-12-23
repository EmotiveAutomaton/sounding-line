# PERSON-2 · Timing qualification before fitting

The initial attempt stopped at the timing check before any fit. The source metadata explicitly says that beep information is unavailable. All 64,810 scheduled prompt numbers are missing. The wave field is a membership label. Treat it as text. The [registration](WAVE2.md) requires consecutive scheduled prompts for its lag. There are zero verifiable scheduled pairs. Keep the protected position at one, regardless of the observed comparison. Keep the failed attempt and its CPU charge.

## Answered-prompt description

This separate description asks whether the same moderation model improves prediction when the lag connects consecutive recorded answers. The [earlier clock protocol](../week7/ANSWERED_PROMPTS.md) defines that sequence. Apply its full same-day version before filtering on traits, tasks or answers to specific items. Require valid UTC creation and completion timestamps in chronological order, a unique answer time within person, and study days matching elapsed creation dates plus one. Exclude an invalid person's lags only. Both prompts must share participant, wave label and study day. The earlier answer must precede the later creation. Both must be task prompts. An intervening social answer or missing item cannot create a new pair. Leave room choice and same-prompt equations intact.

The timing-only audit found 2,272 people with unique prompt creation times within person and day. Missing end times affected 70 records from 69 people. The remaining 2,203 people contributed 62,519 timed answers. Among them, 1,881 people supplied 42,736 consecutive same-day pairs before the task and inventory requirements.

| Elapsed minutes between recorded answers | Value |
|---|---:|
| Minimum | 41.40 |
| First quartile | 99.35 |
| Median | 136.82 |
| Third quartile | 188.05 |
| 90th percentile | 296.66 |
| 95th percentile | 379.19 |
| Maximum | 866.18 |

Of these pairs, 37,493 were at most twice the median apart. The timing counts describe the clock only. No gap cutoff is selected from outcome comparisons. Retain the full five-fold design, identical rows across rivals, eight conditional equations, 200 rotations and 2,000 person draws. The independent reader reconstructs time order directly from the source. Require matching counts, tail count and three-significant-digit estimates before releasing any descriptive contrast. Missed scheduled prompts between answers remain unknowable.

## Numerical safeguards

The earlier SPEECH bank exposed an abnormal line search in the same Tobit estimator. The primary uses its [verified recovery rule](SPEECH_3_RECOVERY.md). The independent implementation uses its own likelihood and derivative. A reproducible abnormal exit can use central differences from the last training iterate on the identical objective. Require convergence, no increase in training loss and both gradient checks below 0.001. Refuse other failures. No replacement draws or alternative endpoints.

## Training refinement after the first clock retry

The first answered-clock attempt stopped during the baseline fits, before any rotation or paired estimate. The speech recovery path checked only abnormal line searches and rejected this exit. Its log does not distinguish a nominal solver success with an excessive gradient from an iteration limit. Preserve that attempt and its charge.

For the next attempt each reader records the exit category separately. Preserve passing fits. A finite abnormal line search, a 150-iteration exit or a reported success with maximum absolute derivative at least 0.001 must reproduce its exact status, message, loss, parameters and derivatives from the original start. Only then refine the same seven-node objective from that iterate with central differences and tighter convergence tolerances. Reject an increased loss, nonfinite output, unresolved exit or either maximum absolute derivative at least 0.001. Keep all folds, rows and the full set of rotation seeds. A rushed exit can distort either the gain or its reference distribution.

## Derivative check before the third retry

The second retry reproduced a nominal solver exit with a residual gradient. Central differences converged, but the combined check still rejected the training fit. It stopped before any paired estimate or rotation. Preserve both the first and second retries.

A constructed example with 120 people, 24 prompts each and a high rate of zero answers identifies a defect. Differentiating the integrand alone ignores the change in the conditional mode, the spread of the integration points and the volume correction. For example, with intercept spread 1.25 and all responses zero the intercept derivative differs from the numerical derivative by 0.0119 per person. The original cutoff is 0.001.

Keep the same finite seven-node likelihood, coordinates, parameter bounds and convergence tests. Apply the chain rule to the moving points in every fit. The primary propagates sensitivities back through the two-dimensional curvature matrix and the mode equation. The independent implementation differentiates forward through the mode, width and tilt in coordinates scaled by the random-effect standard deviations. Compare both calculations with central differences of the original likelihood for each synthetic person across six spreads with mixed and all-zero responses. Require the original likelihood values to match as well. The calibration bank and its implementation remain frozen. This repair applies to the descriptive diary comparison only.

## DESIGN CHECK

Lessons read from sections 2 through 5 and Controls section 1. Under a null, joining across days or dropping an intervening answer can create spurious persistence. Under an alternative, sorting by source order or treating a categorical wave as numeric can erase real adjacency. Exercise shuffled records, missing ends, intervening social answers, duplicate times and day changes in both readers. Refuse mixed or malformed scheduled keys. If the clock fails validation, withhold the comparison. A valid answered clock permits description only. No clock or CPU limit applies.
