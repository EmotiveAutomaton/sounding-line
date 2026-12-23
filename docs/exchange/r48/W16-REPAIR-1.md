# W16-REPAIR-1 · Does a concrete offer predict which discussion stays civil, which challenge earns an award or which recipient donates?

**Registered prediction.** Concrete changes without moralizing should outperform bare warmth in matched discussions and normative appeals in persuasion, especially among resistant recipients.

**Source and sample.** Class P. [Conversations Gone Awry](https://convokit.cornell.edu/documentation/awry.html) and [Winning Arguments](https://www.convokit.cornell.edu/documentation/winning.html) for local research under the archived terms. No text redistribution assumed. [Persuasion for Good](https://gitlab.com/ucdavisnlp/persuasionforgood) author release under Apache 2.0. Use the second nonheading comment in each opening exchange before an attack, one unedited labelled direct challenge per message by someone other than the original poster, or the first three persuader turns. Distinct contributors count second commenters, challengers and recipients respectively. B6 greater than zero records a donation. B7 counts turns.

**Registered quantities.** The [reply design](../../design/stage-15/week16/REPAIR_1.md) holds each pair, original post or dialogue together in five folds. Conditional and ordinary ridge logits use fixed positions and cubic terms for log length and politeness. Offer marks a proposed concrete change without normative terms. Warmth excludes concrete offers. Norm marks moral language. All includes all three indicators. The donation models include five recipient foundation scores and rational.x. The interaction adds their products with norm. Positive gains in nats per pair, challenge or dialogue favor the first model. Positive adjusted log odds favor the offer for the named outcome at average scale values. Intervals use 2,000 whole-cluster draws of held-out scores or approximate one-step changes in full-sample coefficients.

| Quantity | Estimate [interval] | Size and unit | Observations | Reading |
|---|---:|---|---:|---|
| Awry · offer vs warmth · nats | -0.00106194 [-0.00238377, 0.000262441] | 1714 pairs | 1714 | Descriptive |
| ChangeMyView · offer vs warmth · nats | 4.09862e-06 [-0.00033785, 0.000340752] | 2962 posts | 6800 | Descriptive |
| Persuasion · offer vs warmth · nats | 0.000870486 [-0.00158724, 0.00343206] | 1012 dialogues | 1012 | Descriptive |
| Awry · offer vs nuisance · nats | -0.00175208 [-0.00280374, -0.000634256] | 1714 pairs | 1714 | Descriptive |
| Awry · warmth vs nuisance · nats | -0.000690139 [-0.0013576, 2.85283e-05] | 1714 pairs | 1714 | Descriptive |
| Awry · norm vs nuisance · nats | 0.00118649 [-0.00125723, 0.00360762] | 1714 pairs | 1714 | Descriptive |
| Awry · all vs nuisance · nats | -0.00106393 [-0.00378029, 0.00156035] | 1714 pairs | 1714 | Descriptive |
| Awry · offer minus warmth log odds | -0.0843192 [-0.461606, 0.310761] | 1714 pairs | 1714 | Descriptive |
| Awry · offer vs norm · nats | -0.00293856 [-0.00574136, -0.000167811] | 1714 pairs | 1714 | Descriptive |
| Awry · offer minus norm log odds | 0.136976 [-0.285638, 0.531667] | 1714 pairs | 1714 | Descriptive |
| Awry · distinct contributors | 2369 | 1714 pairs | 1714 | Support |
| ChangeMyView · offer vs nuisance · nats | -8.93918e-05 [-0.000393951, 0.000197033] | 2962 posts | 6800 | Descriptive |
| ChangeMyView · warmth vs nuisance · nats | -9.34904e-05 [-0.000247416, 5.77759e-05] | 2962 posts | 6800 | Descriptive |
| ChangeMyView · norm vs nuisance · nats | 5.1248e-05 [-0.000309509, 0.000435794] | 2962 posts | 6800 | Descriptive |
| ChangeMyView · all vs nuisance · nats | -0.000133966 [-0.000638946, 0.000342705] | 2962 posts | 6800 | Descriptive |
| ChangeMyView · offer minus warmth log odds | 0.138834 [-0.198359, 0.472133] | 2962 posts | 6800 | Descriptive |
| ChangeMyView · offer vs norm · nats | -0.00014064 [-0.000571221, 0.000298486] | 2962 posts | 6800 | Descriptive |
| ChangeMyView · offer minus norm log odds | 0.186773 [-0.133564, 0.507625] | 2962 posts | 6800 | Descriptive |
| ChangeMyView · distinct contributors | 3589 | 2962 posts | 6800 | Support |
| Persuasion · offer vs nuisance · nats | -0.000213138 [-0.00213527, 0.00171067] | 1012 dialogues | 1012 | Descriptive |
| Persuasion · warmth vs nuisance · nats | -0.00108362 [-0.00249577, 0.000247977] | 1012 dialogues | 1012 | Descriptive |
| Persuasion · norm vs nuisance · nats | 0.00034763 [-0.00274122, 0.00327396] | 1012 dialogues | 1012 | Descriptive |
| Persuasion · all vs nuisance · nats | -0.00128905 [-0.00501613, 0.00247948] | 1012 dialogues | 1012 | Descriptive |
| Persuasion · norm by recipient scales vs all · nats | -0.00265895 [-0.0114198, 0.00410234] | 1012 dialogues | 1012 | Descriptive |
| Persuasion · offer minus warmth log odds | 0.0607541 [-0.456834, 0.636539] | 1012 dialogues | 1012 | Descriptive |
| Persuasion · offer vs norm · nats | -0.000560768 [-0.00399583, 0.00291425] | 1012 dialogues | 1012 | Descriptive |
| Persuasion · offer minus norm log odds | 0.613238 [-0.159831, 1.39566] | 1012 dialogues | 1012 | Descriptive |
| Persuasion · distinct contributors | 756 | 1012 dialogues | 1012 | Support |

**Verdict — description.** All three arms passed the [permutation screen](W16-REPAIR-1-cal.md). A second solver reproduced all 25 point estimates with the same features and folds. Pursuit OPEN. Warrant DESCRIPTIVE ONLY. Exposure covers public replies. Art and ToMpathy cannot infer a speaker’s intention from a lexical marker.

**Limit.** The hand-built vocabulary and politeness screen are proxies. Authors can recur across clusters, unmarked revisions can remain, and these selected discussions cannot establish causation.

**Withholding and release condition.** The sources lack comparable pretreatment measures of anger and resistance. That subgroup comparison remains unavailable. No quotations, identities or individual outcomes are released.

[Released table](W16-REPAIR-1.csv) · [Report generator](../../../tools/r48_reports.py) · [Original record](../../../results/phase_2_4_stage_15/WEEK16/REPAIR-1.json)
