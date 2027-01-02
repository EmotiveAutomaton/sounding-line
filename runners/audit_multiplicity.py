"""Multiple-comparison audit — every p-value this project has ever quoted, corrected at last.

DESIGN CHECK (2026-10-14)
Lessons read: LESSONS sections 3-5; CONTROLS, for this completed-cell ledger addition.
Gates, null/alternative/direction: Under the NULL, calibrated null p-values have
no systematic small tail; BH/BY reduce false discoveries across the named family.
Under the ALTERNATIVE, sufficiently small adjusted p-values may retain a signal.
Correction cannot establish an effect's sign, independence or construct validity;
it guards overclaiming from multiplicity, never rescues an invalid original test.
Verdict bands per arm, exhaustive: adjusted BY p < .05 survives BY; otherwise
adjusted BH p < .05 survives BH only; otherwise raw p < .05 loses to correction;
otherwise it was never significant. Equality .05 belongs to the nonsignificant
side. Diagnostic entries are recorded but excluded from decision families.
The campaign-specific eleven-contrast Holm rule is separate and unchanged.

── WHY ───────────────────────────────────────────────────────────────────────────────────────

`FINDINGS.md`, known weakness 1: **this project has never corrected for multiple comparisons.**
Roughly twenty-five tests have been run and reported at p < 0.05 as though each were the only one.
At that rate at least one false positive is expected from chance alone, and we have no idea which
of our numbers it is.

This does the correction retrospectively. It is deliberately unflattering and it should be.

── HOW THE LIST WAS BUILT ────────────────────────────────────────────────────────────────────

**Hand-collected from the verdict files, with the source named for every row**, rather than scraped.
Scraping JSON for anything called "p" would silently mix primary tests with diagnostics and controls,
and the whole point is to be able to argue about what belongs in the family.

**Family definition matters more than the arithmetic here**, so it is explicit and contestable:

    PRIMARY     a test whose result was used to support or reject a claim about the instrument.
    CONTROL     a test run to invalidate one of our own measures.
    DIAGNOSTIC  descriptive, never used to support a claim. Excluded from both families.

── WHICH FAMILY GETS CORRECTED — AN ARGUMENT WE HAD, SETTLED BY REPORTING BOTH ───────────────

I originally corrected only the primary family, on the grounds that correcting controls "makes it
harder to kill a measure, which is backwards." **The curator pushed back and he is substantially
right:** killing a good measure is a real error with a real cost, and weakness 3b is a demonstrated
instance of exactly that happening here.

Where I still disagree, and it is narrow: **multiplicity correction is the wrong instrument for that
failure.** The control over-firing we actually found was C2's length correlation at rho = −0.274,
p = 0.0102, and the error was interpretive — treating any length correlation as fatal without
checking the *direction* of the relationship. No FDR adjustment would have caught it.

The residual disagreement is a judgement about relative costs, not a fact:

    correcting controls   fewer good measures killed for nothing  (fewer Type I on the control)
    NOT correcting them   fewer confounded measures survive       (fewer Type II on the control)

I think the second matters more, because a confounded measure that survives becomes a claim. That is
a position, not arithmetic, so **both families are now reported under both corrections** and the
reader can hold whichever bar they prefer. It costs nothing and removes my judgement from the result.

Both Benjamini-Hochberg and Benjamini-Yekutieli are reported. **BY is the honest one here** -- our
tests reuse the same corpora and the same measures, so they are dependent in unknown directions, and
BH is only valid under independence or positive dependence.
"""

from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

RESULTS = REPO / "results" / "audit"

# (name, p, family, source)  -- family: primary | control | diagnostic
TESTS = [
    ('Week 6 LT1 source-majority primary', 0.11328125, 'primary', 'results/phase_2_4_stage_15/WEEK5/LT1_FROZEN_LATTICE_20261122.json'),
    ('Week 6 LT1 individual-row descriptive tail', 0.017578125, 'diagnostic', 'results/phase_2_4_stage_15/WEEK5/LT1_FROZEN_LATTICE_20261122.json'),
    ('Week 6 LT1 source-claim descriptive tail', 0.0286865234375, 'diagnostic', 'results/phase_2_4_stage_15/WEEK5/LT1_FROZEN_LATTICE_20261122.json'),
    ('Week 6 LT1 secondary whole-person diary reference', 1 / 2001, 'diagnostic', 'results/phase_2_4_stage_15/WEEK5/LT1_FROZEN_LATTICE_20261122.json'),
    # Complete registered descriptive prompt-excluded probe; no unsupported donor probabilities.
    ('D33.m prompt-excluded primary own Wald diagnostic', 6.277688360798217e-07, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_D33_PROMPT_EXCLUDED_FULL_20261105.json'),
    ('D33.m prompt-excluded original_own_sensitivity own Wald diagnostic', 1.3726900611756714e-09, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_D33_PROMPT_EXCLUDED_FULL_20261105.json'),
    ('D33.m prompt-excluded outcome descriptive reference', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_D33_PROMPT_EXCLUDED_FULL_20261105.json'),
    ('D33.m prompt-excluded own_surprise descriptive reference', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_D33_PROMPT_EXCLUDED_FULL_20261105.json'),

    # Complete first-generation interaction probe; empirical sensitivity untested.
    ('S6.m interaction adjusted_own Wald diagnostic', 0.00021489170425375743, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6M_HUMAN_20261104.json'),
    ('S6.m interaction interaction Wald diagnostic', 0.17422640676753606, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6M_HUMAN_20261104.json'),
    ('S6.m interaction original_own Wald diagnostic', 6.039524819785787e-05, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6M_HUMAN_20261104.json'),
    ('S6.m interaction paired_difference Wald diagnostic', 0.6211743061288, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6M_HUMAN_20261104.json'),
    ('S6.m interaction outcome descriptive reference', 0.06467661691542288, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6M_HUMAN_20261104.json'),
    ('S6.m interaction own_surprise descriptive reference', 0.05970149253731343, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6M_HUMAN_20261104.json'),

    # Complete first-generation specification curve on the original sample.
    ('S6.s specification entropy_only adjusted_own Wald diagnostic', 6.246985012390081e-05, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6S_HUMAN_20261104.json'),
    ('S6.s specification entropy_only original_own Wald diagnostic', 6.039524819785787e-05, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6S_HUMAN_20261104.json'),
    ('S6.s specification entropy_only paired_difference Wald diagnostic', 0.9031742317833369, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6S_HUMAN_20261104.json'),
    ('S6.s specification entropy_only outcome descriptive reference', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6S_HUMAN_20261104.json'),
    ('S6.s specification entropy_only own_surprise descriptive reference', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6S_HUMAN_20261104.json'),
    ('S6.s specification margin_only adjusted_own Wald diagnostic', 2.451978329313689e-05, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6S_HUMAN_20261104.json'),
    ('S6.s specification margin_only original_own Wald diagnostic', 6.039524819785787e-05, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6S_HUMAN_20261104.json'),
    ('S6.s specification margin_only paired_difference Wald diagnostic', 0.01594742326402309, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6S_HUMAN_20261104.json'),
    ('S6.s specification margin_only outcome descriptive reference', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6S_HUMAN_20261104.json'),
    ('S6.s specification margin_only own_surprise descriptive reference', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6S_HUMAN_20261104.json'),

    # Complete first-generation fixed-effects follow-up on the original sample.
    ('S6.p fixed-effects adjusted_own Wald diagnostic', 5.9032879983616384e-05, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6P_HUMAN_20261104.json'),
    ('S6.p fixed-effects entropy Wald diagnostic', 0.018039861568010008, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6P_HUMAN_20261104.json'),
    ('S6.p fixed-effects negative_margin Wald diagnostic', 0.6655877223992028, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6P_HUMAN_20261104.json'),
    ('S6.p fixed-effects original_own Wald diagnostic', 6.039524819785787e-05, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6P_HUMAN_20261104.json'),
    ('S6.p fixed-effects paired_difference Wald diagnostic', 0.5923163152305959, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6P_HUMAN_20261104.json'),
    ('S6.p fixed-effects outcome descriptive reference', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6P_HUMAN_20261104.json'),
    ('S6.p fixed-effects own_surprise descriptive reference', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6P_HUMAN_20261104.json'),

    # Complete D7 primary; acceptance references flagged as biased.
    ('D7.h1 complete human acceptance/elapsed positive-tail reference', 0.9402985074626866, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_D7_H1_HUMAN_20261104.json'),
    ('D7.h1 complete human acceptance/none positive-tail reference', 0.9353233830845771, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_D7_H1_HUMAN_20261104.json'),
    ('D7.h1 complete human acceptance/ordinal positive-tail reference', 0.9402985074626866, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_D7_H1_HUMAN_20261104.json'),
    ('D7.h1 complete human duration/elapsed positive-tail reference', 0.736318407960199, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_D7_H1_HUMAN_20261104.json'),
    ('D7.h1 complete human duration/none positive-tail reference', 0.8258706467661692, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_D7_H1_HUMAN_20261104.json'),
    ('D7.h1 complete human duration/ordinal positive-tail reference', 0.7064676616915423, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_D7_H1_HUMAN_20261104.json'),

    # Complete S6 sample primary; revision extension remains untested.
    ('S6 adjusted personal-history primary Wald', 6.039524819785787e-05, 'primary', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6_PRIMARY_20261104.json'),
    ('S6 primary entropy Wald diagnostic', 0.018066736364000753, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6_PRIMARY_20261104.json'),
    ('S6 primary negative_margin Wald diagnostic', 0.6656408783427302, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6_PRIMARY_20261104.json'),
    ('S6 primary original_own Wald diagnostic', 1.0513448023757993e-05, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6_PRIMARY_20261104.json'),
    ('S6 primary paired_difference Wald diagnostic', 3.27010104521091e-05, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6_PRIMARY_20261104.json'),
    ('S6 primary outcome descriptive reference', 0.004975124378109453, 'control', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6_PRIMARY_20261104.json'),
    ('S6 primary own_surprise descriptive reference', 0.004975124378109453, 'control', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S6_PRIMARY_20261104.json'),

    ('PP1 argumentative duration-profile reference', 0.000999000999000999, 'control', 'results/phase_2_4_stage_15/DRIVE/WEEK4_PP1_FULL_20261103.json'),
    ('PP1 creative duration-profile reference', 0.000999000999000999, 'control', 'results/phase_2_4_stage_15/DRIVE/WEEK4_PP1_FULL_20261103.json'),
    ('Week4 S1 3-word skeleton-template sample primary texture', 0.582089552238806, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S1_GRAM_3_RESULT_20261102.json'),
    ('Week4 S1 3-word skeleton-template sample creative texture', 0.7014925373134329, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S1_GRAM_3_RESULT_20261102.json'),
    ('Week4 S1 300-word dictionary sample primary texture', 0.12935323383084577, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S1_DICTIONARY_300_RESULT_20261102.json'),
    ('Week4 S1 300-word dictionary sample creative texture', 0.06965174129353234, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S1_DICTIONARY_300_RESULT_20261102.json'),
    ('Week4 S1 100-word dictionary sample primary texture', 0.7810945273631841, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S1_DICTIONARY_100_RESULT_20261102.json'),
    ('Week4 S1 100-word dictionary sample creative texture', 0.9353233830845771, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S1_DICTIONARY_100_RESULT_20261102.json'),
    ('Week4 S1 12-word sample primary texture', 0.8606965174129353, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S1_WINDOW_12_RESULT_20261102.json'),
    ('Week4 S1 5-word sample primary texture', 0.06965174129353234, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S1_WINDOW_5_RESULT_20261102.json'),
    ('Week4 S1 own-template flow contrast', 0.6019900497512438, 'primary', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S1_RECURRENCE_FULL_20261102.json'),
    ('Week4 S1 creative contrast', 0.6517412935323383, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_S1_RECURRENCE_FULL_20261102.json'),
    # Complete fixed-grid Week 4 descriptive sensitivity; parent already recorded.
    ('D33.s screen_only donor Wald diagnostic', 6.483646675301608e-08, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_D33_SPEC_FULL_20261102.json'),
    ('D33.s screen_only own Wald diagnostic', 1.0791979726555929e-08, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_D33_SPEC_FULL_20261102.json'),
    ('D33.s screen_only own_minus_donor Wald diagnostic', 0.0008888239134319922, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_D33_SPEC_FULL_20261102.json'),
    ('D33.s screen_only outcome descriptive reference', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_D33_SPEC_FULL_20261102.json'),
    ('D33.s screen_only own_surprise descriptive reference', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_D33_SPEC_FULL_20261102.json'),
    ('D33.s cache_only donor Wald diagnostic', 3.89881304625929e-08, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_D33_SPEC_FULL_20261102.json'),
    ('D33.s cache_only own Wald diagnostic', 5.401271660941624e-10, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_D33_SPEC_FULL_20261102.json'),
    ('D33.s cache_only own_minus_donor Wald diagnostic', 0.0006852294600012651, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_D33_SPEC_FULL_20261102.json'),
    ('D33.s cache_only outcome descriptive reference', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_D33_SPEC_FULL_20261102.json'),
    ('D33.s cache_only own_surprise descriptive reference', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_D33_SPEC_FULL_20261102.json'),
    ('D33.s neither donor Wald diagnostic', 3.255714966203818e-08, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_D33_SPEC_FULL_20261102.json'),
    ('D33.s neither own Wald diagnostic', 9.711080945753659e-09, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_D33_SPEC_FULL_20261102.json'),
    ('D33.s neither own_minus_donor Wald diagnostic', 0.0006757312639287814, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_D33_SPEC_FULL_20261102.json'),
    ('D33.s neither outcome descriptive reference', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_D33_SPEC_FULL_20261102.json'),
    ('D33.s neither own_surprise descriptive reference', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WEEK4_D33_SPEC_FULL_20261102.json'),

    # Raw boundary fallback only: zero SE makes this invalid for inference.
    ('S15-V4C-MC199 primary INVALID zero-variance Wald diagnostic', 0.0, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V4C_MC199_COMPLETE_20261101.json'),
    ('D37 constructed calibration world 00', 0.39303482587064675, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 01', 0.6567164179104478, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 02', 0.8557213930348259, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 03', 0.5124378109452736, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 04', 0.9850746268656716, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 05', 0.4228855721393035, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 06', 0.5920398009950248, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 07', 0.4129353233830846, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 08', 0.5671641791044776, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 09', 0.4427860696517413, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 10', 0.9751243781094527, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 11', 1.0, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 12', 1.0, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 13', 1.0, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 14', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 15', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 16', 1.0, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 17', 1.0, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 18', 1.0, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 19', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 20', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 21', 0.009950248756218905, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 22', 0.029850746268656716, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 23', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 24', 0.009950248756218905, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 25', 0.01990049751243781, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 26', 0.11940298507462686, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 27', 0.1044776119402985, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 28', 0.029850746268656716, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('D37 constructed calibration world 29', 0.31343283582089554, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D37_CALIBRATION_20261029.json'),
    ('DR1 Week3 directed rank primary', 0.15257707539162274, 'primary', 'results/phase_2_4_stage_15/DRIVE/DR1_RANK_SUPPLEMENT_20261029.json'),
    ('DR1 Week3 directed rank mid-p', 0.15220024253506412, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/DR1_RANK_SUPPLEMENT_20261029.json'),
    ('DR1 Week3 date rank', 0.978728642634127, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/DR1_RANK_SUPPLEMENT_20261029.json'),
    ('DR1 Week3 date rank mid-p', 0.9786453870857271, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/DR1_RANK_SUPPLEMENT_20261029.json'),
    ('D33 calibration-supported own primary', 7.611128235433416e-10, 'primary', 'results/phase_2_4_stage_15/DRIVE/D33_CALIBRATION_SUPPORTED_FULL_20261029.json'),
    ('D33 calibration-supported donor diagnostic', 5.267972982524512e-08, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D33_CALIBRATION_SUPPORTED_FULL_20261029.json'),
    ('D33 calibration-supported own-minus-donor diagnostic', 0.0007900826507340821, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D33_CALIBRATION_SUPPORTED_FULL_20261029.json'),
    ('D33 calibration-supported own-surprise reference', 0.004975124378109453, 'control', 'results/phase_2_4_stage_15/DRIVE/D33_CALIBRATION_SUPPORTED_FULL_20261029.json'),
    ('D33 calibration-supported outcome reference', 0.004975124378109453, 'control', 'results/phase_2_4_stage_15/DRIVE/D33_CALIBRATION_SUPPORTED_FULL_20261029.json'),
    ('DR1 corrected independent-context diagnostic', 0.000999000999000999, 'control', 'results/phase_2_4_stage_15/DRIVE/DR1_CONTEXT_HUMAN_20261029.json'),
    ('TR4.h1 conditional temporal-order primary', 0.24378109452736318, 'primary', 'results/phase_2_4_stage_15/DRIVE/TR4_H1_HUMAN_20261029.json'),
    ('TR4 biased outcome-order reference', 0.7164179104477612, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/TR4_MAIN_20261027.json'),
    ('TR4 volatility label reference unsupported interval', 0.9430569430569431, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/TR4_MAIN_20261027.json'),
    ('PP3.s ridge_0.1 bank0 full process', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PP3_S_MAIN_20261026.json'),
    ('PP3.s ridge_0.1 bank0 process plus content', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PP3_S_MAIN_20261026.json'),
    ('PP3.s ridge_0.1 bank1 full process', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PP3_S_MAIN_20261026.json'),
    ('PP3.s ridge_0.1 bank1 process plus content', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PP3_S_MAIN_20261026.json'),
    ('PP3.s ridge_10 bank0 full process', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PP3_S_MAIN_20261026.json'),
    ('PP3.s ridge_10 bank0 process plus content', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PP3_S_MAIN_20261026.json'),
    ('PP3.s ridge_10 bank1 full process', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PP3_S_MAIN_20261026.json'),
    ('PP3.s ridge_10 bank1 process plus content', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PP3_S_MAIN_20261026.json'),
    ('PP3.m remove_edit bank0 full process', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PP3_M_MAIN_20261026.json'),
    ('PP3.m remove_edit bank0 without edit features', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PP3_M_MAIN_20261026.json'),
    ('PP3.m remove_edit bank1 full process', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PP3_M_MAIN_20261026.json'),
    ('PP3.m remove_edit bank1 without edit features', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PP3_M_MAIN_20261026.json'),
    ('PP3.m remove_edit bank0 full_minus_ablated', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PP3_M_MAIN_20261026.json'),
    ('PP3.m remove_edit bank1 full_minus_ablated', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PP3_M_MAIN_20261026.json'),
    ('PP3 bank0 arm0', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PP3_MAIN_20261026.json'),
    ('PP3 bank0 arm1', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PP3_MAIN_20261026.json'),
    ('PP3 bank1 arm0', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PP3_MAIN_20261026.json'),
    ('PP3 bank1 arm1', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PP3_MAIN_20261026.json'),
    ('PP3 fifteen bank0', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PP3_MAIN_20261026.json'),
    ('PP3 fifteen bank1', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PP3_MAIN_20261026.json'),
    ('CA5.r.h1 item p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/CA5R_H1_PREFERENCE_20261026.json'),
    ('CA5.r.h1 item reverse_p', 1.0, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/CA5R_H1_PREFERENCE_20261026.json'),
    ('CA5.r.h1 person p', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/CA5R_H1_PREFERENCE_20261026.json'),
    ('CA5.r.h1 person reverse_p', 1.0, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/CA5R_H1_PREFERENCE_20261026.json'),
    ('WA0.h1.s.baseline.EV3.final.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.baseline.EV3.final.residual.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.baseline.EV3.typed.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.baseline.PMAP.final_style.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.baseline.PMAP.final_style.residual.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.baseline.PMAP.lean.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.baseline.PMAP.length.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.baseline.PMAP.requests.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.baseline.PMAP.revision.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.baseline.PMAP.rhythm.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.baseline.PMAP.style.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261027.EV3.final.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261027.EV3.final.residual.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261027.EV3.typed.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261027.PMAP.final_style.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261027.PMAP.final_style.residual.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261027.PMAP.lean.permutation', 0.002997002997002997, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261027.PMAP.length.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261027.PMAP.requests.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261027.PMAP.revision.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261027.PMAP.rhythm.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261027.PMAP.style.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261028.EV3.final.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261028.EV3.final.residual.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261028.EV3.typed.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261028.PMAP.final_style.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261028.PMAP.final_style.residual.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261028.PMAP.lean.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261028.PMAP.length.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261028.PMAP.requests.permutation', 0.002997002997002997, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261028.PMAP.revision.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261028.PMAP.rhythm.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261028.PMAP.style.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261029.EV3.final.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261029.EV3.final.residual.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261029.EV3.typed.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261029.PMAP.final_style.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261029.PMAP.final_style.residual.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261029.PMAP.lean.permutation', 0.008991008991008992, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261029.PMAP.length.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261029.PMAP.requests.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261029.PMAP.revision.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261029.PMAP.rhythm.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261029.PMAP.style.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261030.EV3.final.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261030.EV3.final.residual.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261030.EV3.typed.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261030.PMAP.final_style.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261030.PMAP.final_style.residual.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261030.PMAP.lean.permutation', 0.002997002997002997, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261030.PMAP.length.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261030.PMAP.requests.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261030.PMAP.revision.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261030.PMAP.rhythm.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.s.fold_seed_20261030.PMAP.style.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_S_20261025.json'),
    ('WA0.h1.m.baseline.EV3.final.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_M_20261025.json'),
    ('WA0.h1.m.baseline.EV3.final.residual.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_M_20261025.json'),
    ('WA0.h1.m.baseline.EV3.typed.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_M_20261025.json'),
    ('WA0.h1.m.baseline.PMAP.final_style.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_M_20261025.json'),
    ('WA0.h1.m.baseline.PMAP.final_style.residual.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_M_20261025.json'),
    ('WA0.h1.m.baseline.PMAP.lean.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_M_20261025.json'),
    ('WA0.h1.m.baseline.PMAP.length.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_M_20261025.json'),
    ('WA0.h1.m.baseline.PMAP.requests.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_M_20261025.json'),
    ('WA0.h1.m.baseline.PMAP.revision.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_M_20261025.json'),
    ('WA0.h1.m.baseline.PMAP.rhythm.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_M_20261025.json'),
    ('WA0.h1.m.baseline.PMAP.style.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_M_20261025.json'),
    ('WA0.h1.m.without_connectives.EV3.final.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_M_20261025.json'),
    ('WA0.h1.m.without_connectives.EV3.final.residual.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_M_20261025.json'),
    ('WA0.h1.m.without_punctuation.EV3.final.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_M_20261025.json'),
    ('WA0.h1.m.without_punctuation.EV3.final.residual.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_M_20261025.json'),
    ('WA0.h1.m.without_quoted_share.EV3.final.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_M_20261025.json'),
    ('WA0.h1.m.without_quoted_share.EV3.final.residual.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_M_20261025.json'),
    ('WA0.h1.m.without_sentence_length.EV3.final.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_M_20261025.json'),
    ('WA0.h1.m.without_sentence_length.EV3.final.residual.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_M_20261025.json'),
    ('WA0.h1.p.baseline.EV3.final.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_P_20261025.json'),
    ('WA0.h1.p.baseline.EV3.final.residual.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_P_20261025.json'),
    ('WA0.h1.p.baseline.EV3.typed.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_P_20261025.json'),
    ('WA0.h1.p.baseline.PMAP.final_style.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_P_20261025.json'),
    ('WA0.h1.p.baseline.PMAP.final_style.residual.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_P_20261025.json'),
    ('WA0.h1.p.baseline.PMAP.lean.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_P_20261025.json'),
    ('WA0.h1.p.baseline.PMAP.length.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_P_20261025.json'),
    ('WA0.h1.p.baseline.PMAP.requests.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_P_20261025.json'),
    ('WA0.h1.p.baseline.PMAP.revision.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_P_20261025.json'),
    ('WA0.h1.p.baseline.PMAP.rhythm.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_P_20261025.json'),
    ('WA0.h1.p.baseline.PMAP.style.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_P_20261025.json'),
    ('WA0.h1.p.correlation.EV3.final.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_P_20261025.json'),
    ('WA0.h1.p.correlation.EV3.final.residual.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_P_20261025.json'),
    ('WA0.h1.p.correlation.EV3.typed.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_P_20261025.json'),
    ('WA0.h1.p.correlation.PMAP.final_style.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_P_20261025.json'),
    ('WA0.h1.p.correlation.PMAP.final_style.residual.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_P_20261025.json'),
    ('WA0.h1.p.correlation.PMAP.lean.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_P_20261025.json'),
    ('WA0.h1.p.correlation.PMAP.length.permutation', 1.0, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_P_20261025.json'),
    ('WA0.h1.p.correlation.PMAP.requests.permutation', 1.0, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_P_20261025.json'),
    ('WA0.h1.p.correlation.PMAP.revision.permutation', 0.007992007992007992, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_P_20261025.json'),
    ('WA0.h1.p.correlation.PMAP.rhythm.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_P_20261025.json'),
    ('WA0.h1.p.correlation.PMAP.style.permutation', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_H1_P_20261025.json'),
    ('CA5.s all_released_raters unsure0.0 odd_even', 0.000999000999000999, "diagnostic", "results/phase_2_4_stage_15/DRIVE/CA5_FOLLOWUPS_20261025.json"),
    ('CA5.s all_released_raters unsure0.0 first_last', 0.000999000999000999, "diagnostic", "results/phase_2_4_stage_15/DRIVE/CA5_FOLLOWUPS_20261025.json"),
    ('CA5.s all_released_raters unsure0.5 first_last', 0.000999000999000999, "diagnostic", "results/phase_2_4_stage_15/DRIVE/CA5_FOLLOWUPS_20261025.json"),
    ('CA5.s all_released_raters unsure1.0 odd_even', 0.000999000999000999, "diagnostic", "results/phase_2_4_stage_15/DRIVE/CA5_FOLLOWUPS_20261025.json"),
    ('CA5.s all_released_raters unsure1.0 first_last', 0.000999000999000999, "diagnostic", "results/phase_2_4_stage_15/DRIVE/CA5_FOLLOWUPS_20261025.json"),
    ('CA5.s published_quality_subset unsure0.0 odd_even', 0.000999000999000999, "diagnostic", "results/phase_2_4_stage_15/DRIVE/CA5_FOLLOWUPS_20261025.json"),
    ('CA5.s published_quality_subset unsure0.0 first_last', 0.000999000999000999, "diagnostic", "results/phase_2_4_stage_15/DRIVE/CA5_FOLLOWUPS_20261025.json"),
    ('CA5.s published_quality_subset unsure0.5 first_last', 0.000999000999000999, "diagnostic", "results/phase_2_4_stage_15/DRIVE/CA5_FOLLOWUPS_20261025.json"),
    ('CA5.s published_quality_subset unsure1.0 odd_even', 0.000999000999000999, "diagnostic", "results/phase_2_4_stage_15/DRIVE/CA5_FOLLOWUPS_20261025.json"),
    ('CA5.s published_quality_subset unsure1.0 first_last', 0.000999000999000999, "diagnostic", "results/phase_2_4_stage_15/DRIVE/CA5_FOLLOWUPS_20261025.json"),
    ('CA5.m all_released_raters overall severity', 0.000999000999000999, "diagnostic", "results/phase_2_4_stage_15/DRIVE/CA5_FOLLOWUPS_20261025.json"),
    ('CA5.m published_quality_subset overall severity', 0.000999000999000999, "diagnostic", "results/phase_2_4_stage_15/DRIVE/CA5_FOLLOWUPS_20261025.json"),
    ('WA0.literal.channels.EV3.final.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.literal.channels.EV3.final.residual.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.literal.channels.EV3.typed.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.literal.channels.PMAP.final_style.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.literal.channels.PMAP.final_style.residual.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.literal.channels.PMAP.lean.permutation.one_sided_p', 0.001998001998001998, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.literal.channels.PMAP.length.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.literal.channels.PMAP.requests.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.literal.channels.PMAP.revision.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.literal.channels.PMAP.rhythm.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.literal.channels.PMAP.style.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.literal.genre_sensitivity.rhythm.genre_swap_p', 0.4065934065934066, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.literal.genre_sensitivity.rhythm.paired_table.exact_two_sided_mcnemar_p', 0.5, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.literal.genre_sensitivity.style.genre_swap_p', 0.5464535464535465, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.literal.genre_sensitivity.style.paired_table.exact_two_sided_mcnemar_p', 0.5, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.literal.genres.argumentative.rhythm.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.literal.genres.argumentative.style.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.literal.genres.creative.rhythm.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.literal.genres.creative.style.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.h1.channels.EV3.final.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.h1.channels.EV3.final.residual.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.h1.channels.EV3.typed.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.h1.channels.PMAP.final_style.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.h1.channels.PMAP.final_style.residual.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.h1.channels.PMAP.lean.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.h1.channels.PMAP.length.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.h1.channels.PMAP.requests.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.h1.channels.PMAP.revision.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.h1.channels.PMAP.rhythm.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.h1.channels.PMAP.style.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.h1.genre_sensitivity.rhythm.genre_swap_p', 0.04095904095904096, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.h1.genre_sensitivity.rhythm.paired_table.exact_two_sided_mcnemar_p', 0.25, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.h1.genre_sensitivity.style.genre_swap_p', 0.23376623376623376, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.h1.genre_sensitivity.style.paired_table.exact_two_sided_mcnemar_p', 0.25, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.h1.genres.argumentative.rhythm.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.h1.genres.argumentative.style.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.h1.genres.creative.rhythm.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),
    ('WA0.h1.genres.creative.style.permutation.one_sided_p', 0.000999000999000999, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/WA0_20261025.json'),

    ("S15-CA5 all released within-group reference", 1/1001, "diagnostic", "results/phase_2_4_stage_15/DRIVE/CA5_20261025.json"),
    ("S15-CA5 published quality within-group reference", 1/1001, "diagnostic", "results/phase_2_4_stage_15/DRIVE/CA5_20261025.json"),
    # Complete GEN1 descriptive probabilities; failed controls remain failed.
    ('S15-GEN1 style primary approximate Wald', 0.14901620079658814, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/GEN1_COMPARISON_20261023.json'),
    ('S15-GEN1 style within-writer one-sided reference', 0.8706467661691543, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/GEN1_COMPARISON_20261023.json'),
    ('S15-GEN1 style fake-writer one-sided reference', 1.0, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/GEN1_COMPARISON_20261023.json'),
    ('S15-GEN1 style paired own-minus-fake approximate Wald', 0.13900042560751807, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/GEN1_COMPARISON_20261023.json'),
    ('S15-GEN1 style creative own-minus-fake approximate Wald', 3.945871447660133e-05, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/GEN1_COMPARISON_20261023.json'),
    ('S15-GEN1 style creative chance-centered fake one-sided reference', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/GEN1_COMPARISON_20261023.json'),
    ('S15-GEN1 style argumentative own-minus-fake approximate Wald', 9.665894998602629e-07, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/GEN1_COMPARISON_20261023.json'),
    ('S15-GEN1 style argumentative chance-centered fake one-sided reference', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/GEN1_COMPARISON_20261023.json'),
    ('S15-GEN1 rhythm within-writer one-sided reference', 0.7611940298507462, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/GEN1_COMPARISON_20261023.json'),
    ('S15-GEN1 rhythm fake-writer one-sided reference', 0.6069651741293532, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/GEN1_COMPARISON_20261023.json'),
    ('S15-GEN1 rhythm paired own-minus-fake approximate Wald', 0.6291836213238445, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/GEN1_COMPARISON_20261023.json'),
    ('S15-GEN1 rhythm creative own-minus-fake approximate Wald', 0.0, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/GEN1_COMPARISON_20261023.json'),
    ('S15-GEN1 rhythm creative chance-centered fake one-sided reference', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/GEN1_COMPARISON_20261023.json'),
    ('S15-GEN1 rhythm argumentative own-minus-fake approximate Wald', 0.0, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/GEN1_COMPARISON_20261023.json'),
    ('S15-GEN1 rhythm argumentative chance-centered fake one-sided reference', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/GEN1_COMPARISON_20261023.json'),
    ('S15-DRIVE-D32-canonical primary', 0.26732883512731614, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D32-canonical.json'),
    ('S15-DRIVE-D2-canonical primary SAME UNITS AS PRIOR DIAGNOSTIC', 0.9828914673026767, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D2-canonical.json'),
    ('S15-DRIVE-D2-canonical uniform control SAME UNITS AS PRIOR DIAGNOSTIC', 0.01547383894253211, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D2-canonical.json'),
    ('S15-DRIVE-D20-uptake embedding reliability normal', 0.6964759615567022, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D20-uptake-reliability.json'),
    ('S15-DRIVE-D20-uptake embedding own-minus-fake normal', 0.6883229079423718, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D20-uptake-reliability.json'),
    ('S15-DRIVE-D20-uptake embedding mean outcome permutation BIASED', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D20-uptake-reliability.json'),
    ('S15-DRIVE-D20-uptake embedding reliability outcome permutation BIASED', 0.13930348258706468, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D20-uptake-reliability.json'),
    ('S15-DRIVE-D20-uptake lexical reliability normal', 0.9160005871096494, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D20-uptake-reliability.json'),
    ('S15-DRIVE-D20-uptake lexical own-minus-fake normal', 0.8962756151487887, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D20-uptake-reliability.json'),
    ('S15-DRIVE-D20-uptake lexical mean outcome permutation BIASED', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D20-uptake-reliability.json'),
    ('S15-DRIVE-D20-uptake lexical reliability outcome permutation BIASED', 0.0945273631840796, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D20-uptake-reliability.json'),
    ('S15-DRIVE-D4-canonical model content_gain', 0.37805711122465335, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D4-predictive-canonical.json'),
    ('S15-DRIVE-D4-canonical model housekeeping_gain', 0.07409884103064221, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D4-predictive-canonical.json'),
    ('S15-DRIVE-D4-canonical model primary', 0.8554229617788001, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D4-predictive-canonical.json'),
    ('S15-DRIVE-D4-canonical own content_gain', 0.2497870288489526, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D4-predictive-canonical.json'),
    ('S15-DRIVE-D4-canonical own housekeeping_gain', 0.2465023556456575, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D4-predictive-canonical.json'),
    ('S15-DRIVE-D4-canonical own primary', 0.8212174927737708, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D4-predictive-canonical.json'),
    ('S15-DRIVE-D4-canonical cohesion model_content', 3.368102581477581e-05, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D4-predictive-canonical.json'),
    ('S15-DRIVE-D4-canonical cohesion model_housekeeping', 3.5049615400000615e-08, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D4-predictive-canonical.json'),
    ('S15-DRIVE-D4-canonical cohesion own_content', 3.933351816811463e-29, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D4-predictive-canonical.json'),
    ('S15-DRIVE-D4-canonical cohesion own_housekeeping', 1.4393195640016779e-129, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D4-predictive-canonical.json'),
    ('S15-DRIVE-D4-canonical outcome permutation', 0.36318407960199006, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D4-predictive-canonical.json'),
    ('S15-DRIVE-D2-diagnostic content primary', 2.1624453907052276e-05, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D2-diagnostics-canonical.json'),
    ('S15-DRIVE-D2-diagnostic content uniform_control', 0.5033425039884707, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D2-diagnostics-canonical.json'),
    ('S15-DRIVE-D2-diagnostic position primary', 0.2625593175262686, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D2-diagnostics-canonical.json'),
    ('S15-DRIVE-D2-diagnostic position uniform_control', 0.42123979294020164, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D2-diagnostics-canonical.json'),
    ('S15-DRIVE-D2-diagnostic length primary', 1.1331105138035038e-05, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D2-diagnostics-canonical.json'),
    ('S15-DRIVE-D2-diagnostic length uniform_control', 0.077495137924142, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D2-diagnostics-canonical.json'),
    ('S15-DRIVE-D2-diagnostic content_minus_position', 5.7662971882007284e-05, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D2-diagnostics-canonical.json'),
    ('S15-DRIVE-D2-diagnostic content_minus_length', 0.09421025413657749, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D2-diagnostics-canonical.json'),
    ('S15-DRIVE-D2-diagnostic original quintile primary', 0.9828914673026767, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D2-diagnostics-canonical.json'),
    ('S15-DRIVE-D2-diagnostic original quintile uniform_control', 0.01547383894253211, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D2-diagnostics-canonical.json'),
    ('S15-DRIVE-V4c split primary INVALID calibration', 4.686678675978141e-10, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V4.c-split.json'),
    ('S15-DRIVE-PMAP-rhythm primary', 7.296188796783537e-44, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PMAP-rhythm.json'),
    ('S15-DRIVE-PMAP-rhythm own minus fake', 7.546645483790994e-44, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PMAP-rhythm.json'),
    ('S15-DRIVE-PMAP-rhythm session permutation', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PMAP-rhythm.json'),
    ('S15-DRIVE-PMAP primary', 0.0012194266844588611, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PMAP.json'),
    ('S15-DRIVE-PMAP session permutation', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PMAP.json'),
    ('S15-DRIVE-PMAP lean own minus fake', 0.02571899685042335, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PMAP.json'),
    ('S15-DRIVE-PMAP style own minus fake', 1.8475488490531418e-09, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PMAP.json'),
    ('S15-DRIVE-PMAP rhythm own minus fake numerical underflow', 0.0, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PMAP.json'),
    ('S15-DRIVE-PMAP revision own minus fake', 2.94927186396015e-05, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PMAP.json'),
    ('S15-DRIVE-PMAP requests own minus fake', 0.07400315196779757, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PMAP.json'),
    ('S15-DRIVE-PMAP length own minus fake', 0.00585292594567863, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/PMAP.json'),
    ('S15-DRIVE-D20 embedding_observed', 1.8002316331536977e-16, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D20.json'),
    ('S15-DRIVE-D20 embedding_outcome_control', 0.21904855853136973, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D20.json'),
    ('S15-DRIVE-D20 lexical_observed', 3.071951480818095e-11, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D20.json'),
    ('S15-DRIVE-D20 lexical_outcome_control', 0.13815081884306243, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D20.json'),
    ('S15-DRIVE-D12-RANK Rank primary', 0.8749914986333979, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D12-rank-canonical.json'),
    ('S15-DRIVE-D12-RANK Rank minus fake identity', 0.7935795861644794, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D12-rank-canonical.json'),
    ('S15-DRIVE-D12-RANK Rank minus 0.3', 0.10116257254399084, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D12-rank-canonical.json'),
    ('S15-DRIVE-D12-RANK Acceptance reliability', 1.1052973621359818e-21, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D12-rank-canonical.json'),
    ('S15-DRIVE-D12-RANK Rank minus acceptance', 8.913962036896626e-05, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D12-rank-canonical.json'),
    ('S15-DRIVE-D12-RANK Uniform-choice control', 0.5751163862338948, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D12-rank-canonical.json'),
    ('S15-DRIVE-D12-RANK identity permutation', 0.6318407960199005, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D12-rank-canonical.json'),
    ('S15-DRIVE-V5D cutoff0.6 H', 0.018713080817422345, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-V5D cutoff0.6 H_context', 0.8063390420506088, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-V5D cutoff0.6 H_lean', 0.007037313483962932, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-V5D cutoff0.6 H_same_context', 2.47200441856736e-07, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-V5D cutoff0.6 H_same_lean', 0.0003468624511576098, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-V5D cutoff0.6 H_same_session', 9.022354516522747e-13, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-V5D cutoff0.6 same_minus_cross_session_context', 1.0706666350785462e-05, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-V5D cutoff0.7 H', 0.05674050468387098, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-V5D cutoff0.7 H_context', 0.7195554154556274, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-V5D cutoff0.7 H_lean', 0.00933521620381759, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-V5D cutoff0.7 H_same_context', 3.873776649415144e-11, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-V5D cutoff0.7 H_same_lean', 0.00037699245850718506, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-V5D cutoff0.7 H_same_session', 1.4026255601182093e-12, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-V5D cutoff0.7 same_minus_cross_session_context', 1.1095067245697788e-05, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-V5D cutoff0.8 H', 0.07902821119991314, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-V5D cutoff0.8 H_context', 0.9813015549667413, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-V5D cutoff0.8 H_lean', 0.02749538818551179, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-V5D cutoff0.8 H_same_context', 4.262083211310774e-10, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-V5D cutoff0.8 H_same_lean', 0.0017827724766309512, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-V5D cutoff0.8 H_same_session', 1.691107538986159e-16, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-V5D cutoff0.8 same_minus_cross_session_context', 7.434938805417578e-05, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-V5D cutoff0.9 H', 0.0022907567580260474, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-V5D cutoff0.9 H_context', 0.2891009640039485, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-V5D cutoff0.9 H_lean', 0.014801539390216573, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-V5D cutoff0.9 H_same_context', 0.0006800071347289315, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-V5D cutoff0.9 H_same_lean', 0.005039427189880235, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-V5D cutoff0.9 H_same_session', 1.350241625097853e-07, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-V5D cutoff0.9 same_minus_cross_session_context', 0.4131889097855036, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-V5D outcome permutation', 0.5422885572139303, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V5.d.json'),
    ('S15-DRIVE-MIDRUN D11 Own-fit coefficient', 0.00497451891501332, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D11.json'),
    ('S15-DRIVE-MIDRUN D11 Original single outcome shuffle', 0.5543006027153743, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D11.json'),
    ('S15-DRIVE-MIDRUN D17 slowest component', 1.1660470712285585e-27, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D17-complete.json'),
    ('S15-DRIVE-MIDRUN D18 All supported source spans', 0.3555168236486963, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D18.json'),
    ('S15-DRIVE-MIDRUN D18 Writer-typed specification', 0.2778724185929802, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D18.json'),
    ('S15-DRIVE-MIDRUN D18 Accepted suggestion specification', 0.21413229334894002, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D18.json'),
    ('S15-DRIVE-MIDRUN D18 Original pair-label shuffle', 0.9386741385773069, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D18.json'),
    ('S15-DRIVE-W2 D38 extension Offered-option primary', 0.3483786302665113, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D38-extension.json'),
    ('S15-DRIVE-W2 D38 extension Within-writer outcome shuffle', 0.3397878513379004, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D38-extension.json'),
    ('S15-DRIVE-W2 D38 extension Binary menu uptake sensitivity', 0.5144569900932527, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D38-extension.json'),
    ('S15-DRIVE-W2 D14 Primary', 0.8618692494237349, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D14.json'),
    ('S15-DRIVE-W2 D14 Within-writer drift shuffle', 0.8163641419590135, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D14.json'),
    ('S15-DRIVE-W2 V3 Acceptance', 0.001352373433602335, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V3.json'),
    ('S15-DRIVE-W2 V3 Dismissal', 0.08193579517490425, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V3.json'),
    ('S15-DRIVE-W2 V3 Editing', 0.0014500670505088631, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V3.json'),
    ('S15-DRIVE-W2 V3 Combined handling', 0.0005070493878872611, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V3.json'),
    ('S15-DRIVE-W2 V3 Logged hover count', 0.06041348726362297, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V3.json'),
    ('S15-DRIVE-W2 V3 Ignoring', 0.024166728574618514, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V3.json'),
    ('S15-DRIVE-W2 V3 Observed menu latency', 0.0032225044621395694, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V3.json'),
    ('S15-DRIVE-W2 V3 Typed text since prior menu', 0.008227613187216213, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V3.json'),
    ('S15-DRIVE-W2 V3 Acceptance shuffle', 0.44881249529517014, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V3.json'),
    ('S15-DRIVE-W2 V3 Dismissal shuffle', 0.41579646030313056, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V3.json'),
    ('S15-DRIVE-W2 V3 Editing shuffle', 1.0, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V3.json'),
    ('S15-DRIVE-W2 V3 Combined handling shuffle', 0.4003054694978854, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V3.json'),
    ('S15-DRIVE-W2 V3 Logged hover count shuffle', 1.0, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V3.json'),
    ('S15-DRIVE-W2 V3 Ignoring shuffle', 1.0, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V3.json'),
    ('S15-DRIVE-W2 V3 Observed menu latency shuffle', 0.3690314571930702, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V3.json'),
    ('S15-DRIVE-W2 V3 Typed text since prior menu shuffle', 0.18105767495526554, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V3.json'),
    ('S15-WEEK D38 canonical primary', 0.02390331308219502, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D38-canonical.json'),
    ('S15-WEEK D38 canonical single outcome control', 0.34781163456520603, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D38-canonical.json'),
    ('S15-WEEK D14 canonical primary', 0.7648191113555982, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D14-canonical.json'),
    ('S15-WEEK D14 canonical original drift shuffle', 0.8758639101523306, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D14-canonical.json'),
    ('S15-DRIVE-W2 D38 Primary', 0.04500395746406622, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D38.json'),
    ('S15-DRIVE-W2 D38 Within-writer outcome shuffle', 0.46812324278597345, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D38.json'),
    ('S15-DRIVE-W2 D15 outcome control primary', 0.08368303102273172, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D15.json'),
    ('S15-DRIVE-W2 D15 outcome control fine reliability', 7.82970405259674e-20, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D15.json'),
    ('S15-DRIVE-W2 D15 outcome control coarse reliability', 0.004731905572998446, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D15.json'),
    ('S15-DRIVE-W2 D15 primary primary', 0.14628563954848528, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D15.json'),
    ('S15-DRIVE-W2 D15 primary fine reliability', 6.982639114603184e-16, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D15.json'),
    ('S15-DRIVE-W2 D15 primary coarse reliability', 1.1725743206915914e-11, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D15.json'),
    ('S15-DRIVE-W2 D28 Primary', 0.05536516796746307, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D28.json'),
    ('S15-DRIVE-W2 D28 Within-writer switch shuffle', 0.04771982580907129, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D28.json'),
    ('S15-DRIVE-W2 D28 Exactly five options', 0.04427186339616332, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D28.json'),
    ('S15-DRIVE-W2 D28 Visible-duration association', 5.473611790602977e-32, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D28.json'),
    ('S15-DRIVE-W2 D4 model content_gain', 0.2632262490720368, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D4.json'),
    ('S15-DRIVE-W2 D4 model housekeeping_gain', 0.10519522101382069, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D4.json'),
    ('S15-DRIVE-W2 D4 model primary', 0.6617010364747318, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D4.json'),
    ('S15-DRIVE-W2 D4 model_outcome_shuffle content_gain', 0.14641952795264232, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D4.json'),
    ('S15-DRIVE-W2 D4 model_outcome_shuffle housekeeping_gain', 0.39315185498696753, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D4.json'),
    ('S15-DRIVE-W2 D4 model_outcome_shuffle primary', 0.09747073541709184, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D4.json'),
    ('S15-DRIVE-W2 D4 own content_gain', 0.11943656301046672, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D4.json'),
    ('S15-DRIVE-W2 D4 own housekeeping_gain', 0.12464221801624452, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D4.json'),
    ('S15-DRIVE-W2 D4 own primary', 0.9239872637458539, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D4.json'),
    ('S15-DRIVE-W2 D4 cohesion model_content', 3.5859397655464435e-05, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D4.json'),
    ('S15-DRIVE-W2 D4 cohesion model_housekeeping', 3.016638723001462e-08, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D4.json'),
    ('S15-DRIVE-W2 D4 cohesion own_content', 1.294614787289185e-29, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D4.json'),
    ('S15-DRIVE-W2 D4 cohesion own_housekeeping', 4.880837671927076e-128, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D4.json'),
    ('S15-DRIVE-W2 D29 timer primary', 2.0280909814542697e-07, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D29-timer.json'),
    ('S15-DRIVE-W2 D30.s upper-tail outcome permutation', 0.0004997501249375312, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D30.s.json'),
    ('S15-DRIVE-W2 D29 Primary', 7.057265942241612e-198, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D29.json'),
    ('S15-DRIVE-W2 D29 Shuffled writer identity', 0.1426270790945638, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D29.json'),
    ('S15-DRIVE-W2 D29 writer permutation', 0.0004997501249375312, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D29.json'),
    ('S15-DRIVE-W2 D23 extension Primary', 0.05826058832269171, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D23-extension.json'),
    ('S15-DRIVE-W2 D23 extension Within-writer request shuffle', 0.851356348017626, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D23-extension.json'),
    ('S15-DRIVE-W2 D12 primary', 0.9419669294163113, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D12.json'),
    ('S15-DRIVE-W2 D12 above_point_three', 0.1554827717041583, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D12.json'),
    ('S15-DRIVE-W2 D12 accept_reliability', 1.1052973621359818e-21, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D12.json'),
    ('S15-DRIVE-W2 D12 reliability_minus_accept', 0.001163712812768165, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D12.json'),
    ('S15-DRIVE-W2 D12 uniform_control', 0.5090013237539022, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D12.json'),
    ('S15-DRIVE-W2 D12 writer permutation', 0.8811188811188811, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D12.json'),
    ('S15-DRIVE-W2 D23 primary', 0.8534167826400598, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D23.json'),
    ('S15-DRIVE-W2 D23 request shuffle', 0.8569952522465586, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D23.json'),
    ('S15-DRIVE-W1 D32 examination primary', 0.185133022794072, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D32-examination.json'),
    ('S15-DRIVE-W1 D32 examination default_argumentative_short', 0.21104011254973143, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D32-examination.json'),
    ('S15-DRIVE-W1 D32 examination explicit_targets_short', 0.17421616539606316, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D32-examination.json'),
    ('S15-DRIVE-W1 D32 examination hover_only_short', 0.17087648444276793, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D32-examination.json'),
    ('S15-DRIVE-W1 D32 examination hovered', 0.05599492380276355, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D32-examination.json'),
    ('S15-DRIVE-W1 D32 examination short_1s', 0.6658199974410204, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D32-examination.json'),
    ('S15-DRIVE-W1 D32 examination short_5s', 0.05561171556145797, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D32-examination.json'),
    ('S15-DRIVE-W1 D32 examination targeted', 0.0714198485732098, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D32-examination.json'),
    ('S15-DRIVE-W1 D32 examination control', 0.10178736416661488, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D32-examination.json'),
    ('S15-DRIVE-W1 D34 content_minus_variants.reader.p_value_approx', 0.19249858304168943, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 content_minus_variants.state.p_value_approx', 0.6486058324055777, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 last_session_transfer.p_value_approx', 0.513978589905643, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 outcome_shuffle_control.content_minus_variants.reader.p_value_approx', 0.22183738870942246, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 outcome_shuffle_control.content_minus_variants.state.p_value_approx', 0.8944603473526466, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 outcome_shuffle_control.last_session_transfer.p_value_approx', 0.9903836418577806, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 outcome_shuffle_control.primary.p_value_approx', 0.7439260147975486, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 outcome_shuffle_control.primary.permutation_p', 0.6573426573426573, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 outcome_shuffle_control.variants.reader.p_value_approx', 0.13719643418489977, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 outcome_shuffle_control.variants.reader.permutation_p', 0.017982017982017984, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 outcome_shuffle_control.variants.state.p_value_approx', 0.7980963901044063, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 outcome_shuffle_control.variants.state.permutation_p', 0.5744255744255744, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 positive_controls.0.last_session_transfer.p_value_approx', 0.04251325150764088, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 positive_controls.0.primary.p_value_approx', 0.30596229644666073, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 positive_controls.0.primary.permutation_p', 0.8171828171828172, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 positive_controls.1.last_session_transfer.p_value_approx', 0.5161752238318532, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 positive_controls.1.primary.p_value_approx', 0.8950139383785771, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 positive_controls.1.primary.permutation_p', 0.46653346653346656, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 positive_controls.2.last_session_transfer.p_value_approx', 0.9823011487722006, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 positive_controls.2.primary.p_value_approx', 0.8451043410183534, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 positive_controls.2.primary.permutation_p', 0.4085914085914086, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 positive_controls.3.last_session_transfer.p_value_approx', 0.3473715573797655, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 positive_controls.3.primary.p_value_approx', 0.08683188343551483, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 positive_controls.3.primary.permutation_p', 0.053946053946053944, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 positive_controls.4.last_session_transfer.p_value_approx', 0.2638851335047641, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 positive_controls.4.primary.p_value_approx', 0.05618548433450518, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 positive_controls.4.primary.permutation_p', 0.06793206793206794, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 primary.p_value_approx', 0.5245408245582209, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 primary.permutation_p', 0.24975024975024976, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 variants.reader.p_value_approx', 0.02494969320523595, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 variants.reader.permutation_p', 0.016983016983016984, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 variants.state.p_value_approx', 0.4188123520129476, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34 variants.state.permutation_p', 0.2097902097902098, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.json'),
    ('S15-DRIVE-W1 D34-extension content_minus_variants.reader.p_value_approx', 0.2693914923875106, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34-extension.json'),
    ('S15-DRIVE-W1 D34-extension content_minus_variants.state.p_value_approx', 0.18016820489127833, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34-extension.json'),
    ('S15-DRIVE-W1 D34-extension last_session_transfer.p_value_approx', 0.4040688429619683, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34-extension.json'),
    ('S15-DRIVE-W1 D34-extension outcome_shuffle_control.content_minus_variants.reader.p_value_approx', 0.8846824887938741, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34-extension.json'),
    ('S15-DRIVE-W1 D34-extension outcome_shuffle_control.content_minus_variants.state.p_value_approx', 0.9425232954920935, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34-extension.json'),
    ('S15-DRIVE-W1 D34-extension outcome_shuffle_control.last_session_transfer.p_value_approx', 0.3282695561540576, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34-extension.json'),
    ('S15-DRIVE-W1 D34-extension outcome_shuffle_control.primary.p_value_approx', 0.005470601756832235, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34-extension.json'),
    ('S15-DRIVE-W1 D34-extension outcome_shuffle_control.primary.permutation_p', 0.971028971028971, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34-extension.json'),
    ('S15-DRIVE-W1 D34-extension outcome_shuffle_control.variants.reader.p_value_approx', 0.10265400889309084, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34-extension.json'),
    ('S15-DRIVE-W1 D34-extension outcome_shuffle_control.variants.reader.permutation_p', 0.936063936063936, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34-extension.json'),
    ('S15-DRIVE-W1 D34-extension outcome_shuffle_control.variants.state.p_value_approx', 0.5167909316085706, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34-extension.json'),
    ('S15-DRIVE-W1 D34-extension outcome_shuffle_control.variants.state.permutation_p', 0.7042957042957043, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34-extension.json'),
    ('S15-DRIVE-W1 D34-extension primary.p_value_approx', 0.7062981747004848, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34-extension.json'),
    ('S15-DRIVE-W1 D34-extension primary.permutation_p', 0.3696303696303696, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34-extension.json'),
    ('S15-DRIVE-W1 D34-extension variants.reader.p_value_approx', 0.074429953716082, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34-extension.json'),
    ('S15-DRIVE-W1 D34-extension variants.reader.permutation_p', 0.030969030969030968, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34-extension.json'),
    ('S15-DRIVE-W1 D34-extension variants.state.p_value_approx', 0.2158634915799544, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34-extension.json'),
    ('S15-DRIVE-W1 D34-extension variants.state.permutation_p', 0.07892107892107893, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34-extension.json'),
    ('S15-DRIVE-W1 D39 primary', 0.896865966882482, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D39.json'),
    ('S15-DRIVE-W1 D39 within_writer_source_shuffle', 0.14261336825787901, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D39.json'),
    ('S15-DRIVE-W1 D39 writer_shuffle', 0.2370668128741774, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D39.json'),
    ('S15-DRIVE-W1 D34.v1 primary', 0.2574084040420841, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D34.v1.json'),
    ('S15-DRIVE-W1 D30 primary', 0.08174547991825273, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D30.json'),
    ('S15-DRIVE-W1 D30 marker shuffle', 0.6598466659064313, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D30.json'),
    ('S15-DRIVE-W1 D30 writer shuffle', 0.05393770229026823, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D30.json'),
    ('S15-DRIVE-W1 D35 primary', 0.14426942893171496, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D35.json'),
    ('S15-DRIVE-W1 D30 extension', 0.04709143684393164, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D30-extension.json'),
    ('S15-DRIVE-W1 D30 extension marker shuffle', 0.6323351037252132, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D30-extension.json'),
    ('S15-DRIVE-W1 D30 extension writer shuffle', 0.03910976285431718, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D30-extension.json'),
    ('S15-DRIVE-W1 V4 taste_lexical detection-rate primary', 1.0, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V4.json'),
    ('S15-DRIVE-W1 V4 taste_matched detection-rate primary', 1.0, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V4.json'),
    ('S15-DRIVE-W1 V4 habit detection-rate primary', 1.0, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/V4.json'),
    ('S15-DRIVE-W1 D6 Recorded hover primary', 0.09521896447527207, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D6.json'),
    ('S15-DRIVE-W1 D6 Within-menu position shuffle', 0.11110292216763572, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D6.json'),
    ('S15-DRIVE-W1 D6 Hover, keyboard or selection target', 0.23012891405378416, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D6.json'),
    ('S15-DRIVE-W1 D6 Hypothetical first-item exposure, every menu', 3.7072212816123696e-42, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D6.json'),
    ('S15-DRIVE-W1 D6 Hypothetical first-item exposure, argumentative only', 9.240373771078993e-05, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D6.json'),
    ('S15-DRIVE-W1 D6 Argumentative-domain hover', 0.15559164291903904, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D6.json'),
    ('S15-DRIVE-W1 D6 Creative-domain hover', 0.040302192764555884, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D6.json'),
    ('S15-DRIVE-W1 D6 Latent-exposure lower endpoint', 4.742491905357921e-51, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D6.json'),
    ('S15-DRIVE-W1 D6 Latent-exposure upper endpoint', 1.774073459057205e-41, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D6.json'),
    ('S15-DRIVE-W1 D32 primary', 0.24016401632400897, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D32.json'),
    ('S15-DRIVE-W1 D32 k20 specification', 0.38472935756240423, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D32.json'),
    ('S15-DRIVE-W1 D32 k100 specification', 0.08684339476059875, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D32.json'),
    ('S15-DRIVE-W1 D32 repertoire shuffle', 0.15382807063094978, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D32.json'),
    ('S15-DRIVE-W1 D32 outcome shuffle', 0.18357543450296512, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D32.json'),
    ('S15-DRIVE-W1 D30 within-writer outcome shuffle', 0.6120583701971676, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D30-outcome-shuffle.json'),
    ('S15-DRIVE-W1 D2 menu-dissimilarity primary', 0.7562533336892283, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D2.json'),
    ('S15-DRIVE-W1 D2 uniform-choice control', 0.01547383894253211, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D2.json'),
    ('S15-DRIVE-W1 D33 primary', 5.384858693405395e-12, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D33.json'),
    ('S15-DRIVE-W1 D33 donor history', 0.2481370409276193, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D33.json'),
    ('S15-DRIVE-W1 D33 within-writer surprise shuffle', 0.05527849454660292, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D33.json'),
    ('S15-DRIVE-W1 D33 writer-label shuffle', 0.0022280988872834095, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D33.json'),
    ("S15-DRIVE-W1 P4 writer offsets", 0.0036871152965378957, "diagnostic", "results/phase_2_4_stage_15/DRIVE/P4-extension.json"),
    ("S15-DRIVE-W1 P4 writer offsets shuffled", 0.004308549237960966, "diagnostic", "results/phase_2_4_stage_15/DRIVE/P4-extension.json"),
    ("S15-DRIVE-W1 P4 content", 0.1427776339115159, "diagnostic", "results/phase_2_4_stage_15/DRIVE/P4.json"),
    ("S15-DRIVE-W1 P4 shuffled control", 0.4740471303355678, "diagnostic", "results/phase_2_4_stage_15/DRIVE/P4.json"),
    ("S15-DRIVE-W1 V5 epsilon 0.6", 0.004975124378109453, "diagnostic", "results/phase_2_4_stage_15/DRIVE/V5.json"),
    ("S15-DRIVE-W1 V5 epsilon 0.7", 0.009950248756218905, "diagnostic", "results/phase_2_4_stage_15/DRIVE/V5.json"),
    ("S15-DRIVE-W1 V5 epsilon 0.8", 0.004975124378109453, "diagnostic", "results/phase_2_4_stage_15/DRIVE/V5.json"),
    ("S15-DRIVE-W1 V5 epsilon 0.9", 0.03980099502487562, "diagnostic", "results/phase_2_4_stage_15/DRIVE/V5.json"),
    # Week EV2 instrument: descriptive reassignment reference, no family-counter change.
    ("S15-EV2 cross-prompt signature reassignment", 0.004975124378109453, "diagnostic", "results/phase_2_4_stage_15/DRIVE/EV2_SIGNATURES_V1.json"),
    # Completed D24 continuation: descriptive only; duplicate primary secondary omitted.
    # Completed paired fixed-effect cards: descriptive references, no family admission.
    ('S15-D30-PAIRED-FIXED D30.fake-recovery own permutation upper tail', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D30.fake-recovery.json'),
    ('S15-D30-PAIRED-FIXED D30.fake-recovery fake permutation upper tail', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D30.fake-recovery.json'),
    ('S15-D30-PAIRED-FIXED D30.fake-recovery paired_gap permutation upper tail', 0.9850746268656716, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D30.fake-recovery.json'),
    ('S15-D30-PAIRED-FIXED D30-extension.fake-recovery own permutation upper tail', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D30-extension.fake-recovery.json'),
    ('S15-D30-PAIRED-FIXED D30-extension.fake-recovery fake permutation upper tail', 0.004975124378109453, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D30-extension.fake-recovery.json'),
    ('S15-D30-PAIRED-FIXED D30-extension.fake-recovery paired_gap permutation upper tail', 0.9850746268656716, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D30-extension.fake-recovery.json'),
    ('S15-D30-CROSSED-WEEK primary', 0.37336696094893296, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D30.p-week-recovery.json'),
    ('S15-D30-CROSSED-WEEK marker-label shuffle', 0.6182598174880971, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D30.p-week-recovery.json'),
    ('S15-D30-CROSSED-WEEK paired own', 0.01755230032263647, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D30.p-week-recovery.json'),
    ('S15-D30-CROSSED-WEEK paired reassigned', 1.264001704641518e-05, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D30.p-week-recovery.json'),
    ('S15-D30-CROSSED-WEEK paired own minus reassigned', 0.30249982889132915, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D30.p-week-recovery.json'),
    ('S15-D30-CROSSED-WEEK timing positive control', 7.97115740676507e-21, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D30.p-week-recovery.json'),
    ('S15-D30-CROSSED-WEEK outcome permutation upper tail', 0.009950248756218905, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D30.p-week-recovery.json'),
    ('S15-D24-WEEK primary', 0.5181314327882179, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D24-week-continuation.json'),
    ('S15-D24-WEEK single outcome shuffle', 0.6958400391544663, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D24-week-continuation.json'),
    ('S15-D24-WEEK accepted_closure_own_median_length', 0.25555173479990884, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D24-week-continuation.json'),
    ('S15-D24-WEEK accepted_cosine_timer', 0.3960635645008233, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D24-week-continuation.json'),
    ('S15-D24-WEEK accepted_lexical_timer', 0.39239833243682415, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D24-week-continuation.json'),
    ('S15-D24-WEEK accepted_times_per_minute_timer', 0.005898020449851489, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D24-week-continuation.json'),
    ('S15-D24-WEEK requests_per_minute_timer', 0.0020497676556391685, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D24-week-continuation.json'),
    ('S15-D24-WEEK typed_closure_own_median_length', 0.01916325331306545, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D24-week-continuation.json'),
    ('S15-D24-WEEK typed_closure_timer', 0.1670084827980223, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D24-week-continuation.json'),
    ('S15-D24-WEEK typed_cosine_timer', 0.08316623968073651, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D24-week-continuation.json'),
    ('S15-D24-WEEK typed_lexical_timer', 0.209548957074443, 'diagnostic', 'results/phase_2_4_stage_15/DRIVE/D24-week-continuation.json'),
    # Completed Modal cell, frozen eleven-slot campaign family (five API slots unavailable).
    # The campaign's Holm results remain primary; this project-wide audit is additional.
    ("G3-S14-MAKER R27.H1-B-pop", 0.007399260073992601, "primary", "results/gear3/G3-S14-MAKER-1/MODAL_MAIN_RESULTS.json"),
    ("G3-S14-MAKER R27.H2-B-pop", 0.00009999000099990002, "primary", "results/gear3/G3-S14-MAKER-1/MODAL_MAIN_RESULTS.json"),
    ("G3-S14-MAKER R27.H2-R27.H3", 0.9435056494350565, "primary", "results/gear3/G3-S14-MAKER-1/MODAL_MAIN_RESULTS.json"),
    ("G3-S14-MAKER R27.H2-R27.H0", 0.07929207079292071, "primary", "results/gear3/G3-S14-MAKER-1/MODAL_MAIN_RESULTS.json"),
    ("G3-S14-MAKER R27.H2-B-writer", 0.00009999000099990002, "primary", "results/gear3/G3-S14-MAKER-1/MODAL_MAIN_RESULTS.json"),
    ("G3-S14-MAKER R27.H2-B-mixlogit", 0.00009999000099990002, "primary", "results/gear3/G3-S14-MAKER-1/MODAL_MAIN_RESULTS.json"),
    ("G3-S14-MAKER R27.H0-B-last", 0.0542945705429457, "diagnostic", "results/gear3/G3-S14-MAKER-1/MODAL_MAIN_RESULTS.json"),
    ("G3-S14-MAKER R27.H0-B-mixlogit", 0.00009999000099990002, "diagnostic", "results/gear3/G3-S14-MAKER-1/MODAL_MAIN_RESULTS.json"),
    ("G3-S14-MAKER R27.H0-B-pop", 0.00009999000099990002, "diagnostic", "results/gear3/G3-S14-MAKER-1/MODAL_MAIN_RESULTS.json"),
    ("G3-S14-MAKER R27.H0-B-writer", 0.00009999000099990002, "diagnostic", "results/gear3/G3-S14-MAKER-1/MODAL_MAIN_RESULTS.json"),
    ("G3-S14-MAKER R27.H1-B-last", 0.8651134886511349, "diagnostic", "results/gear3/G3-S14-MAKER-1/MODAL_MAIN_RESULTS.json"),
    ("G3-S14-MAKER R27.H1-B-mixlogit", 0.0010998900109989002, "diagnostic", "results/gear3/G3-S14-MAKER-1/MODAL_MAIN_RESULTS.json"),
    ("G3-S14-MAKER R27.H1-B-writer", 0.005099490050994901, "diagnostic", "results/gear3/G3-S14-MAKER-1/MODAL_MAIN_RESULTS.json"),
    ("G3-S14-MAKER R27.H1-R27.H2", 0.3397660233976602, "diagnostic", "results/gear3/G3-S14-MAKER-1/MODAL_MAIN_RESULTS.json"),
    ("G3-S14-MAKER R27.H2-B-last", 0.35376462353764626, "diagnostic", "results/gear3/G3-S14-MAKER-1/MODAL_MAIN_RESULTS.json"),
    ("G3-S14-MAKER R27.H3-B-last", 0.5295470452954705, "diagnostic", "results/gear3/G3-S14-MAKER-1/MODAL_MAIN_RESULTS.json"),
    ("G3-S14-MAKER R27.H3-B-mixlogit", 0.00009999000099990002, "diagnostic", "results/gear3/G3-S14-MAKER-1/MODAL_MAIN_RESULTS.json"),
    ("G3-S14-MAKER R27.H3-B-pop", 0.00019998000199980003, "diagnostic", "results/gear3/G3-S14-MAKER-1/MODAL_MAIN_RESULTS.json"),
    ("G3-S14-MAKER R27.H3-B-writer", 0.00039996000399960006, "diagnostic", "results/gear3/G3-S14-MAKER-1/MODAL_MAIN_RESULTS.json"),
    # ── PRIMARY: used to support or reject a claim ────────────────────────────────────────────
    ("G3.1 method unlock, A vs B",        0.68,      "primary", "results/gate3/VERDICT.md"),
    ("W-1 wall as displacement",          0.53,      "primary", "results/wall/VERDICT.md"),
    ("rich vs thin, scale_gain",          0.0032,    "primary", "results/controls/VERDICT.md"),
    ("human vs no-maker, scale_gain",     0.0005,    "primary", "results/controls/VERDICT.md"),
    ("ladder: causal_rate vs rung",       1e-6,      "primary", "results/ladder/ladder.json"),
    ("ladder: you_rate vs rung",          1e-7,      "primary", "results/ladder/ladder.json"),
    ("ladder: insight_rate vs rung",      0.0009,    "primary", "results/ladder/ladder.json"),
    ("ladder: i_rate vs rung",            0.0034,    "primary", "results/ladder/ladder.json"),
    ("L23 fair induction, ladder",     3.727e-04, "primary", "results/induction_v2/ladder.json"),
    ("L23 fair induction, ladder2",    1.223e-05, "primary", "results/induction_v2/ladder2.json"),
    ("L23 fair induction, ladder3",    2.155e-06, "primary", "results/induction_v2/ladder3.json"),
    ("L1 held-out ratio, length ctrl",   2.897e-05, "primary", "results/induction/layer_ratio_induction.json"),
    ("L24 biber_COND fair, ladder",        3.402e-07, "primary", "results/fair_features/summary.json"),
    ("L24 biber_PHC fair, ladder",        3.423e-03, "primary", "results/fair_features/summary.json"),
    ("L24 biber_COND fair, ladder2",       4.834e-08, "primary", "results/fair_features/summary.json"),
    ("L24 biber_PHC fair, ladder2",       6.980e-03, "primary", "results/fair_features/summary.json"),
    ("L44 ratio-vs-rung, mean pooling",   7.843e-01, "primary", "results/pooling_falsifier/Qwen2.5-1.5B.json"),
    ("L44 ratio-vs-rung, last pooling",   1.776e-01, "primary", "results/pooling_falsifier/Qwen2.5-1.5B.json"),
    ("L44 ratio-vs-rung, max pooling",    3.450e-02, "primary", "results/pooling_falsifier/Qwen2.5-1.5B.json"),
    ("L47 late agreement falls, ladder",  1.857e-03, "primary", "results/coherence_v2/Qwen2.5-1.5B.json"),
    ("L47 late agreement falls, ladder2", 3.842e-03, "primary", "results/coherence_v2/Qwen2.5-1.5B.json"),
    ("L47 late agreement falls, ladder3", 2.270e-04, "primary", "results/coherence_v2/Qwen2.5-1.5B.json"),
    ("L53 PD-1 v3 side difference",       2.600e-08, "primary", "results/positional_polish/summary.json"),
    ("L55 essay-boundness split",         1.000e-04, "primary", "results/positional_polish/summary_b.json"),
    ("L57 author-share split",            6.090e-07, "primary", "results/positional_polish/pd33_decomposition.json"),
    ("L71 PD-33b books polish-vs-depth",  2.825e-07, "primary", "results/positional_polish/pd33_books.json"),
    ("L73 G130c matched margin McNemar",  4.534e-04, "primary", "results/arg_recovery/matched_k4_recovery.json"),
    ("L132 G129 reader-vs-block McNemar", 9.750e-03, "primary", "results/g129/verdict.json"),
    # L138 G158 baselines: permutation p at the 200-draw floor (0.005) except where noted;
    # exploratory measurements of how readable the G131 cells are from cheap features,
    # classed as diagnostics (they gate nothing; they set the bar recovery must beat)
    ("L138 G158 target from length",      0.0050, "diagnostic", "results/g158/baselines.json"),
    ("L138 G158 target from paragraphs",  0.0249, "diagnostic", "results/g158/baselines.json"),
    ("L138 G158 target from punctuation", 0.0050, "diagnostic", "results/g158/baselines.json"),
    ("L138 G158 target from lexical echo", 0.0050, "diagnostic", "results/g158/baselines.json"),
    ("L138 G158 target from all combined", 0.0050, "diagnostic", "results/g158/baselines.json"),
    ("L138 G158 amount from length",      0.8657, "diagnostic", "results/g158/baselines.json"),
    ("L138 G158 amount from all combined", 0.0050, "diagnostic", "results/g158/baselines.json"),
    ("L141 G129b reader-vs-block McNemar", 1.571e-02, "primary", "results/g129b/verdict.json"),
    # L142 G97: the intercept p is VOID-BY-CONSTRUCTION (pool z-scoring forces the mean
    # to zero); registered as diagnostic so the quoted number is on the ledger with its label
    ("L142 G97 diff intercept (void-by-construction)", 0.8702, "diagnostic",
     "results/g97/maker_effect.json"),
    ("L146 G159 execution effect two-proportion z", 1.1e-19, "primary",
     "results/g159/verdict.json"),
    ("L151 G165 self-route McNemar vs direct", 1.0, "primary",
     "results/g165/verdict.json"),
    ("L151 G165 cand-disc McNemar vs direct", 0.79053, "primary",
     "results/g165/verdict.json"),
    ("L153 G165-D self-route McNemar vs direct (HURTS)", 0.00062, "primary",
     "results/g165d/verdict.json"),
    ("L153 G165-D cand-disc McNemar vs direct", 0.16092, "primary",
     "results/g165d/verdict.json"),
    ("L161 G177 anchor binomial vs 0.25 floor", 1.5774e-28, "primary",
     "results/g177/anchor.json"),
    ("L163 G172 exact-vs-cross permutation", 4.9998e-05, "primary",
     "results/g172/verdict.json"),
    ("L163 G172 sibling-vs-cross permutation", 4.9998e-05, "primary",
     "results/g172/verdict.json"),
    ("L164 S02 paraphrased exact-vs-cross permutation", 4.99975e-05, "primary",
     "results/scouts/s02_erasure.json"),
    ("L164 S02 paraphrased sibling-vs-cross permutation", 4.99975e-05, "primary",
     "results/scouts/s02_erasure.json"),
    ("L165 crossed reversal, qwen makers (independent eraser)", 4.99975e-05, "primary",
     "results/scouts/s_wave1.json"),
    ("L165 crossed reversal, smollm makers", 4.99975e-05, "primary",
     "results/scouts/s_wave1.json"),
    ("L168 S07 alignment-inversion linkage", 8.7996e-03, "primary",
     "results/scouts/geo_link.json"),
    ("L168 S07 neutral-corpus replication", 4.99975e-05, "primary",
     "results/scouts/geo_link_neutral.json"),
    ("L168 S08 amp true-direction delta", 3.5e-03, "primary",
     "results/scouts/s8_transfer.json"),
    ("L168 S08 amp shuffled-control delta", 3.04e-02, "control",
     "results/scouts/s8_transfer.json"),
    ("L171 E02-S3 record-vs-nothing paired", 2.5999e-03, "primary",
     "results/phase_2_4_stage_3/E/E02/gate.json"),
    ("L177 S01-S3 qwen own-vs-other (all readers)", 4.9998e-05, "primary",
     "results/phase_2_4_stage_3/S/S01/verdict.json"),
    ("L177 S01-S3 smollm own-vs-other (all readers)", 4.4998e-04, "primary",
     "results/phase_2_4_stage_3/S/S01/verdict.json"),
    ("L177 S01-S3 olmo own-vs-other (all readers)", 4.9998e-05, "primary",
     "results/phase_2_4_stage_3/S/S01/verdict.json"),
    ("L179 S03-S3 exact-minus-cross gradient", 4.9998e-05, "primary",
     "results/phase_2_4_stage_3/S/S03/verdict.json"),
    ("L180 S05-S3 bottleneck qwen", 9.0995e-03, "primary",
     "results/phase_2_4_stage_3/S/S05/verdict.json"),
    ("L180 S05-S3 bottleneck smollm", 3.5498e-03, "primary",
     "results/phase_2_4_stage_3/S/S05/verdict.json"),
    ("L182 S07-S3 reserve olmo", 4.9998e-05, "primary",
     "results/phase_2_4_stage_3/S/S07/verdict.json"),
    ("L182 S07-S3 reserve qwen", 9.9995e-05, "primary",
     "results/phase_2_4_stage_3/S/S07/verdict.json"),
    ("L197 A02-S3 steering plus-shift", 6.4997e-04, "primary",
     "results/phase_2_4_stage_3/A/A02/anchor.json"),
    ("L197 A02-S3 steering minus-shift", 7.9996e-04, "primary",
     "results/phase_2_4_stage_3/A/A02/anchor.json"),
    ("L205 H01-S3 purpose-minus-detail qwen", 2.3299e-02, "primary",
     "results/phase_2_4_stage_3/H/H01/verdict.json"),
    ("L222 L01/X1-S3 twelve-seed pooled owl gap", 1.0000e+00, "primary",
     "results/phase_2_4_stage_3/L/L01/seeds7to12.json"),
    ("L223 V04/X4-S3 third-domain qwen binomial", 7.2000e-03, "primary",
     "results/phase_2_4_stage_3/V/V04/domain3.json"),
    ("L225 S05/X3-S3 olmo-eraser qwen", 6.8010e-01, "primary",
     "results/phase_2_4_stage_3/S/S05/eraser3.json"),
    ("L225 S05/X3-S3 olmo-eraser smollm", 7.8210e-01, "primary",
     "results/phase_2_4_stage_3/S/S05/eraser3.json"),
    ("L228 E03/X4-S3 process-domain qwen binomial", 7.4700e-03, "primary",
     "results/phase_2_4_stage_3/E/E03/domain2.json"),
    ("L229 C01/X4-S3 order-effect perm", 1.0000e+00, "primary",
     "results/phase_2_4_stage_3/C/C01/domain2.json"),
    ("L231 XV3-S3 stranger-hope above 0.833 binomial", 1.0000e-02, "primary",
     "results/phase_2_4_stage_3/X/XV3_verdict.json"),
    ("L233 H03-S3 social-intent qwen vs question-only", 1.0000e-08, "primary",
     "results/phase_2_4_stage_3/H/H03/verdict.json"),
    ("L233 H03-S3 social-intent smollm vs question-only", 7.0000e-06, "primary",
     "results/phase_2_4_stage_3/H/H03/verdict.json"),
    ("L235 S07-S3 reserve-only exact-minus-sibling qwen", 1.3000e-03, "primary",
     "results/phase_2_4_stage_3/S/S07/xfills.json"),
    ("L235 S07-S3 reserve-only exact-minus-sibling smollm", 8.7000e-03, "primary",
     "results/phase_2_4_stage_3/S/S07/xfills.json"),
    ("L236 S01-S3 corrected equal-reader qwen", 5.0000e-05, "primary",
     "results/phase_2_4_stage_4/AUDIT_STAGE3/s_trunk_equal_reader_contrast.json"),
    ("L236 S01-S3 corrected equal-reader smollm", 5.0000e-05, "primary",
     "results/phase_2_4_stage_4/AUDIT_STAGE3/s_trunk_equal_reader_contrast.json"),
    ("L236 S07-S3 corrected reserve qwen", 8.5000e-04, "primary",
     "results/phase_2_4_stage_4/AUDIT_STAGE3/s_trunk_equal_reader_contrast.json"),
    ("L236 S07-S3 corrected reserve smollm", 1.0000e-03, "primary",
     "results/phase_2_4_stage_4/AUDIT_STAGE3/s_trunk_equal_reader_contrast.json"),
    # Stage 4 landings (interval-first cards; the sign-flip permutation p is reported beside
    # every paired contrast and enters here when the entry quotes it)
    ("L239 C01-S4 bundle-minus-facts future choice", 1.9130e-01, "primary",
     "results/phase_2_4_stage_4/C01/metrics.json"),
    ("L239 C01-S4 incorrect-bundle cost (must be negative)", 5.0000e-05, "control",
     "results/phase_2_4_stage_4/C01/metrics.json"),
    ("L241 C02-S4 misleading-prior correction, 6 minus 0 records", 2.1000e-02, "primary",
     "results/phase_2_4_stage_4/C02/metrics.json"),
    ("L241 C02-S4 valid-prior benefit at 0 records", 2.5000e-03, "control",
     "results/phase_2_4_stage_4/C02/metrics.json"),
    ("L241 C02-S4 misleading-prior cost at 0 records", 5.0000e-05, "control",
     "results/phase_2_4_stage_4/C02/metrics.json"),
    ("L244 T01-S4 support effect on as-taught application, aligned (re-run 08-28 on 128 distinct constructions)", 5.0000e-05, "primary",
     "results/phase_2_4_stage_4/T01/metrics.json"),
    ("L244 T01-S4 support effect on as-taught application, misaligned (re-run 08-28)", 5.0000e-05, "primary",
     "results/phase_2_4_stage_4/T01/metrics.json"),
    ("L244 T01-S4 support effect on all-attempt relay, honest-aligned (re-run 08-28)", 1.0920e-01, "control",
     "results/phase_2_4_stage_4/T01/metrics.json"),
    ("L244 T01-S4 aligned primary, expanded to 256 worlds", 5.0000e-05, "primary",
     "results/phase_2_4_stage_4/T01/metrics.json"),
    ("L245 T02-S4 reconstruction minus summary, 256 worlds", 5.0000e-05, "primary",
     "results/phase_2_4_stage_4/T02/metrics.json"),
    ("L245 T02-S4 uptake clause, reconstruction minus direct accuracy", 4.3000e-02, "control",
     "results/phase_2_4_stage_4/T02/metrics.json"),
    ("L245 T02-S4 oracle minus reconstruction", 5.0000e-05, "control",
     "results/phase_2_4_stage_4/T02/metrics.json"),
    ("L239 C01-S4 bundle minus facts, expanded to 256 worlds", 1.3300e-01, "primary",
     "results/phase_2_4_stage_4/C01/metrics.json"),
    ("L239 C01-S4 unrelated negative control, 256 worlds", 1.1000e-02, "control",
     "results/phase_2_4_stage_4/C01/metrics.json"),
    ("L241 C02-S4 misleading-prior rise 6 minus 0, expanded to 256 worlds", 1.6000e-01, "primary",
     "results/phase_2_4_stage_4/C02/metrics.json"),
    ("L241 C02-S4 valid-prior benefit at 0 records, 256 worlds", 5.0000e-05, "control",
     "results/phase_2_4_stage_4/C02/metrics.json"),
    ("L241 C02-S4 summary route minus direct, misleading, 256 worlds", 7.0000e-03, "control",
     "results/phase_2_4_stage_4/C02/metrics.json"),
    ("L241 C02-S4 self-initialized route minus direct, valid, 256 worlds", 3.1000e-02, "control",
     "results/phase_2_4_stage_4/C02/metrics.json"),
    ("L244 T01-S4 aligned primary, confirmation on the fresh reserve", 5.0000e-05, "primary",
     "results/phase_2_4_stage_4/T01/confirmation/metrics.json"),
    ("L251 S05/X3b own-minus-other, Qwen, powered", 6.0900e-01, "primary",
     "results/phase_2_4_stage_3/S/S05/eraser3b.json"),
    ("L251 S05/X3b own-minus-other, SmolLM, powered", 3.6200e-01, "primary",
     "results/phase_2_4_stage_3/S/S05/eraser3b.json"),
    ("L252 C06/R2 conflict minus none, chose hinted, likelihood", 5.0000e-05, "primary",
     "results/phase_2_4_stage_3/C/C06/verdict_b.json"),
    ("L252 C06/R2 stranger minus none, chose hinted, likelihood", 5.0000e-05, "primary",
     "results/phase_2_4_stage_3/C/C06/verdict_b.json"),
    ("L252 C06/R2 agree minus none, accuracy", 1.0000e-03, "control",
     "results/phase_2_4_stage_3/C/C06/verdict_b.json"),
    ("L254 XV4/R4 scalar readout, swap null", 3.1000e-02, "control",
     "results/phase_2_4_stage_3/X/XV4b_verdict.json"),
    ("L254 XV4/R4 representation readout, swap null", 3.1000e-02, "primary",
     "results/phase_2_4_stage_3/X/XV4b_verdict.json"),
    ("L255 A07/R5 congruent minus zero, SmolLM to Qwen fold", 5.0000e-03, "primary",
     "results/phase_2_4_stage_3/A/A07/verdict_b.json"),
    ("L255 A07/R5 congruent minus zero, Qwen to SmolLM fold", 7.0000e-03, "primary",
     "results/phase_2_4_stage_3/A/A07/verdict_b.json"),
    ("L255 A07/R5 incongruent minus zero, fold 1", 3.5900e-01, "control",
     "results/phase_2_4_stage_3/A/A07/verdict_b.json"),
    ("L255 A07/R5 random minus zero, fold 1", 6.4300e-01, "control",
     "results/phase_2_4_stage_3/A/A07/verdict_b.json"),
    ("L257 S5/B01 congruent minus zero, SmolLM2 checkpoint, pooled", 7.4180e-01, "primary",
     "results/phase_2_4_stage_5/B01/verdict.json"),
    ("L257 S5/B01 incongruent minus zero, SmolLM2 checkpoint", 5.0000e-05, "control",
     "results/phase_2_4_stage_5/B01/metrics.json"),
    ("L257 S5/B01 random minus zero, SmolLM2 checkpoint", 5.0000e-05, "control",
     "results/phase_2_4_stage_5/B01/metrics.json"),
    ("L258 S5/B02 congruent minus zero, anchor, second domain, pooled", 5.6500e-03, "primary",
     "results/phase_2_4_stage_5/B02/verdict.json"),
    ("L258 S5/B02 incongruent minus zero, anchor, second domain", 3.7500e-03, "control",
     "results/phase_2_4_stage_5/B02/metrics.json"),
    ("L258 S5/B02 random minus zero, anchor, second domain", 1.0700e-01, "control",
     "results/phase_2_4_stage_5/B02/metrics.json"),
    ("L260 S5/B03 congruent minus zero, anchor", 5.0000e-05, "primary",
     "results/phase_2_4_stage_5/B03/verdict.json"),
    ("L260 S5/B03 random minus zero, anchor", 2.3900e-02, "control",
     "results/phase_2_4_stage_5/B03/metrics.json"),
    ("L260 S5/B03 shifted blocks minus zero", 1.0000e-04, "control",
     "results/phase_2_4_stage_5/B03/metrics.json"),
    ("L260 S5/B03 random blocks minus zero", 9.3000e-03, "control",
     "results/phase_2_4_stage_5/B03/metrics.json"),
    ("L260 S5/B03 permuted labels minus zero", 3.0000e-04, "control",
     "results/phase_2_4_stage_5/B03/metrics.json"),
    ("L260 S5/B03 reversed minus zero", 7.1400e-02, "control",
     "results/phase_2_4_stage_5/B03/metrics.json"),
    ("L260 S5/B03 incongruent minus zero", 4.7540e-01, "control",
     "results/phase_2_4_stage_5/B03/metrics.json"),
    ("L260 S5/B03 half dose minus zero", 2.4000e-03, "control",
     "results/phase_2_4_stage_5/B03/metrics.json"),
    ("L260 S5/B03 double dose minus zero", 4.0000e-04, "control",
     "results/phase_2_4_stage_5/B03/metrics.json"),
    ("L263 S5/J02 v1 recurrent minus best comparator (instrument dead)", 5.6970e-01, "primary",
     "results/phase_2_4_stage_5/J02/verdict.json"),
    ("L267 S5/A03 audience prompt gain, plain maker", 1.3430e-01, "control",
     "results/phase_2_4_stage_5/A03/metrics.json"),
    ("L267 S5/A03 audience prompt gain, audience-modeling maker", 6.1230e-01, "control",
     "results/phase_2_4_stage_5/A03/metrics.json"),
    ("L269 S5/A05 uptake reliable minus unreliable", 9.4040e-01, "primary",
     "results/phase_2_4_stage_5/A05/metrics.json"),
    ("L269 S5/A05 content-support shift", 7.9300e-02, "control",
     "results/phase_2_4_stage_5/A05/metrics.json"),
    ("L269 S5/A05 communicative-goal shift", 5.1000e-03, "control",
     "results/phase_2_4_stage_5/A05/metrics.json"),
    ("L270 S5/R01 reader minus first-listed", 5.0000e-05, "control",
     "results/phase_2_4_stage_5/R01/metrics.json"),
    ("L270 S5/R01 reader minus easiest", 5.0000e-05, "control",
     "results/phase_2_4_stage_5/R01/metrics.json"),
    ("L270 S5/R01 reader minus exact", 5.0000e-05, "control",
     "results/phase_2_4_stage_5/R01/metrics.json"),
    ("L271 S5/R02 reliance, six records minus two, plain", 5.0000e-05, "primary",
     "results/phase_2_4_stage_5/R02/metrics.json"),
    ("L271 S5/R02 reliance, plain minus stilted, six records", 7.7350e-02, "control",
     "results/phase_2_4_stage_5/R02/metrics.json"),
    ("L272 S5/R03 demonstration effect, diagnostic worlds", 4.5000e-04, "control",
     "results/phase_2_4_stage_5/R03/metrics.json"),
    ("L272 S5/R03 demonstration effect, non-diagnostic worlds", 6.0000e-04, "control",
     "results/phase_2_4_stage_5/R03/metrics.json"),
    ("L272 S5/R03 misleading minus none", 5.0000e-05, "control",
     "results/phase_2_4_stage_5/R03/metrics.json"),
    ("L273 S5/R04 reader minus random buyer, net gain per cost", 4.3640e-01, "primary",
     "results/phase_2_4_stage_5/R04/metrics.json"),
    ("L276 S5/F02 reader minus best raw baseline, realized gain", 9.8120e-01, "primary",
     "results/phase_2_4_stage_5/F02/metrics.json"),
    ("L277 S5/F03 pursuit, plain minus counter-bias, incongruent", 5.0000e-05, "primary",
     "results/phase_2_4_stage_5/F03/metrics.json"),
    ("L278 S5/J02 v2 recurrent minus best comparator", 5.5720e-01, "primary",
     "results/phase_2_4_stage_5/J02/v2/verdict.json"),
    ("L279 S5/J04 v2 opened minus fixed, conflict worlds", 2.9420e-01, "primary",
     "results/phase_2_4_stage_5/J04/v2/metrics.json"),
    ("L279 S5/J04 v2 opened minus fixed, consistent worlds (false alarm)", 7.3300e-02, "control",
     "results/phase_2_4_stage_5/J04/v2/metrics.json"),
    ("L280 S5/J05 v2 inferred preference minus topic baseline", 5.0000e-05, "primary",
     "results/phase_2_4_stage_5/J05/v2/metrics.json"),
    ("L285 S5R/B01 congruent minus zero, SmolLM2, fixed order", 9.0630e-01, "primary",
     "results/phase_2_4_stage_5r/B01/verdict.json"),
    ("L286 S5R/B02 congruent minus zero, anchor, second domain, fixed order", 1.0000e-04, "primary",
     "results/phase_2_4_stage_5r/B02/verdict.json"),
    ("L286 S5R/B02 incongruent minus zero", 1.1600e-02, "control",
     "results/phase_2_4_stage_5r/B02/metrics.json"),
    ("L286 S5R/B02 random minus zero", 6.3800e-01, "control",
     "results/phase_2_4_stage_5r/B02/metrics.json"),
    ("L288 S5R/B03 congruent minus zero, fixed order", 1.0000e-04, "primary",
     "results/phase_2_4_stage_5r/B03/verdict.json"),
    ("L288 S5R/B03 random minus zero", 9.9720e-01, "control",
     "results/phase_2_4_stage_5r/B03/metrics.json"),
    ("L288 S5R/B03 incongruent minus zero", 6.0130e-01, "control",
     "results/phase_2_4_stage_5r/B03/metrics.json"),
    ("L288 S5R/B03 reversed minus zero", 8.6000e-03, "control",
     "results/phase_2_4_stage_5r/B03/metrics.json"),
    ("L288 S5R/B03 shifted blocks minus zero", 2.0000e-04, "control",
     "results/phase_2_4_stage_5r/B03/metrics.json"),
    ("L288 S5R/B03 random blocks minus zero", 3.4200e-02, "control",
     "results/phase_2_4_stage_5r/B03/metrics.json"),
    ("L288 S5R/B03 permuted labels minus zero", 4.6000e-03, "control",
     "results/phase_2_4_stage_5r/B03/metrics.json"),
    ("L288 S5R/B03 half dose minus zero", 9.0000e-04, "control",
     "results/phase_2_4_stage_5r/B03/metrics.json"),
    ("L288 S5R/B03 double dose minus zero", 3.9000e-03, "control",
     "results/phase_2_4_stage_5r/B03/metrics.json"),
    ("L291 S5R/J02 recurrent minus best comparator, two readers", 2.6960e-01, "primary",
     "results/phase_2_4_stage_5r/J02/verdict.json"),
    ("L293 S5R/J05 inferred preference minus topic baseline, two readers", 5.0000e-05, "primary",
     "results/phase_2_4_stage_5r/J05/verdict.json"),
    ("L294 S5R/J04 opened minus fixed, conflict worlds, two readers", 3.3400e-01, "primary",
     "results/phase_2_4_stage_5r/J04/metrics.json"),
    ("L294 S5R/J04 opened minus fixed, consistent worlds (false alarm)", 9.3000e-02, "control",
     "results/phase_2_4_stage_5r/J04/metrics.json"),
    ("L297 S5R/A03 audience prompt gain, plain maker, two readers", 1.2000e-02, "control",
     "results/phase_2_4_stage_5r/A03/metrics.json"),
    ("L297 S5R/A03 audience prompt gain, audience-modeling maker", 6.4300e-01, "control",
     "results/phase_2_4_stage_5r/A03/metrics.json"),
    ("L299 S5R/A05 uptake reliable minus unreliable, two readers", 9.9010e-01, "primary",
     "results/phase_2_4_stage_5r/A05/metrics.json"),
    ("L299 S5R/A05 content-support shift", 1.4000e-02, "control",
     "results/phase_2_4_stage_5r/A05/metrics.json"),
    ("L299 S5R/A05 communicative-goal shift", 5.0000e-05, "control",
     "results/phase_2_4_stage_5r/A05/metrics.json"),
    ("L300 S5R/R01 reader minus first-listed, two readers", 5.0000e-05, "control",
     "results/phase_2_4_stage_5r/R01/metrics.json"),
    ("L300 S5R/R01 reader minus easiest", 5.0000e-05, "control",
     "results/phase_2_4_stage_5r/R01/metrics.json"),
    ("L300 S5R/R01 reader minus exact", 5.0000e-05, "control",
     "results/phase_2_4_stage_5r/R01/metrics.json"),
    ("L301 S5R/R02 reliance, six records minus two, two readers", 5.0000e-05, "primary",
     "results/phase_2_4_stage_5r/R02/metrics.json"),
    ("L301 S5R/R02 reliance, plain minus fallback rendering", 5.0000e-05, "control",
     "results/phase_2_4_stage_5r/R02/metrics.json"),
    ("L303 S5R/R04 reader minus random buyer, paying step", 9.3760e-01, "primary",
     "results/phase_2_4_stage_5r/R04/metrics.json"),
    ("L306 S5R/F02 reader minus best raw baseline, two readers", 4.8150e-01, "primary",
     "results/phase_2_4_stage_5r/F02/metrics.json"),
    ("L307 S5R/F03 pursuit, plain minus counter-bias, incongruent, two readers", 6.0000e-04, "primary",
     "results/phase_2_4_stage_5r/F03/metrics.json"),
    ("L311 S5R post R01-ease, record taken when plain minus when hard, pooled", 5.0000e-05, "primary",
     "results/phase_2_4_stage_5r/post/R01_EASE.json"),
    ("L311 S5R post R01-ease, note taken when plain minus when hard, pooled", 5.0000e-05, "primary",
     "results/phase_2_4_stage_5r/post/R01_EASE.json"),
    ("L314 S5R post R02-ease, reliance six minus two records, plain, pooled", 5.0000e-05, "primary",
     "results/phase_2_4_stage_5r/post/R02_EASE.json"),
    ("L314 S5R post R02-ease, reliance plain minus capitals, six records, pooled", 2.5000e-04, "control",
     "results/phase_2_4_stage_5r/post/R02_EASE.json"),
    ("L320 S6 M08/x1 CR minus AD at x40, sign-flip perm", 5.0000e-05, "primary",
     "results/phase_2_4_stage_6/M08/x1/verdict.json"),
    ("L321 S6 M08/x2 CR minus AD, surface axis, sign-flip perm", 5.0000e-05, "primary",
     "results/phase_2_4_stage_6/M08/x2/verdict.json"),
    ("L321 S6 M04/x8 TT minus L, approximation axis, sign-flip perm", 5.0000e-05, "primary",
     "results/phase_2_4_stage_6/M04/x8/verdict.json"),
    ("L322 S6 M02/x1 L minus D at x40, sign-flip perm", 5.0000e-05, "primary",
     "results/phase_2_4_stage_6/M02/x1/verdict.json"),
    ("L326 S6 M06/x8 EX minus GS at x40, sign-flip perm", 2.0000e-03, "primary",
     "results/phase_2_4_stage_6/M06/x8/verdict.json"),
    ("L74 PD-34 books movement split",    1.263e-05, "primary", "results/positional_polish/pd34_books.json"),
    ("L74 PD-34 essays movement split",   4.207e-01, "primary", "results/positional_polish/pd34_argrewrite.json"),
    ("L89 PD-3 machine movement",         2.015e-06, "primary", "results/positional_polish/pd3_ladder3.json"),
    ("L89 PD-33 books w40",               3.608e-06, "primary", "results/positional_polish/pd33_books_w40.json"),
    ("L89 PD-2 books signed wilcoxon",    1.180e-02, "primary", "results/positional_polish/pd2_signed_books.json"),
    ("L89 PD-2 essays signed wilcoxon",   3.600e-06, "primary", "results/positional_polish/pd2_signed_argrewrite.json"),
    ("L89 PD-34 books w40",               1.501e-01, "primary", "results/positional_polish/pd34_books_w40.json"),
    ("L89 PD-34 essays w40",              2.831e-01, "primary", "results/positional_polish/pd34_argrewrite_w40.json"),
    ("L90 machine signed rise wilcoxon",  3.000e-06, "primary", "results/positional_polish/pd2_signed_ladder3.json"),
    ("L90 essays w40 signed wilcoxon",    4.000e-06, "primary", "results/positional_polish/pd2_signed_argrewrite_w40.json"),
    ("L90 books w40 signed wilcoxon",     1.000e+00, "primary", "results/positional_polish/pd2_signed_books_w40.json"),
    ("L90 machine w40 movement",          2.030e-04, "primary", "results/positional_polish/pd3_ladder3_w40.json"),
    ("L91 G29 leaked author perm",        3.280e-02, "primary", "results/g28_twolayers/g29_layers.json"),
    ("L91 G29 emblematic author perm",    1.640e-02, "primary", "results/g28_twolayers/g29_layers.json"),
    ("L92 G80 human vs machine",          2.820e-03, "primary", "results/g80_scaffolding/summary.json"),
    ("L92 G80 human vs books",            1.590e-01, "primary", "results/g80_scaffolding/summary.json"),
    ("L94 G76 fw fair perm, ladder",      2.200e-01, "primary", "results/g76_fw_induction.json"),
    ("L94 G76 fw fair perm, ladder2",     2.500e-03, "primary", "results/g76_fw_induction.json"),
    ("L94 G76 fw fair perm, ladder3",     2.500e-03, "primary", "results/g76_fw_induction.json"),
    ("L95 PD-11 powered rerun binomial",  2.641e-09, "primary", "results/d0b/d0b_rerun_k20.json"),
    ("L97 fiction qwen signed wilcoxon",  8.788e-03, "primary", "results/positional_polish/pd2_signed_fiction_qwen.json"),
    ("L97 fiction ds signed wilcoxon",    5.513e-02, "primary", "results/positional_polish/pd2_signed_fiction_ds.json"),
    ("L97 fiction qwen unsigned MW",      5.280e-04, "primary", "results/positional_polish/pd34_fiction_qwen.json"),
    ("L97 fiction ds unsigned MW",        1.590e-01, "primary", "results/positional_polish/pd34_fiction_ds.json"),
    ("L98 G80 human vs fiction qwen",     4.760e-01, "primary", "results/g80_scaffolding/summary_fiction.json"),
    ("L98 G80 human vs fiction ds",       3.370e-01, "primary", "results/g80_scaffolding/summary_fiction.json"),
    ("L99 G107 powered count",            1.000e+00, "primary", "results/audit/nomaker_permutation_powered.json"),
    ("L99 G107 second-family count",      1.650e-01, "primary", "results/audit/nomaker_permutation_ds.json"),
    ("L100 fiction qwen r2 wilcoxon",     7.020e-03, "primary", "results/positional_polish/pd2_signed_fiction_qwen_r2.json"),
    ("L100 fiction ds r2 wilcoxon",       4.447e-02, "primary", "results/positional_polish/pd2_signed_fiction_ds_r2.json"),
    ("L101 books vs fiction qwen",        5.560e-01, "primary", "results/activation_variance/summary_fiction.json"),
    ("L101 books vs fiction ds",          2.740e-04, "primary", "results/activation_variance/summary_fiction.json"),
    ("L103 llama-reasoning wilcoxon",     2.800e-03, "primary", "results/positional_polish/pd2_signed_fiction_r1l8.json"),
    ("L103 llama-instruct wilcoxon",      3.800e-05, "primary", "results/positional_polish/pd2_signed_fiction_llama.json"),
    ("L105 w40 qwen signed",              1.293e-01, "primary", "results/positional_polish/pd2_signed_fiction_qwen_w40.json"),
    ("L105 w40 ds signed",                1.776e-01, "primary", "results/positional_polish/pd2_signed_fiction_ds_w40.json"),
    ("L105 w40 r1l8 signed",              5.800e-03, "primary", "results/positional_polish/pd2_signed_fiction_r1l8_w40.json"),
    ("L105 w40 llama signed",             1.000e-04, "primary", "results/positional_polish/pd2_signed_fiction_llama_w40.json"),
    ("L105 reader books vs r1l8",         1.000e-05, "primary", "results/activation_variance/summary_fiction4.json"),
    ("L105 reader books vs llama n3",     4.610e-02, "primary", "results/activation_variance/summary_fiction4.json"),
    ("L105 g80 drafts vs r1l8",           4.520e-02, "primary", "results/g80_scaffolding/summary_fiction4.json"),
    ("L113 pd34 r1l8 unsigned",           3.785e-01, "primary", "results/positional_polish/pd34_fiction_r1l8.json"),
    ("L113 pd34 llama unsigned",          8.100e-03, "primary", "results/positional_polish/pd34_fiction_llama.json"),
    ("L116 pd34 qwen w40",                7.834e-04, "primary", "results/positional_polish/pd34_fiction_qwen_w40.json"),
    ("L116 pd34 ds w40",                  3.661e-02, "primary", "results/positional_polish/pd34_fiction_ds_w40.json"),
    ("L116 pd34 llama w40",               2.663e-01, "primary", "results/positional_polish/pd34_fiction_llama_w40.json"),
    ("L116 pd34 r1l8 w40",                8.105e-02, "primary", "results/positional_polish/pd34_fiction_r1l8_w40.json"),
    ("L44v2 pooling max arm",             2.900e-03, "primary", "results/pooling_falsifier/Qwen2.5-1.5B_v2.json"),
    ("L44v2 pooling last-token arm",      2.820e-01, "primary", "results/pooling_falsifier/Qwen2.5-1.5B_v2.json"),
    ("L24 biber_CONT fair, ladder",       1.700e-03, "primary", "results/fair_features/summary.json"),
    ("L24 biber_CONT fair, ladder2",      4.490e-07, "primary", "results/fair_features/summary.json"),
    ("L24 biber_COND fair, ladder3",      1.590e-13, "primary", "results/fair_features/summary.json"),
    ("L24 biber_CONT fair, ladder3",      5.290e-03, "primary", "results/fair_features/summary.json"),
    ("L24 biber_PHC fair, ladder3",       7.100e-05, "primary", "results/fair_features/summary.json"),
    ("L19 echo restriction, ladder2",     3.068e-01, "primary", "results/spec_recovery/ladder2_noecho.json"),
    ("L28 gpt2-medium, ladder",           3.246e-05, "primary", "results/induction_v2/ladder_gpt2-medium.json"),
    ("L28 gpt2-medium, ladder2",          4.623e-08, "primary", "results/induction_v2/ladder2_gpt2-medium.json"),
    ("L28 gpt2-medium, ladder3",          8.486e-04, "primary", "results/induction_v2/ladder3_gpt2-medium.json"),
    ("L28 SmolLM2, ladder3",              9.441e-03, "primary", "results/induction_v2/ladder3_SmolLM2-360M.json"),
    ("L28 Qwen-0.5B, ladder3",            2.547e-03, "primary", "results/induction_v2/ladder3_Qwen2.5-0.5B.json"),
    ("L28 gpt2-large, ladder",            8.601e-05, "primary", "results/induction_v2/ladder_gpt2-large.json"),
    ("L28 gpt2-large, ladder2",           2.291e-06, "primary", "results/induction_v2/ladder2_gpt2-large.json"),
    ("L28 pythia-410m, ladder3",          3.029e-03, "primary", "results/induction_v2/ladder3_pythia-410m.json"),
    ("L32 nomaker specrec wins",          6.100e-03, "primary", "results/spec_recovery/nomaker_control.json"),
    ("L33 provenance framing, ratio",     5.588e-09, "primary", "results/provenance_framing/ladder2.json"),
    ("ladder: tentative_rate vs rung",    0.0133,    "primary", "results/ladder/ladder.json"),
    ("ladder: exclusive_rate vs rung",    0.0917,    "primary", "results/ladder/ladder.json"),
    ("ladder: TTR vs rung",               1e-5,      "primary", "results/ladder/ladder.json"),
    ("ladder: scale_gain vs rung",        1e-5,      "primary", "results/ladder/ladder.json"),
    ("layer ratio vs rung (THE ONE)",     0.0529,    "primary", "results/layer_ratio/layer_ratio.json"),
    ("layer ratio human vs machine",      1.96e-15,  "primary", "results/shuffle_sweep/VERDICT.md"),
    ("causal_rate transfer: vs rich",     0.0011,    "primary", "results/rung_minus1/VERDICT.md"),
    ("causal_rate transfer: vs thin",     0.025,     "primary", "results/rung_minus1/VERDICT.md"),
    ("causal_rate transfer: vs averaged", 0.069,     "primary", "results/rung_minus1/VERDICT.md"),
    ("diversity: career vs breadth",      0.65,      "primary", "results/diversity/VERDICT.md"),
    ("diversity: sign test",              0.62,      "primary", "results/diversity/VERDICT.md"),

    # ── CONTROL: run to invalidate our own measures. Excluded from the family. ─────────────────
    ("C2 layer ratio vs word count",      0.0102,    "control", "results/layer_ratio/VERDICT_CONTROL.md"),
    ("C3 register: half A vs half B",     0.0033,    "control", "results/layer_ratio/VERDICT_CONTROL.md"),
    ("ladder void: rung vs length",       0.0037,    "control", "results/ladder/VERDICT.md"),
    ("sweep: sentence-shuffled gap",      1.97e-14,  "control", "results/shuffle_sweep/VERDICT.md"),
    ("sweep: word-shuffled gap",          5.83e-16,  "control", "results/shuffle_sweep/VERDICT.md"),
]


def bh(ps: list[float]) -> list[float]:
    """Benjamini-Hochberg adjusted p-values (step-up, monotone-enforced)."""
    n = len(ps)
    order = sorted(range(n), key=lambda i: ps[i])
    adj = [0.0] * n
    prev = 1.0
    for rank, i in enumerate(reversed(order), start=1):
        k = n - rank + 1
        prev = min(prev, ps[i] * n / k)
        adj[i] = prev
    return adj


def by(ps: list[float]) -> list[float]:
    """Benjamini-Yekutieli: BH scaled by the harmonic number. Valid under arbitrary dependence."""
    n = len(ps)
    c = sum(1.0 / k for k in range(1, n + 1))
    return [min(1.0, p * c) for p in bh(ps)]


def report(fam: list[tuple], title: str) -> tuple[list[dict], dict]:
    ps = [t[1] for t in fam]
    a_bh, a_by = bh(ps), by(ps)
    print(f"\n{'=' * 82}\n{title}  (n = {len(fam)})\n{'=' * 82}")
    print(f"{'test':<36}{'raw p':>11}{'BH':>11}{'BY':>11}  verdict")
    print("-" * 82)
    rows = []
    for (name, p, kind, src), b, y in sorted(zip(fam, a_bh, a_by), key=lambda z: z[0][1]):
        mark = ("survives" if y < 0.05 else
                "SURVIVES BH ONLY" if b < 0.05 else
                ">>> LOST" if p < 0.05 else "was never significant")
        print(f"{name:<36}{p:>11.2e}{b:>11.3f}{y:>11.3f}  {mark}")
        rows.append({"test": name, "kind": kind, "p_raw": p, "p_bh": b, "p_by": y,
                     "sig_raw": p < 0.05, "sig_bh": b < 0.05, "sig_by": y < 0.05,
                     "source": src})
    summ = {"n": len(fam),
            "n_sig_raw": sum(r["sig_raw"] for r in rows),
            "n_sig_bh": sum(r["sig_bh"] for r in rows),
            "n_sig_by": sum(r["sig_by"] for r in rows),
            "expected_false_positives": round(0.05 * len(fam), 1),
            "lost_to_BY": [r["test"] for r in rows if r["sig_raw"] and not r["sig_by"]]}
    print(f"\nsignificant uncorrected {summ['n_sig_raw']:>3} | BH {summ['n_sig_bh']:>3} | "
          f"BY {summ['n_sig_by']:>3}   (expected false positives uncorrected: "
          f"{summ['expected_false_positives']})")
    if summ["lost_to_BY"]:
        print("LOST TO CORRECTION: " + "; ".join(summ["lost_to_BY"]))
    return rows, summ


def atlas_family() -> dict:
    """Check the separately registered descriptive family against the released table."""
    path = REPO / "results/phase_2_4_stage_15/WEEK9/ATL4-shelf-cells.csv"
    with path.open(encoding="utf8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    tested = []
    marked = 0
    for row in rows:
        if row["p"]:
            assert row["floor_only"] == "False" and row["q"]
            tested.append(row)
        else:
            assert not row["q"] and not row["fdr_mark"]
    for row, adjusted in zip(tested, by([float(r["p"]) for r in tested]), strict=True):
        assert math.isclose(adjusted, float(row["q"]), rel_tol=1e-12)
        assert (adjusted <= .10) == (row["fdr_mark"] == "True")
        marked += adjusted <= .10
    return {"source": path.relative_to(REPO).as_posix(), "method": "BY", "threshold": .10,
            "tested": len(tested), "marked": marked, "role": "descriptive atlas"}


def week21_family() -> dict:
    """Check the five registered leads apart from the earlier legacy families."""
    source = REPO / "results/phase_2_4_stage_15/WEEK21/WASH_VERIFIED.json"
    evidence = json.loads(source.read_bytes())
    plan = json.loads((REPO / "docs/design/stage-15/week21/REGISTRATION.json").read_bytes())
    names = plan["holm"]
    assert len(set(names)) == len(names) == plan["m"] == 5
    assert evidence["agreement"] and evidence["maximum_difference"] < 1e-8
    assert evidence["unit"] == "W21-WASH-TREE" and names[3] == evidence["unit"]
    assert evidence["draws"] == 2000 and evidence["minimum_atom"] == 189
    for mode in ["refit", "diagnostic"]:
        pair = evidence[mode]["probabilities"]
        assert len(pair) == 2 and all(0 < x <= 1 and math.isclose(x*2001, round(x*2001)) for x in pair)
    # Missing tests occupy their positions. Never treat them as observed nulls.
    raw = [max(evidence["refit"]["probabilities"]) if key == evidence["unit"] else 1. for key in names]
    corrected = [min(1., max(v * sum(q >= v for q in raw) for v in raw if v <= p)) for p in raw]
    assert raw == evidence["family_raw"] and corrected == evidence["family_holm"]
    return {"source": source.relative_to(REPO).as_posix(), "method": "Holm", "threshold": plan["alpha"],
            "family": names, "raw": raw, "adjusted": corrected, "unavailable_as_one": 4,
            "co_required": evidence["refit"]["probabilities"],
            "fixed_prediction_diagnostic": evidence["diagnostic"]["probabilities"]}


def week22_family() -> dict:
    """One step-one gate, four unavailable leads, no contingent substitutions."""
    source = REPO / "results/phase_2_4_stage_15/WEEK22/RELEASED.json"
    data = json.loads(source.read_bytes())
    plan = json.loads((REPO / "docs/design/stage-15/week22/REGISTRATION.json").read_bytes())
    family = data["parity"]
    assert family["family"] == plan["family"] and len(set(plan["family"])) == plan["m"] == 5
    assert family["unavailable"] == plan["family"][1:] and family["maximum_error"] < 1.e-12
    ps = []
    for name, control in (("bri", "os-bri-common"), ("sun", "os-sun")):
        x = data["model"][name]
        assert x["draws"] == 2000 and 0 < x["p"] <= 1
        assert math.isclose(2001*x["p"], round(2001*x["p"]))
        ok = data["depth"][control]["passed"] and x["rank"] <= 2 and x["peak"] > 2.8 and x["lower"] > 0
        ps.append(x["p"] if ok else 1.)
        assert ps[-1] == x["gated"]
    raw = [min(1., max(4*sorted(ps+[1.]*3)[1], 2*min(ps[0], 1.)))] + [1.]*4
    adjusted = [min(1., max(v * sum(x >= v for x in raw) for v in raw if v <= p)) for p in raw]
    assert raw == family["probabilities"] and adjusted == family["adjusted"]
    return {"source": source.relative_to(REPO).as_posix(), "method": "Holm", "threshold": plan["alpha"],
            "family": plan["family"], "raw": raw, "adjusted": adjusted, "unavailable_as_one": 4,
            "scope": "Aspect divergence only. No mechanism selection.", "cohort_gates": ps}


def main() -> None:
    fam = [t for t in TESTS if t[2] == "primary"]
    ps = [t[1] for t in fam]
    a_bh, a_by = bh(ps), by(ps)

    print(f"{len(TESTS)} tests collected; {len(fam)} in the correction family "
          f"(controls excluded, see module docstring)\n")
    print(f"{'test':<36}{'raw p':>11}{'BH':>11}{'BY':>11}  verdict")
    print("-" * 82)
    rows = []
    for (name, p, _, src), b, y in sorted(zip(fam, a_bh, a_by), key=lambda z: z[0][1]):
        keep_raw = p < 0.05
        keep_bh = b < 0.05
        keep_by = y < 0.05
        mark = ("survives" if keep_by else
                "SURVIVES BH ONLY" if keep_bh else
                ">>> LOST" if keep_raw else "was never significant")
        print(f"{name:<36}{p:>11.2e}{b:>11.3f}{y:>11.3f}  {mark}")
        rows.append({"test": name, "p_raw": p, "p_bh": b, "p_by": y,
                     "sig_raw": keep_raw, "sig_bh": keep_bh, "sig_by": keep_by, "source": src})

    n_raw = sum(r["sig_raw"] for r in rows)
    n_bh = sum(r["sig_bh"] for r in rows)
    n_by = sum(r["sig_by"] for r in rows)
    lost = [r["test"] for r in rows if r["sig_raw"] and not r["sig_by"]]

    print("\n" + "=" * 82)
    print(f"significant at p<0.05 uncorrected : {n_raw} of {len(fam)}")
    print(f"                    after BH      : {n_bh}")
    print(f"                    after BY      : {n_by}   <- the honest one")
    print(f"expected false positives, uncorrected: {0.05 * len(fam):.1f}")
    if lost:
        print("\nLOST TO CORRECTION:")
        for t in lost:
            print(f"  - {t}")
    print("=" * 82)

    # ── the curator's position, run as a sensitivity analysis rather than argued about ─────────
    ctrl = [t for t in TESTS if t[2] == "control"]
    rows_c, summ_c = report(ctrl, "CONTROLS, corrected — the curator's position")
    rows_all, summ_all = report([t for t in TESTS if t[2] in ("primary", "control")],
                                "EVERYTHING IN ONE FAMILY — the most conservative reading")

    print("\n" + "=" * 82)
    print("DOES THE CHOICE OF FAMILY CHANGE ANY CONCLUSION?")
    print("=" * 82)
    by_prim = {r["test"]: r["sig_by"] for r in rows}
    flips = [r["test"] for r in rows_all
             if r["kind"] == "primary" and by_prim.get(r["test"]) != r["sig_by"]]
    if flips:
        print("  Conclusions that FLIP when controls join the family:")
        for t in flips:
            print(f"    - {t}")
    else:
        print("  No primary conclusion changes. The disagreement about family membership is")
        print("  real but does not move a single verdict, so it can be recorded and set aside.")
    ctrl_lost = summ_c["lost_to_BY"]
    print(f"\n  Controls that would stop firing if corrected: "
          f"{', '.join(ctrl_lost) if ctrl_lost else 'none'}")
    if not ctrl_lost:
        print("  -> every control that killed a measure would still kill it under correction.")
        print("     So the argument is moot on this data, whichever side is right in principle.")

    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "multiplicity.json").write_text(json.dumps(
        {"primary": {"summary": {"n_family": len(fam), "n_sig_raw": n_raw, "n_sig_bh": n_bh,
                                 "n_sig_by": n_by, "lost_to_correction": lost}, "tests": rows},
         "controls_corrected": {"summary": summ_c, "tests": rows_c},
         "all_one_family": {"summary": summ_all, "tests": rows_all},
         "primary_conclusions_that_flip": flips,
         "controls_that_would_stop_firing": ctrl_lost, "week9_diary_atlas": atlas_family(),
         "week21_holm": week21_family(), "week22_holm": week22_family()}, indent=2),
        encoding="utf-8", newline="\n")
    print(f"\nwrote {(RESULTS / 'multiplicity.json').relative_to(REPO)}")


if __name__ == "__main__":
    main()
