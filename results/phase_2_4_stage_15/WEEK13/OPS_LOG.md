# Week 13 operations

## December 19 UTC · LOOK-resolution

At 00:31:34 the initial attempt stopped on a failed convergence check while fitting the sixth arm of audit set 16. The Windows job exited with code 1 after 536.21875 CPU-seconds. Its block closed as failed at 00:31:35. The attempt produced no estimate for release. Its charge and files remain intact.

The last complete group of six brought the progress counter to 410. Five more draws had already been saved. All 415 files matched their original seeds, review and digests. The retry preserved 120 pilot sets, 200 calibration sets and 95 audit sets. It started at the first missing draw, without resampling any saved draw or carrying over a partial fit.

The engineering repair keeps the original optimizer for successful fits. When a finite fit fails, the [operator](../../../runners/drive/cards/week13_resolution.py) uses the analytic curvature of the same penalized likelihood and requires a maximum absolute gradient of at most 0.00000001 in the original scaled coordinates. The known-answer check used masked alternatives and unequal observation weights. The independent score check passed and both numerical paths agreed within 0.00001. A changed input pin was refused. The data, loss, penalty, folds, draws and [decision rules](../../../docs/design/stage-15/week13/RESOLUTION.md) stayed fixed.

The new review was admitted at 00:38:50 under the one-worker limit with the same 72,000 CPU-second reservation limit. The 435 seconds between block closure and admission were spent diagnosing and qualifying the repair. No other reviewed unit was waiting. The original failure and the retry count as one roster entry. The [return](../../../docs/exchange/WEEK13_RETURN.md) tracks each attempt separately.

These SHA-256 digests identify the two reviews and the original evidence verified before filing.

| Record | SHA-256 |
|---|---|
| Initial review | `d7266834a49ed31c4a10d322c4f2b81b919e6c681c2fcd55d3c80ebc3ec72e63` |
| Failed attempt | `a52114a352fcf549d7bc201606d9e22e0652c0f27f7da7ded5c8d414c2105db1` |
| Cost | `753129d9f674d5266b2463ceab13faa65b91af1d7ef04d3d285b9fd6668563aa` |
| Closed block | `e456cbf849a93307bdbeb606a9e7f9d9167451c3b1989ecc7216d20a5f226484` |
| 415 checkpoint names and digests | `b07122d700df9bf21af47bd9e180cd26dffb17661fca3b886b83305bbee9585c` |
| Repair review | `26bda127f2512a12b9c6b09831800f328d1988ef0918d635eb0ade1cb90a8c86` |

## December 19 UTC · completed recovery and independent recount

The repair finished at 01:02:36. Its Windows job used 1,408.078125 CPU-seconds, bringing the two attempts to 1,944.296875. One failed numerical fit required the fallback. Its maximum scaled gradient was below 0.000000000006. The control and decision thresholds were unchanged.

The recount reconciled all 1,520 distinct sets against the two reviews. It checked the 415 recovered files byte for byte, excluded 120 pilots and 200 calibration sets, and reconstructed the counts from six groups of 200. The separate calculation used sorted null gains, paired interval endpoints and beta quantiles for exact binomial bounds. All means, counts, intervals and decisions matched. No reversal required a repeat. The SHA-256 of the ordered file inventory is `200560b64db71a57c214098c62790f473599512b2b8f6255dd62cf0411539c75`.

The [report](../../../docs/exchange/r48/W13-LOOK-resolution.md) retains the failed recovery requirement. The [next comparison](../../../docs/design/stage-15/week13/LOOK_BRACKET.md) is a separate diagnostic. It entered the one-worker queue at 01:08:21 and started at 01:08:22 after source checks, constructed trials and review. No ready comparison waited during the build. No change to the ceiling or the prior closing duty.

## December 19 UTC · resolution and transfer checks

The [bracket](../../../docs/exchange/r48/W13-LOOK-bracket.md) finished at 01:36:44. Its block ended one second later. The independent recount verified all 1,540 file digests and distinct draw keys, excluded 140 pilots and reconstructed every count, exact binomial interval and recovery decision in 1,400 audits. No fit required the fallback. No reversal required a repeat. The ordered inventory has SHA-256 `54c55cd610ec1815c6132bb9485a49ca03802db6fcccc8f7c934f57360cc330c`. The original margin and reading stand.

The [remaining diagnostics](../../../docs/design/stage-15/week13/RANK5.md) ran in the same single workstation slot. The table gives UTC start and end times, charged CPU seconds from the Windows jobs, and each immutable review. All five jobs exited successfully.

| Unit | Start | End | CPU seconds | Review SHA-256 |
|---|---|---|---:|---|
| LOOK-bracket | 01:08:22 | 01:36:44 | 1680.609375 | `e08e559c2c50cdeb1ea6f59d530ac03834bf2fe25f7ec8fe30692ac48b57bb1d` |
| SOURCE-stress | 01:46:14 | 01:46:16 | 0.765625 | `e7356331a017ffdb7a4e95364f9c7d8ca04c52289a5b3a98711bec33ce5bf924` |
| LEARN-shifts | 01:46:19 | 01:46:21 | 0.875 | `1ad7c23d91852d2e64945ebc6b63a004ceec7d619a7ab2464f519e06e4301d28` |
| LOOK-transfer | 01:48:09 | 01:50:03 | 112.078125 | `0f09638b24626497d25c0449c607dfdbfb2e25158b4f47f3f28608960dc16c1f` |
| CHECK-transfer | 01:53:25 | 01:53:44 | 18.671875 | `8cb5f95b1f4a20a82847c85678f57b490880d5124fcddf8efc2a6c593e0c8dd1` |

An independent enumeration with rational probabilities checked each of the 24 source cells, including the exact tie and fully copied reread. The timing audit used both original thresholds unchanged. Its false-call counts, exact intervals, ordering and hold decisions were checked on both layouts. No causal or human claim follows from either simulation.

The transfer check held out the person fold, problem fold and price layout together. The random-price control failed. The [verification](../../../docs/exchange/r48/W13-CHECK-transfer.md) reconstructed the paid sequence separately from logged attempts and checked all 225 saved fits and 600 exchanges. Losses and gains agreed to within 0.00000001 nats. All 200 random-price exchanges passed, even the smallest gain exceeded .005. The test is void. No control, predictor or cutoff was changed. The ordered private fit inventory has SHA-256 `dcd2c3260705259662dbd3fca1b1aab24d4d8b918d8223a9e92c9520827e5e6f`.

The ready list emptied at the final admission at 01:53:25 UTC. The last block closed at 01:53:45. The gaps between these blocks went to construction, fixture checks and review. No qualified successor remained waiting. The four failed attempts and 37 successful jobs total 4,663.234375 CPU-seconds, including 59.921875 for CHECK jobs. Nothing remains reserved. The prior closing table is due at 04:00 UTC. The Sunday clock and ceilings are unchanged.

## December 19 · Timing follow-ups

The [Week 11 table](../../../docs/exchange/WEEK11_CLOSING_TABLE.md) cleared at 04:04 UTC. At the curator's subsequent request Gear 1 resumed on the workstation at 08:00 UTC. Both new blocks used one below-normal CPU job at a time on processors 16 and 17.

| Unit | Parent | Question | CPU-seconds |
|---|---|---|---:|
| LEARN-tail | LEARN-shifts, LEARN-lengths | Does discarding ambiguous days prevent false detections? | 0.937500 |
| LEARN-clock | LEARN-shifts | What happens under wider timing error and correlated noise? | 1.046875 |
| LEARN-pair | LEARN-tail, LEARN-clock | Can a simultaneous comparison preserve the response? | 0.937500 |

The first two operators shared a contrast check against a separate fit on retained days. The third checked the exact response to shared, weakened and delayed jumps. All three used generated cases only. The ready list emptied on the final admission at 08:06:18 UTC. Total use is 4,666.15625 CPU-seconds over 44 attempts. No change to the allowance, checks reserve, prior results or Sunday cutoff.
