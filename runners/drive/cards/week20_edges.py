"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
import zipfile
import numpy as np
import pandas as pd
from .week20_source import BASE, entries, pin, tick, need, sha, completed, history, controls
FILES=BASE
HUMAN=False
PEAK=2
def review(args):
    need(args==['case'],'Scope')
    return dict(prior=completed('clock01')['checks']['case'],sha=[e['sha256'] for e in entries('case')])
def edges(t,v):
    ix=np.flatnonzero(np.r_[True,v[1:]!=v[:-1]])
    return t[ix],v[ix]
def compare(t,x,u,y):
    a,b=edges(t,x)
    c,e=edges(u,y)
    j=np.searchsorted(t,u)
    need(np.array_equal(t[j],u) and np.array_equal(b,e),'Changed episode or grid')
    diff=x[j]!=y
    boundary=np.searchsorted(a,u[diff])
    distance=np.minimum(np.abs(u[diff]-a[boundary.clip(0,len(a)-1)]),
                        np.abs(u[diff]-a[(boundary-1).clip(0,len(a)-1)]))
    return dict(changes=len(a)-1,mismatch=int(diff.sum()),max_delta=int(abs(a-c).max()),
                max_distance=int(distance.max(initial=0)),bounded=bool(np.all(distance<=50) and np.all(abs(a-c)<=50)))
def fixture():
    t=np.arange(1000);v=(t>=512).astype(int)
    return compare(t,v,t[::50],(t[::50]>=500).astype(int))['mismatch']==1 and controls()
def execute(d,rec):
    e,=entries('case')
    checks=[];layout={}
    with zipfile.ZipFile(pin(e))as z:
        def grid(k,t,i):
            with z.open(f'CASE_full/data/interpolated/{k}/sub_{i}.csv')as f:
                r=pd.read_csv(f,usecols=[t,'video'])
            return r[t].to_numpy(),r.video.to_numpy()
        for i in range(1,31):
            u,y=grid('annotations','jstime',i)
            t,v=grid('physiological','daqtime',i)
            checks.append(compare(t,v,u,y))
            layout[f's{i}']=np.stack((u,y))
            tick(d,'paired edges',i)
    dest=d/'work/layout.npz'
    np.savez_compressed(dest,**layout)
    return dict(release=False,human_fold=False,people=len(checks),layout=sha(dest),
       mismatches=sum(r['mismatch']for r in checks),changes=sum(r['changes']for r in checks),
       max_distance=max(r['max_distance']for r in checks),max_delta=max(r['max_delta']for r in checks),
       paired=all(r['bounded'] for r in checks),history=history(range(30),[],[range(30)]))
