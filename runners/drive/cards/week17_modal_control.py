"""W17 DERIVE-2 M15. Matched second-view controls with unchanged nested fits.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: exclude the outer component from both
maps. A second view fitted on held rows would overstate recovery.
Verdict bands per arm, exhaustive: reject a changed gate or support,
withhold failed nulls and singular scales, otherwise describe locally.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import REPO,read,now,filehash,freeze,atomic
from .week15 import require,digest
from . import week17_dyad_control as c

w=c.w
bank=c.bank
PARENTS=c.PARENTS
MEMORY,FORECAST=4,550
DOC=w.DESIGN/'DYAD_MODAL.md'
TEST=REPO/'tests/test_week17_modal_control.py'
SUP=REPO/'tools/week17_modal_slots.py'
HAND=REPO/'tools/week17_modal_handoff.py'
GRID={u.replace('-paired-','-M15-'):v for u,v in c.GRID.items()}
UNITS=list(GRID)


def inputs(u):
    require(u in GRID,'Control scope')
    return c.inputs(c.UNITS[0])+[Path(c.__file__),DOC,TEST,SUP,HAND]


def ready():
    c.ready()
    first=read(c.gate.authenticated('DERIVE-2-cal')[0]/'RESULT.json')['decision']
    require(first['methods']['dialog1-M15']['status']=='CALIBRATED_NULL','Existing exclusion')
    require(len(GRID)==20 and len(set(GRID.values()))==20,'Incomplete grid')
    return c.layout()


def maps(x,second,fit):
    """Specialize the final entry of week17_dynamics.features."""
    m=bank.m
    a=m.scale(second,fit)
    width=x.shape[1]
    require(a.shape==x.shape and width==14,'M15 shape')
    def inverse(v):
        eig,vec=np.linalg.eigh(v[fit].T@v[fit]+np.eye(width))
        return (vec/np.sqrt(eig))@vec.T
    left,right=inverse(x),inverse(a)
    u,_,v=np.linalg.svd(left@x[fit].T@a[fit]@right)
    z=m.scale(np.c_[a@right@v.T[:,:5],x@left@u[:,5:10]],fit)
    z-=x@(np.linalg.pinv(x[fit],rcond=1e-9)@z[fit])
    z[:,z[fit].std(0)<1.e-8]=0.
    return m.scale(z,fit)


def path(data,t,v):
    y,base,axes,_=bank.paths(data,t,v)
    x=bank.m.scale(data['history'][:,-1],t)
    z=maps(x,data['modality'],t)
    future=data['future']
    return y,base,axes,bank.m.ridgepath(z,future-future[t].mean(0),t,v)


def forecast(data,g,fold,tick):
    tr,te=list(bank.folds(g,np.ones(len(g),bool),True))[fold]
    require(not set(g[te,0])&set(g[tr,0]),'Outer overlap')
    common=np.zeros((6,14))
    axis=np.zeros(6)
    loss=np.zeros((6,6))
    visits=np.zeros(len(g),int)
    for k,(t,v) in enumerate(bank.folds(g,tr,False)):
        tick(k)
        require(not np.any(te&(t|v)) and not set(g[t,0])&set(g[v,0]),'Inner overlap')
        visits[v]+=1
        y,base,two,z=path(data,t,v)
        e=y-base
        common+=np.square(e).sum(1)
        axis+=np.square(y-two).sum((1,2))
        loss+=np.square(e).sum((1,2))[:,None]+np.square(z).sum((1,2))-2*e.reshape(6,-1)@z.reshape(6,-1).T
    require(np.array_equal(visits,tr) and all(np.isfinite(a).all() for a in (common,axis,loss)),
            'Invalid training predictions')
    ref=int(common.sum(1).argmin())
    var=common[ref]/tr.sum()
    if np.any(var<=1e-12):
        return dict(hold='Degenerate common variance')
    tick(3)
    y,base,two,z=path(data,tr,te)
    added,first=divmod(int(loss.T.argmin()),6)
    def score(p):
        return 2.5*np.log1p(np.square(y-p)/(2*var)).mean(1)
    value=score(base[ref])
    gain=np.stack([value-score(two[axis.argmin()]),value-score(base[first]+z[added])],axis=1)
    require(gain.shape==(te.sum(),2) and np.isfinite(gain).all(),'Invalid prediction')
    ids=g[te,0]
    return dict(n=int(te.sum()),rooms=[dict(group=int(i),n=int(sum(ids==i)),
           gain=gain[ids==i].mean(0).tolist()) for i in np.unique(ids)])


def control(g,h,label,dose,i):
    x=c.generate(g,label,dose,i)
    a=c.pack(x[:,:16],x[:,15+h])
    kind=label.split('-')[1]
    seed=18150000+i+1000*['smooth','axes','k4','k8','k10','k14'].index(kind)
    noise=np.random.default_rng(seed).normal(size=x[:,15].shape)
    a['modality']=x[:,15]+.5*noise
    return a


def panel(g,h,label,dose,i):
    a=control(g,h,label,dose,i)
    rows=[]
    for k in range(4):
        out=forecast(a,g,k,lambda _:None)
        require('hold' not in out,'Invalid common variance')
        rows.extend(out['rooms'])
    rows.sort(key=lambda x:x['group'])
    counts=np.bincount(g[:,0])
    require([r['group'] for r in rows]==list(range(len(counts))) and
            [r['n'] for r in rows]==counts.tolist(),'Paired coverage')
    gain=np.array([row['gain'] for row in rows])
    mean=np.average(gain,axis=0,weights=counts)
    return dict(i=i,drift=float(mean[1]),axes=float(mean[1]-mean[0]),equal=float(gain[:,1].mean()),
                input_sha=c.digest([a['modality'].shape[0],digest_bytes(a['modality']),digest_bytes(a['history'])]))


def digest_bytes(x):
    from hashlib import sha256
    return sha256(np.ascontiguousarray(x,dtype='<f8').tobytes()).hexdigest()


def fixture(u):
    require(u in GRID,'Scope')
    g=np.repeat(np.arange(16),4)[:,None]
    sample=control(g,1,'dialog1-k4-low',.35,0)
    tr,te=next(bank.folds(g,np.ones(len(g),bool),True))
    y,b,a,z=path(sample,tr,te)
    y0,b0,a0,paths=bank.paths(sample,tr,te)
    expected=dict(paths)[15]
    require(all(np.allclose(l,r,rtol=1e-10,atol=1e-11)
            for l,r in ((y,y0),(b,b0),(a,a0),(z,expected))),'Original M15 disagreement')
    return dict(method=15,h=GRID[u][0],panels=200,matched=True)


def assemble(u,d,token,replay=False):
    h,world,dose=GRID[u]
    g=c.layout()
    allrows=[]
    for k in range(0,200,10):
        p=d/f'cell-modal-{k:03d}.json'
        if not replay:
            atomic(d/'WORK.json',dict(at=now(),panels=k,total=200))
            values=[panel(g,h,world,dose,j) for j in range(k,k+10)]
            freeze(p,dict(unit=u,review=token,values=values,sha=digest(values)))
        r=read(p)
        require(r['unit']==u and r['review']==token and r['sha']==digest(r['values'])
                and [v['i'] for v in r['values']]==list(range(k,k+10)),'Checkpoint drift')
        allrows.extend(r['values'])
    x=np.array([[v[t] for t in ('drift','axes','equal')] for v in allrows])
    sig=[v['input_sha'] for v in allrows]
    require(x.shape==(200,3) and np.isfinite(x).all() and len(set(sig))==200,'Coverage')
    row=dict(h=h,world=world,history=digest(sig),calls=int((x[:,0]>=.005).sum()),
             means=x.mean(0).tolist(),layout=filehash(c.SHAPE))
    return dict(unit=u,sample=200,rows=[row],limit='M15 paired qualification only. No new vote.')
