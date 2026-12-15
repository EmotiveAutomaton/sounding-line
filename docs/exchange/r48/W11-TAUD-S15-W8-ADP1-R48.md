# W11-TAUD-S15-W8-ADP1-R48 · Do bad surprises fade more slowly after controlling for shuffled ratings and equal fading rates?

**Registered prediction.** Both held-out rate differences exceed their shuffled references and false positives stay rare in every equal-rate scenario.

**Source and sample.** Class P. Rutledge et al., Great Brain Experiment first plays (Dryad, CC0). The three equal-rate scenarios come from Round 37 pf_accel. 42,380 players provided twelve happiness ratings during their first game.

**Registered quantities.** Repeated the original player split, rate grid and 2,000 whole-player resamples. Refit both panels on 200 within-player rating permutations. Repeated the same fits on 100 simulated populations per equal-rate scenario using the original rating clocks.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| All held-out players / bad minus good fading rate | 0.2 [0.2, 0.25] | 12715 people | — | Descriptive |
| All held-out players / identifiable shuffles | 200 | 200 shuffles | — | Control |
| All held-out players / 95th percentile of shuffled rate differences | 0.85 | 200 shuffles | — | Control |
| Scale-end exclusion / bad minus good fading rate | 0.2 [0.15, 0.25] | 11652 people | — | Descriptive |
| Scale-end exclusion / identifiable shuffles | 200 | 200 shuffles | — | Control |
| Scale-end exclusion / 95th percentile of shuffled rate differences | 0.85 | 200 shuffles | — | Control |
| A0 / identifiable populations | 100 | 100 populations | — | Control |
| A0 / both lower bounds positive | 0 | 100 populations | — | Control |
| A0 / upper false-positive bound | 0.029513 | 100 populations | — | Control |
| A0b / identifiable populations | 100 | 100 populations | — | Control |
| A0b / both lower bounds positive | 0 | 100 populations | — | Control |
| A0b / upper false-positive bound | 0.029513 | 100 populations | — | Control |
| A3 / identifiable populations | 100 | 100 populations | — | Control |
| A3 / both lower bounds positive | 0 | 100 populations | — | Control |
| A3 / upper false-positive bound | 0.029513 | 100 populations | — | Control |

**Verdict — could not say.** Panels clearing zero and their own shuffled upper tail: 0 of 2. Equal-rate scenarios meeting the 5% upper false-positive bound: 3 of 3. Retention requires every check to pass.

**Limit.** The rates use a discrete grid. The observations cover a few minutes of game play, and scale endpoints can change how long a surprise appears to last.

**Withholding and release condition.** Public group summaries. Source rows and individual fits stay on the workstation.

[Released table](W11-TAUD-S15-W8-ADP1-R48.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/TAUD-S15-W8-ADP1-R48.json)
