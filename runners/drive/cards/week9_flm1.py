"""Lead and lag among the 14 verified one-Hertz Emo-FilM consensus curves."""
import numpy as np
import pandas as pd
from . import week9_local as local, week9_replay, week9_ratings as source, week9_block2_game as calibration
from runners.stage14.common import filehash, read

REPLAY="FLM1-leadlag-replay"
STUDY="FLM1-consensus-curves"
MANIFEST="66e6f4c955fc9ec7c2a411bad08621cfb3b9015fff025dd098400611b90ed2d1"
MAIN=(("Fear","Sad"),("Anger","Sad"),("Fear","Anger"),("Sad","Undo"),("Tackle","Oppose"),("Oppose","Undo"))


def layout():
    base=source.folder("emo-film-annotations")
    path=base/"FLM1_CONSENSUS_MANIFEST.json"
    if filehash(path)!=MANIFEST:
        raise ValueError("Film roster changed")
    meta=read(path)
    if (len(meta["films"]),meta["sampling_frequency_hz"],meta["start_time_seconds"],meta["table_has_header"])!=(14,1,0,False):
        raise ValueError("Film clock differs")
    return path,meta,base.parents[1]


def design(unit):
    if unit==REPLAY:
        return calibration.replay_design("FLM1",6000)
    if unit!=STUDY:
        raise ValueError("Unknown film unit")
    path,meta,root=layout()
    pins={path:MANIFEST}
    for film in meta["films"]:
        for kind in ("table","sidecar"):
            item=film[kind]
            pins[root/item["path"]]=item["sha256"]
    return local.design("FLM1","Emo-FilM ds004872 1.0.3, CC0",[*pins,source.ROOT_NOTE],pins,22000,1.4,[REPLAY])


def fixture():
    op=local.bundle.operator("leadlag")
    rng=np.random.default_rng(39)
    curves=[]
    for _ in range(6):
        x=rng.normal(size=260)
        curves.append(np.c_[x,np.roll(x,8)])
    r=op.run(curves,[(0,1)],B=60,seed=39)
    if op.verdict(r,(0,1),"a_leads",margin=3.)["verdict"]!="met":
        raise ValueError("Eight-second constructed lead was not recovered")
    return dict(known_seconds=8,margin=3,films=6)


def run(unit,directory,mode):
    if unit==REPLAY:
        return calibration.replay("leadlag",directory,mode)
    _,meta,root=layout()
    names=meta["columns_in_order"]
    labels=list(dict.fromkeys([*MAIN,*[(x,y) for x in ("Suddenly","Attention","Tackle","Pride") for y in ("Fear","Anger","Sad")]]))
    pairs=[(names.index(x),names.index(y)) for x,y in labels]
    curves=[]
    missing={}
    lengths=[]
    for film in meta["films"]:
        side=read(root/film["sidecar"]["path"])
        if side["SamplingFrequency"]!=1 or side["StartTime"]!=0 or side["Columns"]!=names:
            raise ValueError("Film columns or sample clock differ")
        x=pd.read_csv(root/film["table"]["path"],sep="\t",header=None).to_numpy(dtype=float)
        if x.shape!=(film["sample_rows"],len(names)):
            raise ValueError("Film dimensions differ")
        lengths.append(len(x))
        missing[film["film"]]=int((~np.isfinite(x)).sum())
        sd=np.nanstd(x,axis=0)
        curves.append(np.divide(x-np.nanmean(x,axis=0),sd,out=np.full_like(x,np.nan),where=sd>0))
    op=local.bundle.operator("leadlag")
    result=op.run(curves,pairs,B=2000,seed=39)
    i,j=names.index("Sad"),names.index("Undo")
    cor=[float(np.corrcoef(x[:,i],x[:,j])[0,1]) for x in curves if np.isfinite(x[:,[i,j]]).all()]
    vals=np.array(cor)
    if not len(vals):
        raise ValueError("No film supplies the registered concurrent pair")
    rng=np.random.default_rng(39)
    zero=dict(mean=float(vals.mean()),films=len(vals),interval=np.quantile(
        vals[rng.integers(len(vals),size=(2000,len(vals)))].mean(axis=1),[.025,.975]).tolist())
    controls=fixture()
    results=dict(pairs=labels,table=result,zero_lag_sad_undo=zero,decisions={
        name:op.verdict(result,pairs[labels.index(pair)],kind,margin=3.)
        for name,pair,kind in [("fear_before_sad",("Fear","Sad"),"a_leads"),("anger_before_sad",("Anger","Sad"),"a_leads"),
                               ("sad_undo",("Sad","Undo"),"together")]})
    local.summary(directory,mode,dict(films=14,observations=sum(lengths),lengths=lengths,missing=missing),controls,results)


def check(unit,directory):
    return week9_replay.check(unit,directory) if unit==REPLAY else local.checked(unit,directory)
