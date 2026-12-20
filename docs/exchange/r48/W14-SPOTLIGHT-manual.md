# W14-SPOTLIGHT-manual · Are adjacent typed word windows less alike across a long pause?

**Registered prediction.** A pause might separate less similar word windows than splits within a burst.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Comparison and exclusions](../../design/stage-15/week14/SPANS.md). CoAuthor P6 production ledger. Verify every session against its original index. Unrevised linked typed words with single-character deltas only.

**Registered quantities.** Compare five words on each side of the first matchable pause over two seconds with disjoint within-burst windows. Match session, token and elapsed thirds and sentence start. Average 200 placements, then sessions within writer. Resample 2,000 writer means. [Operator](../../../runners/drive/cards/week14_spans.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Matched sessions | 560 |  sessions | — | Descriptive |
| Writers represented | 55 |  writers | — | Descriptive |
| All sessions | 1399 |  sessions | — | Descriptive |
| With a real split | 679 |  sessions | — | Descriptive |
| Production records | 460507 |  records | — | Descriptive |
| Candidate splits | 1047 |  splits | — | Descriptive |
| Matched pseudo sets | 200 |  sets | — | Descriptive |
| Cosine difference | 0.0123142 [-0.0081267, 0.0339443] | 55 cosine | — | Descriptive |
| Lexical entropy difference | -0.00835592 [-0.0256357, 0.00726596] | 55 nats | — | Descriptive |

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** This measures lexical overlap on selected stable runs. It does not identify a mental bottleneck, independent topic shifts, or the effect of a request. Pseudo placements are a sensitivity check.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-SPOTLIGHT-manual.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/SPOTLIGHT-manual.json)
