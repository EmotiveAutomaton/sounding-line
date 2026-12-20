# W14-CHECK14-pair-replay · Do the earlier shared-clock counts reproduce with the original seeds?

**Registered prediction.** The matched, delayed and attenuated generated panels should reproduce the original counts and limits.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Comparison and exclusions](../../design/stage-15/week14/PAIRED_SUNDAY.md). Generated Week 13 paired-clock layouts. Recheck both sizes and summarize the 1,678-person layout.

**Registered quantities.** Repeat LEARN-pair under its original unit key. Require the entire table, sample sizes and binomial limits to agree. Compare 200 panels per arm. [Operator](../../../runners/drive/cards/week14_paired.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Matched quantities | 89 |  rows | — | Control |
| matched pulse | 200 |  panels | — | Control |
| matched worst rival | 11 |  panels | — | Control |
| attenuated pulse | 200 |  panels | — | Control |
| attenuated worst rival | 198 |  panels | — | Control |
| late pulse | 200 |  panels | — | Control |
| late worst rival | 200 |  panels | — | Control |

**Verdict — description.** Generated calibration only. No human outcome or scientific verdict.

**Limit.** Same implementation and seeds. Reproduction on invented data does not validate a reference item in a diary.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-CHECK14-pair-replay.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/CHECK14-pair-replay.json)
