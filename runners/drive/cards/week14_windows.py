"""Signed response under five predeclared clocks. No forecasts from later outcomes.

DESIGN CHECK (2026-12-19)
Lessons read: LESSONS sections 2, 3, 4 and 5, CONTROLS section 1.
Gates, null/alternative/direction: under the null, no gain. Under the alternative,
earlier adverse feedback raises gain above .005 nats and beats the donor.
Failure direction: selection makes relapse look too high, noise pushes gain too low.
Verdict bands per arm, exhaustive: failed checks void. At or below the margin,
or an interval spanning zero, descriptive only. Above it still awaits rival panels.
"""
from .week14 import DESIGN,STATE,RAW,read,digest,freeze
from . import week14_game as g

WINDOWS={'immediate':(1,), 'short':(2,3), 'middle':tuple(range(4,9)),
         'recovery':tuple(range(9,13)), 'lead':(-1,)}

def inputs(u):
    return {**g.inputs(u),Path(g.__file__):None,DESIGN/'WINDOWS.md':None,
            Path(__file__).parents[3]/'tools/week14_next.py':None}

def clocks(plays,shifts):
    # For the falsification arm alone, deliberately look one trial ahead.
    index=np.arange(12,29)[:,None]-np.array(shifts)
    chosen=plays[:,index,6]==1
    return -innovation(plays)[:,index].mean(2),chosen.mean(2)

def fixture(u):
    a=np.zeros((2,30,10))
    a[:,:,3]=2
    a[:,11,6]=1
    a[0,11,7]=2
    require(clocks(a,(1,))[0][:,0].tolist()==[-1.,1.],'Signed gamble')
    require(clocks(a,(2,3))[0][1,1]==.5,'Past average')
    a[:,13,6]=1
    early=clocks(a,(1,))[0][:,0]
    later=clocks(a,(-1,))[0][:,0]
    a[:,13:,7]=2
    require(np.array_equal(early,clocks(a,(1,))[0][:,0]) and
            not np.array_equal(later,clocks(a,(-1,))[0][:,0]),'Lead leakage')
    return dict(**g.fixture(u),boundaries=True,window=WINDOWS[u.split('-')[-1]][0])

def fit_loss(X,y,tr,te,c):
    mu=X[tr].mean(0)
    sd=np.maximum(1.e-7,X[tr].std(0))
    m=LogisticRegression(C=c,max_iter=500,tol=1e-7).fit((X[tr]-mu)/sd,y[tr])
    require(m.n_iter_[0]<500,'Unresolved optimizer')
    z=m.decision_function((X[te]-mu)/sd)
    return np.logaddexp(0,z)-y[te]*z

import os
import numpy as np
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from pathlib import Path
from .week14 import report,require,rng
from .week14_common import interval,means
from . import week13_heads as h
from . import week13 as predecessor
from runners.stage14.common import atomic
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[key]='1'

def offers(a):
    safe,hi,lo=a[...,2:5].transpose(2,0,1)
    gain=(lo>=0).astype(float)
    loss=(hi<=0).astype(float)
    edge=(hi+lo)/2-safe
    span=hi-lo
    return np.stack([safe,span,edge,gain,loss,edge*span,edge*gain,edge*loss,safe*span],axis=-1)

def innovation(a):
    # Only a previous chosen gamble supplies a signed surprise.
    return np.where(a[...,6]==1,a[...,7]-(a[...,3]+a[...,4])/2,0.)


def panel(x,start,count,u,d,seed=0,*,clock_fn=clocks):
    n=len(start)
    hist=x[start[:,None]+np.arange(3)]
    a=hist.reshape(n,90,-1)
    pid=np.repeat(np.arange(n),count-3)
    offset=np.arange(len(pid))-np.repeat(np.cumsum(count-3)-(count-3),count-3)
    late=x[start[pid]+3+offset]
    v=offers(a)
    z=offers(late)
    y=a[:,:,6]
    require(np.isin(y,[0,1]).all() and np.isin(late[:,:,6],[0,1]).all(),'Nonbinary choices')
    base=np.empty(z.shape[:2])
    e=np.empty_like(base)
    r=np.empty_like(base)
    donor=np.empty(n,int)
    fold=rng('game',seed).permutation(n)%5
    for k in range(5):
        train=fold!=k
        test=~train
        rows=test[pid]
        source=v[train].reshape(-1,v.shape[-1])
        mu=source.mean(0)
        sd=np.maximum(source.std(0),.00001)
        m=LogisticRegression(C=1,tol=1e-7,max_iter=400).fit((source-mu)/sd,y[train].ravel())
        require(m.n_iter_[0]<400,'Policy fit unresolved')
        b=m.coef_[0]/sd
        alpha=m.intercept_[0]-mu@b
        prob=expit(v@b+alpha)
        base[rows]=z[rows]@b+alpha
        # Random intercept with training-only moment estimate of excess variance.
        shifts=[]
        for sl in (slice(0,30),slice(30,90)):
            pr=prob[:,sl]
            info=np.sum(pr*(1-pr),axis=1)
            score=(y[:,sl]-pr).sum(1)
            var=max(.0001,np.mean(((score**2-info)/info**2)[train]))
            shifts.append(score/(info+1/var))
        e[rows]=expit(base[rows]+shifts[0][pid[rows],None])
        r[rows]=expit(base[rows]+shifts[1][pid[rows],None])
        ids=np.flatnonzero(test)
        from scipy.spatial import cKDTree
        match=np.column_stack([shifts[1],y[:,30:].mean(1),v[:,:30,2].mean(1),prob[:,:30].var(1),info])
        xx=(match[ids]-match[train].mean(0))/np.maximum(.0001,match[train].std(0))
        nb=cKDTree(xx).query(xx,k=2)[1]
        donor[ids]=ids[np.where(nb[:,0]==np.arange(len(ids)),nb[:,1],nb[:,0])]
    require(np.all(donor!=np.arange(n)),'Self donor')
    # Recompute donor early probabilities at the recipient offer from frozen play-one shifts.
    from scipy.special import logit
    first=np.cumsum(count-3)-(count-3)
    shift=logit(e[first,0])-base[first,0]
    donorD=expit(base+shift[donor[pid],None])-r
    delta=e-r
    t=np.arange(12,29)
    name=u.split('-')[-1]
    shock,opportunity=clock_fn(late,WINDOWS[name])
    shock=shock.ravel()
    person=np.repeat(pid,len(t))
    f=fold[person]
    pre=late[:,t-1,:]
    y=late[:,t,6].ravel()
    recent=r[:,t].ravel()
    own=delta[:,t].ravel()
    other=donorD[:,t].ravel()
    last=pre[:,:,6].ravel()
    X=np.column_stack([z[:,t].reshape(len(y),-1),z[:,t-1].reshape(len(y),-1),
        recent,own,other,last,pre[:,:,7].ravel(),np.cumsum(late[:,:,7],axis=1)[:,t-1].ravel(),
        np.repeat(offset,len(t)),np.tile(t,len(pid)),shock,abs(shock),opportunity.ravel(),
        shock*recent,shock*last,shock*z[:,t,2].ravel(),last*pre[:,:,7].ravel(),
        np.mean([late[:,t-j,6] for j in range(1,6)],axis=0).ravel()])
    losses=np.full((3,n),np.nan)
    cs=np.logspace(-5,2,8)
    pins=digest(read(STATE/'reviews'/read(d/'RESERVATION.json')['review']['review'])['pins'])
    selected=[]
    for i,extra in enumerate((None,own,other)):
        A=X if extra is None else np.column_stack([X,extra*shock])
        for k in range(5):
            held=fold==k
            path=f'fit-{i}-{k}.json'
            old=RAW/u/path
            if old.exists():
                rec=read(old)
                require(rec['pin']==pins and rec['key']==path and rec['hash']==digest(rec['data']),'Stale fit')
            else:
                inner=(k+1)%5
                risks=[]
                for c in cs:
                    loss=fit_loss(A,y,(f!=k)&(f!=inner),f==inner,c)
                    risks.append(means(loss,person[f==inner]).mean())
                idx=int(np.argmin(risks))
                test=fit_loss(A,y,f!=k,f==k,cs[idx])
                values=means(test,person[f==k])
                dat=[idx,values.tolist()]
                rec=dict(pin=pins,key=path,hash=digest(dat),data=dat)
            freeze(d/path,rec)
            idx,vals=rec['data']
            selected.append(idx)
            losses[i,held]=vals
            atomic(d/'progress-fits.json',dict(finished=len(selected),total=15))
    require(np.isfinite(losses).all(),'Incomplete held forecasts')
    rows=[['Players',n,'players'],['Decisions',len(y),'decisions'],['With observed gamble',int((opportunity>0).sum()),'decisions'],
          ['Selected boundary penalties',sum(i in (0,7) for i in selected),'fits']]
    iv={}
    for label,vv in [('Direct loss',losses[0]),('Own gain',losses[0]-losses[1]),('Own advantage over donor',losses[2]-losses[1])]:
        rows.append([label,float(vv.mean()),'nats per decision'])
        iv[label]=interval(vv,(u,label))
    return report('Does the personal interaction improve loss on the '+name+' clock?',
        'Previously exposed Rutledge players with four or more plays. Trials 13 through 29 of every later play. All players weighted equally.',
        'Use shifts '+str(WINDOWS[name])+' in trials. Average signed adverse surprises with safe exposures coded zero and separate opportunity share. Compare direct, own and matched donor interactions with five held player folds and eight training penalties selected on a rotating inner fold. Intervals use 2,000 player resamples of fitted losses.',
        rows,('Deliberately unavailable future feedback. Falsification only.' if name=='lead' else 'Conditional on return. Varying exposure and correlated shocks can mimic recovery. No mechanism reading before rival checks.'),
        intervals=iv,headline='Own gain',sizes={k:n for k in iv})

def run(u,d):
    x,start,count,_=g.data()
    return panel(x,start,count,u,d)
