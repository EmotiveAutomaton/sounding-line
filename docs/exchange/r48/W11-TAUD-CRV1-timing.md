# W11-TAUD-CRV1-timing · Do timing differences between infant and adult readings survive order and exposure adjustment?

**Registered prediction.** Infant-directed readings have longer vowels and fewer syllables per second of phonation.

**Source and sample.** Class P. Rosslund et al. (2024), Norwegian parents reading the same picture book to an infant and an adult. OSF mbuzs v1, CC BY 4.0. https://doi.org/10.1098/rsos.240572 Parents with both readings in a visit. Each parent has equal total weight.

**Registered quantities.** Replayed the original paired estimates and 2,000 whole-parent resamples. For each visit, differenced infant and adult readings and adjusted for block order, log ratios of observation counts and log ratios of annotated passage spans. The adjusted contrast is evaluated at equal exposure with order balanced.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Vowel duration difference (ms) / original | 22.9506 [19.932, 25.9064] | 124 people | 314 | Descriptive |
| Vowel duration difference (ms) / adjusted | 15.9015 [10.1149, 19.725] | 124 people | 314 | Descriptive |
| Vowel duration difference (ms) / valid adjusted resamples | 2000 | 2000 draws | — | Control |
| Vowel duration difference (ms) / missing order | 0 | 314 paired visits | — | Control |
| Vowel duration difference (ms) / missing span | 0 | 314 paired visits | — | Control |
| Articulation rate difference (syllables per phonation second) / original | -0.408013 [-0.489254, -0.326361] | 124 people | 314 | Descriptive |
| Articulation rate difference (syllables per phonation second) / adjusted | -0.392028 [-0.514326, -0.222367] | 124 people | 314 | Descriptive |
| Articulation rate difference (syllables per phonation second) / valid adjusted resamples | 2000 | 2000 draws | — | Control |
| Articulation rate difference (syllables per phonation second) / missing order | 0 | 314 paired visits | — | Control |
| Articulation rate difference (syllables per phonation second) / missing span | 0 | 314 paired visits | — | Control |

**Verdict — could not say.** The recorded controls permit a partial adjustment. Actual session exposure and the audit’s matched simulation are unavailable.

**Limit.** Actual full block duration and number of attempts are unavailable. The recorded passage span covers the first to last annotated phrase. The observed count covers timing measurements, and the two blocks were elicited separately. Parents in the same family may be related across bootstrap clusters.

**Withholding and release condition.** Public group summaries. Source rows and individual fits stay on the workstation.

[Released table](W11-TAUD-CRV1-timing.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/TAUD-CRV1-timing.json)
