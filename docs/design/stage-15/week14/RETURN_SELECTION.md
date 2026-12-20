# Week 14 · Selection into the fourth play

DESIGN CHECK (2026-12-20)

Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.

Gates, null/alternative/direction: under the null the signed interaction has no extra forecast value against a full history rival. Under the alternative a personal response might improve forecasts more than adding the donor's response. The direction of this error is a false positive if people who return are unusually predictable. The opposite selection may hide a real gain.

Verdict bands per arm, exhaustive: hold on broken support, coverage, timing, fitting or interval checks. Give only counts under 20 contributors. Every valid estimate is a sensitivity analysis. No independent confirmation, causal attribution or mechanism verdict. Keep the main comparison on all later plays unchanged.

## The same horizon for every person

Section 5 asks how selective return affects the [history comparison](HISTORY.md). Lock the risk set at three completed plays. The endpoint is a fourth play with decisions 13 through 29, starting from an identical number of completed plays and retaining all five clock definitions. This keeps players with long histories from contributing more targets. Include all returners in each contrast. The future draw remains a falsification only.

Assign fourth-play returners to the same player groups as before. Divide those stopping after play three independently among the five groups. Predict return with a ridge logit on other people using play-specific averages of gambling, payoff, sure amount, range, expected advantage, negative gambling payouts and advantage on gambles including zeros for safe decisions. Use training-only standardization and C of .1. Weight returning people by inverse held return probability capped at ten and report effective sample size. This addresses selection on these observations only. No independence or missing-at-random claim.

Use the current and prior offer, position, prior decision and payoff, all history summaries including the previous twelve actions, first-three-play summaries, matched early, recent and donor policies, opportunity and shock terms, and the population, chance and retrieval rivals. Choose the full rival's inverse C among powers of ten from .0001 through 1000 using the next of five person groups inside training. Re-estimate standardization, policy and donor features without the test people. Reuse the same selected penalty for both additions and count ties in grid order. Retain the ordered development losses privately. Score all alternatives after clipping probability to [.01,.99]. The difference per missing player lies between minus and plus log(99) on this scale. Add those two extremes for every absent fourth play to the observed sum and divide by the full three-play population. This bounds a hypothetical gain if each absent player supplied one such play. It does not recover the choices. Bootstrap 2,000 paired player means with and without fixed weights. No per-player data leave the worker.

The previous 35 fits on five times as many decisions took about 317 CPU-seconds per unit. Allow 700 forecast seconds for 55 held and development choice fits, repeated history and donor construction, 5 propensity fits and full checks per clock. Cap each at 1,800 CPU-seconds and 5 GiB. One numerical thread per job. Use the ordinary five-worker Gear 2 admission, limits and Sunday cutoffs.
