# W14-DYAD-frontier · How far were agreements from any efficient allocation?

**Registered prediction.** A settlement can lie on the efficient frontier without maximizing combined points.

**Source and sample.** Class P. [Design](../../design/stage-15/week14/DESIGN.md) and [source dictionary](../../design/stage-15/week14/FIELDS.md). [Comparison and exclusions](../../design/stage-15/week14/SUNDAY.md). Chawla et al., CaSiNo (CC BY 4.0). Count every dialogue. Score agreements only.

**Registered quantities.** Rebuild both scores from assigned priorities and offer direction. Enumerate 64 allocations and verify the Pareto set two ways. Measure minimum absolute point differences summed across parties. Compare consecutive formal offers in fixed roles. Resample 2,000 dialogue panels. [Operator](../../../runners/drive/cards/week14_deals.py).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Mean distance to frontier | 0.838806 [0.756219, 0.925423] | 1005 points per agreement | — | Descriptive |
| Dialogues | 1030 |  dialogues | — | Descriptive |
| Role records | 2060 |  roles | — | Descriptive |
| Formal offers | 1181 |  offers | — | Descriptive |
| Walkaways | 25 |  dialogues | — | Descriptive |
| Agreements | 1005 |  dialogues | — | Descriptive |
| Nondominated | 677 |  agreements | — | Descriptive |
| Maximum total | 396 |  agreements | — | Descriptive |
| Mean sum | 37.9532 |  points | — | Descriptive |
| Mean attainable fraction | 0.964064 |  fraction | — | Descriptive |
| With previous offer | 83 |  agreements | — | Descriptive |
| Without previous offer | 922 |  agreements | — | Descriptive |
| Both gained | 4 |  agreements | — | Descriptive |
| Blank satisfaction | 0 |  roles | — | Descriptive |
| Blank partner rating | 0 |  roles | — | Descriptive |
| Mean joint change from previous offer | 0.518072 |  points | — | Descriptive |

**Verdict — description.** Coverage or exploratory comparison only. No confirmatory conclusion.

**Limit.** Role codes repeat and cannot identify people. No participant transfer, subjective welfare, or claim that recognizing a priority caused a trade. Walkaways have no settlement.

**Withholding and release condition.** No source records, keys, fitted weights or individual forecasts are released. A separate source review would be required.

[Released table](W14-DYAD-frontier.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK14/DYAD-frontier.json)
