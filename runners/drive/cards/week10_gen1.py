"""Registered fixed-rate nested and direct phone-game comparisons.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS sections 3-5. Under the null,
permuting the added columns within a play should preserve chance gains. Under
the alternative, a specific slope improves the original held-out prediction
and permuting it loses that gain. Verdict bands, exhaustive: more than 20 of
200 shuffled gains passing voids the test. Otherwise a positive lower bound
and gain at least .002 is met; an upper bound below .002 is missed; every
other difference is undecided. The extra second difference alone is descriptive.
"""
from pathlib import Path
import numpy as np

from . import week9_block2_game as game, week10_bundle as bundle
from runners.stage14.common import atomic, read, filehash

UNITS = ("GEN1-nested","GEN1-direct","GEN1-bands")


def design(unit):
    if unit not in UNITS:
        raise ValueError("Unknown fixed-rate comparison")
    original = game.design("SET4",20000,5.)
    members = bundle.materialize()
    extra = [bundle.BASE/"ops/op_model_compare.py",bundle.BASE/"pf_slope_power.py"]
    return dict(source=original["source"],inputs=[*original["inputs"],*extra],
                expected={**original["expected"],**{p:members[p] for p in extra}},
                cap=34000 if unit=="GEN1-bands" else 22000,peak=5.,operations=["execute"])


def features(standard):
    # The exact bundle helper computes differences between consecutive rated
    # trials inside a play. All sets share the same ten complete rating times.
    import pf_slope_power as pf
    diffs = np.stack([pf.columns(standard[:,:,j]) for j in range(3)],axis=2)
    return standard[:,2:],diffs[:,2:,:,1],diffs[:,2:,:,2]


def compare(unit, y, who, half, base, first, second):
    def flatten(x):
        return x.reshape(-1,x.shape[-1])
    op = bundle.operator("model_compare")
    if unit=="GEN1-direct":
        matrices=[np.stack([base[:,:,2],first[:,:,2],second[:,:,2]],axis=-1),base[:,:,2:3]]
        names=["derivatives","level"]
    else:
        matrices=[np.concatenate([base,first,second],axis=-1),np.concatenate([base,first],axis=-1),base]
        names=["standard_plus_both","standard_plus_slope","standard"]
    return op.run(y.ravel(),[flatten(x) for x in matrices],np.repeat(who,y.shape[1]),
                  np.repeat(half,y.shape[1]),names=names,B=2000,seed=39)


def decision(delta):
    if delta["lo"]>0 and delta["diff"]>=.002:
        return "met"
    if delta["hi"]<.002:
        return "missed"
    return "undecided"


def fixture():
    bundle.operator("model_compare")
    base=np.arange(2*12*3,dtype=float).reshape(2,12,3)
    std,first,second=features(base)
    assert std.shape==(2,10,3) and np.all(first==3) and np.all(second==0)
    assert decision(dict(lo=.0001,hi=.003,diff=.002))=="met"
    assert decision(dict(lo=-.1,hi=.0019,diff=.001))=="missed"
    assert decision(dict(lo=-.1,hi=.002,diff=.001))=="undecided"
    return dict(common_clock=True,trial_reset=True,thresholds=True)


def panel(unit,directory,label,y,who,half,base,first,second):
    obs=compare(unit,y,who,half,base,first,second)
    if obs["void"]:
        return dict(observed=obs,readings={},reason="No supported comparison")
    keys=[k for k in obs["diff"] if not k.endswith("|standard_plus_slope")]
    ck=directory/(label+"-shuffles.json")
    state=read(ck) if ck.exists() else dict(done=0,met={k:0 for k in keys})
    for idx in range(state["done"],200):
        rng=np.random.default_rng([41,1,idx])
        order=rng.random(y.shape).argsort(axis=1)[:,:,None]
        shifted=compare(unit,y,who,half,base,np.take_along_axis(first,order,axis=1),
                        np.take_along_axis(second,order,axis=1))
        if shifted["void"] or obs["n_people"]!=shifted["n_people"]:
            raise ValueError("Shuffle changed support")
        for k in keys:
            state["met"][k]+=int(decision(shifted["diff"][k])=="met")
        state["done"]=idx+1
        atomic(ck,state)
    readings={k:("void" if state["met"][k]>20 else "description" if obs["n_people"]<100
                 else decision(obs["diff"][k])) for k in keys}
    return dict(observed=obs,shuffles=state,readings=readings)


def run(unit,directory,mode):
    if unit not in UNITS or mode!="execute":
        raise ValueError("Unknown unit or operation")
    bundle.operator("model_compare")
    plays,who,attempts,counts=game.source()
    rate=read(game.phone.RATE)["panels"]["all_players"]["development_rates"][0]
    base,y,_=game.phone.history(plays,rate)
    base,first,second=features(base)
    y=y[:,2:]
    bands={"all":np.ones(len(who),dtype=bool)}
    if unit=="GEN1-bands":
        _,inverse,n=np.unique(who,return_inverse=True,return_counts=True)
        count=n[inverse]
        bands={str(low):((count>=low)&(count<=high)) for low,high in [(2,2),(3,3),(4,5),(6,7),(8,len(who))]}
    panels={label:panel(unit,directory,label,y[mask],who[mask],attempts[mask]%2,
                   base[mask],first[mask],second[mask]) for label,mask in bands.items()}
    atomic(directory/"execute_SUMMARY.json",dict(unit=unit,rate=rate,panels=panels,source_counts=counts))


def check(unit,directory):
    p=directory/"execute_SUMMARY.json"
    result=read(p)
    if result["unit"]!=unit or not result["panels"]:
        raise ValueError("Incomplete comparison")
    for data in result["panels"].values():
        if not data["observed"]["void"] and data["shuffles"]["done"]!=200:
            raise ValueError("Incomplete shuffles")
    return {p.name:filehash(p)}
