# Week 17 R3 · Input and fold checks

## DESIGN CHECK (2026-12-27)

Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.

Gates, null/alternative/direction: using a failed attempt, losing a site or sharing a held rater across folds can bias either world. Shared raters can inflate apparent transfer. A missing film or a zero-filled appraisal can hide real transfer.

Verdict bands per arm, exhaustive: refuse duplicate winners, missing historical charges, changed receipts or incomplete checkpoints. Wait for the complete published R2 tier. After that check the sources, clocks, calibration and disclosure conditions separately before admission. These checks grant no scoring permission.

## Coverage before dispatch

Run `python -m tools.week17_r3_inputs` on W. The input check verifies the eight designated replay parents, the two other Stage 4 companion receipts, six film inputs, nine historical film crossings and five community inputs. It checks the repaired DERIVE-2 parent and the failed attempt's cost. It matches parent publications and hashes checkpoints without fitting or ranking an outcome. The 30 inputs are a technical inventory. They add no study rows.

The [earlier film split](CROSSFILM.md) covered a subset of items and used rater panels. R3 needs all 50 items. The new index can address each of the 1,086,008 ways to leave five of 44 raters out for any of 14 films without allocating the full grid. These are possible assignments. Assignment alone does not establish that every item was observed. Keep both held strips out of training, require whole-viewer separation and verify timing against the [film inventory](FILM.md) before any physiology transfer. Never pair the two releases by participant identifier.

The community iterator leaves each of five [site editions](LANGUAGE.md) out exactly once. Namespaces stay local to each site. Keep held-site data outside training and retain writer deletion when constructing the room norms. Preserve all earlier source and control exclusions on the independent replays.

## Handoff

Use `python -m unittest discover -s tests -p test_week17_r3_inputs.py` to check small exhaustive deletions, boundary ranks, both held strips, five distinct sites and a failed original with a unique repair. Rerun the input check after the R2 publication. The joint R2 receipt must cover all three blocks. Rebuild the independent solvers under fresh review before opening their respective inputs. The input check does not dispatch, change the earlier return or touch worker reservations.
