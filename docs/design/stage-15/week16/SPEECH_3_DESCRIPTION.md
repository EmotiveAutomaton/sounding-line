# SPEECH-3 · Anxiety reports across settings

## Decision before comparison

The [registered calibration](../../../exchange/r48/W16-SPEECH-3-cal.md) failed. Its 200 panels per arm used the planned 1,578 people. The recovery check does not authorize a claim about five independent components. Follow [the sheet](SHEET_2026-12-22.md) by describing the available proxies, fitted weights and bounds. No result here can change the original screen, the six Holm positions or a prediction rule. No limit on time or CPU applies. Gear 2 uses one local CPU thread per worker. Charge all attempts and checks.

The pre-fit inventory counts below come from the original SPEECH bind and the additional routing check. Pair people by the recorded ID within each diary. Use no demographics, static personal profiles, text, or author names. Keep only aggregate descriptions with at least eleven distinct contributors. Preserve the original sample and roster decisions for other comparisons.

## Diary routing

* The [EMOTIONS diaries](https://doi.org/10.5334/jopd.83) ask distinct questions in interaction (1) and task (2) prompts. Use all 1,678 people observed in both settings on 0057, and all 307 on 0056. The sheet's 1,578 does not match the recorded route intersection. No arbitrary subsample is taken. Check the complete numerical support before fitting. Questions on 0057 have prior exposure. Treat 0056 separately.
* Subtract one from the 1–6 anxiety answer. Put predictors on a zero-to-one scale using the supplied endpoints. Use the same four composites in both settings. Average insecurity and shame, average sadness with loneliness and exclusion where present, average anger and resentment, and reverse relaxation. These labels name the questions. They do not identify a latent process.
* Only the task branch asks about concentration, intellectual activity and overwhelm. For the expanded task fit average concentration and intellectual activity, also using corona thinking on 0057. Include the 0057 binary corona research code as a separate contrast of code 2 against 1 without assuming the polarity. Average overwhelm with reverse relaxation. Never impute a task item on a social row. Report task minus social slopes only from the four common measures in identical people. This limits the rotation comparison to shared support. Do not estimate a social seeking coefficient.
* The [College Experience release](https://doi.org/10.1145/3643501) 0040 contains 217,155 rows. Exactly 35,348 have all four answers, from 218 respondents. The codebook gives a 0–3 two-week scale for the three PHQ questions and 1–5 for current stress. Model worrying and nervousness separately against the other, depressed and current stress. Keep the mixed recall windows visible. These are separate concurrent descriptions. No five-component match is available here.

## Estimands and rivals

For each diary fit a left-censored normal likelihood with one Gaussian intercept per person. Estimate the residual scale and intercept spread by maximum marginal likelihood. Integrate at seven adaptive Hermite nodes using the differentiated diary implementation. Keep the residual scale Jacobian for every positive observation. Report raw response steps per full predictor range. Use the full fit for slopes and whole-person one-step bootstrap intervals with the inverse observed information and cluster scores. Resample identical people for the two scenes. Give the central 95% range of 2,000 draws. The intervals describe sampling uncertainty conditional on this model. They cannot rule out a latent interpretation after failed calibration.

For held scores use five fixed person folds and never fit on held outcomes. Compare the full predictor set to threat alone, stress alone, and threat plus sadness, substituting the other PHQ question and depressed in 0040. Use identical people and prompts within each comparison. Compute the joint log likelihood per held person, average people equally and resample whole held people 2,000 times. Report gains in nats per person. The .005 threshold and a positive lower bound cannot grant retention here.

For JV, stress-test the frozen training fits on 200 replicates of each rival. Draw a smooth Gaussian cloud with the same joint between-person and within-person covariance before restoring the floor. Use the actual person sizes. Separately add Gaussian reporting errors with pairwise correlation −.10 and standard deviation .30 of each observed column's spread. Restore the response floor and keep the same person folds in both checks. Show paired held gains and a one-step sensitivity for each slope and scene contrast. These are diagnostics of fixed fits, not replacement calibrations. No new calibration or threshold is selected from these runs.

Before the 200 diagnostics per rival, exercise the same scoring and slope code on three separate probe pairs numbered minus three to minus one. Check finiteness and exclude them from all summaries. Record cumulative worker CPU on the local progress receipt. No timing observation changes a panel count.

## Comments

For [GoEmotions](https://github.com/google-research/google-research/tree/master/goemotions), use only comment and rater keys, the unclear flag and the named binary labels. Remove unclear votes and require unique comment and rater pairs. For a within-comment comparison require both a nervousness vote and a vote without it. The count check finds 1,532 such comments. Within each comment compare the two sets of votes on fear, sadness or grief, anger or annoyance, and curiosity or confusion. Each target is binary. Use the two-category Dirichlet-multinomial model with prior halves on present and absent for each set and subtract the posterior mean for unmarked votes from that for marked votes. Show the raw paired difference alongside. Average comments equally with 2,000 whole-comment resamples, conditional on the rater pool. Require eleven distinct raters in each contributing group and withhold unsupported contrasts. The comments do not identify speakers or anxiety episodes.

## DESIGN CHECK (2026-12-22)

Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.

Gates, null/alternative/direction: floor censoring, structural skips, reused raters and split respondents can inflate a contrast under the null or reverse its direction under the alternative. Check derivatives against numerical differences, require full clusters, test the known direction on constructed data and refuse a mismatched pair. Hold absent fields and preserve both failed controls and disagreeing measurements.

Verdict bands per arm, exhaustive: stop on a broken receipt, solver failure or unsupported encoding. Withhold small or unpaired cells. Every remaining quantity is descriptive, including any apparently precise gain. No causal or component decision is allowed.
