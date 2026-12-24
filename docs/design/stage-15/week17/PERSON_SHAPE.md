# W17-PERSON-1-shape · Calibration at the observed diary size

## DESIGN CHECK (2026-12-23)

Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.

Gates, null/alternative/direction: under the two nulls, uneven prompt counts may inflate false calls. Under a real planted split the smaller diary could lower recovery. Use the existing PERSON-1 calibration readout and its original thresholds in both directions. A construction control tests sensitivity to the opportunity distribution. It cannot establish a human effect.

Verdict bands per arm, exhaustive: reject incomplete or altered inputs, identify each failed null, pooled limit, ordering or recovery check, otherwise record agreement with the sensitivity thresholds. Compare the decision for each component with the original once both records are complete. Report discrepancies and withhold interpretation of any unstable component. Passing here cannot rescue a failed registration or add a Holm position.

## Reason and scope

The [trait source review](PERSON_1.md) found 50,215 eligible diary prompts among the 1,645 respondents with complete traits. The original W17-PERSON-1-cal simulates 61,957 near-balanced observations. Does its recovery decision survive the observed, unequal number of prompts per respondent? This is an additional Stage 2 check of that calibration, prompted by the source audit before the original bank finished. The original bank, six protected positions and reserve sequence stay fixed.

* Verify input hashes against both prospective trait reviews. Use only the completeness of the 30 baseline items and diary identity, time and route to obtain a sorted frequency distribution of lengths. Require 2,272 original people, 64,810 prompts, exactly 1,645 complete respondents with 30,586 interaction and 19,629 solitary prompts. Keep counts by length local. Do not use observed outcomes, person-level values or any Class S source.
* Preserve the original synthetic survey, five-dimensional cue process, single floor-censored latent diary readout, .72 facet reliability, .35 halo, 80% floor, nested block penalties, random intercepts, whole-person folds and 2,000 paired draws. Randomly allocate the observed lengths to synthetic people in every panel. This tests the combined change in size and imbalance. It cannot isolate those changes or model informative missingness. Preserve the equal-length generator as a fixture.
* Use the registered two nulls and .12, .22 and .35 SD plants, 200 independent panels per condition. Seed by the new bank identifier, condition and panel index. Compare independent banks. Require gains of at least .005 with a positive lower bound. Evaluate transfer, diary and joint separately with at most 12 and 10 false calls, 20 pooled, nondecreasing recovery and at least 165 calls at .22. Independently recompute every count before release. No tuning, outcome comparisons, changes to either source or replacement seeds.

## Admission and return

After all six verified binds, run three disjoint parts on the ordinary Gear 2 CPU leases with one numerical thread per worker. Allocate global index modulo three, 334, 333 and 333 panels. Checkpoint each panel and retain the original seeds on recovery. Project 7,200 CPU seconds per worker, based on the ongoing 61,957-row bank, with a measured first panel and first 5% checkpoint. Allow 0.625 GiB per worker from the comparable process tree's 0.36 GiB measured peak. No closing clock, stop ladder or CPU ceiling.

One additional diagnostic counts separately from the 68 sheet and addendum records. Parts are execution receipts only. Require all 1,000 distinct panels, exact hashes, times, costs, replay and a single joined R48 report with the original comparison. The terminal is W17-PERSON-1-shape. Treat the three part receipts and block boundary as one batch. No part receives a separate scientific reading.
