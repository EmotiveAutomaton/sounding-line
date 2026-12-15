# W11-TAUD-S15-W8-ACC1-R48 · Does the held-out acceleration result survive shuffling and five no-acceleration scenarios?

**Registered prediction.** All three observed acceleration slopes clear the corresponding shuffle thresholds and false positives stay rare in every null scenario.

**Source and sample.** Class P. Great Brain Experiment first plays, Rutledge et al. (Dryad, CC0). Round 37 pf_accel2 supplies the simulation parameters. 42,380 first-play clocks with 30 trials and 12 ratings each.

**Registered quantities.** Replayed the original 70/30 split and all three held-out fits. Shuffled ratings independently within player 200 times. Simulated 100 populations at the original clocks in each of five no-acceleration scenarios. A positive verdict requires three lower whole-player interval bounds above zero. Each scenario has a one-sided 95% exact upper bound on its false-positive rate.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Common fading rate / observed slope | 0.00300221 [0.00248818, 0.003528] | 12715 people | — | Descriptive |
| Common fading rate / 95th percentile of shuffled slopes | 0.000449031 | 200 shuffles | — | Control |
| Separate fading rates / observed slope | 0.00237036 [0.00186587, 0.00289023] | 12715 people | — | Descriptive |
| Separate fading rates / 95th percentile of shuffled slopes | 0.000449054 | 200 shuffles | — | Control |
| Scale-end exclusion / observed slope | 0.00288702 [0.00243725, 0.00334414] | 11652 people | — | Descriptive |
| Scale-end exclusion / 95th percentile of shuffled slopes | 0.000408417 | 200 shuffles | — | Control |
| A0 / populations with three positive lower bounds | 1 | 100 populations | — | Control |
| A0 / identifiable populations | 100 | 100 populations | — | Control |
| A0 / upper bound on false-positive probability | 0.0465598 | 100 valid populations | — | Control |
| A0b / populations with three positive lower bounds | 3 | 100 populations | — | Control |
| A0b / identifiable populations | 100 | 100 populations | — | Control |
| A0b / upper bound on false-positive probability | 0.0757108 | 100 valid populations | — | Control |
| A2 / populations with three positive lower bounds | 2 | 100 populations | — | Control |
| A2 / identifiable populations | 100 | 100 populations | — | Control |
| A2 / upper bound on false-positive probability | 0.0616192 | 100 valid populations | — | Control |
| A3 / populations with three positive lower bounds | 7 | 100 populations | — | Control |
| A3 / identifiable populations | 100 | 100 populations | — | Control |
| A3 / upper bound on false-positive probability | 0.127458 | 100 valid populations | — | Control |
| A4 / populations with three positive lower bounds | 4 | 100 populations | — | Control |
| A4 / identifiable populations | 100 | 100 populations | — | Control |
| A4 / upper bound on false-positive probability | 0.0891963 | 100 valid populations | — | Control |

**Verdict — could not say.** 3 of three observed slopes cleared zero and their shuffle thresholds. 1 of five simulated scenarios met the required 5% upper bound on false positives.

**Limit.** The worlds reproduce rating counts and timings. They simulate rewards and personal variation. A rating covers several trials, and the size of a simulated reward is specific to the generator.

**Withholding and release condition.** Public group summaries. Source rows and individual fits stay on the workstation.

[Released table](W11-TAUD-S15-W8-ACC1-R48.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK11/TAUD-S15-W8-ACC1-R48.json)
