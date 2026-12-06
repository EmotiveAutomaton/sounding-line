"""GEN1 rate controls on odd/even plays with a rate selected on each training fold.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS sections 3-5. Under a null
slope, shuffling added columns within a play can reproduce its apparent gain.
Under the alternative the observed gain exceeds chance. Failure direction:
more than 20 met controls out of 200 void a contrast. Verdict bands exhaustive:
positive lower bound and gain at least .002, met; upper below .002, missed;
otherwise undecided. The two-rate base retains the second-rate level in both
members of each comparison. All rates are selected without test-half ratings.
"""
from pathlib import Path
import numpy as np
from . import week10_gen1 as base
from runners.stage14.common import atomic, filehash, read


def design(unit):
    if unit!="GEN1-rate": raise ValueError(unit)
    spec=base.design("GEN1-nested")
    spec["inputs"].append(Path(base.__file__))
    spec.update(peak=5.5,cap=47000)
    return spec


def fit(a,y):
    gram=a.T@a
    return np.linalg.lstsq(gram+1e-10*np.trace(gram)/len(gram)*np.eye(len(gram)),a.T@y,rcond=None)[0]


def centered(a,person,mask,total):
    """Centre rows on each writer's training mean (also used on her test rows)."""
    sums=np.zeros((total,a.shape[1]))
    np.add.at(sums,person[mask],a[mask])
    counts=np.bincount(person[mask],minlength=total)
    means=sums/np.maximum(1,counts[:,None])
    return a-means[person]


def folds(person,half):
    who,pid=np.unique(person,return_inverse=True)
    eligible=np.flatnonzero((np.bincount(pid[half==0],minlength=len(who))>=2)&
                            (np.bincount(pid[half==1],minlength=len(who))>=2))
    rng=np.random.default_rng(39)
    assignment=np.full(len(who),-1)
    assignment[rng.permutation(eligible)]=np.arange(len(eligible))%2
    return pid,eligible,assignment,rng


def choose_rate(bank,y,pid,half,assignment):
    valid=assignment[pid]>=0
    best={}
    for h in (0,1):
        train=valid & (half==h)
        yc=centered(y[:,None],pid,train,len(assignment)).ravel()
        errors={f:{} for f in (0,1)}
        for rate,cols in bank.items():
            xc=centered(cols,pid,train,len(assignment))
            for f in errors:
                mask=train & (assignment[pid]!=f)
                a=xc[mask]; b=yc[mask]
                errors[f][rate]=float(np.sum((b-a@fit(a,b))**2))
        for f,loss in errors.items():
            best[h,f]=min(loss,key=lambda rate:(loss[rate],rate))
    return best


def evaluate(y,pid,half,assignment,eligible,draws,features):
    """Same held-out predictions and paired whole-player bootstrap as op_model_compare."""
    n=len(assignment);valid=assignment[pid]>=0
    sse={};sst=np.zeros(n)
    for h in (0,1):
        train=(half==h)&valid; test=(half!=h)&valid
        yc=centered(y[:,None],pid,train,n).ravel()
        yt=centered(y[:,None],pid,test,n).ravel()
        sst+=np.bincount(pid[test],weights=yt[test]**2,minlength=n)
        for f in (0,1):
            src=train&(assignment[pid]!=f); dst=test&(assignment[pid]==f)
            for name,cols in features(h,f).items():
                xc=centered(cols,pid,train,n)
                err=yc[dst]-xc[dst]@fit(xc[src],yc[src])
                sse.setdefault(name,np.zeros(n))[:] += np.bincount(pid[dst],weights=err**2,minlength=n)
    st=sst[eligible]; den=st[draws].sum(1)
    if st.sum()<=0 or np.any(den<=0):
        raise ValueError("Unsupported held-out rating variation")
    pairs=[("both","standard"),("slope","standard"),("both","slope"),("derivatives","level")]
    out={}
    for a,b in pairs:
        delta=(sse[b]-sse[a])[eligible]
        lo,hi=np.percentile(delta[draws].sum(1)/den,[2.5,97.5])
        out[a+"|"+b]=dict(diff=float(delta.sum()/st.sum()),lo=float(lo),hi=float(hi))
    return out


def fixture():
    op=base.bundle.operator("model_compare")
    rng=np.random.default_rng(41)
    pid,half=np.repeat(np.arange(12),20),np.tile(np.arange(20)%2,12)
    x=rng.normal(size=(len(pid),3)); y=rng.normal(size=len(pid))+x[:,0]
    mats=dict(both=x,slope=x[:,:2],standard=x[:,:1],derivatives=x,level=x[:,:1])
    p,v,f,r=folds(pid,half)
    got=evaluate(y,p,half,f,v,r.integers(0,len(v),(40,len(v))),lambda h,k:mats)
    exact=op.run(y,list(mats.values()),pid,half,names=list(mats),seed=39,B=40)
    for key,d in got.items():
        for field,val in d.items(): assert np.isclose(val,exact["diff"][key][field])
    bank={.1:x,.9:rng.normal(size=x.shape)}
    original=choose_rate(bank,y,p,half,f)
    for h in (0,1):
        for fold in (0,1):
            other=y.copy(); other[(half!=h)|(f[p]==fold)]+=rng.normal(0,20,((half!=h)|(f[p]==fold)).sum())
            assert choose_rate(bank,other,p,half,f)[h,fold]==original[h,fold]
    return dict(registered_scores_and_intervals=True,training_selection_isolated=True)


def run(unit,directory,mode):
    if unit!="GEN1-rate" or mode!="execute": raise ValueError(unit)
    base.bundle.operator("model_compare")
    plays,who,attempts,_=base.game.source()
    rate_grid=[round(i/10,2) for i in range(1,10)]
    candidates={}; features={}
    flatten=lambda x:x.reshape(-1,x.shape[-1])
    for r in sorted(set(rate_grid+[round(r/2,2) for r in rate_grid])):
        standard,y,_=base.game.phone.history(plays,r)
        arrays=base.features(standard)
        if not all(np.isfinite(a).all() for a in arrays) or not np.isfinite(y).all():
            raise ValueError("Rate grid changes the common support")
        features[r]=arrays
        if r in rate_grid: candidates[r]=flatten(arrays[0])
    y=y[:,2:]; half=np.repeat(attempts%2,y.shape[1])
    pid,v,fold,rng=folds(np.repeat(who,y.shape[1]),half)
    flat_y=y.ravel(); draws=rng.integers(0,len(v),(2000,len(v)))
    selected=choose_rate(candidates,flat_y,pid,half,fold)
    panels={}
    for double in (False,True):
        label="two_rates" if double else "selected_rate"
        def matrices(h,f,order):
            rate=selected[h,f]; std,first,second=features[rate]
            if order is not None:
                first=np.take_along_axis(first,order,axis=1)
                second=np.take_along_axis(second,order,axis=1)
            foundation=std; level=std[:,:,2:3]
            if double:
                extra=features[round(rate/2,2)][0]
                foundation=np.concatenate([foundation,extra],axis=2)
                level=np.concatenate([level,extra[:,:,2:3]],axis=2)
            cat=lambda *args:flatten(np.concatenate(args,axis=2))
            return dict(standard=flatten(foundation),slope=cat(foundation,first),both=cat(foundation,first,second),
                        derivatives=cat(level,first[:,:,2:3],second[:,:,2:3]),level=flatten(level))
        def compare(order):
            return evaluate(flat_y,pid,half,fold,v,draws,lambda h,f:matrices(h,f,order))
        diffs=compare(None)
        ck=directory/(label+"-shuffles.json")
        counts=read(ck) if ck.exists() else dict(done=0,met={k:0 for k in diffs if k!="both|slope"})
        for j in range(counts["done"],200):
            order=np.random.default_rng([41,1,j]).random(y.shape).argsort(axis=1)[:,:,None]
            result=compare(order)
            for k in counts["met"]: counts["met"][k]+=int(base.decision(result[k])=="met")
            counts["done"]=j+1
            atomic(ck,counts)
        panels[label]=dict(observed=dict(void=False,diff=diffs,n_people=len(v),n_obs_used=int((fold[pid]>=0).sum())),
                           shuffles=counts,readings={k:"void" if n>20 else base.decision(diffs[k]) for k,n in counts["met"].items()})
    atomic(directory/"execute_SUMMARY.json",dict(unit=unit,selected_by_training_half_and_fold={f"{h}-{f}":r for (h,f),r in selected.items()},panels=panels))


def check(unit,directory):
    return base.check(unit,directory)
