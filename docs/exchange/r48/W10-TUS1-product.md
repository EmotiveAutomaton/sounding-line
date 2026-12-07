# W10-TUS1-product · Does company add more meaning in activities that otherwise score higher?

**Registered prediction.** A positive interaction survives the rank and curvature checks, and the company lift is smaller in lower-scoring activities.

**Source and sample.** Class P. US Bureau of Labor Statistics, American Time Use Survey Well-Being Modules and Basic Activity and Who files, 2010, 2012, 2013 and 2021. US government public-domain data. 121,644 rated episodes in four survey years. Company information was absent or conflicting in 238 episodes. Each table gives the contributing respondents and episodes.

**Registered quantities.** Divide meaning by its standard deviation across the registered episodes. Learn activity and company scores on the other half of respondents. Fit the product within respondent with a 0.016 margin, 2,000 whole-respondent resamples and 200 shuffles. A joint positive reading requires both the interaction and the lift-ratio checks.

pooled joint / activity by company interaction: 0.00349665 [-0.00153148, 0.00861676] (40949 people).

<details><summary>All 46 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| pooled half0 / activity by company interaction | 0.0111042 [0.00376709, 0.0183775] | 20466 people | 60513 | Descriptive |
| pooled half0 / interaction with squared terms | 0.0112279 [0.00404723, 0.0186506] | 20466 people | 60513 | Descriptive |
| pooled half0 / interaction on within-person ranks | 0.004362 [0.00190643, 0.00682091] | 20466 people | 60513 | Descriptive |
| pooled half0 / interaction for a top-third rating | 0.0111306 [0.00744559, 0.0147463] | 20466 people | 60513 | Descriptive |
| pooled half0 / held-out gain over the sum | 0.000198673 [-9.80197e-05, 0.000497797] | 20466 people | 60513 | Descriptive |
| pooled half0 / lift_low | 0.0679759 [0.0546399, 0.0821108] | 20466 people | 60513 | Descriptive |
| pooled half0 / lift_high | 0.170786 [0.145248, 0.195035] | 20466 people | 60513 | Descriptive |
| pooled half0 / ratio | 0.398019 [0.303261, 0.514674] | 20466 people | 60513 | Descriptive |
| pooled half0 / aH_bH | 0.232883 [0.2192, 0.246966] | 20466 people | 60513 | Descriptive |
| pooled half0 / aH_bL | 0.0620973 [0.0422922, 0.0828628] | 20466 people | 60513 | Descriptive |
| pooled half0 / aL_bH | -0.0183655 [-0.0289677, -0.00761194] | 20466 people | 60513 | Descriptive |
| pooled half0 / aL_bL | -0.0863414 [-0.0923984, -0.0806074] | 20466 people | 60513 | Descriptive |
| pooled half0 / interaction / shuffled passes | 0 | 20466 people | 200 | Control |
| pooled half0 / low-to-high lift ratio / shuffled passes | 200 | 20466 people | 200 | Control |
| pooled half0 / lift in low-scoring activities / shuffled passes | 6 | 20466 people | 200 | Control |
| pooled half1 / activity by company interaction | -0.00472122 [-0.0119575, 0.0023008] | 20483 people | 60548 | Descriptive |
| pooled half1 / interaction with squared terms | -0.00332009 [-0.0111665, 0.00456566] | 20483 people | 60548 | Descriptive |
| pooled half1 / interaction on within-person ranks | -0.000176436 [-0.00258576, 0.00213218] | 20483 people | 60548 | Descriptive |
| pooled half1 / interaction for a top-third rating | 0.0083681 [0.00471234, 0.0119353] | 20483 people | 60548 | Descriptive |
| pooled half1 / held-out gain over the sum | 7.76896e-08 [-0.000140867, 0.000139942] | 20483 people | 60548 | Descriptive |
| pooled half1 / lift_low | 0.0721108 [0.0584139, 0.0861323] | 20483 people | 60548 | Descriptive |
| pooled half1 / lift_high | 0.1427 [0.117078, 0.17045] | 20483 people | 60548 | Descriptive |
| pooled half1 / ratio | 0.50533 [0.381231, 0.673515] | 20483 people | 60548 | Descriptive |
| pooled half1 / aH_bH | 0.22803 [0.213835, 0.24269] | 20483 people | 60548 | Descriptive |
| pooled half1 / aH_bL | 0.0853298 [0.0632477, 0.106389] | 20483 people | 60548 | Descriptive |
| pooled half1 / aL_bH | -0.0208667 [-0.0318742, -0.00984611] | 20483 people | 60548 | Descriptive |
| pooled half1 / aL_bL | -0.0929775 [-0.0990547, -0.0869094] | 20483 people | 60548 | Descriptive |
| pooled half1 / interaction / shuffled passes | 0 | 20483 people | 200 | Control |
| pooled half1 / low-to-high lift ratio / shuffled passes | 200 | 20483 people | 200 | Control |
| pooled half1 / lift in low-scoring activities / shuffled passes | 6 | 20483 people | 200 | Control |
| pooled joint / activity by company interaction | 0.00349665 [-0.00153148, 0.00861676] | 40949 people | 121061 | Descriptive |
| pooled joint / interaction with squared terms | 0.00387525 [-0.00153499, 0.00940632] | 40949 people | 121061 | Descriptive |
| pooled joint / interaction on within-person ranks | 0.00217604 [0.000476386, 0.00387458] | 40949 people | 121061 | Descriptive |
| pooled joint / interaction for a top-third rating | 0.00981809 [0.00743102, 0.0124291] | 40949 people | 121061 | Descriptive |
| pooled joint / held-out gain over the sum | 8.22484e-06 [-6.06329e-05, 7.9375e-05] | 40949 people | 121061 | Descriptive |
| pooled joint / lift_low | 0.0697502 [0.0573357, 0.0814419] | 40949 people | 121061 | Descriptive |
| pooled joint / lift_high | 0.192903 [0.178785, 0.208008] | 40949 people | 121061 | Descriptive |
| pooled joint / ratio | 0.361582 [0.293854, 0.434055] | 40949 people | 121061 | Descriptive |
| pooled joint / aH_bH | 0.215264 [0.207148, 0.223904] | 40949 people | 121061 | Descriptive |
| pooled joint / aH_bL | 0.0223606 [0.0101661, 0.0339408] | 40949 people | 121061 | Descriptive |
| pooled joint / aL_bH | -0.0381238 [-0.0479848, -0.0279408] | 40949 people | 121061 | Descriptive |
| pooled joint / aL_bL | -0.107874 [-0.113738, -0.10203] | 40949 people | 121061 | Descriptive |
| pooled joint / interaction / shuffled passes | 0 | 40949 people | 200 | Control |
| pooled joint / low-to-high lift ratio / shuffled passes | 199 | 40949 people | 200 | Control |
| pooled joint / lift in low-scoring activities / shuffled passes | 8 | 40949 people | 200 | Control |
| Arithmetic mean of the two half interactions | 0.00319148 | 40949 people | 121061 | Descriptive |

</details>

**Verdict — missed.** pooled half0 — interaction met (interaction, rank and curved intervals above zero), low-to-high lift ratio void (met on 200 of 200 shuffles), lift in low-scoring activities met (lift_low interval above zero). pooled half1 — interaction missed (interaction interval below m = 0.016), low-to-high lift ratio void (met on 200 of 200 shuffles), lift in low-scoring activities met (lift_low interval above zero). pooled joint — interaction missed (interaction interval below m = 0.016), low-to-high lift ratio void (met on 199 of 200 shuffles), lift in low-scoring activities met (lift_low interval above zero).

**Limit.** Company is a proxy for passing something on, and activity family is a proxy for competence. Respondents usually rated three episodes. Scale curvature can change an interaction. Early activity selection was imperfect and 2021 covered March to December. Findings describe the unweighted sample.

**Withholding and release condition.** All registered fits are reported. People with fewer than two usable episodes supplied no within-person contrast. The arithmetic half mean has no independent interval.

[Released table](W10-TUS1-product.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/TUS1-product.json)
