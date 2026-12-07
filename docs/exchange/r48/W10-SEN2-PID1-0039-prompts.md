# W10-SEN2-PID1-0039-prompts · Can prompts replace daily means on the first PID1 diary?

**Registered prediction.** The clock must identify every prompt in a reproducible order to supply an independent sensitivity comparison.

**Source and sample.** Class P. openESM diary 0039, original PID1 release, documented day, date and beep fields. The source dictionary identifies beep 1 as the only daily prompt. 515 people, 28,027 response rows, 28,020 observed person-days.

**Registered quantities.** Check the scheduled beep code, count records for each person and study day, and verify the diary date offset. Compare the cleaned prompt values to their daily means only if the keys are unique.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Person-days with a repeated prompt key | 7 | 28020 person-days | — | Support |
| Records with a beep other than 1 or missing | 0 | 28027 response rows | — | Support |
| Distinct contributing people | 515 | 28027 response rows | — | Support |
| Maximum records on a person-day | 2 | 28020 person-days | — | Support |

**Verdict — void for the prompt-clock comparison.** All 28,027 records used beep 1. Seven of 28,020 observed person-days contained two records with that same beep. The released date and beep fields cannot order the two responses on those days.

**Limit.** The codebook describes one scheduled beep per day. Row position cannot resolve the repeated clock keys. The existing daily-mean fit combines responses on those days.

**Withholding and release condition.** Aggregate clock support is reported. No participant identifier or individual diary response leaves the working area.

[Released table](W10-SEN2-PID1-0039-prompts.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/SEN2-PID1-0039-prompts.json)
