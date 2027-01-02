"""NT. Fit training-only acoustic maps on native, unlabeled frames.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null the two calculations agree. Under the alternative, leakage
or duplication inflates support, missing speakers or a sign change can
erase real signal. Require a corruption witness for both directions.
Verdict bands per arm, exhaustive:
Pass only for exact membership and finite differences strictly below 1e-8.
All other outcomes hold the affected check. No release or admission follows.
"""
import numpy as np
from . import week21_bank as bank, week20_geometry as geo, week20_source as source
from .week21_run import need,sha,LOCAL,atomic,now
HUMAN=False
PEAK=2
FILES=bank.FILES+['week20_geometry.py']

def review(args):
    k,=args
    need(k in ('c3b','crema','ravdess'),'Unexpected parent')
    receipt=source.completed('frame-'+k)
    check=bank.receipt('bind-voice')['checks'][k]
    p=source.LOCAL/('frame-'+k)/'work/frame.npz'
    need(check['frame']['floor'] and not receipt['labels'] and
         receipt['frame']==sha(p) and check['rows']==geo.SIZES[k][-1],'Frozen frame')
    return dict(frame=receipt['frame'],bind=sha(LOCAL/'bind-voice/BLOCK_DONE.json'),evaluate=False)

def nullspace(x,z):
    # Row-vector LEACE: whiten X, annihilate the span of whitened
    # cross-covariance, then restore X's original units.
    t=x.T@x/len(x)
    e,v=np.linalg.eigh(t)
    mask=e>max(1e-12,e[-1]*1e-10)
    need(mask.sum()>=3,'Collapsed input')
    w=v[:,mask]/np.sqrt(e[mask])
    u,sv,_=np.linalg.svd(w.T@x.T@z/len(x),full_matrices=False)
    q=u[:,sv>max(1e-11,sv.max()*1e-9)]
    return np.eye(x.shape[1])-w@q@q.T@(v[:,mask]*np.sqrt(e[mask])).T

def ladder(X,Z,S):
    center=X.mean(0)
    x=X-center
    z=Z-Z.mean(0)
    a=np.eye(X.shape[1])
    b=nullspace(x,z)
    c=nullspace(x,np.column_stack((z,S-S.mean(0))))
    return center,np.stack((a,.5*(a+b),b,c))

def fixture():
    r=bank.rng('NT','witness')
    s=np.eye(4)[np.arange(130)%4]
    z=r.normal(size=(130,3))
    x=z@r.normal(size=(3,16))+s@r.normal(size=(4,16))+r.normal(size=(130,16))
    mu,m=ladder(x,z,s)
    cov=(x-mu).T@np.column_stack((z,s))/len(x)
    q=m[3]
    return bool(np.max(abs(cov[:,:3]))>.05 and np.max(abs(q.T@cov))<1.e-8 and
        np.max(abs(q@q-q))<1.e-8 and np.max(abs(m[2].T@cov[:,:3]))<1.e-8 and
        np.max(abs(m[1].T@cov[:,:3]-.5*cov[:,:3]))<1.e-8 and np.array_equal(m[0],np.eye(16)))

def splits(a,s):
    # All script bins represented, including the two-script case.
    for i in range(5):
        for j in range(min(5,len(set(s)))):
            sides=a%5==i
            scripts=s%min(5,len(set(s)))==j
            yield ~sides&~scripts,sides&scripts

def execute(d,rec):
    k,=rec['args']
    with np.load(source.LOCAL/('frame-'+k)/'work/frame.npz',allow_pickle=False) as f:
        x,z,a,s,c=[f[q] for q in ['features','formants','actor','script','clip']]
    x=x.astype(float);z=z.astype(float)
    n,ns,m,ticks=geo.SIZES[k]
    need(x.shape==(ticks,16) and z.shape==(ticks,4) and np.isfinite(x).all() and
         np.isfinite(z).all() and (len(set(a)),len(set(s)),len(set(c)))==(n,ns,m),'Dimensions')
    carriers=np.eye(ns)[s]
    count=np.zeros(ticks,int);maps=[];means=[]
    for i,(tr,te) in enumerate(splits(a,s)):
        need(te.any() and tr.any() and not (set(a[tr])&set(a[te]) or set(s[tr])&set(s[te]) or
             set(c[tr])&set(c[te])),'Crossed split')
        mu,mat=ladder(x[tr],z[tr],carriers[tr])
        need(np.isfinite(mat).all(),'Map failure')
        count[te]+=1
        maps.append(mat);means.append(mu)
        atomic(d/'STEP.json',dict(at=now(),completed=i+1,expected=5*min(ns,5)))
    need((count==1).all(),'Missing tick')
    out=d/'work/scrub.npz'
    np.savez(out,transforms=np.stack(maps),centers=np.stack(means))
    return dict(products={out.name:sha(out)},source=k,ticks=ticks,splits=len(means),labels=False,
                human_fold=False,release=False,evaluation=False,requires='W20 readback, NT bank and verified support')
