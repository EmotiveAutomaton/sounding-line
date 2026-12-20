# W14-OVERLAY-schola-edits · Does the first operation recur after the opposite change in continuous editor views?

**Registered prediction.** In an unbroken editor view a pure change may recur after the opposite change.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Comparison and exclusions](../../design/stage-15/week14/REVISIONS.md). Minnesota NLP ScholaWrite. Use all sorted released changes within each project and author. Aggregate research use only.

**Registered quantities.** Require unique increasing timestamps, gaps up to 30 minutes and exact continuity of the visible text. Use one contiguous insertion or deletion and retain replacements as possible third actions. [Operator](../../../runners/drive/cards/week14_edits.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Released edits | 61504 |  edits | — | Descriptive |
| Project scoped author streams | 12 |  streams | — | Descriptive |
| Projects | 5 |  projects | — | Descriptive |
| Continuous triples | 44187 |  triples | — | Descriptive |
| Excluded triples | 17293 |  triples | — | Descriptive |
| insert envelopes | 43014 |  edits | — | Descriptive |
| delete envelopes | 9214 |  edits | — | Descriptive |
| replace envelopes | 9276 |  edits | — | Descriptive |
| same envelopes | 0 |  edits | — | Descriptive |
| insert first | 3167 |  triples | — | Descriptive |
| insert return | 0.380486 |  fraction | — | Descriptive |
| delete first | 2126 |  triples | — | Descriptive |
| delete return | 0.137817 |  fraction | — | Descriptive |

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** Overlapping triples in five projects. No population interval. Filtering, partial views and automatic edits prevent a manual-effort or retention interpretation.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-OVERLAY-schola-edits.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/OVERLAY-schola-edits.json)
