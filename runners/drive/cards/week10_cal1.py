"""CAL1. Calibrate the registered diagonal on invented writers at TOP1's released shape.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS sections 3-5. Under the null
a false diagonal survives only at its measured false-call rate. Under the
alternative, increasing a correctly paired driver should raise recovery.
Verdict bands, exhaustive: above one tenth of shuffled verdicts met is void.
An eligible interval above the registered positive band is met; one entirely
below the margin can be missed. All other comparisons are undecided.
The calibration includes the five pair comparisons, the pooled diagonal
and assignment, with every planted and counterexample world retained. A
missing four-in-five crossing yields no calibrated margin for that reliability.
"""
import importlib
from pathlib import Path

import numpy as np
from . import week10_bundle as bundle
from runners.stage14.common import atomic, filehash, read

UNIT = "TRN1-cal"
COUNT = 868
ROUNDS = 100
REPS = 20


def design(unit):
    if unit.startswith("CAL1-GAP1-"):
        from . import week10_gap1 as gap
        return gap.design(unit)
    if unit.startswith("CAL1-STR1-"):
        from . import week10_stress_cal as stress
        return stress.design(unit)
    if unit.startswith("CAL1-PID1-"):
        from . import week10_pid_cal as pid
        return pid.design(unit)
    if unit in ("SPM1-0040-cal","SPM1-0039-cal"):
        from . import week10_spm_cal as spm
        spec=spm.design(unit)
        spec["inputs"].append(Path(spm.__file__))
        return spec
    if unit != UNIT:
        raise ValueError("Unknown calibration")
    files = bundle.materialize()
    paths = [bundle.BASE / p for p in ("pf_trait_need.py","ops/op_trait_need.py","ops/op_topics.py")]
    return dict(inputs=paths, expected={p:files[p] for p in paths}, source="constructed-writers",
                peak=1.5, cap=60000, operations=["execute"])


def fixture():
    from . import week10_gap1 as gap
    assert gap.fixture()
    from . import week10_stress_cal as stress
    assert stress.fixture()
    from . import week10_pid_cal as pid
    assert pid.fixture()
    from . import week10_spm_cal as spm
    source_shape_checks=spm.fixture()
    bundle.operator("trait_need")
    pf = importlib.import_module("pf_trait_need")
    vectors, people, traits, marks, _ = pf.make(np.random.default_rng(41),18,12,"NONE",0.,0.3)
    assert vectors.shape == (216,16) and marks.shape == (216,5) and traits.shape == (18,5)
    assert np.array_equal(np.bincount(people),np.full(18,12))
    return dict(**source_shape_checks,invented=True, passed=True, production_shape=[COUNT,ROUNDS], replications=REPS)


def run(unit, directory, mode):
    if unit.startswith("CAL1-GAP1-"):
        from . import week10_gap1 as gap
        return gap.run(unit, directory, mode)
    if unit.startswith("CAL1-STR1-"):
        from . import week10_stress_cal as stress
        return stress.run(unit, directory, mode)
    if unit.startswith("CAL1-PID1-"):
        from . import week10_pid_cal as pid
        return pid.run(unit, directory, mode)
    if unit in ("SPM1-0040-cal","SPM1-0039-cal"):
        from . import week10_spm_cal as spm
        return spm.run(unit,directory,mode)
    if unit != UNIT or mode != "execute":
        raise ValueError("Unknown operation")
    bundle.operator("trait_need")
    pf = importlib.import_module("pf_trait_need")
    cells = []
    for ci, (shape, world, size, rel) in enumerate(pf.cells()):
        if shape != "SEALED":
            continue
        samples = []
        atlas_kind = {"ATLAS_SAME":"SAME","ATLAS_HALF":"HALF"}.get(world)
        for rep in range(REPS):
            checkpoint = directory / f"made-{ci}-{rep}.json"
            if not checkpoint.exists():
                V, person, trait, marks, atlas = pf.make(np.random.default_rng([41,3,ci,rep]),
                                        COUNT,ROUNDS,world,size,rel,atlas_kind)
                res = pf.op.run(V,person,trait,marks=None if atlas_kind else marks, atlas=atlas,
                                k=32,direct=False,seed=1000*ci+rep,**pf.OPK)
                route = res["topic"]
                kinds = [f"pair_{i}" for i in range(5)] + ["diagonal","assignment"]
                verdicts = {k:pf.op.verdict(res,k,m=pf.M_ASSIGN if k=="assignment" else pf.M_PAIR,
                                            route="topic")["verdict"] for k in kinds}
                selected = {k:route[k] for k in ("contrast_all","table","assignment","split_half","shuffles")}
                atomic(checkpoint,dict(route=selected,verdicts=verdicts))
            sample = read(checkpoint)
            samples.append((sample["route"],sample["verdicts"]))
        metrics = {k:float(v) for k,v in pf.summarize(samples).items()}
        cells.append(dict(cell=ci,world=world,size=size,reliability=rel,metrics=metrics))
        atomic(directory/"CALIBRATION_PROGRESS.json",dict(complete_cells=len(cells)))
    margins = {}
    for rel in (0.3,0.1):
        passing = sorted((r for r in cells if r["world"]=="DIAG" and r["reliability"]==rel
                          and r["metrics"]["DIAG_MET"]>=0.8),key=lambda r:r["size"])
        margins[str(rel)] = None if not passing else dict(size=passing[0]["size"],
                                           contrast=passing[0]["metrics"]["MED_CALL"])
    atomic(directory/"execute_SUMMARY.json",dict(unit=unit,writers=COUNT,rounds=ROUNDS,
           worlds_per_cell=REPS,cells=cells,margins=margins,primary_reliability=0.3))


def check(unit,directory):
    if unit.startswith("CAL1-GAP1-"):
        from . import week10_gap1 as gap
        return gap.check(unit,directory)
    if unit.startswith("CAL1-STR1-"):
        from . import week10_stress_cal as stress
        return stress.check(unit,directory)
    if unit.startswith("CAL1-PID1-"):
        from . import week10_pid_cal as pid
        return pid.check(unit, directory)
    if unit in ("SPM1-0040-cal","SPM1-0039-cal"):
        from . import week10_spm_cal as spm
        return spm.check(unit,directory)
    bundle.operator("trait_need")
    pf = importlib.import_module("pf_trait_need")
    path = directory/"execute_SUMMARY.json"
    summary = read(path)
    expected={i for i,cell in enumerate(pf.cells()) if cell[0]=="SEALED"}
    if (summary["unit"]!=unit or {r["cell"] for r in summary["cells"]}!=expected
            or any(r["metrics"]["SH_N"]!=REPS*pf.OPK["n_shuffle"] for r in summary["cells"])):
        raise ValueError("Incomplete invented-world calibration")
    return {path.name:filehash(path)}
