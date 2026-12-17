"""AQ7. Does risk taking change at the original balance?

DESIGN CHECK (2026-12-16)
Lessons read: LESSONS §§2–5, L73 and L132, CONTROLS §1.
Gates, null/alternative/direction: The smooth null includes a strong negative
slope. The alternative adds a step only below zero. The direction of failure is as follows.
using outcomes after the choice would contaminate the flag. An omitted
smooth rival could make the apparent step too large.
Verdict bands per arm, exhaustive: met needs the lower bound above zero and the point
above both null maxima. Missed needs a recovered plant above the entire
interval. Otherwise could not say. Fifths and variants remain descriptive.
"""
import numpy as np
from scipy.special import expit,logit
from runners.stage14.common import atomic
from . import week11_ij as ij,week11_ih_7 as prior
from .week11_r44_common import check,op

NAMES='behind certain win lose kind_loss kind_mixed sum5 sum7 sum9 total total_sq trial'.split()
DECAY=np.array([.5,.7,.9])

def design(unit):
    tag=ij.key(unit)
    if not ij.cells('AQ7-bind')['returning']['all_totals_rebuildable']:raise ValueError('No totals')
    pins=prior.design('U10-AQ7-bind')['expected']
    needs=['AQ7-bind']
    if tag!='AQ7-cal':needs+=['AQ7-cal']
    if tag not in ['AQ7-cal','AQ7-even']:needs+=['AQ7-even']
    return ij.design_for(unit,'Returning phone game players, five fixed groups',pins,needs,
                         [prior,prior.game,prior.tr],cap=36000 if tag=='AQ7-cal' else 7200,peak=5.0)

def terms(x,j,total,sums,scale):
    certain,win,lose=x[:,j,2:5].T
    t=total/scale
    return np.column_stack([total<0,certain,win,lose,(win<=0)&(lose<0),(win>0)&(lose<0),
                            sums,t,t*t,x[:,j,0]])

def build(x,scale,sim=None):
    p,t=x.shape[:2]
    total=np.zeros(p)
    sums=np.zeros((p,3))
    since=np.zeros((p,t))
    y=np.zeros((p,t))
    X=np.empty((p,t,len(NAMES)))
    for j in range(t):
        X[:,j]=terms(x,j,total,sums,scale)
        if sim is None:
            y[:,j]=x[:,j,6]
            outcome=x[:,j,7]
        else:
            rng,base,center,beta,wins=sim
            eta=base+(X[:,j]-center)@beta
            y[:,j]=rng.random(p)<expit(eta)
            gambled=np.where(rng.random(p)<wins,x[:,j,3],x[:,j,4])
            outcome=np.where(y[:,j]>0,gambled,x[:,j,2])
        if j+1<t:since[:,j+1]=np.where(outcome<0,1,since[:,j]+1)
        total+=outcome
        sums=sums*DECAY+outcome[:,None]
    return X,y,since

def fit(operator,X,y,person,names):
    p,t=y.shape
    z=operator.run(y.ravel(),X.reshape(p*t,-1),np.repeat(np.arange(p),t),
                   cluster=np.repeat(person,t),x_names=names,linear=False)
    if z['void']:raise ValueError(z['reason'])
    return z

def reading(s,cal):
    if s['lo']>0 and s['est']>cal['highest']:return 'met'
    if cal['size'] is not None and s['hi']<cal['size']:return 'missed'
    return 'could not say'

def fixture():
    x=np.zeros((2,4,11))
    x[:,:,7]=[-1,1,2,-2]
    z,_,gap=build(x,2.)
    assert z[0,:,0].tolist()==[0,1,0,0] and z[1,:,9].tolist()==[0,-.5,0,1]
    assert z[0,:,6].tolist()==[0,-1,.5,2.25] and gap[0].tolist()==[0,1,2,3]
    assert reading(dict(est=.2,lo=.1,hi=.3),dict(highest=.2,size=None))=='could not say'
    return dict(before_only=True,decay=True,play_reset=True,boundary=True)

def calibration(operator,x,X,y,person,scale,d):
    fit0=fit(operator,X[:,:,1:],y,person,NAMES[1:])
    beta=np.array([0]+[fit0['coef'][n]['est'] for n in NAMES[1:]])
    base=logit(y.mean(1).clip(.05,.95))
    risky=y==1
    win=np.isclose(x[:,:,7],x[:,:,3])
    lose=np.isclose(x[:,:,7],x[:,:,4])
    if not np.all((win^lose)[risky]):raise ValueError('Unbound gamble outcome')
    rate=win[risky].mean()
    center=X.mean(1)
    bank={}
    rng=np.random.default_rng(0)
    for label,e in [('nothing',0),('smooth',0),('step05',.05),('step10',.10),('step20',.20)]:
        estimates=[]
        b=beta.copy()
        b[0]=e
        if label=='smooth':b[NAMES.index('total')]=-.5
        for j in range(10):
            z,a,_=build(x,scale,(rng,base,center,b,rate))
            s=fit(operator,z,a,person,NAMES)['coef']['behind']
            estimates.append(s)
            atomic(d/'METER.json',dict(cell=label,draw=j+1))
        v=[s['est'] for s in estimates]
        bank[label]=dict(plant=e,above=sum(s['lo']>0 for s in estimates),mean=np.mean(v),spread=np.std(v,ddof=1),
                         low=min(v),high=max(v),games=estimates)
    size=next((b['plant'] for b in bank.values() if b['plant'] and b['above']>=8),None)
    return dict(win_share=rate,baseline=fit0['coef'],summaries=bank,size=size,
                highest=max(bank[t]['high'] for t in ('nothing','smooth')))

def run(unit,d,mode):
    tag=ij.key(unit)
    with np.load(prior.game.SRC/'task.npz',allow_pickle=False) as raw:
        keep,person,audit=prior.tr.roster({k:raw[k] for k in ('person','repeat_eligible','counter')})
        plays=raw['plays'][keep]
    assert (audit['people'],audit['plays'])==(15463,59291)
    delta=np.zeros(plays.shape[:2])
    delta[:,1:]=np.cumsum(plays[:,:-1,7],axis=1)
    scale=delta.std()
    folds=np.array_split(np.random.default_rng(0).permutation(audit['people']),5)
    operator=op('pairs')
    parts=[]
    for i,fold in enumerate(folds if tag=='AQ7-all' else folds[:1]):
        take=np.isin(person,fold)
        x,ids=plays[take],person[take]
        X,y,gap=build(x,scale)
        if tag=='AQ7-cal':
            cal=calibration(operator,x,X,y,ids,scale,d)
            ij.finish(d,unit,dict(**cal,people=len(fold),plays=len(ids),total_sd=scale),'calibration')
            return
        names=NAMES.copy()
        if tag=='AQ7-rating':
            # The first rating is at baseline. The rest follow the trial on their row.
            rating=np.full(y.shape,np.nan)
            rating[:,0]=x[:,0,9]
            rating[:,2:]=x[:,1:-1,9]
            X=np.dstack([X,rating])
            names+=['previous_happiness']
        if tag=='AQ7-since':
            X=np.dstack([X,gap])
            names+=['since_loss']
        fit1=fit(operator,X,y,ids,names)
        parts.append(dict(people=len(fold),plays=len(ids),counts=fit1['counts'],behind=fit1['coef']['behind']))
        atomic(d/'METER.json',dict(fifths=i+1))
    word=reading(parts[0]['behind'],ij.cells('AQ7-cal')) if tag=='AQ7-even' else 'description'
    ij.finish(d,unit,dict(people=sum(t['people'] for t in parts),fifths=parts,
                          mean=np.mean([t['behind']['est'] for t in parts]),total_sd=scale),word)
