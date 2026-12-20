# W14-CHECK14-look-path · How does switch coverage change when unfinished purchases are removed?

**Registered prediction.** Reconstructing payments from attempts should recover the same legal paths, while conditioning on finished purchases changes support.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Comparison and exclusions](../../design/stage-15/week14/DECISIONS.md). Callaway et al., Experiment 5. All nonpractice random-price trials including stops without a purchase.

**Registered quantities.** Count payments from logged attempts by cell and rebuild visible option totals. Compare every state to the original route. Count moves across options at paid continuations, without open purchases and at successive disclosures. Assign all trials outside first-lead support to each extreme for the bounds. [Operator](../../../runners/drive/cards/week14_decision.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Verified opportunities | 14561 |  states | — | Control |
| Entries | 2500 |  trials | — | Control |
| First leads | 1287 |  trials | — | Control |
| No payment | 943 |  trials | — | Control |
| Missing final clocks | 0 |  trials | — | Control |
| Free attempts | 371 |  attempts | — | Control |
| Before | 3037 |  events | — | Control |
| After | 11524 |  events | — | Control |
| Ties | 4422 |  events | — | Control |
| Continuations | 9989 |  events | — | Control |
| Switches | 4021 |  events | — | Control |
| Stops | 1535 |  events | — | Control |
| Incomplete stops | 43 |  events | — | Control |
| Clean continuations | 5178 |  events | — | Control |
| Clean switches | 3884 |  events | — | Control |
| Reveal transitions | 5285 |  events | — | Control |
| Reveal switches | 3962 |  events | — | Control |
| Lead switches | 662 |  events | — | Control |
| Ordinary switch share | 0.402543 |  fraction | — | Control |
| No partial switch share | 0.750097 |  fraction | — | Control |
| Successive revelations switch share | 0.749669 |  fraction | — | Control |
| Lower support bound | 0.2648 |  fraction | — | Control |
| Upper support bound | 0.75 |  fraction | — | Control |

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** Same exposed trials. Completed disclosures condition on later activity. Bounds describe missing support and do not estimate an intervention.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-CHECK14-look-path.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/CHECK14-look-path.json)
