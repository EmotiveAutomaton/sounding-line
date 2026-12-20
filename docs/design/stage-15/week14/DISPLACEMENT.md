# Week 14 · How much agreement comes from sharing the recent estimate?

DESIGN CHECK (2026-12-20)

Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.

Gates, null/alternative/direction: under the null, sharing a reference estimated with error creates apparent agreement even for a stable player. Exact enumeration of seven fair bits gives .0625 with a four-observation reference and zero in either split order. The direction of this error is a false positive if shared error is mistaken for movement. Under the alternative a personal difference may survive splitting and exceed the donor contrast. A split can also reduce precision and attenuate a real association.

Verdict bands per arm, exhaustive: hold if the population, sign, fixture or coverage checks fail. Fewer than 20 contributors gives counts only. All supported differences are descriptive, including any that differ from zero. Use the held prediction in the [history comparison](HISTORY.md) as the primary quantity. This is a separate diagnostic from section 5 of the sheet.

## Five clocks on the same players

Use the five signed clocks, folds and returner panel of OVERLAY-history. For each opportunity evaluate the product of the residual choice and the displacement toward the early action probability at the same offer. First share the recent estimate from plays two and three across the two factors. Next estimate two policies using play two and play three separately, each with the early play as the common baseline in the training population. Use the first recent estimate in the choice residual and the second in the displacement, then reverse them. Subtract the matched donor product before averaging. For this difference keep the full early and donor estimates fixed and average both orders of the split residual. Use the donor defined by the full three-play exposure. A split does not eliminate shared fitting error or serial dependence.

Compare a positive mean adverse signal against zero, then against a negative mean. Zero includes safe choices and offsetting signals. This is a comparison on observed support, not random assignment. Pool no player without both conditions. Give every contributing player equal weight. Retain both the raw product and a separately adjusted version. Subtract an out-of-person regression on the current and immediately prior offer design, play index, trial, recent policy, own and donor displacements. Fit a linear predictor with standardized training inputs, an intercept and a unit ridge penalty without conditioning on shock. Use the same folds for every contrast. Resample the paired player differences 2,000 times. The future window is a timing challenge only. No choosing a window from its score.

No new sources. The five completed history fits cost 1,583.047 CPU-seconds together. Each new unit fits 15 policy models, five linear adjustments and no iterative held choice rivals. Forecast 360 seconds each with a cap of 900 CPU-seconds and 5 GiB per worker. Keep the five-worker ceiling, earlier charges, verification reserve and the existing Sunday limits.
