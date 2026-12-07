"""Link stable baseline traits to repeatable personal slopes in diary 0057.

DESIGN CHECK (2026-12-07). Lessons read: LESSONS §§2–5, and CONTROLS §1.
Under the null a trait row shuffled among people has no systematic tie to
personal slopes. Under the alternative that tie exceeds the trait-shuffle
band and its whole-person interval clears zero in the same direction.
Sharing items between an outcome and its predictors can increase correlations
by construction. The three outcome items are absent from every need mark.
Verdict bands are exhaustive: the operator decides whether each slope repeats.
An ineligible or nonrepeating slope supplies no trait interpretation. Supported
correlations have descriptive directions only; above one tenth shuffled
passes voids that cell. Constant inputs have no rank interval.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import atomic, filehash, read
from . import week10_trd1 as levels, week7_answered_v1 as clocks

FEELINGS = ("int_sad", "int_angry", "int_ashamed")
DOMAINS = list(levels.DOMAINS)
UNIT = "TRD1-slopes"
PARENT = "TRD1-levels-routing1"


def design(unit):
    if unit != UNIT:
        raise ValueError(unit)
    info = levels.design(PARENT)
    operator = levels.bundle.BASE / "ops/op_person_slopes.py"
    info["expected"][operator] = levels.bundle.materialize()[operator]
    note = levels.NOTE.with_name("TRD1_SLOPES_BINDING.md")
    return dict(info, inputs=[*info["inputs"], operator, note, Path(levels.__file__), Path(clocks.__file__), Path(clocks.utc_seconds.__code__.co_filename)],
                cap=24000, requires=[PARENT])


def halves(days):
    # Keep a study day on one side, including a day with only ineligible prompts.
    by_day = days.groupby("id", sort=False)["day"].rank(method="dense")
    width = by_day.groupby(days["id"], sort=False).transform("max")
    return by_day.gt(np.ceil(width / 2)).astype(int)


def outcome(frame):
    if set(FEELINGS) & set(levels.RATINGS):
        raise ValueError("Outcome overlaps a need item")
    return levels.bounded(frame, list(FEELINGS), 6).mean(axis=1, skipna=False)


def association_table(slope, traits, repeats, B=2000, copies=200):
    op = levels.bundle.operator("trait_need")
    rng = np.random.default_rng([41, 7])
    n = len(traits)
    if n < 10:
        return []
    # Share one person-level resample and intact trait-row permutation per draw
    # across the table. The source roster is complete on all five domains.
    draw = rng.integers(0,n,(B,n))
    weights = np.bincount((draw + n*np.arange(B)[:,None]).ravel(),minlength=B*n).reshape(B,n)
    estimator = op._Cells(slope, weights)
    estimate = estimator.point(traits)
    lo,hi = np.nanpercentile(estimator.boot(traits), [2.5,97.5],axis=0)
    ref = np.stack([rng.permutation(n) for _ in range(200)])
    ref_lo,ref_hi = np.nanpercentile(estimator.perm(traits,ref),[2.5,97.5],axis=0)
    def passes(x,l,h):
        return ((l>0)&(x>ref_hi))|((h<0)&(x<ref_lo))
    counts = np.zeros(estimate.shape,dtype=int)
    eligible = np.array([v["verdict"]=="met" for v in repeats])
    for _ in range(copies):
        permuted = traits[rng.permutation(n)]
        point = estimator.point(permuted)
        # A trait shuffle cannot change the within-person slope repeatability.
        # When no column is eligible no shuffled association can pass.
        if eligible.any():
            lower,upper=np.nanpercentile(estimator.boot(permuted),[2.5,97.5],axis=0)
            counts += passes(point,lower,upper) & eligible
    records = []
    for i,trait in enumerate(DOMAINS):
        for j,need in enumerate(levels.NEEDS):
            entry=dict(trait=trait,need=need,n=n,shuffles=copies,shuffled_passes=int(counts[i,j]),
                       repeat=repeats[j]["verdict"],reading="slope did not qualify")
            if eligible[j]:
                values = [estimate[i,j],lo[i,j],hi[i,j],ref_lo[i,j],ref_hi[i,j]]
                if np.isfinite(values).all():
                    entry.update(estimate=float(values[0]),interval=list(map(float,values[1:3])),
                                 shuffle_band=list(map(float,values[3:])),reading="descriptive")
                    if counts[i,j] > copies/10:
                        entry["reading"]="void on shuffle control"
                else:
                    entry["reading"]="undefined rank comparison"
            records.append(entry)
    return records


def fixture():
    days=pd.DataFrame({"id":["b","a","a","a","a","b"],"day":[3,1,1,4,9,1]})
    assert halves(days).tolist()==[1,0,0,0,1,0]
    f=pd.DataFrame([[1,2,3],[3,None,5]],columns=FEELINGS)
    assert outcome(f).iloc[0]==2 and pd.isna(outcome(f).iloc[1])
    rng=np.random.default_rng(71)
    people=np.repeat(np.arange(72),32)
    part=np.tile(np.repeat([0,1],16),72)
    coef=rng.normal(size=(72,4))
    x=rng.normal(size=(len(people),4))
    y=(x*coef[people]).sum(axis=1)+rng.normal(scale=.02,size=len(people))
    op=levels.bundle.operator("person_slopes")
    fit=op.run(y,x,people,part,B=30,seed=41)
    ids=np.array(fit["people"]["ids"])
    raw=np.array(fit["people"]["slope_raw"]).T
    gates=[op.verdict(fit,"slope_"+str(j),"repeats") for j in range(4)]
    assert all(v["verdict"]=="met" for v in gates)
    trait=np.column_stack([coef[ids],rng.normal(size=len(ids))])
    gates[1]=dict(verdict="missed")
    table=association_table(raw,trait,gates,B=30,copies=4)
    assert len(table)==20 and table[0]["estimate"]>.9
    assert all("estimate" not in z for z in table if z["need"]=="Respect")
    return dict(clock_halves=True,disjoint_complete_outcome=True,planted_person_slopes=True,withheld_unrepeatable=True)


def run(unit,directory,mode):
    if unit!=UNIT or mode!="execute":
        raise ValueError(unit)
    b,d,_=levels.sources()
    static=pd.read_csv(b,usecols=["id_for_merging",*levels.BASELINE],dtype={"id_for_merging":str})
    scores=levels.traits(static.set_index("id_for_merging"))
    columns=[*clocks.CLOCKS,"interaction",*levels.RATINGS,*FEELINGS]
    frame=pd.read_csv(d,sep="\t",usecols=columns,dtype={"id":str},low_memory=False)
    order,clock_counts=clocks.chronology(frame[list(clocks.CLOCKS)],include_validity=True)
    valid=frame.loc[order.index[order.valid_clock]].copy()
    valid["day"]=pd.to_numeric(valid.day,errors="raise")
    half=halves(valid)
    bad=outcome(valid)
    shortfalls=levels.marks(valid)
    for need,upper in (("Competence",6),("Respect",5),("Belonging",6)):
        shortfalls[need]=upper-shortfalls[need]
    use=shortfalls.notna().all(axis=1) & bad.notna() & valid.id.isin(scores.dropna().index)
    code,keys=pd.factorize(valid.id[use],sort=True)
    result=dict(unit=unit,people=len(keys),prompts=int(use.sum()),clock_excluded_people=clock_counts["clock_excluded_people"])
    if len(keys)<10 or half[use].nunique()<2:
        result.update(disposition="insufficient clock-valid support",cells=[],repeats=[])
    else:
        op=levels.bundle.operator("person_slopes")
        fit=op.run(bad[use].to_numpy(),shortfalls.loc[use,list(levels.NEEDS)].to_numpy(),code,half[use].to_numpy(),B=2000,seed=41)
        repeats=[dict(need=need,**fit["repeat"]["slope_"+str(j)],**op.verdict(fit,"slope_"+str(j),"repeats")) for j,need in enumerate(levels.NEEDS)]
        index=np.array(fit["people"]["ids"],dtype=int)
        raw_slopes=np.asarray(fit["people"]["slope_raw"],dtype=float).T
        table=association_table(raw_slopes,scores.loc[keys.take(index),DOMAINS].to_numpy(),repeats)
        result.update(disposition="repeatability applied",counts=fit["counts"],repeats=repeats,cells=table)
    atomic(directory/"execute_SUMMARY.json",result)


def check(unit,directory):
    path=directory/"execute_SUMMARY.json"
    q=read(path)
    if q["unit"]!=unit or len(q["cells"]) not in (0,20):
        raise ValueError("Incomplete slope roster")
    for cell in q["cells"]:
        if cell["shuffles"]!=200 or ("estimate" in cell and cell["repeat"]!="met"):
            raise ValueError("Unqualified slope comparison")
    return {path.name:filehash(path)}
