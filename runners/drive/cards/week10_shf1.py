"""Describe standing and feeling on interaction prompts in the two status diaries.

DESIGN CHECK. A level association can arise with no temporal carry. A fall and
a feeling that influences the next rating can give the same lag asymmetry.
Keep both descriptive. A reversed pride comparison or compressing clock gaps
would change their meaning. The fixture checks the sign and missing items.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from runners.stage14.common import atomic, filehash, read
from . import week10_bundle as bundle, week9_r40_status_clock as clock
from .week9_r40_diaries import items, clocks

NEG = ["status_criticised", "status_ignored", "status_upstaged", "status_sidelined"]
POS = ["status_admired", "status_respected"]


def spec(unit):
    card, member, feeling = unit.split("-")
    if card != "SHF1" or member not in ("0056", "0057") or feeling not in ("ashamed", "proud"):
        raise ValueError(unit)
    return member, "int_"+feeling


def design(unit):
    member, feeling = spec(unit)
    _, _, paths, pins = items.binding(member, [*NEG,*POS,feeling])
    operator = bundle.BASE/"ops/op_pid.py"
    pins[operator] = bundle.materialize()[operator]
    return dict(inputs=[*paths,operator,*[Path(m.__file__) for m in (bundle,clock,clock.diary,clocks)]],
                expected=pins, operations=["execute"], cap=11500, peak=2.5,
                source="Reviewed openESM "+member+" interaction ratings and answered-prompt clock")


def shortfall(frame, feeling):
    score = frame[NEG].mean(axis=1,skipna=False)-frame[POS].mean(axis=1,skipna=False)
    return score if feeling=="int_ashamed" else -score


def rank_corr(x,y):
    if len(x)<3 or np.ptp(x)==0 or np.ptp(y)==0:
        return None
    return float(np.corrcoef(rankdata(x),rankdata(y))[0,1])


def fixture():
    f=pd.DataFrame({k:[4.,2.] for k in NEG}|{k:[1.,1.] for k in POS})
    f.loc[1,NEG[0]]=np.nan
    assert shortfall(f,"int_ashamed")[0]==3 and shortfall(f,"int_proud")[0]==-3
    assert pd.isna(shortfall(f,"int_ashamed")[1])
    assert np.isclose(rank_corr([1,2,3],[3,2,1]),-1) and rank_corr([1,1,1],[1,2,3]) is None
    return clock.fixture() | dict(standing_sign=True,complete_composite=True,rank_with_ties=True)


def describe(f):
    paired=f[["id","z","y"]].dropna()
    groups=paired.groupby("id",sort=True)
    means=groups[["z","y"]].mean()
    centered=paired[["z","y"]]-groups[["z","y"]].transform("mean")
    within=centered.assign(zy=centered.z*centered.y, zz=centered.z**2).groupby(paired.id)[["zy","zz"]].sum()
    x,y=means.z.to_numpy(),means.y.to_numpy()
    rng=np.random.default_rng(41)
    products, squares=within.zy.to_numpy(),within.zz.to_numpy()
    slopes, ranks=[],[]
    for _ in range(2000):
        if not len(x):
            break
        draw=rng.integers(len(x),size=len(x))
        den=squares[draw].sum()
        if den>0:
            slopes.append(products[draw].sum()/den)
        rho=rank_corr(x[draw],y[draw])
        if rho is not None:
            ranks.append(rho)
    def interval(est,draws):
        lo,hi=np.quantile(draws,[.025,.975]).tolist() if draws else (None,None)
        return dict(est=est,lo=lo,hi=hi,valid_draws=len(draws))
    return dict(people=len(x),prompts=len(paired),
                within=interval(float(products.sum()/squares.sum()) if squares.sum()>0 else None,slopes),
                between=interval(rank_corr(x,y),ranks))


def run(unit,directory,mode):
    if mode!="execute":
        raise ValueError(mode)
    member,feeling=spec(unit)
    fields=[*NEG,*POS,feeling]
    path=items.binding(member,fields)[0]
    raw=pd.read_csv(path,sep="\t",usecols=[*clocks.CLOCKS,"interaction",*fields],dtype={"id":str})
    f=clock.prepare(raw,fields,items.BOUNDS[member])
    eligible=pd.to_numeric(raw.loc[f.index,"interaction"],errors="coerce").eq(1)
    f=f.assign(z=shortfall(f,feeling).where(eligible),y=f[feeling].where(eligible))
    pid=pd.factorize(f.id,sort=True)[0]
    params=dict(target="same",window=2,skip=1,m=.003,B=2000,n_shuffle=200,seed=41)
    fit=bundle.operator("pid").run(pid,f.prompt_order.to_numpy(),f.z.to_numpy(),f.y.to_numpy(),**params)
    atomic(directory/"execute_SUMMARY.json",dict(unit=unit,descriptive_only=True,
           choices="All six standing ratings required. Keep every validated answered-prompt position; noninteraction prompts have missing ratings. Resample whole people.",
           levels=describe(f),counts=fit["counts"],total=fit["gain"]["I2_minus_mirror"],
           shuffled=fit["shuffles"]["total_adds_skip"],lag=fit["lag1_asym"]))


def check(unit,directory):
    path=directory/"execute_SUMMARY.json"
    v=read(path)
    if v["unit"]!=unit or v["descriptive_only"] is not True or v["counts"]["B"]!=2000 or v["counts"]["window"]!=2:
        raise ValueError("Invalid SHF1 summary")
    return {path.name:filehash(path)}
