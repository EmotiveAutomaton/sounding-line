"""AQ13. M1 source-shaped point calibration, no verdict words.

DESIGN CHECK (2026-12-16)
Lessons read: LESSONS §§2–5, L73 and L132, CONTROLS §1.
Gates, null/alternative/direction: A symmetric null should center near zero,
but a sudden onset can skew the mirror. The alternative lowers Q1 and Q2d.
The direction of failure is as follows. pooling the planted cells into the null would shift the
floor downward and conceal recoverable friction.
Verdict bands per arm, exhaustive: use the extreme absent values, never an interval
from simulated point fits. No detected size means no missed verdict.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from runners.stage14.common import atomic,filehash,read
from . import week11_ij as ij,week11_r44_aq13 as a,week11_ih_diary as di
from .week11_r44_common import check,op

WEIGHTS=Path('results/phase_2_4_stage_15/WEEK11/AQ2-all.json').resolve()
FEEL=[a.A,a.S]
ABSENT=['plain','one','friction','setting','symmetric','fast','slow','quarrel']
SIZES=[.05,.10,.15,.25]
KEYS=['Q1','Q2a','Q2s','Q2d']

def design(unit):
    if ij.key(unit)!='AQ13-cal-0056':raise ValueError(unit)
    if read(WEIGHTS)['aggregate']!=ij.c.result('U28-AQ2-all'):raise ValueError('Parent mismatch')
    return ij.design_for(unit,'Made interaction pairs, 0056 margins and AQ2-all weights',
        {WEIGHTS:filehash(WEIGHTS)},['AQ13-bind-0056','U28-AQ2-all'],[a,a.old,di,di.aq2],peak=2.5,cap=14400)

def cut(v,shares):
    return np.searchsorted(np.quantile(v,np.cumsum(shares)[:-1]),v)+1

def draw(cell,seed,N,nd,shares,w,spread):
    r=np.random.default_rng(seed)
    who=np.repeat(np.arange(N),r.geometric(1/nd,N))
    D=len(who)
    normal=r.standard_normal
    if cell in ABSENT[4:]:
        def trajectory(rho,p=None):
            z=normal(D) if p is None else np.zeros(D)
            bank=[]
            for j in range(3 if p is None else 13):
                z=rho*z+(.8*normal(D) if p is None else (r.random(D)<p)*r.exponential(1.5,D))
                bank.append(z)
            y=np.stack(bank[-3:],1)
            return (y-y.mean())/y.std() if p else y
        g=trajectory(.6) if cell=='symmetric' else trajectory(.6,.3) if cell=='fast' else trajectory(.8,.15)
        z=normal((D,3,7))+.7*normal((N,1,7))[who]
        z+=g[:,:,None]*np.array([-1]+[1]*6)
        if cell=='quarrel':
            z[:,:,[0,2,3,4,6]]+=(trajectory(.6)-g)[:,:,None]*np.array([-1,1,1,1,1])
        y=np.stack([cut(z[:,:,i],shares[i]) for i in range(7)],2)
    else:
        l=np.array([-.5,.5,.5,.5,.5])
        def part(n,m):return l*normal((n,m,1))+np.sqrt(.75)*normal((n,m,5))
        v=np.sqrt(.3)*part(N,1)[who]+np.sqrt(.2)*part(D,1)+np.sqrt(.5)*part(D,3)
        own=spread*normal((N,2))[who]
        base=own[:,None,:]+r.logistic(size=(D,3,2))
        if cell=='setting':
            u=.5*normal((D,1,2))
            v[:,:,[1,3]]+=u
            base+=u
        x=np.zeros_like(v)
        def std(t):return (t-t.mean(axis=0))/t.std(axis=0)
        for j in range(3):
            for i in range(5):x[:,j,i]=cut(v[:,j,i],shares[i])
            wx=(x[:,j]-1)@w.T
            base[:,j]+=wx
            if j==2:break
            res=base[:,j]-own
            if cell=='one':base[:,j+1]+=wx.mean(1)[:,None]*[.15,.30]
            if cell=='leftover':base[:,j+1]+=.20*(x[:,j,[1,2]]-1)
            if cell=='friction':v[:,j+1,1:]+=.15*std(res.mean(1))[:,None]
            if isinstance(cell,float):v[:,j+1,[1,2,3]]+=cell*std(res)[:,[0,0,1]]
        y=np.concatenate([x,np.stack([cut(base[:,:,i],shares[5+i]) for i in range(2)],2)],axis=2)
    cols=di.FIVE+FEEL
    f=pd.DataFrame(y.reshape(-1,7),columns=cols)
    f['id']=np.repeat(who,3)
    f['day']=np.repeat(np.arange(D),3)
    f['interaction']=1
    return di.paired(f,cols)

def measure(x,operator):
    z=a.compare(operator,a.split(x,FEEL,'all',di.FIVE),a.C,0)
    def val(k,key):return z['results'][k][key]['difference']['est']
    v=[val(a.A,a.Q1),val(a.A,a.Q2),val(a.S,a.Q2),z['joint'][a.Q2]['est']]
    assert np.isfinite(v).all() and v[3]==v[1]-v[2]
    return v

def stats(v):
    return dict(mean=np.mean(v),spread=np.std(v,ddof=1),low=min(v),high=max(v))

def fixture():
    x=draw(.25,1,90,6,[[.55,.10,.10,.10,.10,.05]]*7,np.zeros((2,5)),np.ones(2))
    assert len(x)%2==0 and measure(x,op('pairs'))[0]<0
    assert all(x[k].between(1,6).all() for k in x if k!='id')
    return dict(typed_direction=True,identity=True,days_do_not_bridge=True)

def run(unit,d,mode):
    ref=ij.cells('AQ13-bind-0056')
    b=ref['joint']
    w=read(WEIGHTS)['aggregate']['cells']
    weights=np.array([[w[k]['forward']['coef']['held_'+f.removeprefix('status_')]['est']
                       for f in di.FIVE] for k in FEEL])
    shares=[[v['share'] for v in ref['levels'][k]['levels']] for k in di.FIVE+FEEL]
    args=(b['people'],b['pairs']/(2*b['people']),shares,weights)
    # Use only entry counts from plain, with the same random numbers across tuning trials.
    target=np.array([[ref['cuts']['all'][k][s]['entering_people'] for k in FEEL] for s in ('forward','mirror')])
    def counts(x):return np.array([[(x.groupby('id')[p+k].nunique()>1).sum() for k in FEEL] for p in ('b_','a_')])
    lo=np.zeros(2)
    hi=np.full(2,12.)
    for _ in range(9):
        mid=(lo+hi)/2
        got=np.mean([counts(draw('plain',j,*args,mid)) for j in range(1000,1004)],0)
        more=got.mean(0)>target.mean(0)
        lo=np.where(more,mid,lo)
        hi=np.where(more,hi,mid)
    spread=(lo+hi)/2
    operator=op('pairs')
    data={}
    entrants=[]
    for i,cell in enumerate(ABSENT+SIZES+['leftover']):
        bank=[]
        for j in range(20):
            seed=1000+20*i+j
            x=draw(cell,seed,*args,spread)
            if cell=='plain':entrants.append(counts(x))
            bank.append(measure(x,operator))
            if j%4==3:atomic(d/'METER.json',dict(cell=i+1,draw=j+1,seed=seed))
        data[str(cell)]=np.array(bank)
    achieved=np.mean(entrants,0)
    if np.any(np.abs(achieved/target-1)>.1):raise ValueError('Entry mismatch on plain')
    ordinary=np.vstack([data[k] for k in ABSENT])
    bounds={}
    for i,key in enumerate(KEYS):
        floor=ordinary[:,i].min()
        bound=dict(floor=floor,ceiling=ordinary[:,i].max())
        if i in (0,3):
            sizes={str(s):int((data[str(s)][:,i]<floor).sum()) for s in SIZES}
            selected=next((s for s in sizes if sizes[s]>=16),None)
            bound.update(below_floor=sizes,size=selected,m=None if selected is None else data[selected][:,i].mean())
        bounds[key]=bound
    ij.finish(d,unit,dict(people=b['people'],pairs=b['pairs'],diaries=260,spread=spread.tolist(),
              target=target.tolist(),achieved=achieved.tolist(),bounds=bounds,
              summaries={k:{key:stats(v[:,i]) for i,key in enumerate(KEYS)} for k,v in data.items()}),'calibration')
