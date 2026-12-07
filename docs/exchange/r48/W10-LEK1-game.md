# W10-LEK1-game · Which fading rate predicts a returning player's ratings on other plays?

**Registered prediction.** A fading rate strictly between zero and one predicts better than either endpoint.

**Source and sample.** Class P. The Great Brain Experiment, Rutledge et al. (2014), A computational and neural model of momentary subjective well-being. The original published model estimated a fading factor for recent rewards. At one, two and four complete plays the rosters contained 13,628, 12,451 and 2,740 players. Across the grid, 12,371 and 2,740 had informative fits in both halves at two and four plays respectively.

**Registered quantities.** Sum signed reward surprises between ratings and reset the carry at each play. Fit each player's baseline and sensitivity on odd plays and predict even plays, then reverse them. Skill is one minus squared prediction error divided by the error of the player's training mean. Fit one rate for both signs on eleven grid points. Resample whole players 2,000 times.

4-play prefix / best fading rate: 0.4 [0.3, 0.5] (2740 players).

<details><summary>All 33 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| 1-play prefix / source players | 13628 | 13628 players | — | Support |
| 1-play prefix / eligible players | 0 | 13628 players | — | Support |
| 1-play prefix / fraction of ratings at zero | 0.0217811 | 163536 ratings | — | Descriptive |
| 2-play prefix / source players | 12451 | 12451 players | — | Support |
| 2-play prefix / eligible players | 12371 | 12451 players | — | Support |
| 2-play prefix / fraction of ratings at zero | 0.0268854 | 298824 ratings | — | Descriptive |
| 2-play prefix / best fading rate | 0.3 [0.3, 0.4] | 12371 players | — | Descriptive |
| 2-play prefix / held-out skill at rate 0.0 | 0.0505404 [0.0429117, 0.0576302] | 12371 players | — | Descriptive |
| 2-play prefix / held-out skill at rate 0.1 | 0.0562843 [0.048553, 0.0636718] | 12371 players | — | Descriptive |
| 2-play prefix / held-out skill at rate 0.2 | 0.0607372 [0.0528833, 0.0685366] | 12371 players | — | Descriptive |
| 2-play prefix / held-out skill at rate 0.3 | 0.0633586 [0.0553366, 0.0715275] | 12371 players | — | Descriptive |
| 2-play prefix / held-out skill at rate 0.4 | 0.0631917 [0.0546556, 0.0717561] | 12371 players | — | Descriptive |
| 2-play prefix / held-out skill at rate 0.5 | 0.0584744 [0.0491134, 0.0677662] | 12371 players | — | Descriptive |
| 2-play prefix / held-out skill at rate 0.6 | 0.0457804 [0.0350889, 0.0561374] | 12371 players | — | Descriptive |
| 2-play prefix / held-out skill at rate 0.7 | 0.0180287 [0.0045776, 0.0305747] | 12371 players | — | Descriptive |
| 2-play prefix / held-out skill at rate 0.8 | -0.0398361 [-0.0584903, -0.0235925] | 12371 players | — | Descriptive |
| 2-play prefix / held-out skill at rate 0.9 | -0.158156 [-0.18665, -0.133325] | 12371 players | — | Descriptive |
| 2-play prefix / held-out skill at rate 1.0 | -0.389144 [-0.439866, -0.345808] | 12371 players | — | Descriptive |
| 4-play prefix / source players | 2740 | 2740 players | — | Support |
| 4-play prefix / eligible players | 2740 | 2740 players | — | Support |
| 4-play prefix / fraction of ratings at zero | 0.0336527 | 131520 ratings | — | Descriptive |
| 4-play prefix / best fading rate | 0.4 [0.3, 0.5] | 2740 players | — | Descriptive |
| 4-play prefix / held-out skill at rate 0.0 | 0.08227 [0.0727949, 0.0913643] | 2740 players | — | Descriptive |
| 4-play prefix / held-out skill at rate 0.1 | 0.0885728 [0.0784939, 0.0984657] | 2740 players | — | Descriptive |
| 4-play prefix / held-out skill at rate 0.2 | 0.0936622 [0.0828174, 0.104084] | 2740 players | — | Descriptive |
| 4-play prefix / held-out skill at rate 0.3 | 0.0972207 [0.0855804, 0.10851] | 2740 players | — | Descriptive |
| 4-play prefix / held-out skill at rate 0.4 | 0.0987395 [0.0863703, 0.1111] | 2740 players | — | Descriptive |
| 4-play prefix / held-out skill at rate 0.5 | 0.0973389 [0.0835142, 0.110436] | 2740 players | — | Descriptive |
| 4-play prefix / held-out skill at rate 0.6 | 0.091328 [0.0761148, 0.105632] | 2740 players | — | Descriptive |
| 4-play prefix / held-out skill at rate 0.7 | 0.0770669 [0.0600665, 0.0930416] | 2740 players | — | Descriptive |
| 4-play prefix / held-out skill at rate 0.8 | 0.0462039 [0.0268946, 0.0645904] | 2740 players | — | Descriptive |
| 4-play prefix / held-out skill at rate 0.9 | -0.0180067 [-0.0402732, 0.00542661] | 2740 players | — | Descriptive |
| 4-play prefix / held-out skill at rate 1.0 | -0.132691 [-0.164269, -0.0996562] | 2740 players | — | Descriptive |

</details>

**Verdict — interior predictive optimum in both repeat-play comparisons.** At two plays the best common fading rate was 0.3 [0.3, 0.4]. At four plays it was 0.4 [0.3, 0.5]. A single play supplies no held-out comparison.

**Limit.** These intervals describe a common predictive rate. Smoothing can improve predictions. The study does not establish each player's own rate or separate positive and negative reward histories.

**Withholding and release condition.** The full held-out skill grid, support counts and floor shares are filed. Individual game histories stay in the job.

[Released table](W10-LEK1-game.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK10/LEK1-game.json)
