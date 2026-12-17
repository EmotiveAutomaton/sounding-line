# W11-AQ11-bind · Which fields identify offers, predictions and responses across successive rounds?

**Registered prediction.** Record field coverage and marginal counts before any comparisons. No directional prediction or model is registered.

**Source and sample.** Class P. Public ultimatum game, Experiment 1. The retained terms allow aggregate tests. [Methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC8544818/) and [analysis code](https://github.com/jpheffne/epe/blob/3031323d4140067b102d6db4fc5e7312038fa745/analysis/epe_ms_analyses.Rmd). 7,960 rows cover both roles. The responder panel has 201 people and 4,020 trials.

**Registered quantities.** Order each responder by `trial` and require a difference of one. Read `reward` as the offer and `choice` as the decision. The 500 by 500 grid uses centered coordinates around zero, with higher X for pleasantness and higher Y for activation. The table gives observed endpoints separately for the four axes. Count refusals over recorded responder decisions only. See the [field inventory](W11-AQ11-bind-fields.md).

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Adjacent consecutive trial pairs | 3819 | 201 people | 4020 | Support |
| People in role other | 197 | 197 people | — | Support |
| People in role self | 201 | 201 people | — | Support |
| Responders with 20 trials | 201 | 201 people | — | Support |
| trials | 4020 | 201 people | 4020 | Support |
| choices | 4020 | 201 people | 4020 | Support |
| refusals | 1088 | 201 people | 4020 | Support |
| refusal share | 0.270647 | 201 people | 4020 | Support |
| people distinct labels every trial | 201 | 201 people | 4020 | Support |
| missing labels | 0 | 201 people | 4020 | Support |
| adjacent same label | 0 | 201 people | 4020 | Support |
| EP_X1 / observed answers | 4020 | 201 people | 4020 | Support |
| EP_X1 / observed distinct | 495 | 201 people | 4020 | Support |
| EP_X1 / observed maximum | 249 | 201 people | 4020 | Support |
| EP_X1 / observed minimum | -250 | 201 people | 4020 | Support |
| EP_Y1 / observed answers | 4020 | 201 people | 4020 | Support |
| EP_Y1 / observed distinct | 480 | 201 people | 4020 | Support |
| EP_Y1 / observed maximum | 249 | 201 people | 4020 | Support |
| EP_Y1 / observed minimum | -250 | 201 people | 4020 | Support |
| feedback_X1 / observed answers | 4020 | 201 people | 4020 | Support |
| feedback_X1 / observed distinct | 500 | 201 people | 4020 | Support |
| feedback_X1 / observed maximum | 250 | 201 people | 4020 | Support |
| feedback_X1 / observed minimum | -250 | 201 people | 4020 | Support |
| feedback_Y1 / observed answers | 4020 | 201 people | 4020 | Support |
| feedback_Y1 / observed distinct | 486 | 201 people | 4020 | Support |
| feedback_Y1 / observed maximum | 250 | 201 people | 4020 | Support |
| feedback_Y1 / observed minimum | -250 | 201 people | 4020 | Support |

**Verdict — binding filed.** All 201 responders had distinct displayed partner labels throughout their trials. The method describes pseudorandom splits for Experiment 1. Its explicit statement about a unique proposer per round concerns a different game.

**Limit.** A label cannot establish a new human proposer. The pre-offer rating is a forecast about the offer.

**Withholding and release condition.** All registered aggregate counts are reported. Response records and identifiers remain private. For instrument text outside a verified reuse grant, the inventory gives a field gloss and the provider reference.

[Released table](W11-AQ11-bind.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/AQ11-bind.json)
