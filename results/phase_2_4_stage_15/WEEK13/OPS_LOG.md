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
