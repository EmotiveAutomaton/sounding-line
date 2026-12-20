# W14-BST2009-aggregate · How closely do the published model markers match the digitized judgments without a path mapping?

**Registered prediction.** The available points allow a direct comparison and bounds. Missing path labels prevent individual reconstruction.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Comparison and exclusions](../../design/stage-15/week14/BENCHMARK.md). Baker, Saxe and Tenenbaum (2009), digitized reference markers and Experiment 1 stimuli. Use the published point order only. No participant records.

**Registered quantities.** Read blocks of 95. For distances only, clip to unit support and normalize each triple. Preserve original coordinates for correlation. Bound absolute error over all 32 later markers by allowing any probability for the twelve gaps. Test path reversal and a closed passage on an invented grid. [Operator](../../../runners/drive/cards/week14_benchmark.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Published triples | 95 |  triples | — | Descriptive |
| Synthetic forward | 8 |  moves | — | Descriptive |
| Synthetic reverse | 8 |  moves | — | Descriptive |
| Synthetic barrier | 1 |  blocked | — | Descriptive |
| M1_b0.5 mean distance | 0.254625 |  total variation | — | Descriptive |
| M1_b0.5 median distance | 0.242127 |  total variation | — | Descriptive |
| M1_b0.5 pooled correlation | 0.580442 |  Pearson r | — | Descriptive |
| M2_b0.5_g0.65 mean distance | 0.0577602 |  total variation | — | Descriptive |
| M2_b0.5_g0.65 median distance | 0.0502148 |  total variation | — | Descriptive |
| M2_b0.5_g0.65 pooled correlation | 0.950148 |  Pearson r | — | Descriptive |
| M3_b1.0_k0.95 mean distance | 0.142238 |  total variation | — | Descriptive |
| M3_b1.0_k0.95 median distance | 0.127998 |  total variation | — | Descriptive |
| M3_b1.0_k0.95 pooled correlation | 0.589173 |  Pearson r | — | Descriptive |
| H_b2.5 mean distance | 0.0714622 |  total variation | — | Descriptive |
| H_b2.5 median distance | 0.0661709 |  total variation | — | Descriptive |
| H_b2.5 pooled correlation | 0.917803 |  Pearson r | — | Descriptive |
| Third experiment panels | 8 |  panels | — | Descriptive |
| Paired reference points | 20 |  points | — | Descriptive |
| Missing printed predictions | 12 |  points | — | Descriptive |
| Paired absolute error | 0.06859 |  probability | — | Descriptive |
| All point error lower | 0.0428688 |  probability | — | Descriptive |
| All point error upper | 0.355572 |  probability | — | Descriptive |

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** The original retrospective query-to-point key, independent Figure 9 path coding, and participant judgments are unavailable in these inputs. No guessed stimulus labels, path fits, independent participant validation or reconstructed predictions. The reversal check is synthetic.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-BST2009-aggregate.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/BST2009-aggregate.json)
