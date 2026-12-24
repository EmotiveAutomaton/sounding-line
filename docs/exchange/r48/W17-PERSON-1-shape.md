# W17-PERSON-1-shape · Does the trait calibration decision survive the smaller, uneven diary?

**Registered prediction.** Allow at most 12 domain and 10 halo false calls, 20 pooled, nondecreasing recovery and at least 165 calls at .22 SD per component.

**Source and sample.** Class P. Two independently seeded synthetic banks. The second uses the distribution of eligible diary lengths. Each bank contains 200 panels in each of five conditions. Each panel represents 706 survey participants and 1,645 diarists.

**Registered quantities.** Compare transfer, diary and joint detection counts with 2,000 whole-person draws per panel. A detection requires a gain of at least .005 nats and a positive lower bound.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| joint · domains null · 61,957 prompts · calls | 0 | 200 panels | — | Control |
| joint · domains null · 50,215 prompts · calls | 0 | 200 panels | — | Control |
| joint · halo null · 61,957 prompts · calls | 0 | 200 panels | — | Control |
| joint · halo null · 50,215 prompts · calls | 0 | 200 panels | — | Control |
| joint · 0.12 SD plant · 61,957 prompts · calls | 0 | 200 panels | — | Control |
| joint · 0.12 SD plant · 50,215 prompts · calls | 0 | 200 panels | — | Control |
| joint · 0.22 SD plant · 61,957 prompts · calls | 8 | 200 panels | — | Control |
| joint · 0.22 SD plant · 50,215 prompts · calls | 12 | 200 panels | — | Control |
| joint · 0.35 SD plant · 61,957 prompts · calls | 198 | 200 panels | — | Control |
| joint · 0.35 SD plant · 50,215 prompts · calls | 200 | 200 panels | — | Control |
| transfer · domains null · 61,957 prompts · calls | 0 | 200 panels | — | Control |
| transfer · domains null · 50,215 prompts · calls | 1 | 200 panels | — | Control |
| transfer · halo null · 61,957 prompts · calls | 1 | 200 panels | — | Control |
| transfer · halo null · 50,215 prompts · calls | 0 | 200 panels | — | Control |
| transfer · 0.12 SD plant · 61,957 prompts · calls | 1 | 200 panels | — | Control |
| transfer · 0.12 SD plant · 50,215 prompts · calls | 1 | 200 panels | — | Control |
| transfer · 0.22 SD plant · 61,957 prompts · calls | 40 | 200 panels | — | Control |
| transfer · 0.22 SD plant · 50,215 prompts · calls | 35 | 200 panels | — | Control |
| transfer · 0.35 SD plant · 61,957 prompts · calls | 180 | 200 panels | — | Control |
| transfer · 0.35 SD plant · 50,215 prompts · calls | 181 | 200 panels | — | Control |
| diary · domains null · 61,957 prompts · calls | 0 | 200 panels | — | Control |
| diary · domains null · 50,215 prompts · calls | 0 | 200 panels | — | Control |
| diary · halo null · 61,957 prompts · calls | 0 | 200 panels | — | Control |
| diary · halo null · 50,215 prompts · calls | 0 | 200 panels | — | Control |
| diary · 0.12 SD plant · 61,957 prompts · calls | 0 | 200 panels | — | Control |
| diary · 0.12 SD plant · 50,215 prompts · calls | 0 | 200 panels | — | Control |
| diary · 0.22 SD plant · 61,957 prompts · calls | 0 | 200 panels | — | Control |
| diary · 0.22 SD plant · 50,215 prompts · calls | 0 | 200 panels | — | Control |
| diary · 0.35 SD plant · 61,957 prompts · calls | 168 | 200 panels | — | Control |
| diary · 0.35 SD plant · 50,215 prompts · calls | 146 | 200 panels | — | Control |

**Verdict — Sensitivity decisions unchanged.** Both banks missed the recovery requirement on all three measures. At 0.22 SD, comparing the original and uneven diaries in that order, transfer detected 40 and 35 splits per 200 panels, diary detected 0 and 0 and the joint check detected 8 and 12. Both banks met the false-call limits and preserved dose ordering.

**Limit.** Size and imbalance change together. Simulation noise can also change a decision. This check cannot rescue a failed gate or establish a human effect.

**Withholding and release condition.** Only simulation totals appear here. The observed length distribution stays local.

[Released table](W17-PERSON-1-shape.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK17/PERSON-1-shape.json)
