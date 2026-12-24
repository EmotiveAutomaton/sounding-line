# SOCIAL-1 · source checks and comparison under construction

## DESIGN CHECK (2026-12-23)

Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.

Gates, null/alternative/direction: under the null a shared speaker or duplicate vote can create a positive contrast. Under the alternative, mismatched speech rate, silent pauses or timing gaps can mask a real gain. Verify raw joins, four contributing corpora, the calibration, repeat-speaker variation, the distinct-person floor and the independent implementation before accepting an estimate.

Verdict bands per arm, exhaustive: a failed control retains its Holm position with tail one. Inadequate support is inconclusive. An upper bound below zero is adverse. A positive conclusion requires a positive double dissociation and lower bound, clamping in the registered direction and the six-test Holm threshold. Otherwise state what the bound excludes. Neither a single source nor a missing component earns a reading.

## Outcome-blind source audit

The [identity audit](../../../../tools/week17_social_sources.py) reads the metadata and joins before fitting. Its two graph traversals agreed. A connected component can contain many conversations. Counts below describe source structure and do not represent independent responses.

| Source | Sessions | Linked groups | Treatment |
|---|---:|---:|---|
| AMI | 171 | 34 | Use role keys only on matched streams. Keep recurring speakers together. |
| ICSI | 75 | 1 | Hold out the entire corpus for text prediction. Cluster the uptake analysis by meeting and check dependence by leaving out each speaker. |
| IQ2 | 108 | 64 | The two directories contain byte-identical transcripts and vote tables. Use the registered underscore directory once. Exclude hosts and moderators from speaker features. |
| Switchboard | 1,155 | 36 | The largest group contains 1,115 calls. Retain its size and examine influence. |
| Tennis | 81,974 exchanges | 358 players | Keep each player together. Interviewer questions cannot supply player identities. |

The designated IQ2 and Switchboard transcript releases have no numeric turn timestamps. Do not infer pause durations from text or label an untimed slot silent. IQ2 can supply the vote contrast at the debate level with the two opposing sides paired. Switchboard can supply a lexical comparison. Report their timing limitations. Audio and properly timed tokens are needed for the duration and pitch contrasts.

## Preparation and remaining dependencies

[The first implementation](../../../../runners/drive/cards/week17_pause.py) and [a separate rebuild](../../../../runners/drive/cards/week17_pause_replay.py) have passed [constructed tests](../../../../tests/test_week17_pauses.py). A preceding filled pause is one marker before a content word. Reject stacked markers and overlapping intervals. Use a 150 ms minimum for unfilled pauses and a 1.25 duration ratio in either direction. Match without replacement within speaker, fold, context and surprise stratum. Preserve rushed opportunities separately. Learn unigram frequencies, bigram history and unknown-word mass outside the held speaker and partner component. Establish the surprise cut from training only. Keep a single linked corpus out of its own reference model. A holdout cannot replace a missing control or support count.

The registered reduction averages um and uh separately in each arm. Subtract the status slope from the uptake slope. Use fixed support and 2,000 whole-cluster draws shared by the two markers and voice contrasts. Report pitch restriction separately from partner accommodation. A failed rank check withholds its affected contrast.

The source owner delivered the workstation-only timing projection under `DC-20261223-W17-CANDOR-WORDS`. The delivery receipt matched the private handoff. Keep gaps and unmatched tokens, and reject substitutions from another transcription pass. Count every read, review context labels and check the historical roster and release forms on W before admission. Exclude the unkeyed attention question. The [original gate](GPT_PREFLIGHT_REVIEW.md) remains in force.

The four [reader checks](SOCIAL_READERS.md) passed their separate traversals and checkpoint replays. The same-edition word and turn check remained on the workstation. Source parsing alone cannot identify a silent pause or establish a social context. Exact context and pitch joins, disclosure review, the remaining source adapters and the final paired fixture are still required. No production block has been admitted for SOCIAL-1.

## December 24 · Timing boundaries before admission

On constructed turns the two implementations both misclassified a 150 ms pause after 1, 60 and 300 seconds. Subtracting the floating-point endpoints rounded the interval below the threshold. The primary now subtracts decimal timestamps and the verifier independently subtracts rational timestamps. Both retain the inclusive 150 ms threshold. For matching, use the larger duration divided by the smaller one, which preserves the ordering of absolute log distances. Accept ratios through 5/4 in either direction and take the earlier candidate on a tie.

The [regression tests](../../../../tests/test_week17_pauses.py) cover five recording offsets, gaps one microsecond either side of the cutoff, the exact boundary, both directions of the matching limit and a tie without replacement. Source adapters still need acoustic evidence before supplying a silent interval. This correction changes no completed comparison or registered threshold.
