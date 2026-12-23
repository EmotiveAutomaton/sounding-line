# W16-R3-SPEECH-chunk-overwriting · Does shared phrasing preserve details while competing words displace them?

Use Hippocorpus V3 (hcV3-stories in the January 2022 ZIP). Require exactly one recalled and one retold account linked by recAgnPairId and the same worker. Use the local [CoAuthor](https://coauthor.stanford.edu/) research logs and their bound release metadata. Replay change operations in UTF-16. A revision burst contains human changes at gaps of at most ten seconds, ends at an automated change or clock reversal, includes a deletion, and touches at least two preexisting clauses. Track old positions despite intermediate insertions. Analyze the original passage against the end of this burst. Omit neither failed fits nor unfavorable directions. Do not release any passages, identifiers or links.

Split on punctuation and line endings. Keep clauses with at least four alphabetic words. Measure the fraction of distinct source words participating in exact adjacent word pairs shared with the preceding clause, separately from other words shared with that clause. Repeat at lag three as a distance comparison. Measure retention of words and adjacent pairs unique to the target clause in its original document. A copied shared pair cannot by itself count as retention. Require both kinds of unique material. Include all eligible clauses in a qualifying burst, including unchanged clauses, and require two eligible clauses for within-document estimation.

Predict higher retention with preceding phrase coverage and lower retention with unpaired overlap. Adjust both terms for lag-three coverage, log lengths of current and preceding clauses, normalized position and unique word fraction. Remove document or burst means. Estimate joint slopes per ten percentage points of coverage and their differences. Refit on 2,000 resamples of writers using sufficient statistics. Require variation from at least eleven writers in each reported exposure. This is a lexical diagnostic of two possible mechanisms. It cannot identify a memory mechanism from writing logs.

The first attempt stopped before revision replay. The archive has 1,447 files and the released task list has 1,445 sessions from 61 writers. Verify every original file digest and match every released entry and event count. Follow the [prior replay](../../../../runners/stage9/coauthor.py) by excluding the two logs absent from the task list. Do not infer their authors.

The second attempt refused a non-text insertion. Use the previously verified [timing roster](../../../../runners/drive/cards/week10_brs1.py) for this clock-based analysis. It binds 1,399 reconstructed sessions with usable timing across the same 61 writers. One of the other registered logs failed reconstruction and 45 other reconstructed logs were absent from the timing list. Keep the source digests and writer, original count and text checks. Never convert an embedded object to a word.

Apply the [operating order and checks](RESERVE.md).

## DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: a broken join under the null can cause a false positive.
Reversed key order under the alternative risks a false negative.
The failure direction for a lower bound that is too high is false retention.
Check source pins, timing, labels and invented positive cases.
Verdict bands per arm, exhaustive: reject bad keys, withhold thin or
undocumented contrasts, otherwise report descriptions with no decision.
