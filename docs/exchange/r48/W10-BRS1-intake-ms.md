# W10-BRS1-intake-ms · Do the original writing logs reproduce the timing cohort?

**Registered prediction.** All 1,399 authenticated sessions link to their original event clocks.

**Source and sample.** Class P. The CoAuthor event release and the authenticated WLG pause records. 61 writers, 1,399 sessions.

**Registered quantities.** Verify raw hashes and writer ownership, then recompute each eligible interval from its two original timestamps.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| before_sentence / eligible intervals | 22240 | 61 people | 1399 | Support |
| before_word / eligible intervals | 328866 | 61 people | 1399 | Support |
| within_word / eligible intervals | 1.2201e+06 | 61 people | 1399 | Support |

**Verdict — timing intake passed.** All sessions reproduced the registered timing inputs.

**Limit.** The writing study has 61 writers and its comparisons are descriptive under the Week 10 support rule.

**Withholding and release condition.** Only counts are reported. Earlier studies find that pause lengths depend on position and writing fluency.

[Released table](W10-BRS1-intake-ms.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/BRS1-intake-ms.json)
