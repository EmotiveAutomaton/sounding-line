# W11-NUL12-GEN2-K6-shorter-memory · Does the six-lag shorter-memory reading survive 2,000 within-play shuffles?

**Registered prediction.** On the reward prediction-error stream, retain the 0.20 shorter-memory margin, the positive immediate-weight check and the ten-percent shuffle ceiling.

**Source and sample.** Class P. Rutledge smartphone game. The same reviewed repeat-play roster supplied the six-lag comparison. Rutledge et al. (2014) fitted fading sums on this phone game. The Round 42 literature review also identified a ten-error supplementary model on a different task in Blain and Rutledge (2020). The review did not recover its individual lag estimates. 14,808 players contributed 57,932 eligible plays before the control.

**Registered quantities.** First reproduce the original fit and its 200 shuffles. Run the same operator with 2,000 shuffles and check that every observed weight and interval matches the parent. Keep the original play parity, learning rate, six lags, start index and 2,000 person bootstraps.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| all / memory shape | -0.290839 [-0.30812, -0.275061] | 14808 people | 579320 | Descriptive |
| all / immediate reward prediction-error weight | 0.125112 [0.122292, 0.128163] | 14808 people | 579320 | Descriptive |
| all / shorter-memory margin | 0.2 | 14808 people | — | Control |
| all / shorter-memory shuffle passes | 3 | 2000 shuffles | — | Control |

**Verdict — met.** The all reading was met, with 3 of 2000 shuffle passes.

**Limit.** The comparison reuses the same players and game. It tests the six-lag observation window.

**Withholding and release condition.** The released table contains group summaries. The dated record preserves the operator output, including unavailable estimates.

[Released table](W11-NUL12-GEN2-K6-shorter-memory.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/NUL12-GEN2-K6-shorter-memory.json)
