# PLAY contributor reconciliation

## DESIGN CHECK (2026-12-25)

Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.

Gates, null/alternative/direction: treating a person present only once as an informative contributor can mask a small group regardless of the direction of an association. Check actual within-person exposure variation. Compare identity sets and row clocks between implementations.

Verdict bands per arm, exhaustive: refuse any changed input, discrepancy in contributor membership or changed clock fingerprint. Retain unsupported partitions as holds. Record all other decisions locally pending the remaining historical checks.

For the original [PLAY](PLAY.md) pair only, reconstruct the three public diary populations with the original two readers. Use the same response availability masks. Calculate only exposure variation after removing the registered nuisance terms. Use a zero response in the first implementation and omit the response entirely from the second. Compare exact actor sets at the original threshold, support totals and fingerprints against both saved parents. Use original order for earlier released LD and LE memberships. Check the individual carry components, their union, concurrent attenuation and the joint partition separately. Independent enumeration must agree at the eleven-person boundary for every nonempty piece. No estimate is fitted or released by this check.

Run the [fixtures](../../../../tests/test_week17_play_support.py) and [reviewed worker](../../../../tools/week17_play_support.py) on W in one Gear 2 CPU slot with one numerical thread. Allow 4 GiB and 240 CPU seconds as planning estimates. No deadlines, CPU limits, GPU, private archive or external service. Retain attempt and usage records. A failed check requires diagnosis and fresh admission. Keep only flags and source names in the checkpoint. Earlier source comparisons outside the addendum and the link to NONFUNG remain separate checks.
