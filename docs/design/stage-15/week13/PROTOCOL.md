# What is worth checking? • Measurement protocol

This is a design and a stimulus specification. The weekend work uses public aggregates and generated participants only. Recruitment, new data collection and participant-facing implementation are outside this release.

## One decision

An editor can send a message, pay to inspect a source, or take a safe fallback. All offer positions and prices are visible. After an inspection the editor sees the purchased observation, then chooses. The analyst records the available menu, evidence already displayed, intervention, assigned position, action, payment and observation cutoff. An abandoned session is censored. A participant who finishes without buying anything contributes a no-purchase decision.

Start with the [invented cases](../../../../results/phase_2_4_stage_15/WEEK13/SOURCE.json) and the [paired menu generator](../../../../runners/drive/cards/week13_heads.py). Remove utilities, maximizers, actual fault, model labels and withheld outcomes from the presentation. Keep only the assigned disclosures. Payoff units are experimental points.

| Stage | Visible information | Randomized change | What distinguishes the alternatives |
|---|---|---|---|
| Opening | Five equally valued options, weights, prices and positions | Exchange locations within a menu | Price and weight can reproduce exact immediate value here. Use this stage for costs and entry. |
| Unequal scores | One disclosed result and the updated lead | Change the lead, keeping the price and physical target fixed | A price-only rule stays with its original target. A sufficiently large lead can make stopping optimal. |
| Reread | One reading with known reliability | Move the independent source among three familiar locations | Informative search follows the source under relocation. A familiarity rule stays put. |
| Release | Two required checks, a preview, and a visible release notice | Independently resolve style, comprehension or an irrelevant fact | A recipient-directed check should stop selectively when comprehension becomes clear. |

For the two-source decision, the first observation is 80% accurate. A repeat costs .02 and copies the previous answer with probability q. Otherwise it is independently 80% accurate. An independent archive costs .03 and is 78% accurate. A correct choice pays .90, an error pays zero, and the fallback pays .75. Use q equal to zero or one with equal probability for the benchmark. Show q only in the informed arm. Include intermediate q values in the separate switch test. In a sham pair change visual appearance while keeping price, accuracy and dependency fixed. The [answer key](../../../exchange/r48/W13-SOURCE.md) stays with the evaluator.

## Assignment and scoring

Use blocks balanced across order, source location and cost within editor. Assign release credibility between editors to limit carryover. Keep the assignment separate from the scoring table. Present new content after release and charge effort for a private correction. Record the first prepared response separately from the final action. In the [generated editor codebook](../../../../results/phase_2_4_stage_15/WEEK13/RELEASE-identify.json) two kinds of editor deliberately share the same visible law. The correct response on their identity is to abstain.

Score the full menu including stopping, the conditional first purchase, subsequent switching and stopping, completed reveals, total effort and payoff regret separately. Give equal weight to people in the primary prediction score. Keep timing at trial level when the release lacks individual click timestamps. Report the representative panel before the disagreement-enriched subset. Report censoring and selective loss by randomized arm. A preliminary power calculation on generated agents does not establish human power.

A later human study would require independent permission, an unexposed panel, frozen hypotheses and a credibility check for release. Existing public outcomes cannot validate that people experienced a private change of motive.
