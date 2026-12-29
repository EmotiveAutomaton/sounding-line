# Week 19 execution and verification

The last numerical worker finished on 29 December 2026 at 07:10:54.926942 UTC (28 December at 23:10:54.926942 Pacific). The controllers finished reconciling at 07:10:56 UTC. Independent local report verification finished at 07:13:02 UTC. All 40 entries received a local disposition. A control failure or an unresolved source requirement counts as a disposition. It supplies no estimate of a human effect.

## Scope and accounting

Both hosts used Gear 2 with one numerical thread per worker. No GPU or paid job ran. The registration imposed no closing time, stop ladder or CPU ceiling. The table counts measured worker time, including unsuccessful attempts. It excludes controller and review time.

| Host | Terminal record | Worker CPU seconds |
|---|---|---:|
| Workstation | 75 completed attempts and five retained failures | 13,647.890625 |
| Spark B | Three original and two extended synthetic controls | 349.116764 |

The first two inventory attempts failed the supervisor’s process identity check. Five replacements verified the launcher, parent and child identities and covered all 27 sources in disjoint batches. The corrected schema and voice inventory checks preserved the diary disclosure hold. The time-use coverage check and call-directory reader were repaired. The static outcome retained its measurement hold. No failed control was rerun as a technical repair.

## Public verification

The [return](../../../docs/exchange/WEEK19_RETURN.md) separates protected comparisons, descriptions, controls and unavailable measurements. The [verification index](PARITY.json) covers the first 24 reports and 17 supporting records. The [closing receipt](QUEUE_CLOSE.json) adds the inventory report and the verification index itself. The numerical closure and parity flags describe the local check before publication.

From the repository root, run `python tools/r48_reports.py --check` to compare each report and table with the hashes in these two records. Run `python tools/record_views.py check` to check the scorecard and its links to the reviewed register. Neither command scores participants.

The [registration](../../../docs/design/stage-15/week19/REGISTRATION.json) binds the original commission by SHA-256. Its source text, the sealed archives and raw worker records remain local. The [summary forms](../../../docs/design/stage-15/week19/FORMS.json) apply to the whole source population. The four reports involving sealed sources contain controls and reasons for withholding human estimates.

The release includes the Week 19 modules and the shared archive path and disclosure functions they import. The public excerpts retain those functions under their original import paths. The full earlier study modules remain in the workstation archive. Launching a worker requires the original, hash-matched commission and approved local inputs.
