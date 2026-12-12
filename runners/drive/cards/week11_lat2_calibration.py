"""Source-matched pf_cells table 1 for the two registered 0056 Neuroticism pairs.

DESIGN CHECK (2026-12-12). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: Under no pair-specific signal, unequal item
reliability and floor use can make the raw contrast positive. Carry those answer
distributions into the simulator and raise the margin to the larger of .05 and
the 95th percentiles of the null raw and corrected estimates. Under the alternative, a planted FEEL or
NEED signal should raise its own directional pass rate. Low recovery makes a
negative reading uninformative. Shared response or halo can inflate null passes.
Verdict bands per arm, exhaustive: a null pass rate above .10, or recovery under
.50 at the smallest directional planting, limits the empirical arm to description.
Missing correction or margin is void. For calibrated arms retain the operator's
met, missed, undecided and shuffle-void outcomes and the number of worlds in each.
"""
from pathlib import Path
import sys
import tempfile

import numpy as np
import pandas as pd

from runners.stage14.common import atomic, filehash, read
from . import week11_bundle as bundle, week11_cal4 as base, week11_cal4_cells as prior
from . import week11_lat2_cells as cells

UNIT = "CAL4-TRC1-0056"
PARENT = "LAT2-cells-0056"
# The two calibration pairs use slots 0 and 1 in the original four-pair simulator.
# Slots 2 and 3 have the same response shapes and are not independent replications.
LABELS = ["Stress"]*4 + ["FEAR","SADNESS","FEAR","SADNESS"]


def design(unit):
    if unit != UNIT:
        raise ValueError(unit)
    d = cells.design(PARENT)
    d["inputs"] += [Path(cells.__file__),Path(base.__file__),Path(prior.__file__),Path(prior.src.__file__),
                    bundle.BASE/"pf_cells.py", Path(bundle.gear.AUTHORITY).parent/"LAT2_CALIBRATION.md"]
    d.update(requires=[PARENT],cap=80000,peak=3.,source="Invented table-1 worlds at the observed OpenESM 0056 activity-form shape")
    return d


def shape():
    diary, static = cells.sources("0056")
    marks = list(cells.FIELDS["0056"])
    f = pd.read_csv(diary, sep="\t", usecols=["id","day","interaction",*marks], dtype={"id":str})
    t = pd.read_csv(static, usecols=["id_for_merging",*cells.ITEMS], dtype={"id_for_merging":str})
    z, values, ids, day = cells.inputs("0056",f,cells.baseline("0056",t))
    measured = read(bundle.gear.ROOT/PARENT/"execute_SUMMARY.json")
    if (len(z),int(z.count()),len(day)) != (measured["source_people"],measured["people_with_baseline"],measured["dated_prompts"]):
        raise ValueError("Calibration roster differs from the empirical table")
    present = np.isfinite(z.to_numpy(float))
    values.columns = ["Stress","FEAR","SADNESS"]
    components = {}
    for field,label in zip(marks,values.columns):
        valid = present[ids] & values[label].notna().to_numpy()
        if int(valid.sum()) != measured["support"][field]["dated_ratings"]:
            raise ValueError("Calibration mark count differs from parent")
        components[label] = [prior.src.hist(values.loc[valid,label])]
    return dict(N=len(z), pid=ids,day=day, labels=LABELS, mask=values[LABELS].notna().to_numpy(),
                trait_present=np.repeat(present[:,None],4,axis=1), components=components)


def simulator(directory, sh):
    # Keep the twelve artificial auxiliary items as supplied. Only the registered
    # unadjusted pairs are read, so those items are never surrogate observations.
    edits = prior.edits(sh)
    if "marks[:, 8 + k]" not in edits[-1][0]:
        raise ValueError("Unexpected auxiliary item patch")
    script=base.copyedit(bundle.BASE/"pf_cells.py",directory,edits[:-1])
    sys.path.insert(0,str(bundle.BASE/"ops"))
    mod=base.load("w11_lat2_cells_calibration",script)
    mod.SOURCE=sh
    return mod


def fixture():
    ids = np.repeat(np.arange(12),8)
    sh=dict(N=12,pid=ids,day=np.tile(np.arange(8),12),labels=LABELS,mask=np.ones((96,8),bool),
            trait_present=np.ones((12,4),bool),components={label:[prior.src.hist([1,2,4,6])] for label in set(LABELS)})
    sh["mask"][0,4]=False
    sh["trait_present"][3,:]=False
    with tempfile.TemporaryDirectory() as tmp:
        mod=simulator(Path(tmp),sh)
        traits,marks,people,days,_=mod.simulate(np.random.default_rng(42),0,.3,0,False)
        assert traits.shape==(12,4) and np.isnan(traits[3]).all()
        assert np.array_equal(np.isfinite(marks[:,:8]),sh["mask"])
        assert np.array_equal(days,sh["day"]) and np.array_equal(people,ids)
    return dict(two_separate_marginal_pairs=True,source_response_mask=True,day_parity=True,missing_trait=True)


def run(unit, directory, mode):
    if unit!=UNIT or mode!="execute":
        raise ValueError((unit,mode))
    sh=shape()
    mod=simulator(directory,sh)
    def world(i, rep):
        path=directory/f"world-{i}-{rep}.json"
        if not path.exists():
            name,h,cn,cf,shared=mod.WORLDS[i]
            tr,mk,ids,days,_=mod.simulate(np.random.default_rng([42,301,i,rep]),h,cn,cf,shared)
            fit=mod.O.run(tr,mk,person=ids,day=days,pairs=mod.pairs_list(),B=mod.B_RUN,n_perm=40,
                          n_shuffle=8 if rep<3 else 0,B_shuffle=100,seed=rep,trait_names=mod.NTR)
            atomic(path,fit)
        return read(path)
    nulls={"NONE","HALO","EQUAL","SHARED"}
    estimates=[{"raw":[], "corrected":[]} for _ in range(4)]
    for i,(name,*_) in enumerate(mod.WORLDS):
        if name not in nulls: continue
        for rep in range(mod.NREP):
            fit=world(i,rep)
            for j,dist in enumerate(estimates):
                for tag in dist:
                    x=fit["pairs"][j].get(tag)
                    if x and x["est"] is not None: dist[tag].append(x["est"])
    margins=[max(.05,*[float(np.quantile(v,.95)) for v in d.values()]) if all(d.values()) else None for d in estimates]
    rows=[]
    for i,(name,*_) in enumerate(mod.WORLDS):
        counts=[dict.fromkeys(("met","missed","undecided","void"),0) for _ in margins]
        for rep in range(mod.NREP):
            fit=world(i,rep)
            for j,margin in enumerate(margins):
                value=fit["pairs"][j].get("corrected")
                outcome="void" if margin is None or not value or value["lo"] is None else mod.O.verdict(fit,"larger",m=margin,pair=j)["verdict"]
                counts[j][outcome]+=1
        rows.extend(dict(world=name,pair_index=j,worlds=mod.NREP,counts=c) for j,c in enumerate(counts))
    atomic(directory/"execute_SUMMARY.json",dict(unit=unit,people=sh["N"],prompts=len(sh["pid"]),margins=margins,
           pairs=["FEAR minus Stress","Stress minus FEAR","SADNESS minus Stress","Stress minus SADNESS"],
           worlds=rows, diff_sha256=filehash(directory/"pf_cells.py.diff"),
           limit="The two calibrations are marginal. Their simulated trait slots are independent. The two empirical comparisons share one baseline score."))


def check(unit,directory):
    p=directory/"execute_SUMMARY.json";r=read(p)
    if unit!=r["unit"] or len(r["worlds"])!=44 or not all(sum(x["counts"].values())==x["worlds"] for x in r["worlds"]):
        raise ValueError("Incomplete simulated calibration")
    return {f.name:filehash(f) for f in (p,directory/"pf_cells.py.diff")}
