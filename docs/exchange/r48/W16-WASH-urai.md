# W16-WASH-urai · Does a larger pupil response after feedback predict a weaker tendency to repeat or alternate choices?

**Registered prediction.** A larger response should predict less repetition in repeaters and more repetition in alternators.

**Source and sample.** Class P. Urai, Braun and Donner (2017), [version 8](https://doi.org/10.6084/m9.figshare.4300043.v8), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived estimates. See the [study protocol](../../design/stage-15/week16/WASH-urai.md). All 27 participants contribute. Observations are adjacent trial pairs in the same session and block with positive response times at both ends.

**Registered quantities.** Fit repeat probability separately by person and session parity. Adjust for evidence, prior response and accuracy, timing, pupil measures and session. Use the opposite half to orient each slope. A negative oriented slope means weaker history per within-session standard deviation. The last human row gives the fraction with consistent directions. Use 2,000 whole-cluster draws for 95% percentile intervals. For each source or domain, 200 synthetic normal panels check averaging at the first contrast’s cluster count. Count positive lower bounds at zero and find the first shift reaching 160 at 0, 0.1, 0.25, 0.5, 1 or 2 standard deviations.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| feedback_pupil · oriented repeat slope | -0.00666723 [-0.0135986, 0.00108017] | 27 people | 64650 | Descriptive |
| feedback_pupil · repeat slope | -0.0116815 [-0.0186018, -0.0044677] | 27 people | 64650 | Descriptive |
| feedback_pupil · unadjusted slope | -0.00899749 [-0.0126018, -0.00543783] | 27 people | 64650 | Descriptive |
| baseline_pupil · oriented repeat slope | -0.00320553 [-0.0062498, -8.74507e-05] | 27 people | 64650 | Descriptive |
| History direction agrees across halves | 0.777778 [0.62963, 0.925926] | 27 people | 64650 | Descriptive |
| history · null calls | 5 | 200 panels | — | Control |
| history · first shift with at least 160 calls (SD) | 1 | 200 panels | — | Control |

**Verdict — description.** Residualizing feedback independently checks the regression. Invented choice histories check sign and timing. The synthetic diagnostic tests averaging alone. Pursuit OPEN. Warrant DESCRIPTIVE ONLY. Exposure covers these source tasks. Art and ToMpathy cannot infer individual intent from these aggregates.

**Limit.** A pupil association in a perceptual task cannot identify norepinephrine, establish a causal reset or measure Meaning.

**Withholding and release condition.** Exclude pairs touching nonpositive times without bridging the gaps. Release no trial or participant rows.

[Released table](W16-WASH-urai.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK16/WASH-urai.json)
