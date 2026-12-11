# W11-CAL4-replay · Do the nine supplied made worlds reproduce their reference tables here?

**Registered prediction.** Use the comparator and tolerance supplied in the Round 42 bundle for each table.

**Source and sample.** Class P. Round 42 model code, constructed data and supplied reference tables. 9 original scripts produced 9 tables.

**Registered quantities.** Run the unmodified bundle comparator with --all on the workstation. It runs the scripts in scratch directories. The dated record retains the comparator’s line and elapsed time for each table.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Made-world scripts completed | 9 | 9 scripts | — | Support |
| identical tables | 9 | 9 tables | — | Control |
| within one run tables | 0 | 9 tables | — | Control |
| different tables | 0 | 9 tables | — | Control |
| pf_cells.txt / identical | 1 | 1 table | — | Control |
| pf_cells_tie.txt / identical | 1 | 1 table | — | Control |
| pf_closes.txt / identical | 1 | 1 table | — | Control |
| pf_kernel.txt / identical | 1 | 1 table | — | Control |
| pf_kernel_every.txt / identical | 1 | 1 table | — | Control |
| pf_social.txt / identical | 1 | 1 table | — | Control |
| pf_split.txt / identical | 1 | 1 table | — | Control |
| pf_stress_short.txt / identical | 1 | 1 table | — | Control |
| pf_thirds.txt / identical | 1 | 1 table | — | Control |

**Verdict — registered replay completed.** 9 tables were identical, 0 were within one run, and 0 differed.

**Limit.** Reproduction concerns the numerical implementation of these made worlds. Every empirical study has its own source and calibration.

**Withholding and release condition.** The released table contains group summaries. The dated record preserves the operator output, including unavailable estimates.

[Released table](W11-CAL4-replay.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/CAL4-replay.json)
