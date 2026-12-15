# W11-TAUD-S15-W8-ACC1-R48-bind-shuffles · Does the held-out reward-acceleration slope survive shuffling ratings within each player?

**Registered prediction.** All three original slopes exceed the upper tail of their own within-player shuffle comparison.

**Source and sample.** Class P. Rutledge et al., Great Brain Experiment, verified first plays (Dryad, CC0). 42,380 players in the original seeded development and evaluation split.

**Registered quantities.** Reproduced the original three estimates, endpoints and whole-player intervals. Shuffled the twelve observed ratings separately within each player 200 times on their original clocks. Refitted development rates and evaluated on held-out players, including the original endpoint restriction.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| common / valid shuffled fits | 200 | 200 shuffles | — | Control |
| common / 95th percentile of shuffled slopes | 0.000449031 | 200 shuffles | — | Control |
| common / shuffles at or above original slope | 0 | 200 shuffles | — | Control |
| endpoint / valid shuffled fits | 200 | 200 shuffles | — | Control |
| endpoint / 95th percentile of shuffled slopes | 0.000408417 | 200 shuffles | — | Control |
| endpoint / shuffles at or above original slope | 0 | 200 shuffles | — | Control |
| two_rates / valid shuffled fits | 200 | 200 shuffles | — | Control |
| two_rates / 95th percentile of shuffled slopes | 0.000449054 | 200 shuffles | — | Control |
| two_rates / shuffles at or above original slope | 0 | 200 shuffles | — | Control |

**Verdict — shuffle control.** The no-acceleration simulations at the original sample size remain a separate part of the audit.

**Limit.** The shuffles preserve each player’s ratings and their times but break temporal dependence between successive values.

**Withholding and release condition.** Public group summaries. Source rows and individual fits stay on the workstation.

[Released table](W11-TAUD-S15-W8-ACC1-R48-bind-shuffles.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/TAUD-S15-W8-ACC1-R48-bind-shuffles.json)
