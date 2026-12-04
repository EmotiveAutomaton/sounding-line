# W9-SET4-game-model-comparison-FM · Which game model improves held-out rating prediction?

**Registered prediction.** The results thread's: the fourth term of E3 does not repeat for a person. The analyst's: surprises beat level alone, and the third set does not beat surprises.

**Source and sample.** Class P. Rutledge repeat-play phone game. 15,463 repeat players. Model comparisons use the common derivative rows.

**Registered quantities.** Compare out-of-sample prediction on identical rows and compare personal repeat with its registered bar.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| derivatives over standard | -0.0198618 [-0.0215848, -0.0181876] | 14808 people | — | Descriptive |
| standard over level | 0.0301644 [0.0286088, 0.0317545] | 14808 people | — | Descriptive |
| personal derivatives / dial / corrected repeat | 0.565277 [0.550087, 0.580112] | 14730 people | — | Descriptive |
| personal derivatives / level / corrected repeat | 0.6957 [0.68334, 0.707155] | 14730 people | — | Descriptive |
| personal derivatives / share_0 / corrected repeat | 0.099425 [0.0649112, 0.133435] | 10774 people | — | Descriptive |
| personal derivatives / share_1 / corrected repeat | 0.0703445 [0.0351851, 0.105325] | 10774 people | — | Descriptive |
| personal derivatives / share_2 / corrected repeat | 0.0723596 [0.0358037, 0.107714] | 10774 people | — | Descriptive |
| personal derivatives / slope_0 / corrected repeat | 0.374378 [0.352496, 0.3958] | 14730 people | — | Descriptive |
| personal derivatives / slope_1 / corrected repeat | 0.0970089 [0.0648059, 0.127965] | 14730 people | — | Descriptive |
| personal derivatives / slope_2 / corrected repeat | 0.0561125 [0.0219415, 0.0884069] | 14730 people | — | Descriptive |
| personal derivatives / own_minus_group / held-out difference | 15.0654 [3.22733, 27.0755] | 15463 people | — | Descriptive |
| personal derivatives / own_minus_stranger / held-out difference | 130.421 [69.9444, 212.528] | 15463 people | — | Descriptive |
| personal derivatives / pooled_minus_group / held-out difference | 26.2415 [18.304, 35.0998] | 15463 people | — | Descriptive |
| personal derivatives / pooled_minus_group_slopes / held-out difference | 0 [-1.42109e-14, 7.10543e-15] | 15463 people | — | Descriptive |

**Verdict — standard terms preferred.** The standard terms improved on level alone. The derivative terms scored below the standard model. Repeatability of the second difference also fell below its registered bar.

**Limit.** Three sets of columns are compared on twelve ratings a play. A term can matter and still not be told apart at that count.

**Withholding and release condition.** The released quantities are aggregate. Source rows stayed in the approved analysis.

[Released table](W9-SET4-game-model-comparison-FM.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK9/SET4-game-model-comparison-FM.json)
