# W13-LOOK-horizons · When in the first four purchase decisions does a value-based forecast help?

**Registered prediction.** A value calculation might outperform cheapest then most important. Silence and incomplete attempts count.

**Source and sample.** Class P. [Source and design](../../design/stage-15/week13/DESIGN.md). [Additional checks](../../design/stage-15/week13/CHECKS.md). [Experiment 5](https://github.com/fredcallaway/optimal-nudging/tree/f8d1719725b23851078dc137dff242a0a97b8af0). Experiment 5, all 7,500 trials and all starting decisions. Five person folds, three layouts, four models and four horizons. Retain a stop if it occurs within the horizon.

**Registered quantities.** Fit each model on training trajectories once. Score held prefixes through each action limit. Resample held-person mean losses 2,000 times and check tasks. Compare an exact two-reveal rollout with an immediate stopping option against a one-reveal calculation on first actions. Test the final ten trials per person separately after training on the first twenty. [Operator](../../../runners/drive/cards/week13_horizons.py).

random first 4 incremental gain: 0.000928337 [-5.73002e-05, 0.00190232] (250 nats per decision).

<details><summary>All 195 released quantities</summary>

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| random first 1 opportunities | 2500 |  decisions | — | Descriptive |
| random first 1 trials | 2500 |  starts | — | Descriptive |
| random first 1 price | 2.22573 |  nats per sequence | — | Descriptive |
| random first 1 price normalized | 2.22573 |  nats per decision | — | Descriptive |
| random first 1 history | 1.46154 |  nats per sequence | — | Descriptive |
| random first 1 history normalized | 1.46154 |  nats per decision | — | Descriptive |
| random first 1 continuous | 1.46275 |  nats per sequence | — | Descriptive |
| random first 1 continuous normalized | 1.46275 |  nats per decision | — | Descriptive |
| random first 1 discrete | 1.46284 |  nats per sequence | — | Descriptive |
| random first 1 discrete normalized | 1.46284 |  nats per decision | — | Descriptive |
| random first 1 incremental gain | -0.0013069 [-0.00273676, 0.000239992] | 250 nats per decision | — | Descriptive |
| random first 1 incremental gain half 1 | -0.00205214 | 125 nats per decision | — | Descriptive |
| random first 1 incremental gain half 2 | -0.000561654 | 125 nats per decision | — | Descriptive |
| random first 1 incremental gain task check | -0.00126732 [-0.00206307, -0.000462168] | 914 nats per decision | — | Descriptive |
| random first 2 opportunities | 4057 |  decisions | — | Descriptive |
| random first 2 trials | 2500 |  starts | — | Descriptive |
| random first 2 price | 3.59437 |  nats per sequence | — | Descriptive |
| random first 2 price normalized | 2.26328 |  nats per decision | — | Descriptive |
| random first 2 history | 2.55129 |  nats per sequence | — | Descriptive |
| random first 2 history normalized | 1.39436 |  nats per decision | — | Descriptive |
| random first 2 continuous | 2.55027 |  nats per sequence | — | Descriptive |
| random first 2 continuous normalized | 1.39364 |  nats per decision | — | Descriptive |
| random first 2 discrete | 2.55025 |  nats per sequence | — | Descriptive |
| random first 2 discrete normalized | 1.39363 |  nats per decision | — | Descriptive |
| random first 2 incremental gain | 0.00073584 [-0.000430993, 0.00197303] | 250 nats per decision | — | Descriptive |
| random first 2 incremental gain half 1 | 0.000169891 | 125 nats per decision | — | Descriptive |
| random first 2 incremental gain half 2 | 0.00130179 | 125 nats per decision | — | Descriptive |
| random first 2 incremental gain task check | 0.00083746 [-3.31769e-05, 0.00171595] | 914 nats per decision | — | Descriptive |
| random first 3 opportunities | 5440 |  decisions | — | Descriptive |
| random first 3 trials | 2500 |  starts | — | Descriptive |
| random first 3 price | 4.75498 |  nats per sequence | — | Descriptive |
| random first 3 price normalized | 2.24913 |  nats per decision | — | Descriptive |
| random first 3 history | 3.41381 |  nats per sequence | — | Descriptive |
| random first 3 history normalized | 1.3364 |  nats per decision | — | Descriptive |
| random first 3 continuous | 3.41208 |  nats per sequence | — | Descriptive |
| random first 3 continuous normalized | 1.33555 |  nats per decision | — | Descriptive |
| random first 3 discrete | 3.41198 |  nats per sequence | — | Descriptive |
| random first 3 discrete normalized | 1.33551 |  nats per decision | — | Descriptive |
| random first 3 incremental gain | 0.000886238 [-0.000162515, 0.00193051] | 250 nats per decision | — | Descriptive |
| random first 3 incremental gain half 1 | 0.00182741 | 125 nats per decision | — | Descriptive |
| random first 3 incremental gain half 2 | -5.49322e-05 | 125 nats per decision | — | Descriptive |
| random first 3 incremental gain task check | 0.000951525 [0.000143693, 0.00177712] | 914 nats per decision | — | Descriptive |
| random first 4 opportunities | 6643 |  decisions | — | Descriptive |
| random first 4 trials | 2500 |  starts | — | Descriptive |
| random first 4 price | 5.81103 |  nats per sequence | — | Descriptive |
| random first 4 price normalized | 2.25228 |  nats per decision | — | Descriptive |
| random first 4 history | 4.21692 |  nats per sequence | — | Descriptive |
| random first 4 history normalized | 1.33035 |  nats per decision | — | Descriptive |
| random first 4 continuous | 4.21472 |  nats per sequence | — | Descriptive |
| random first 4 continuous normalized | 1.32948 |  nats per decision | — | Descriptive |
| random first 4 discrete | 4.21452 |  nats per sequence | — | Descriptive |
| random first 4 discrete normalized | 1.32942 |  nats per decision | — | Descriptive |
| random first 4 incremental gain | 0.000928337 [-5.73002e-05, 0.00190232] | 250 nats per decision | — | Descriptive |
| random first 4 incremental gain half 1 | 0.000362052 | 125 nats per decision | — | Descriptive |
| random first 4 incremental gain half 2 | 0.00149462 | 125 nats per decision | — | Descriptive |
| random first 4 incremental gain task check | 0.000917665 [0.000115926, 0.0017627] | 914 nats per decision | — | Descriptive |
| random first 4 cumulative gain | 0.0023902 |  nats per sequence | — | Descriptive |
| random two reveal gain | 0.0014634 [-0.00349208, 0.00645803] | 250 nats per decision | — | Descriptive |
| random two reveal gain half 1 | -0.00124216 | 125 nats per decision | — | Descriptive |
| random two reveal gain half 2 | 0.00416897 | 125 nats per decision | — | Descriptive |
| random two reveal gain task check | 0.00257391 [-0.00259266, 0.00809645] | 914 nats per decision | — | Descriptive |
| random chronological gain | -0.000255505 [-0.00192538, 0.00143486] | 246 nats per decision | — | Descriptive |
| random chronological gain half 1 | 0.000583157 | 123 nats per decision | — | Descriptive |
| random chronological gain half 2 | -0.00109417 | 123 nats per decision | — | Descriptive |
| random chronological gain task check | -0.00118532 [-0.00259179, 0.000258256] | 543 nats per decision | — | Descriptive |
| greedy first 1 opportunities | 2500 |  decisions | — | Descriptive |
| greedy first 1 trials | 2500 |  starts | — | Descriptive |
| greedy first 1 price | 2.12869 |  nats per sequence | — | Descriptive |
| greedy first 1 price normalized | 2.12869 |  nats per decision | — | Descriptive |
| greedy first 1 history | 1.47112 |  nats per sequence | — | Descriptive |
| greedy first 1 history normalized | 1.47112 |  nats per decision | — | Descriptive |
| greedy first 1 continuous | 1.46854 |  nats per sequence | — | Descriptive |
| greedy first 1 continuous normalized | 1.46854 |  nats per decision | — | Descriptive |
| greedy first 1 discrete | 1.46868 |  nats per sequence | — | Descriptive |
| greedy first 1 discrete normalized | 1.46868 |  nats per decision | — | Descriptive |
| greedy first 1 incremental gain | 0.00244007 [-0.00107226, 0.00606066] | 250 nats per decision | — | Descriptive |
| greedy first 1 incremental gain half 1 | -0.000296715 | 125 nats per decision | — | Descriptive |
| greedy first 1 incremental gain half 2 | 0.00517684 | 125 nats per decision | — | Descriptive |
| greedy first 1 incremental gain task check | 0.00280677 [0.000876802, 0.00474225] | 935 nats per decision | — | Descriptive |
| greedy first 2 opportunities | 4071 |  decisions | — | Descriptive |
| greedy first 2 trials | 2500 |  starts | — | Descriptive |
| greedy first 2 price | 3.49713 |  nats per sequence | — | Descriptive |
| greedy first 2 price normalized | 2.16973 |  nats per decision | — | Descriptive |
| greedy first 2 history | 2.54476 |  nats per sequence | — | Descriptive |
| greedy first 2 history normalized | 1.40009 |  nats per decision | — | Descriptive |
| greedy first 2 continuous | 2.54493 |  nats per sequence | — | Descriptive |
| greedy first 2 continuous normalized | 1.4009 |  nats per decision | — | Descriptive |
| greedy first 2 discrete | 2.54492 |  nats per sequence | — | Descriptive |
| greedy first 2 discrete normalized | 1.40083 |  nats per decision | — | Descriptive |
| greedy first 2 incremental gain | -0.000736341 [-0.00316656, 0.00161182] | 250 nats per decision | — | Descriptive |
| greedy first 2 incremental gain half 1 | 0.000194666 | 125 nats per decision | — | Descriptive |
| greedy first 2 incremental gain half 2 | -0.00166735 | 125 nats per decision | — | Descriptive |
| greedy first 2 incremental gain task check | -0.000572286 [-0.00227098, 0.0011748] | 935 nats per decision | — | Descriptive |
| greedy first 3 opportunities | 5363 |  decisions | — | Descriptive |
| greedy first 3 trials | 2500 |  starts | — | Descriptive |
| greedy first 3 price | 4.60061 |  nats per sequence | — | Descriptive |
| greedy first 3 price normalized | 2.16241 |  nats per decision | — | Descriptive |
| greedy first 3 history | 3.38366 |  nats per sequence | — | Descriptive |
| greedy first 3 history normalized | 1.35564 |  nats per decision | — | Descriptive |
| greedy first 3 continuous | 3.38371 |  nats per sequence | — | Descriptive |
| greedy first 3 continuous normalized | 1.35624 |  nats per decision | — | Descriptive |
| greedy first 3 discrete | 3.38375 |  nats per sequence | — | Descriptive |
| greedy first 3 discrete normalized | 1.35619 |  nats per decision | — | Descriptive |
| greedy first 3 incremental gain | -0.000547414 [-0.00229257, 0.00137153] | 250 nats per decision | — | Descriptive |
| greedy first 3 incremental gain half 1 | -0.000289383 | 125 nats per decision | — | Descriptive |
| greedy first 3 incremental gain half 2 | -0.000805444 | 125 nats per decision | — | Descriptive |
| greedy first 3 incremental gain task check | -8.41775e-05 [-0.00168542, 0.00138206] | 935 nats per decision | — | Descriptive |
| greedy first 4 opportunities | 6407 |  decisions | — | Descriptive |
| greedy first 4 trials | 2500 |  starts | — | Descriptive |
| greedy first 4 price | 5.54504 |  nats per sequence | — | Descriptive |
| greedy first 4 price normalized | 2.17176 |  nats per decision | — | Descriptive |
| greedy first 4 history | 4.10171 |  nats per sequence | — | Descriptive |
| greedy first 4 history normalized | 1.35125 |  nats per decision | — | Descriptive |
| greedy first 4 continuous | 4.09994 |  nats per sequence | — | Descriptive |
| greedy first 4 continuous normalized | 1.35123 |  nats per decision | — | Descriptive |
| greedy first 4 discrete | 4.10015 |  nats per sequence | — | Descriptive |
| greedy first 4 discrete normalized | 1.35123 |  nats per decision | — | Descriptive |
| greedy first 4 incremental gain | 2.4007e-05 [-0.00189554, 0.00170284] | 250 nats per decision | — | Descriptive |
| greedy first 4 incremental gain half 1 | 0.000106308 | 125 nats per decision | — | Descriptive |
| greedy first 4 incremental gain half 2 | -5.82942e-05 | 125 nats per decision | — | Descriptive |
| greedy first 4 incremental gain task check | 0.000770807 [-0.00071905, 0.00227693] | 935 nats per decision | — | Descriptive |
| greedy first 4 cumulative gain | 0.00156286 |  nats per sequence | — | Descriptive |
| greedy two reveal gain | 0.00126359 [-0.00224227, 0.0046491] | 250 nats per decision | — | Descriptive |
| greedy two reveal gain half 1 | -0.000941655 | 125 nats per decision | — | Descriptive |
| greedy two reveal gain half 2 | 0.00346883 | 125 nats per decision | — | Descriptive |
| greedy two reveal gain task check | 0.00135144 [-0.00275263, 0.0053844] | 935 nats per decision | — | Descriptive |
| greedy chronological gain | 0.00158862 [0.000280684, 0.00286378] | 250 nats per decision | — | Descriptive |
| greedy chronological gain half 1 | 0.00174253 | 125 nats per decision | — | Descriptive |
| greedy chronological gain half 2 | 0.0014347 | 125 nats per decision | — | Descriptive |
| greedy chronological gain task check | 0.00192779 [0.000648633, 0.00312454] | 596 nats per decision | — | Descriptive |
| extreme first 1 opportunities | 2500 |  decisions | — | Descriptive |
| extreme first 1 trials | 2500 |  starts | — | Descriptive |
| extreme first 1 price | 2.19844 |  nats per sequence | — | Descriptive |
| extreme first 1 price normalized | 2.19844 |  nats per decision | — | Descriptive |
| extreme first 1 history | 1.48145 |  nats per sequence | — | Descriptive |
| extreme first 1 history normalized | 1.48145 |  nats per decision | — | Descriptive |
| extreme first 1 continuous | 1.4807 |  nats per sequence | — | Descriptive |
| extreme first 1 continuous normalized | 1.4807 |  nats per decision | — | Descriptive |
| extreme first 1 discrete | 1.48084 |  nats per sequence | — | Descriptive |
| extreme first 1 discrete normalized | 1.48084 |  nats per decision | — | Descriptive |
| extreme first 1 incremental gain | 0.000604855 [0.000204139, 0.00102284] | 250 nats per decision | — | Descriptive |
| extreme first 1 incremental gain half 1 | 0.000664403 | 125 nats per decision | — | Descriptive |
| extreme first 1 incremental gain half 2 | 0.000545307 | 125 nats per decision | — | Descriptive |
| extreme first 1 incremental gain task check | 0.000568414 [0.000329224, 0.000811615] | 915 nats per decision | — | Descriptive |
| extreme first 2 opportunities | 4050 |  decisions | — | Descriptive |
| extreme first 2 trials | 2500 |  starts | — | Descriptive |
| extreme first 2 price | 3.57371 |  nats per sequence | — | Descriptive |
| extreme first 2 price normalized | 2.24248 |  nats per decision | — | Descriptive |
| extreme first 2 history | 2.53542 |  nats per sequence | — | Descriptive |
| extreme first 2 history normalized | 1.3963 |  nats per decision | — | Descriptive |
| extreme first 2 continuous | 2.53496 |  nats per sequence | — | Descriptive |
| extreme first 2 continuous normalized | 1.39611 |  nats per decision | — | Descriptive |
| extreme first 2 discrete | 2.53497 |  nats per sequence | — | Descriptive |
| extreme first 2 discrete normalized | 1.39608 |  nats per decision | — | Descriptive |
| extreme first 2 incremental gain | 0.000222132 [-0.000128798, 0.000566591] | 250 nats per decision | — | Descriptive |
| extreme first 2 incremental gain half 1 | 7.61156e-05 | 125 nats per decision | — | Descriptive |
| extreme first 2 incremental gain half 2 | 0.000368148 | 125 nats per decision | — | Descriptive |
| extreme first 2 incremental gain task check | 0.000378394 [0.000103002, 0.000637984] | 915 nats per decision | — | Descriptive |
| extreme first 3 opportunities | 5432 |  decisions | — | Descriptive |
| extreme first 3 trials | 2500 |  starts | — | Descriptive |
| extreme first 3 price | 4.71203 |  nats per sequence | — | Descriptive |
| extreme first 3 price normalized | 2.2157 |  nats per decision | — | Descriptive |
| extreme first 3 history | 3.36988 |  nats per sequence | — | Descriptive |
| extreme first 3 history normalized | 1.3254 |  nats per decision | — | Descriptive |
| extreme first 3 continuous | 3.36954 |  nats per sequence | — | Descriptive |
| extreme first 3 continuous normalized | 1.32535 |  nats per decision | — | Descriptive |
| extreme first 3 discrete | 3.36955 |  nats per sequence | — | Descriptive |
| extreme first 3 discrete normalized | 1.32531 |  nats per decision | — | Descriptive |
| extreme first 3 incremental gain | 9.05404e-05 [-0.000194368, 0.000395473] | 250 nats per decision | — | Descriptive |
| extreme first 3 incremental gain half 1 | 4.90588e-05 | 125 nats per decision | — | Descriptive |
| extreme first 3 incremental gain half 2 | 0.000132022 | 125 nats per decision | — | Descriptive |
| extreme first 3 incremental gain task check | 0.000236451 [-1.1843e-05, 0.000481023] | 915 nats per decision | — | Descriptive |
| extreme first 4 opportunities | 6561 |  decisions | — | Descriptive |
| extreme first 4 trials | 2500 |  starts | — | Descriptive |
| extreme first 4 price | 5.72296 |  nats per sequence | — | Descriptive |
| extreme first 4 price normalized | 2.22219 |  nats per decision | — | Descriptive |
| extreme first 4 history | 4.11988 |  nats per sequence | — | Descriptive |
| extreme first 4 history normalized | 1.31443 |  nats per decision | — | Descriptive |
| extreme first 4 continuous | 4.11965 |  nats per sequence | — | Descriptive |
| extreme first 4 continuous normalized | 1.31444 |  nats per decision | — | Descriptive |
| extreme first 4 discrete | 4.11968 |  nats per sequence | — | Descriptive |
| extreme first 4 discrete normalized | 1.31441 |  nats per decision | — | Descriptive |
| extreme first 4 incremental gain | 2.21456e-05 [-0.000238828, 0.000290609] | 250 nats per decision | — | Descriptive |
| extreme first 4 incremental gain half 1 | -0.000105432 | 125 nats per decision | — | Descriptive |
| extreme first 4 incremental gain half 2 | 0.000149724 | 125 nats per decision | — | Descriptive |
| extreme first 4 incremental gain task check | 0.000172394 [-4.64542e-05, 0.000394265] | 915 nats per decision | — | Descriptive |
| extreme first 4 cumulative gain | 0.00020489 |  nats per sequence | — | Descriptive |
| extreme two reveal gain | -7.10476e-05 [-0.00363538, 0.00341047] | 250 nats per decision | — | Descriptive |
| extreme two reveal gain half 1 | -0.00215947 | 125 nats per decision | — | Descriptive |
| extreme two reveal gain half 2 | 0.00201737 | 125 nats per decision | — | Descriptive |
| extreme two reveal gain task check | 0.000214705 [-0.00377146, 0.00419329] | 915 nats per decision | — | Descriptive |
| extreme chronological gain | -0.000208035 [-0.000462205, 4.37379e-05] | 248 nats per decision | — | Descriptive |
| extreme chronological gain half 1 | -0.000328432 | 124 nats per decision | — | Descriptive |
| extreme chronological gain half 2 | -8.76371e-05 | 124 nats per decision | — | Descriptive |
| extreme chronological gain task check | -0.000320862 [-0.000577169, -7.31613e-05] | 570 nats per decision | — | Descriptive |

</details>

**Verdict — description.** The source was already inspected. This comparison carries no fresh confirmation.

**Limit.** The 240 fold cells reuse the same people. Horizons count paid decisions or termination. Two-reveal planning treats a completed reveal as a single purchase at its full price. The chronological arm reuses participants. No model sees hidden prize realizations.

**Withholding and release condition.** Source records, private keys and individual predictions stay local. Only aggregates and invented examples are released.

[Released table](W13-LOOK-horizons.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK13/LOOK-horizons.json)
