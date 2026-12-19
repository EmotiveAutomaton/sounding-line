"""Conflict, release credibility, evidence and real cost on generated editors.

DESIGN CHECK (2026-12-18)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null the destination of an
inspection adds nothing beyond vigilance. Under the alternative it helps
predict a later paid repair. Knowing the private decision can inflate
apparent foresight. The failure direction is a false positive gain if the
private decision leaks. Check per-editor splits and pre-decision cutoffs.
Verdict bands per arm, exhaustive: bad clocks or unmatched acquisition void
the cell. Identical laws mandate abstention. Otherwise report generated
held-editor gains of every sign with intervals, without a human reading.
"""
from itertools import product
import numpy as np
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from pathlib import Path
from .week13 import require,rng,report
from . import week13_stats as st
from runners.stage14.common import atomic

def inputs(u):return {Path(st.__file__):None}

def episodes(seed,n=1600):
    g=rng('conflict',seed)
    require(n%8==0,'incomplete assignment')
    # All acquisition starts with the same two compulsory checks. Random
    # resolution then leaves a discretionary inspection in either position.
    who=np.arange(n)%8
    weight=np.take([0.,1.,.5,.85,.15,.1,.5,.5],who)
    habit=g.normal(size=n)
    habit[7::8]=habit[6::8]
    effort=g.uniform(.1,.45,(n,12))
    order=g.integers(2,size=(n,12));arm=g.integers(3,size=(n,12))
    inspect=g.random((n,12))<expit(habit[:,None]-.5*effort)
    style=(g.random((n,12))<expit(2-4*weight[:,None]+.3*order+1.1*((arm==1).astype(float)-(arm==0))))&inspect
    next_target=inspect&~style
    pos=np.column_stack([inspect.mean(1),order.mean(1),effort.mean(1),inspect[:,-3:].mean(1)])
    extra=np.column_stack([style.mean(1),next_target.mean(1),((arm==0)&next_target).mean(1),((arm==1)&style).mean(1)])
    # Equivalent twins receive the same observed training history. Neither label is an input.
    pos[7::8]=pos[6::8];extra[7::8]=extra[6::8]
    return who,weight,habit,pos,extra

def transfer(seed,condition,events):
    conflict,credible,independent,high=condition
    who,w,habit,x,a=events
    g=rng('private',seed,list(condition))
    price=.38 if high else .08
    visibility=.95 if independent else .53
    belief=(1-credible)*.92+.65*credible*(who==5)
    penalty=(1-w)*belief*conflict
    z=g.random((len(w),12))
    harm=g.integers(2,size=z.shape)
    preview=np.where(g.random(z.shape)<visibility,harm,1-harm)
    prepared=(z<expit(2*((1-w[:,None])*(1-credible+.45)-w[:,None])+.3*habit[:,None]))
    pay=expit(3*((.4+.8*preview)*w[:,None]-penalty[:,None]-price)+.2*habit[:,None])
    y=g.random(z.shape)<pay
    keep=g.random(z.shape)>(.05+.15*high+.15*(~y))
    for arr in (preview,prepared,y,keep):arr[7::8]=arr[6::8]
    return prepared,y,keep,preview,price

def fixture(u):
    x=episodes('test',80)
    a=transfer('test',(1,1,1,1),x)
    require(np.array_equal(x[3][6::8],x[3][7::8]) and np.array_equal(a[1][6::8],a[1][7::8]),'unmatched twins')
    snap=x[4].copy()
    a[1][:]=~a[1]
    require(np.array_equal(x[4],snap) and a[4]>0,'future leak')
    return dict(**st.validate(),twins=True,paired=True)

def run(u,d):
    n=1600
    events=episodes(u,n);who,w,habit,x,a=events
    # Keep each identical pair together and count it once in estimation.
    people=np.arange(n)
    valid=who!=7
    fold=st.folds(people,'release-held')
    fold[7::8]=fold[6::8]
    rows=[];intervals={};sizes={};cells=[]
    for cond in product((0,1),repeat=4):
        tag=''.join(map(str,cond))
        prep,y,keep,preview,price=transfer(u,cond,events)
        target=y.reshape(-1);label=preview.reshape(-1)
        p=np.repeat(people,12)
        filt=valid[p]
        A=np.c_[x[p],label]
        Z=np.c_[A,a[p],label[:,None]*a[p]]
        loss=[]
        for mat in [A,Z]:
            v=np.zeros(len(p))
            for f in range(5):
                test=fold[p]==f;tr=~test&filt
                fit=LogisticRegression(max_iter=500,tol=1e-8,solver='newton-cholesky').fit(mat[tr],target[tr])
                v[test]=fit.decision_function(mat[test])
            require(np.allclose(v.reshape(n,12)[6::8],v.reshape(n,12)[7::8]),'label discriminated')
            loss.append(np.logaddexp(0,np.where(target,-v,v)))
        g=loss[0]-loss[1]
        key=tag+' gain';values=st.means(g[filt],p[filt])
        intervals[key]=st.interval(values,u+key);sizes[key]=len(values)
        obs=keep.reshape(-1)&filt
        rows.extend([[key,float(values.mean()),'nats per decision'],[tag+' vigilance',float(loss[0][filt].mean()),'nats per decision'],
          [tag+' destination',float(loss[1][filt].mean()),'nats per decision'],[tag+' price',price,'reward units'],
          [tag+' retained',int(obs.sum()),'of 16800 decisions'],[tag+' under selective loss',float(st.means(g[obs],p[obs]).mean()),'nats per decision'],
          [tag+' prepared rule',float(prep[valid].mean()),'fraction'],[tag+' private repair',float(y[valid].mean()),'fraction'],
          [tag+' indistinguishable twin pairs',n//8,'abstentions']])
        cells.append(tag);atomic(d/'cells.json',dict(done=cells))
    return report('When can the destination of a check improve prediction of a costly private correction?',
        'Generated editors only. Each of 16 settings starts with 1,600 agents. Retain one of each identical pair for scoring, leaving 1,400 independent histories with 12 private decisions apiece.',
        'The four digits mark conflict, credible release, independent preview and high cost. Hold the two acquisition checks fixed. Fit a vigilance model and add prior destinations and their preview interactions in five disjoint folds. Resample agent means 2,000 times. Repeat scoring under outcome-dependent attrition.',
        rows,'The mechanism is programmed. A poor preview is weak evidence and an incomplete release leaves enforcement active. The twin rule abstains by construction. Selective-loss estimates describe observed cases only.',
        intervals=intervals,sizes=sizes,headline='1111 gain',rival='total and recent vigilance plus visible context')
