# W16-ROOM-meetings · Who enters after a proposal or question?

## Scope before estimation

This companion describes observable participation in meetings with at least four people. Keep it separate from [the submitted-choice comparison](../../../exchange/r48/W16-ROOM-1.md). None of these measures identifies a silent listener's beliefs. No individual choice prediction, new lead, or revision to Holm is authorized. The unit is a whole room. The existing CPU dispatcher enforces Gear 2, live resource checks and one numerical thread. No closing time, time ladder or CPU ceiling applies.

The expectation is that questions allow someone outside the last speaking pair to enter. A proposal can also draw in a third person. A secondary question asks whether more balanced early participation accompanies greater satisfaction and smaller ranking errors in the survival task. There is no registered effect threshold for these descriptions.

## Sources and observable events

Use only the public annotations linked to ROOM-bind. Verify every consumed archive against its original binding. Keep aliases internal. Read no speaker demographics. Keep the three corpora separate. Never count two editions of the same ICSI dialogue.

* [AMI](https://groups.inf.ed.ac.uk/ami/download/) uses the manual dialogue-act layer and the speaker roster in meetings.xml. The source lists 171 meetings including nonscenario meetings. Select the scenario subset and require four or more active people mapped by global_name. Take the first timed word layer element in each act's annotated range. Elicitation uses the source ontology labels el.inf, el.sug, el.ass and el.und. The comparator uses inf and sug.
* [ICSI](https://www.sri.com/wp-content/uploads/2021/12/the_icsi_meeting_recorder_dialog_act_mrda_corpus.pdf) uses the core manual dialogue acts, their participant attribute and start time. The first general codes qy, qw, qo, qr and qrr designate questions. Exclude explicit rhetorical markers from this set. Compare acts beginning with statement code s. AMI and ICSI carry CC BY 4.0 notices.
* [GAP](https://www.convokit.cornell.edu/documentation/gap.html), CC BY-NC 4.0, uses the group-qualified speaker and start clock. Require observed participation to match Meeting Size. The focal mark is the Decision annotation Proposal. Compare to utterances without a Decision label. Never interpret Private as the speaker's starting vote. Group_Sat is satisfaction. AGS is the distance from expert ranking, with smaller scores indicating better performance. Keep all qualifying four-person meetings together.

## Calculation

Retain unclassified acts in the stream. Remove acts whose start cannot be established and count them. Sort by onset and never break a simultaneous onset to select an actor. For three consecutive events with unique onsets whose first two speakers differ, count an entry when the next speaker is neither of the first two. Within each room compute entry fractions after each type of second event and their paired difference. Require both types. Report distinct actors, meeting counts, supported windows and missing clocks separately. An entry is the next annotated act and need not answer the question or signal agreement.

Use speaker counts to compute normalized Simpson diversity (one minus the sum of squared shares, divided by one minus the reciprocal of full meeting size). Compute it through the midpoint and three-quarter mark in event order. Include all ties at a boundary and keep silent roster members in the denominator. Report both and their paired change on the same rooms as the entry comparison. In all eligible GAP rooms describe AGS and Group_Sat and their slopes on midpoint diversity. Express slopes per 0.1 diversity unit. Show the mean outcomes even if insufficient spread prevents slopes. Compute a full exact two-sided room-permutation tail for each slope using the absolute covariance, including ties. Six rooms cannot identify a predictive model or a reliable subgroup effect.

Draw 2,000 whole rooms with replacement for each interval with paired measures held together. Use central percentile intervals. For GAP slopes use a centered residual bootstrap at fixed diversity, with one residual per room and paired outcomes sampled together to avoid singular one-room resamples. Report a speaker-overlap sensitivity by resampling whole connected components of rooms sharing a person, keeping all rooms in each sampled component. Omit this sensitivity for a single component or where no actor repeats. The ordinary room interval is conditional on observed participation. Do not treat repeated speakers as independent new people. Release only pooled statistics with at least eleven distinct people. Give no meeting-specific or subgroup measurements. These are behavioral descriptions, without a claim about latent consensus or a comparison between two continuous self-ratings.

## DESIGN CHECK (2026-12-23)

Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.

Gates, null/alternative/direction: under the null, time ties and repeated roles can create false positive entry. Under the alternative, losing unknown acts can bias the entry difference in the negative direction. Test ties, exact role membership, a planted difference, common cutoffs and the direction of ranking error.

Verdict bands per arm, exhaustive: reject a changed source, release no unsupported cell, otherwise provide a descriptive table. An absent predecessor or a failed control cannot be repaired by treating a public proposal as a private response.
