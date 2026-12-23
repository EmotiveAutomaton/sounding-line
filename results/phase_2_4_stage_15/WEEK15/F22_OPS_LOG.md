# Follow-up operations · F22

3 local CPU blocks. Gear 2 allows five simultaneous workers under shared admission. One numerical thread per worker. No time window, stop ladder or CPU ceiling. No allowance change, paid compute, Spark assignment or GPU use.

Times are Pacific. Waiting is plan to claim in seconds, including source checks and time waiting for a slot. Summed waits give an upper bound on potential idle worker time. Actual CPU includes all descendants and checkpoint verification in the measured job.

| Attempt | Claimed | End | Wait (s) | Forecast CPU (s) | Actual CPU (s) | State |
|---|---|---|---:|---:|---:|---|
| F22-ARROW-long16 | Dec 22 06:52:59 | Dec 22 07:08:19 | 7.027 | 1440 | 893.172 | complete |
| F22-ARROW-wide16 | Dec 22 06:52:57 | Dec 22 07:09:15 | 4.960 | 1440 | 950.203 | complete |
| F22-PREEMPT-marker | Dec 22 06:52:56 | Dec 22 06:53:37 | 3.950 | 60 | 35.234 | complete |
| F22-ARROW-base | Dec 22 06:52:55 | Dec 22 06:53:51 | 2.925 | 90 | 46.766 | complete |
| F22-ARROW-long4 | Dec 22 06:52:58 | Dec 22 06:57:07 | 6.009 | 360 | 234.016 | complete |
| F22-ARROW-wide4 | Dec 22 06:53:41 | Dec 22 06:57:53 | 48.494 | 360 | 239.703 | complete |
| F22-OVERLAY-precision | Dec 22 06:55:45 | Dec 22 07:03:43 | 0.599 | 420 | 467.484 | complete |
| F22-PREEMPT-noise | Dec 22 07:12:08 | Dec 22 07:12:28 | 2.371 | 60 | 14.797 | complete |

Measured terminal jobs used 2881.375 CPU-seconds. Recorded admission and supervision through this snapshot used another 24.031 CPU-seconds. The local accounting ledger separately retains filing and test costs.

Total pre-claim time across workers was 0.0212 worker-hours. The last waiting job started at Dec 22 07:12:08 Pacific.

Each completed attempt passed the pinned review and source check, the one-thread check, full checkpoint inventory and aggregate replay. The original Week 15 reports, closures, outage accounting and disputed comparison remain in place.
