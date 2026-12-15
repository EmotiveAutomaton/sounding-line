# W11-TAUD-GAT1 · Does shared interest still amplify partner ratings after accounting for date order and count?

**Registered prediction.** The within-rater interaction remains positive after adding the recorded session controls.

**Source and sample.** Class P. Columbia Speed Dating Experiment, original keyed encounter file and accompanying data key. 529 raters and 6,999 encounters on the same eligibility rules as the original GAT1.

**Registered quantities.** Reproduced the original product coefficient and 2,000 whole-rater bootstrap draws. Added date order, the number of logged encounters per rater and nominal minutes at four minutes per round. Counted encounters before applying rating exclusions. Redundant controls enter once.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Original rating by shared-interest coefficient | 0.104684 [0.0367665, 0.172312] | 529 people | 6999 | Descriptive |
| Original valid whole-rater draws | 2000 | 2000 bootstrap draws | — | Control |
| Adjusted rating by shared-interest coefficient | 0.104909 [0.037126, 0.172802] | 529 people | 6999 | Descriptive |
| Adjusted valid whole-rater draws | 2000 | 2000 bootstrap draws | — | Control |
| Encounters missing a usable session control | 0 | 6999 encounters | — | Descriptive |

**Verdict — could not say.** Independently estimable added controls: date order, logged encounters per rater, nominal minutes at four minutes per round.

**Limit.** The key gives nominal date length. The actual elapsed session time, including breaks, is unavailable. All ratings came from the same person at one sitting. No matched simulation establishes the sensitivity of the full adjustment.

**Withholding and release condition.** Public group summaries. Source rows and individual fits stay on the workstation.

[Released table](W11-TAUD-GAT1.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/TAUD-GAT1.json)
