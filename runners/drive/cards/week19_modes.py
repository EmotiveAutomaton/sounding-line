"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Held-out Gaussian predictive score with one common training variance.
This design check models perfect five-mode observation. Coarse support alone
cannot certify eligible human turns, recipient identity or waveform joins.
"""
import numpy as np
from .week19_run import R,read,need,freeze,sha,atomic,now,LOCAL
from .week19_kernel import summarize,folds,rng,test
from .week19_lag import layout
FILES=['week19_run.py','week19_bind.py','week19_cal.py','week19_kernel.py',
       'week19_lag.py','week19_rooms.py','week19_call_layout.py']
PEAK=2
HUMAN=False
ROOTS={
 'ami':('room-layout-ami','7464fa8e3b270d038e6e8c0117be433d79caf5a323aa6288d8e9d9428eadc66d'),
 'candor':('room-layout-candor-repair1','f4611b69ede7811f154b92fe2c2c4a1a9af41d7108d55db0c842608cdd938d0e')}
def review(args):
    src,=args
    x=layout(*ROOTS[src])
    need(x['components']>=11 and x['active_components']>=11,'Speaker components')
    arm='LAUGH-1-'+src
    return dict(arm=arm,bank=R['arms'][arm],layout=ROOTS[src][1],screen='Synthetic feasibility with perfect observation of mode and response. Five-fold Gaussian log gain vs both rivals, same training variance. Preserve zero rooms. CANDOR 5% simulated per-turn incidence. No empirical admission.')
def support(src):
    x=read(LOCAL/ROOTS[src][0]/'STRUCTURE.json')
    g,size=map(np.asarray,zip(*x['opportunities']))
    if src=='candor':
        size=rng('laugh-rate',src).binomial(size,.05)
    return x['components'],g,np.repeat(np.arange(len(g)),size)
def cv(n,g,fold,x,y,widths):
    pred=np.zeros((len(y),len(widths)))
    for f in range(5):
        train=fold[g]!=f
        need(train.any() and (~train).any(),'CV support')
        a,b=x[train],y[train]
        gram=a.T@a
        rhs=a.T@b
        for z,width in enumerate(widths):
            coef=np.linalg.solve(gram[:width,:width]+np.eye(width)*1e-5,rhs[:width])
            if z==0:
                sigma2=np.mean((b-a[:,:width]@coef)**2)
                need(sigma2>1.e-12,'Variance')
            pred[~train,z]=-.5*(y[~train]-x[~train,:width]@coef)**2/sigma2
    sums=np.array([np.bincount(g,pred[:,-1]-pred[:,i],minlength=n)for i in range(len(widths)-1)])
    return min(test(row)for row in sums)
def panel(src,geo,i,mode,doses):
    n,comp,meeting=geo
    r=rng('laugh',src,i,mode)
    group=comp[meeting]
    m=len(group)
    speaker=meeting*4+r.integers(0,4 if src=='ami' else 2,m)
    base=r.normal(size=4*len(comp))[speaker]
    length=r.normal(size=m)+.2*base
    scalar=r.normal(size=m)+.3*base
    acoustic=r.normal(size=m)+.4*scalar
    label=r.integers(0,5,m)
    join=np.where(r.normal(size=m)+.3*scalar>0,1.,-1.)
    # Preserve every source opportunity and focal speaker. Shift only the
    # synthetic response between meetings of different speaker components.
    feature=join
    if mode=='yoke':
        order=np.argsort(group,kind='stable')
        offset=np.bincount(group).max()
        if offset*2<=m:
            perm=np.empty(m,dtype=int)
            perm[order]=np.roll(order,offset)
        else:
            # No permutation can move a majority component wholly outside.
            # Draw a member of another component, preserving the focal mask.
            perm=r.integers(m,size=m)
            for j in np.unique(group):
                bad=np.where((group==j)&(group[perm]==j))[0]
                if len(bad):perm[bad]=r.choice(np.flatnonzero(group!=j),size=len(bad))
        need(np.all(group[perm]!=group),'Yoke leakage')
        feature=join[perm]
    block=np.eye(5)[label]*feature[:,None]
    x=np.column_stack([np.ones(m),base,length,scalar,acoustic,block])
    signal=np.array([-1.,1.,-.5,.5,1.])[label]*join
    signal/=signal.std()
    noise=r.normal(size=m)+.3*r.normal(size=n)[group]
    baseline=.4*scalar+.25*base+.3*length+noise
    f=folds(n,'LAUGH-1-'+src)
    powers=doses if mode=='plant' else [.25 if mode=='yoke' else 0.]
    return [cv(n,group,f,x,baseline+t*signal,(4,5,10))for t in powers]
def fixture():
    r=rng('modes-test')
    n=22
    g=np.repeat(np.arange(n),20)
    a=r.normal(size=(len(g),10))
    y=a[:,9]+.1*r.normal(size=len(g))
    return bool(cv(n,g,folds(n,'example'),a,y,(4,5,10))>2)
def execute(d,rec):
    src,=rec['args']
    geo=support(src)
    spec=rec['parameters']['bank']
    freeze(d/'STRUCTURE.json',dict(parent=ROOTS[src][1],cluster_count=geo[0],ideal_labels=True,actual_eligibility=False))
    bank={}
    for i in range(200):
        a=[float(v)for mode in ('single','yoke','plant') for v in panel(src,geo,i,mode,spec['doses'])]
        bank[i]=a
        freeze(d/'work'/f'{i:04d}.json',dict(panel=i,statistics=a))
        if i%4==3:atomic(d/'STEP.json',dict(at=now(),source=src,completed=i+1))
    return dict(release=False,human_fold=False,admit=False,arm=rec['parameters']['arm'],structure=sha(d/'STRUCTURE.json'),
                panels={str(i):sha(d/'work'/f'{i:04d}.json')for i in bank},decision=summarize(bank,spec))
