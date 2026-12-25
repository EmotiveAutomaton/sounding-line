# SOCIAL-1 · Assignment of whole calls to folds

## DESIGN CHECK (2026-12-24)

Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.

Gates, null/alternative/direction: under the null, treating conversations with shared speakers as independent can increase precision falsely. Under the alternative an accidental link can lower the number of usable groups. Check recurrence before filtering on any exposure or rating.

Verdict bands per arm, exhaustive: reject conflicting components, incomplete pairs or changes in custody. A component with no recurring speaker cannot provide within-speaker variation in a single rating per conversation. If the upper bound fails, hold that route. If it passes, check variation and disclosure separately. No reading.

## Role in the pair

The earlier [reader check](SOCIAL_READERS.md) established paired channels and matching clocks within each row group. The new assignment spans all groups before any selection. In the first implementation use the [existing speaker graph](../../../../tools/week17_social_sources.py) with tagged conversation and person nodes. Independently traverse calls sharing either participant in reverse input order and rebuild the five-fold packing. The complete graph, all assignments and the eleven-component necessary condition must agree. Two appearances in the same call are not a repeat. A long chain of repeat appearances counts as one independent component.

Use the result only for the call-level eligibility of [SOCIAL-1](SOCIAL_1.md). An impression assigned once per call must not be copied to individual words to create variation. Retain the original four-source, acoustic, partner, independent estimation, full-cluster resampling and historical disclosure requirements. Do not infer eligibility from passing a software test.

## Access and record

Home workstation only. The sole Class S data input is the sides projection authenticated by the prior clock receipt. Read only the side, call, speaker, channel and channel position fields. No surveys, ticks, lexical items, responses, acoustic features or other archives. The fine, coarse and pooled release forms are all empty. The private checkpoint retains just the necessary-condition flag and byte charge with review metadata. Never write a graph, label list, identifier or row. Reserve bytes before every access including metadata. Two passes together must fit the installed read allowance. Send no data to Spark.

Run the [synthetic cases](../../../../tests/test_week17_side_graph.py), lint and `python -m tools.week17_side_graph --verify`. Use `--after` with its unchanged hash under one local Gear 2 lease and a single numerical thread. Plan two GiB and 45 CPU seconds. No GPU, deadline or CPU cap. Record the admitted job, verified replay, measured charge, receipts and any failed attempt. The private eligibility check is part of the existing pair.
