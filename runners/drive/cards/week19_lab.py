"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""C2c. Test the information in self vs informant disagreement for cross-
situation variance, with a common five-domain rival. Never call reporters aspects.
Only data.csv is admitted. All outcomes below are generated.
"""
import numpy as np
import pandas as pd
from collections import defaultdict
from .week19_run import R,need,read,sha,freeze,now,atomic
from .week19_cal import dependency
from .week19_kernel import test,rng,folds,summarize
from .week19_bind import one
PEAK=1
HUMAN=False
FILES=['week19_kernel.py','week19_bind.py','week19_cal.py','week19_run.py']
def review(args):
    need(args==['c2c'],'Lab')
    return dict(bind=dependency('model-rebind','c2c'),arm='MODEL-1-c2c',bank=R['arms']['MODEL-1-c2c'],
                rule='Cross-situation variances for each repeated behavior. Equal behavior average. Compare common reports with signed differences for five domains. No sister-aspect inference.')
def mask():
    f=pd.read_csv(one('c2c','data.csv'),na_values=[-999,-9999,'NA'])
    inputs=[p+'_global_'+k+'_agg'for p in ['SR','IR']for k in 'eacno']
    cells=defaultdict(lambda:defaultdict(list))
    for col in f:
        v=col.split('_')
        if len(v)>=2 and v[1] in ('SMT','SI2','ST'):cells[v[0]][v[1]].append(col)
    need(len(f)==88 and sum(len(y)for x in cells.values()for y in x.values())==37,'Lab series')
    ready=f[inputs].notna().all(axis=1).to_numpy()
    weights=[]
    for name,sets in sorted(cells.items()):
        if len(sets)<2:continue
        counts=np.array([f[v].notna().sum(axis=1).values for v in sets.values()])
        weights.append(counts)
    return ready,weights
def cv(a,x,y,eligible,fold):
    gain=np.zeros(len(y))
    f=np.column_stack([np.ones(len(a)),a,x])
    for k in range(5):
        train=(fold!=k)&eligible
        test_ix=(fold==k)&eligible
        need(train.sum()>f.shape[1]and test_ix.any(),'Lab folds')
        residual=[]
        for dim in (6,11):
            z=f[train,:dim]
            beta=np.linalg.lstsq(z,y[train],rcond=1.e-9)[0]
            residual.append((y[test_ix]-f[test_ix,:dim]@beta)**2)
        gain[test_ix]=residual[0]-residual[1]
    return test(gain)
def panel(weights,ready,fold,i,world,doses):
    r=rng('behavior',world,i)
    n=len(ready)
    traits=r.normal(size=(n,5))
    sr=traits+r.normal(size=(n,5))*.6
    ir=traits+r.normal(size=(n,5))*(.6 if world=='shared'else .9)
    broad=(sr+ir)*.5
    method=sr-ir
    h=method[:,0]/method[:,0].std()
    common=traits[:,0] if world=='shared' else broad[:,0]
    values=[]
    for w in weights:
        errors=r.normal(size=w.shape)*np.exp(.22*common)
        errors+=r.normal(size=w.shape)*.35/np.sqrt(np.maximum(w,1))
        m=w>0
        k=m.sum(axis=0)
        s=((errors**2*m).sum(axis=0)-(errors*m).sum(axis=0)**2/np.maximum(1,k))/np.maximum(k-1,1)
        values.append(np.where(k>=2,s,np.nan))
    valid=ready&np.isfinite(values).any(axis=0)
    y=np.nansum(values,axis=0)/np.maximum(1,np.isfinite(values).sum(axis=0))
    y=(y-y[valid].mean())/y[valid].std()
    return [cv(broad,method,y+t*h,valid,fold)for t in (doses if world=='plant'else [0.])]
def fixture():
    r=rng('lab-check')
    x=r.normal(size=(100,5))
    y=r.normal(size=x.shape)
    return bool(cv(x,y,y[:,1],np.ones(100,bool),folds(100,'lab'))>2.)
def execute(d,rec):
    ready,weights=mask()
    spec=rec['parameters']['bank']
    fold=folds(len(ready),'MODEL-1-c2c')
    freeze(d/'STRUCTURE.json',dict(people=len(ready),repeated_domains=len(weights),items=37,aspects=False))
    bank={}
    for i in range(200):
        row=[v for m in ('shared','axis','plant') for v in panel(weights,ready,fold,i,m,spec['doses'])]
        bank[i]=row
        freeze(d/'work'/f'{i:04d}.json',dict(panel=i,statistics=row))
        if i%20==19:atomic(d/'STEP.json',dict(at=now(),source='c2c',completed=i+1))
    return dict(release=False,human_fold=False,arm=rec['parameters']['arm'],structure=sha(d/'STRUCTURE.json'),
                panels={str(i):sha(d/'work'/f'{i:04d}.json')for i in bank},decision=summarize(bank,spec))
