"""Year-to-year rating profiles over hashed Worry Waves participants."""
import numpy as np
from scipy.stats import spearmanr
from . import week9_ratings as source, week9_local as local
from .week9_local import checked as check

ADMISSION="WWR1-ratings-admission"
STUDY="WWR1-three-wave-profiles"


def design(unit):
    if unit not in (ADMISSION,STUDY):
        raise ValueError("Unknown Worry Waves unit")
    files,pins=source.inputs(source.WORRY,["real_world_worry_waves_dataset.csv","data_codebook.xlsx"])
    return local.design("WWR1","Worry Waves, three yearly rating panels, CC BY 4.0",
                        [*files,source.folder(source.WORRY)/"WORRY_WAVES_FIELD_NOTE.md"],pins,
                        1000 if unit==ADMISSION else 8000,.8,[] if unit==ADMISSION else [ADMISSION])


def profile(a):
    centered=a-a.mean(axis=1,keepdims=True)
    sd=np.linalg.norm(centered,axis=1,keepdims=True)
    return np.divide(centered,sd,out=np.full_like(centered,np.nan),where=sd>0)


def fixture():
    p=profile(np.array([[1.,2.,3.],[3.,2.,1.],[1.,1.,1.]]))
    np.testing.assert_allclose(p[:2]@p[:2].T,[[1,-1],[-1,1]])
    assert np.isnan(p[2]).all()
    return source.fixture() | dict(profile_control="same, reversed and constant")


def estimate(point,draws):
    return dict(estimate=float(point),interval=np.quantile(draws,[.025,.975]).tolist(),draws=len(draws))


def transition(a,b):
    n=len(a)
    rng=np.random.default_rng(39)
    repeats={}
    for i,word in enumerate(source.WAVES):
        ok=np.isfinite(a[:,i])&np.isfinite(b[:,i])
        x,y=a[ok,i],b[ok,i]
        if len(x)<3 or min(x.std(),y.std())==0:
            repeats[word]={"people":len(x),"reading":"insufficient variation"}
            continue
        draw=np.random.default_rng(39).integers(0,len(x),size=(2000,len(x)))
        r=[spearmanr(x[ix],y[ix]).statistic for ix in draw]
        repeats[word]=estimate(spearmanr(x,y).statistic,r) | {"people":len(x)}
    ax,bx=profile(a),profile(b)
    ok=np.isfinite(ax).all(axis=1)&np.isfinite(bx).all(axis=1)
    ax,bx=ax[ok],bx[ok]
    n=len(ax)
    if n<21:
        return dict(repeats=repeats,profile_people=n,profile_reading="fewer than 20 other people")
    # One fixed, balanced comparison network. No writer is paired with herself.
    order=rng.permutation(n)
    shifts=rng.choice(np.arange(1,n),size=20,replace=False)
    peers=np.empty((n,20),int)
    peers[order]=np.stack([np.roll(order,int(s)) for s in shifts],axis=1)
    own=np.sum(ax*bx,axis=1)
    other=np.einsum("ik,ijk->ij",ax,bx[peers])
    point=own.mean()-other.mean()
    draws=[]
    for _ in range(2000):
        w=rng.multinomial(n,np.full(n,1/n))
        edge=w[:,None]*w[peers]
        draws.append(float(np.dot(w,own)/n - np.sum(edge*other)/edge.sum()))
    return dict(repeats=repeats,profile_people=n,comparison_writers=20,own=float(own.mean()),
                other=float(other.mean()),own_minus_other=estimate(point,draws))


def run(unit,directory,mode):
    f,counts=source.worry()
    arrays=[f[[f"{v}_wave{i}" for v in source.WAVES]].to_numpy(float) for i in (1,2,3)]
    control=float(spearmanr(f.worry_wave1,f.anxiety_wave1,nan_policy="omit").statistic)
    if not control>0:
        raise ValueError("Concurrent worry and anxiety control failed")
    counts["complete_three_wave_profiles"]=int(np.isfinite(np.stack(arrays)).all(axis=(0,2)).sum())
    result={"source_rows":counts["source_rows"]} if unit==ADMISSION else {
        f"wave_{i+1}_to_{i+2}":transition(arrays[i],arrays[i+1]) for i in (0,1)}
    local.summary(directory,mode,counts,{"worry_anxiety_rank_correlation":control},result)
