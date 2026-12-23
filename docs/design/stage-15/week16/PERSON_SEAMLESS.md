# PERSON-seamless · Trait profiles, prompt exposure and first-party wording

## DESIGN CHECK (December 22, 2026)

Lessons read in LESSONS sections 2 through 5 and CONTROLS section 1. This is the Wave 3 description, outside Holm. Use one Gear 2 CPU worker and one numerical thread. Forecast one CPU hour. There is no closing time, stop ladder or CPU ceiling.

**Gates, null/alternative/direction.** A shared conversation may inflate prediction in either direction if a partner or returning speaker crosses folds. Form connected components on all recorded sides before selecting any sample. Numeric placeholders or a role assigned by file order can manufacture a gain. Require real ratings and keep each role attached to the prompt. Under the null a new speaker's profile offers no help. Under the alternative a comparable profile improves the held predictive distribution.

**Verdict bands per arm, exhaustive.** Reject an altered binding, malformed record, missing key or split component. Withhold small cells. Describe both signs and both uncertainty calculations. Apply JU to the component interval as a necessary condition for improvement. No directional, mechanistic or confirmatory conclusion follows. The failed acoustic recovery remains in force. This comparison uses no microphone, transcript or acoustic model.

## Support before fitting

The [Seamless Interaction tables](https://github.com/facebookresearch/seamless_interaction/tree/b61b0324461f05221659cc38a1130f854fdd2855/assets) and the [annotation release](https://huggingface.co/datasets/facebook/seamless-interaction) are CC BY-NC 4.0. Verify all consumed files against the two family binds and provider manifest. Resolve all paths from the configured data root. Release no speaker or group keys, words, prompts, predictions or small strata.

The PERSON inventory counted 4,284 nonempty participant records. All five fields contain the literal `Undisclosed` for 1,937 records. The remaining 2,347 have five numeric domain means in [1, 5]. Join vendor and participant exactly as strings, preserving zeroes and suffixes. Use `extraversion_raw`, `agreeableness_raw`, `conscientiousness_raw`, `neuroticism_raw` and `openness_raw` only. These are summaries of the separate BFI-2. Never reconstruct item scores. Of these people, 2,280 match a conversation.

The Status and Belonging proxies `ipc_a` and `ipc_b` occur in the prompt table. Neither the session nor the file key identifies the A/B role. Describe exposure to each complete role code by joining the interaction portion to the unique eight-digit `prompt_hash`. Treat missing B as absent, retain the issued codes, and give partners the same prompt exposure. Do not assign a code to the speaking person's own behavior. The generalization target is a new speaker in a held component, with prompts allowed to recur.

The 491 first-party files contain 660 separate JSON lines. Use the `annotation` field of every segment. This is free text, with no numeric rating label. Describe only the ability to predict first-party response vocabulary. Casefold and split on runs of Unicode letters. Use words seen in at least two training speakers and one pooled remainder for other words. Average word shares within a side, then average sides within a person. No word selection uses held responses. There are 246 eligible sides, 60 speakers and 11 connected groups. Keep the five original component bins even where one is empty. No replacement split or cross-role subgroup result.

## Fixed comparison

Use the SPEECH binding's five-way SHA-256 assignment with namespace `W16|1P-IS|` on every connected component, including both partners and repeated people. Estimate one distribution per person for each target. Compare a uniform mixture of training speakers against the same mixture weighted by similarity of the five trait profiles. Center and scale traits on training speakers. Weight each by exp(−squared distance / 10), then normalize. Add one uniform pseudo-person across the vocabulary to both models after scaling weights to sum to the training count. No bandwidth search. Score mean natural log probability under the held person's distribution. Report the gain in nats per code or word averaged equally over people. Report 2,000 paired component resamples preserving the person weights, with 2,000 paired whole-person draws for sensitivity. The component interval governs. Neither refits the learned rule.

For each target simulate 200 independent Gaussian trait panels matching the trait covariance and 200 with matched scales and pairwise correlation −0.10. Keep all observed response profiles, groups and assignments intact. These comparisons show prediction from unrelated traits under smooth and correlated measurement rivals. They do not identify measurement errors in the responses. Check 200 orthogonal rotations after training standardization. Euclidean distance is invariant under all such rotations, including the 45-degree social rotation. Verify this algebra for every rotation. No profile optimum or specific trait direction is identifiable with this comparison.

The exposure and wording descriptions cannot establish that a trait caused a prompt assignment or a feeling. A vocabulary gain could reflect style, shared prompts or recording context. The limited number of independent groups makes the response interval especially uncertain.
