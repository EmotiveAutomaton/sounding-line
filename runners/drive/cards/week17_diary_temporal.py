"""DERIVE-2 episode eligibility at native short diary histories.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: padding to sixteen observations or joining
across an overnight gap could induce apparent persistence. Require controls at
the actual lag before applying a surviving method to any human test episode.
Verdict bands per arm, exhaustive: refuse incomplete inputs or invalid folds,
retain every prior exclusion and exclude above ten calls in either null. The
complete power and timing grids remain descriptive. No additional vote.
"""
from pathlib import Path
import numpy as np

from runners.stage14.common import now,REPO,read,atomic,freeze,filehash
from . import week17 as w,week17_cal_derive_2 as base,week17_gate as gate
from .week15 import digest,require

PARENTS=[w.HOLM,'DERIVE-2-cal','DERIVE-bind']
MEMORY,FORECAST=3,1500
m=base.m
dyn=base.dyn
LENGTHS=(2,6)
WORLDS=tuple((label,dose) for label,dose in base.WORLDS if label.startswith('episode-'))
GRID={f'W17-DERIVE-2-H{h}-{label}':(h,label,dose) for label,dose in WORLDS for h in LENGTHS}
UNITS=list(GRID)
PANELS=200


def methods(h):
    return (2,3,4,5,6,7,8)+((10,) if h>=6 else ())


def ready():
    base.bind()
    gate.authenticated(w.HOLM)
    path=gate.authenticated('DERIVE-2-cal')[0]
    detail=read(path/'RESULT.json')['decision']['methods']
    require(len(GRID)==20 and len(WORLDS)==10 and len(base.layout('episode'))==2272,'Grid')
    require(all(detail['episode-M%02d'%i]['status']=='CALIBRATED_NULL'
                for i in methods(max(LENGTHS))),'Earlier eligibility')


def inputs(u):
    require(u in GRID,'Scope')
    return [Path(x.__file__) for x in (base,base.b,m,dyn,gate)]+[
            w.DESIGN/'EPISODE_SHORT.md',REPO/'tests/test_week17_diary_temporal.py',
            REPO/'tools/week17_sequence_slots.py']


def features(raw,train,y):
    """Same estimator maps as the full bank, with no padded or future tick."""
    origin=raw[:,-1]
    x=m.scale(origin,train)
    k=min(10,x.shape[1])
    attack=raw[:,0].copy()
    slow=attack.copy()
    for j in range(1,raw.shape[1]):
        v=raw[:,j]
        attack+=np.where(v>attack,.85,.15)*(v-attack)
        slow+=.1*(v-slow)
    def reduce(a):
        return dyn.coordinates(m.scale(a,train),train,k)
    yield 2,reduce(np.c_[attack,slow,attack-slow])
    p=(1+(raw>0).sum(1))/(raw.shape[1]+2)
    mu=raw.mean(1)
    sd=raw.std(1)+.15
    mean=mu+sd*np.exp(-.5*(mu/sd)**2)/(np.sqrt(2*np.pi)*dyn.ndtr(mu/sd))
    yield 3,reduce(np.c_[p,p*mean])
    yield 4,reduce(dyn.switching(raw))
    mix,D=dyn.archetypes(x,train,k)
    yield 5,mix
    yield 6,dyn.sparse(origin,train,k)
    yield 7,dyn.energy(x,train,D)
    outcome=y[train]
    U,_,_=np.linalg.svd(x[train].T@(outcome-outcome.mean(0)),full_matrices=False)
    yield 8,np.c_[x@U[:,:5],(x@U[:,5:k])**2]
    if raw.shape[1]>=6:
        yield 10,dyn.motifs(raw[:,-6:],train,k)


def paths(raw,y,train,test):
    x=m.scale(raw[:,-1],train)
    error=y-y[train].mean(0)
    drift=m.ridgepath(x,error,train,test)
    two=m.ridgepath(dyn.coordinates(x,train,2),error,train,test)
    project=np.linalg.pinv(x[train],rcond=1.e-9)
    def terms():
        for j,z in features(raw,train,y):
            z=m.scale(z,train)
            z-=x@(project@z[train])
            z[:,z[train].std(0)<1.e-8]=0.
            yield j,m.ridgepath(m.scale(z,train),error,train,test)
    return error[test],drift,two,terms()


def predict(raw,y,units):
    n=len(units)
    h=raw.shape[1]
    require(h in (*LENGTHS,16) and len(y)==len(raw)==n and np.isfinite(raw).all()
            and np.isfinite(y).all() and raw.min()>=0,'Episode shape')
    eligible=methods(h)
    out=np.full((n,len(eligible)+1),np.nan)
    for tr,te in base.folds(units,np.ones(n,bool),True):
        losses={j:np.zeros((6,6)) for j in eligible}
        baseline=np.zeros((6,y.shape[1]))
        axes=np.zeros(6)
        count=0
        for train,test in base.folds(units,tr,False):
            a,b,c,extra=paths(raw,y,train,test)
            e=a-b
            baseline+=np.square(e).sum(1)
            axes+=np.square(a-c).sum((1,2))
            norm=np.square(e).sum((1,2))
            count+=len(a)
            for j,z in extra:
                losses[j]+=norm[:,None]+np.square(z).sum((1,2))-2*e.reshape(6,-1)@z.reshape(6,-1).T
        best=int(baseline.sum(1).argmin())
        var=baseline[best]/count
        require(count==int(tr.sum()) and np.all(var>1.e-12) and np.isfinite(list(losses.values())).all(),'Scale')
        a,b,c,extra=paths(raw,y,tr,te)
        def cost(p):
            return (2.5*np.log1p(np.square(a-p)/(2*var))).mean(1)
        ref=cost(b[best])
        out[te,0]=ref-cost(c[axes.argmin()])
        for j,z in extra:
            add,origin=divmod(int(losses[j].T.argmin()),6)
            out[te,eligible.index(j)+1]=ref-cost(b[origin]+z[add])
    require(np.isfinite(out).all(),'Missing held result')
    return out


def panel(h,label,dose,i):
    # Independent of the 16-step control and paired over retained lengths.
    seed=[171726,dict((k,j) for j,(k,_) in enumerate(WORLDS))[label],i]
    r=np.random.default_rng(seed)
    units=base.layout('episode')
    g=base.generate(len(units),'episode',label.split('-')[1],dose,r)
    x=g['history'][:,-h:]
    result=predict(x,g['future'],units).mean(0)
    entry=dict(panel=i,mean=result.tolist(),floor=float((x==0).mean()))
    if dose==.85:
        entry['fast_minus_late']=(result-predict(x,g['paired'],units).mean(0)).tolist()
    return entry


def fixture(u):
    require(u in GRID,'Unknown short panel')
    h,_,_=GRID[u]
    g=base.generate(84,'episode','smooth',0,np.random.default_rng(731))
    mask=np.arange(84)%4!=0
    def predictions():
        a,b,c,d=paths(g['history'][:,-h:],g['future'],mask,~mask)
        return [b,c]+[z for j,z in d]
    first=predictions()
    g['future'][~mask]+=50
    second=predictions()
    require(len(first)==2+len(methods(h)) and all(np.array_equal(x,y) for x,y in zip(first,second)),'Future leakage')
    return dict(h=h,methods=list(methods(h)),held_isolated=True,panels=PANELS)


def assemble(u,d,token,replay=False):
    h,label,dose=GRID[u]
    if not replay:
        ready()
    records=[]
    for start in range(0,PANELS,5):
        path=d/('cell-panel-%03d.json'%start)
        if not replay:
            atomic(d/'WORK.json',dict(at=now(),panels=start,total=PANELS))
            sample=[panel(h,label,dose,i) for i in range(start,start+5)]
            freeze(path,dict(unit=u,review=token,values=sample,sha=digest(sample)))
        v=read(path)
        rows=v['values']
        require(v['unit']==u and v['review']==token and digest(rows)==v['sha'] and
                [p['panel'] for p in rows]==list(range(start,start+5)),'Checkpoint')
        records.extend(rows)
    a=np.array([p['mean'] for p in records])
    floor=float(np.mean([p['floor'] for p in records]))
    require(a.shape==(PANELS,len(methods(h))+1) and np.isfinite(a).all() and .76<floor<.84,'Score checks')
    result=dict(means=a.mean(0).tolist(),calls=(a[:,1:]>=.005).sum(0).tolist(),floor=floor,
                methods=list(methods(h)),h=h,world=label,panels=PANELS)
    if dose==.85:
        delta=np.array([p['fast_minus_late'] for p in records])
        require(delta.shape==a.shape and np.isfinite(delta).all(),'Timing grid')
        result['fast_minus_late']=delta.mean(0).tolist()
    return dict(unit=u,sample=PANELS,rows=[result],limit='Artificial episode controls only. No individual or human outcome. Test both nulls before any diary comparisons.')
