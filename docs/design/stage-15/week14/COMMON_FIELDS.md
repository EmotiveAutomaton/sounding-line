# Week 14 · Can the same five inputs forecast ratings in the second diary?

This exploratory reference extends PARAGON-discover and PARAGON-transfer. The first two studies estimated separate models. Here the source probabilities are frozen before the target reports are loaded. The test asks whether familiar social ratings add information beyond a frozen frequency forecast. It cannot establish independent replication or a dimension of emotion.

## Common dictionary

The Wave 1 codebooks for EMOTIONS Study 2 (0057, page 17) and Study 1 (0056, pages 13–14) give the same six ordered answer levels. The pins are in the operator. Take only classified interactions with complete common items, retaining people with at least six. Do not join people across files. Count exclusions. Neither unique participants nor distinct households across studies have been verified.

| Role | Common variables |
|---|---|
| Inputs | status_respected, status_criticised, status_sidelined, status_ignored, status_upstaged |
| Outputs, each with the int_ prefix | proud, success, superior, angry, envious, resentful, ashamed, insecure, enthusiastic, relaxed, anxious, sad |
| Absent in 0056 and dropped on both sides | comfort, int_excluded, int_lonely |

## Forecast and controls

Each training person contributes one unit divided among their reports. For each output smooth the training category frequencies by one uniformly distributed pseudo-person. For each input level use ten pseudo-people at those marginal frequencies. Average the five probability forecasts and score the observed answer. Unseen levels use the training marginal. Score categories without imposing equal distances between ordinal answers. There is no model selection.

Use all eligible 0057 people to fit the frozen forecast and its marginal. Repeat on the same fields within 0057 and within 0056 with five held-person folds. A fourth forecast multiplies frozen probabilities by the target training marginal divided by the source marginal and renormalizes. It has target information and stays separate. Report mean negative log probability per item and the marginal minus contextual loss. Average items, then reports, then people. Also show the frozen comparison by report. Resample fitted person averages 2,000 times for each descriptive interval. Simultaneous reports and self-selected coverage do not support a random exchange of context labels. No shuffle inference or geometry decision.

## DESIGN CHECK

Lessons read in LESSONS sections 2–5 and CONTROLS section 1. Under the null the frozen contextual table has no benefit over the frozen marginal. Under the alternative its advantage exceeds .005 nats per item. Check the sign on a planted correspondence, the effect of duplicating one person's full history, lack of target leakage and an unseen level. A shared person or response style can inflate apparent transport. Base-rate changes can conceal it. Mapping failures and unsupported folds void the comparison. Below the margin or with a lower bound at or below zero the result stays descriptive. Even above both it needs an independent test. Do not count a gain after local adjustment as zero-shot evidence.

One paired job, PARAGON-common, with a forecast of 120 CPU-seconds and a ceiling of 900. The two earlier references used seconds on the same files. All controls travel with the comparison. Queue behind the ten already commissioned timing checks. The live dispatcher has an immutable registry, so the successor may claim a slot only once those reservations are recorded or the preceding block has ended. No allowance change. Retain the common clock, leases, measured charging and retry rule.
