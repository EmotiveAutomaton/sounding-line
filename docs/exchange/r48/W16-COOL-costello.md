# W16-COOL-costello · How far below initial belief are respondents two months after a conversation?

**Registered prediction.** More people in the treatment group should remain below their starting rating.

**Source and sample.** Class P. Costello, Pennycook and Rand, [corrected Dryad release](https://doi.org/10.5061/dryad.v6wwpzh4h), CC0. See the [study protocol](../../design/stage-15/week16/COOL-costello.md). The corrected release contains 2,094 unique response keys. Apply its inclusion rule. Only Study 1 contributes delayed responses. Studies 2a and 2b contribute separate immediate comparisons.

**Registered quantities.** Subtract control from treatment reductions in confidence on a 0 to 100 scale. Match immediate and later responses on people. Count sustained declines among all matched people at zero and ten point margins. The bounds put every missing later rating at opposite extremes by arm. Resample intact trajectories within arm. Use 2,000 whole-person draws for 95% percentile intervals. For each source use 200 synthetic normal panels with up to 512 clusters. Count positive lower bounds at zero and find the first shift reaching 160 at 0, 0.1, 0.25, 0.5, 1 or 2 standard deviations.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| 2 months · reduction from baseline | 11.6367 [7.40861, 15.6574] | 520 people | 520 | Descriptive |
| 2 months · immediate reduction on same people | 15.5195 [12.4442, 18.6954] | 520 people | 520 | Descriptive |
| 2 months · rebound from post | 3.88274 [0.333526, 7.63957] | 520 people | 520 | Descriptive |
| 2 months · decline sustained | 0.300717 [0.220724, 0.377666] | 520 people | 520 | Descriptive |
| 2 months · ten-point decline sustained | 0.29136 [0.226391, 0.353521] | 520 people | 520 | Descriptive |
| 2 months · observed share difference | -0.0133442 [-0.0780229, 0.0550109] | 738 people | 738 | Descriptive |
| 2 months · missing worst case | -21.7614 [-27.1005, -16.1324] | 738 people | 738 | Descriptive |
| 2 months · missing best case | 37.0893 [32.5499, 41.2929] | 738 people | 738 | Descriptive |
| 10 days · reduction from baseline | 13.9072 [10.4623, 17.4906] | 623 people | 623 | Descriptive |
| 10 days · immediate reduction on same people | 16.0287 [13.1503, 18.9224] | 623 people | 623 | Descriptive |
| 10 days · rebound from post | 2.12155 [-0.695336, 4.98375] | 623 people | 623 | Descriptive |
| 10 days · decline sustained | 0.283179 [0.208787, 0.35529] | 623 people | 623 | Descriptive |
| 10 days · ten-point decline sustained | 0.311054 [0.252846, 0.367452] | 623 people | 623 | Descriptive |
| 10 days · observed share difference | 0.00177015 [-0.0471167, 0.0546092] | 738 people | 738 | Descriptive |
| 10 days · missing worst case | -4.05133 [-8.57707, 0.498461] | 738 people | 738 | Descriptive |
| 10 days · missing best case | 27.1442 [23.3076, 31.0701] | 738 people | 738 | Descriptive |
| Study 1 · immediate reduction | 16.5093 [14.0473, 19.0849] | 738 people | 738 | Descriptive |
| Study 2a · immediate reduction | 13.5816 [10.661, 16.2796] | 568 people | 568 | Descriptive |
| Study 2b · immediate reduction | 12.2602 [9.54924, 14.9205] | 738 people | 738 | Descriptive |
| month2 · null calls | 5 | 200 panels | — | Control |
| month2 · first shift with at least 160 calls (SD) | 0.25 | 200 panels | — | Control |
| day10 · null calls | 1 | 200 panels | — | Control |
| day10 · first shift with at least 160 calls (SD) | 0.25 | 200 panels | — | Control |
| early · null calls | 7 | 200 panels | — | Control |
| early · first shift with at least 160 calls (SD) | 0.25 | 200 panels | — | Control |

**Verdict — description.** Invented trajectories checked ties, zero, missing ratings, direction and persistence. The synthetic diagnostic tests averaging alone. Pursuit OPEN. Warrant DESCRIPTIVE ONLY. Exposure covers these source tasks. Art and ToMpathy cannot infer individual intent from these aggregates.

**Limit.** The corrected sample and follow-up losses limit generalization. Remaining below the starting belief rating cannot establish calm or acceptance of a particular reply.

**Withholding and release condition.** Release no conversation, response or individual history. Keep the corrected sample throughout.

[Released table](W16-COOL-costello.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK16/COOL-costello.json)
