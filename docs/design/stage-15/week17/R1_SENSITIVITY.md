# Week 17 • Reliability and resampling sensitivities

DESIGN CHECK (2026-12-25)

Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.

Gates, null/alternative/direction: noise can attenuate a real effect or create an apparent effect when a control is measured poorly. Compare every eligible dose and null at the same reliability, including weak and nonmonotone results. Leave the two calibration holds in the six-position roster. Never use a sensitivity to rescue an original decision.

Verdict bands per arm, exhaustive: reject unauthenticated or incomplete runs. Missing original controls keep a bank held. Return pointwise intervals, null calls and recovery by tested dose for complete simulations as descriptions only. No new reading word, human scoring, source acquisition, deadlines or CPU ceiling.

## Work and order

The [review](R1_PRECISION.md) verifies the first 97 worlds before this batch. Keep all 97 worlds across nine passing banks at each of .60, .70, .80 and .90. Repeat the 19 worlds of the four passing leads with the original measurement quality and 5,000 whole-group draws. This makes 407 sensitivity jobs of 1,000 synthetic panels each. The two held lead positions, PERSON-1 and WASH-1, stay held. The other four positions are sensitivity checks on synthetic laws only. No previously withheld participant estimate opens. The separate [addendum](R1_ADDENDUM.md) still requires the parent R1 review.

The [laws](../../../../runners/drive/cards/week17_r1_laws.py) preserve the original response, shared covariates and group unit. For newly noisy continuous predictors the extra independent error variance is the predictor variance times (1 − r)/r. These are target reliabilities relative to the simulator, before clipping and nonlinear transformations. For laws already using measurement error, replace the variance ratio in that measurement model. All reliabilities use common simulation streams within a world. The sensitivity seeds are separate from the unchanged continuation. Do not pool sensitivity settings as additional independent panels.

| Bank | Measurement under stress |
| --- | --- |
| DERIVE-1 | Add error to eight voice features after generating the target from the original voice. Retain the speaker folds. |
| DERIVE-2 | Change the innovation measurement loading before the Student scale, plant and zero floor. Preserve the paired errors and the 15 separate methods. |
| SOCIAL-1 | Determine uptake and standing with the latent cue. Measure surprisal with error before classifying high and low contexts. Keep the original silence reference. |
| SOCIAL-2 | Measure play with error for carry and interaction after generating their latent effects. Keep the shared diary sample and original attenuation rule. |
| SOCIAL-3 | Disturb compression for forecasting only. Keep latent diffusion to other authors. |
| SOCIAL-4 | Disturb vulnerability and the two continuous distress measurements. Retain the activity indicator and truncation rule. |
| PERSON-3 | Draw the measurement error once per writer, retaining room selection and exposure to both room types. |
| PERSON-4 | Change survey error at all three waves and use the same variance in the corrected moments and family influence. No real survey events are assigned. |
| NONFUNG-1 | Change both independent proxy error scales while keeping the within-pair correlation, original floor and shared resamples. |

For the eligible lead banks use 5,000 whole-group draws within each reliability too. For the other banks retain their original estimators. Dose contrasts and measurement variants remain separate. The 407,000 proposed panels describe workload only.

## Admission and recovery

Run the [supervisor](../../../../tools/week17_r1_slots.py) with the repository interpreter on W. The first argument to `--check-base` is the existing [handoff](ADVANCE.md) plan digest. It requires the released block and matching intake, then records verified counts locally. After that check, use `--verify r1_sensitivity` and `--after r1_sensitivity DIGEST` on the same ordered list. A replacement uses `--only` for reviewed failed or unstarted units. Retain the original cost and require a separate attempt. Recheck gear, source, measure and host conditions at admission. The ordinary five local slots and one numerical thread per worker apply. Each job forecasts 6 GiB and 14,000 CPU seconds for planning. Revisit forecasts from actual usage. Neither estimate stops work.

The [adapter](../../../../runners/drive/cards/week17_r1_sensitivity.py) freezes 100 ten-panel checkpoints per world, reads each in a second pass, and rejects mixed tokens, missing chunks, changed calls or nonfinite data. Check the actual terminal, thread, checkpoint and charge files before filing. A component alone never closes the tier.

## One-use continuation

The [dependency check](../../../../tools/week17_r1_after.py) can perform the same verification and admission once for a pinned predecessor. Check its WAITING and PULSE receipts under the local r1 plans directory before using any manual path. A worker failure or coordinator hold requires inspection. Never dispatch a second copy while the link owns the next step. An unchanged poll does not wake the owner. Only the complete authenticated earlier block can release the review.
