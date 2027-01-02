"""Stage 15 Week 22, OS–OX. Stage 1. Local candidates only.
DESIGN CHECK (2027-01-01)
Lessons read: LESSONS §§2–5, CONTROLS §6.
Gates, null/alternative/direction:
Under the null leakage inflates apparent detection in either direction.
Under the alternative missing support attenuates true effects towards zero.
Demand low false calls and high recovery separately before using a test.
Verdict bands per arm, exhaustive:
Withhold incomplete coverage, more than 10 calls per null or 18 combined,
or fewer than 185 mid-dose detections. Controls never grant release.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from . import week22_score as q, week22_trials as tr, week22_stats as st, week20_source as src
from .week22_bank import need, sha, read, rng, DESIGN, STAGE, freeze, now
HUMAN=True
PEAK=2
FILES=q.FILES+['week22_score.py','week22_trials.py','week22_leak.py','week20_frames.py','week20_masked.py',
               '../../../docs/design/stage-15/week20/URAI_KEYS.json','../../../docs/design/stage-15/week20/WASH_KEYS.json']

def review(args):
    k,=args
    need(k in ('c1','urai'),'Decision source')
    return dict(registry=sha(q.REG),source=k,parent=q.parent('decision-'+k),frame=q.authorize(k),
                endpoint='signed choice, no variance inference',replicates=2000)

def path(k):
    p,=[src.pin(e) for e in src.entries(k) if Path(e['path']).name==('df.csv'if k=='c1'else '2ifc_data_allsj.csv')]
    return p

def extract(k):
    from . import week20_masked
    from .week20_frames import laggable
    q.authorize(k)
    a,blocks,t,valid,tonic,ev,rt,mp,y,win,phase=week20_masked.project(path(k),k)
    layout=np.load(tr.leak.design(k),allow_pickle=False)
    need(np.array_equal(np.vstack([a,blocks,t]),layout[:3]),'Layout drift')
    ids=np.flatnonzero(laggable(blocks,t,8))
    need(len(ids)==(70144 if k=='c1'else 55283),'Initial support')
    test=ids[valid[ids[:,None]-np.arange(9)].all(1)]
    prev=test-1
    g=a[test]
    u=set(a)
    need(set(g)==u and src.history(u,[u],[set(g)]),'Trial frame changed')
    need(np.all(tonic[test]==tonic[prev]) if k=='c1'else np.isfinite(tonic[prev]).all(),'State')
    # Both source flags are positive for higher drug or larger pupil.
    # Zero signal is still a trial. Retain a zero stimulus-direction nuisance there.
    return g,st.folds(g,'bias-'+k),tr.design(np.sign(ev[test]),win[prev],y[prev],-tonic[prev],ev[test]),y[test,None]

def stable(g,f,x,y):
    from scipy.linalg import qr
    # Pivot nuisance only. Preserve both signed slope columns, and require
    # independent support on every training set. No outcome determines rank.
    nuisance=x[:,:9]
    _,r,p=qr(nuisance,mode='economic',pivoting=True,check_finite=True)
    rank=int((abs(np.diag(r))>1.e-10*abs(r[0,0])).sum())
    keep=sorted(p[:rank].tolist())
    remove=sorted(set(range(9))-set(keep))
    cols=keep+[9,10]
    for fold in range(5):
        use=f!=fold
        b=nuisance[use][:,keep]
        coeff=np.linalg.lstsq(b,nuisance[use],rcond=None)[0]
        need(np.max(abs(nuisance[:,keep]@coeff-nuisance))<1.e-11,'Validation span differs')
        need(np.linalg.matrix_rank(x[use][:,cols])==len(cols),'Target alias')
    if not remove:return tr.estimate(g,f,x,y),[]
    # The original solver uses fixed offsets. Only the width changes.
    out=np.empty((g.max()+1,y.shape[1],4))
    z=np.column_stack([x[:,cols],y])
    gram=np.stack([(z[g==t].T@z[g==t])/np.sum(g==t)for t in range(len(out))])
    foldid=np.array([f[g==t][0] for t in range(len(out))])
    need(np.array_equal(foldid[g],f),'Person leakage')
    p=len(cols)
    for fold in range(5):
        te=foldid==fold
        a=gram[~te].mean(0)
        err=[]
        for n in range(p-2,p+1):
            core=a[:n,:n]
            need(np.linalg.matrix_rank(core)==n,'Rank defect after exact projection')
            coef=np.linalg.solve(core,a[:n,p:])
            residual=np.vstack([-coef,np.zeros((p-n,y.shape[1])),np.eye(y.shape[1])])
            err.append(((gram[te]@residual)*residual).sum(1))
        grad=np.linalg.solve(core,np.eye(p))[-2:]
        adj=grad@(gram[te,:p]@residual)
        out[te,:,:2]=(coef[-2:]-adj).transpose(0,2,1)[:,:,::-1]
        out[te,:,2:]=np.stack([v-err[-1] for v in err[:-1]],axis=2)
    need(np.isfinite(out).all(),'Decision score')
    return out,remove

def fixture():
    r=rng('redundant-fixed')
    g=np.repeat(np.arange(20),80)
    f=st.folds(g,'fold')
    x=r.normal(size=(len(g),11))
    x[:,0]=1.
    y=r.normal(size=(len(g),1))
    full,held=stable(g,f,x,y)
    need(not held and np.array_equal(full,tr.estimate(g,f,x,y)),'Changed original calibration')
    x[:,1]=x[:,2]*2
    y=x[:,9:10]+2*x[:,10:11]
    projected,held=stable(g,f,x,y)
    need(len(held)==1 and np.max(abs(projected[:,0,:2]-[2.,1.]))<1.e-12,'Nuisance-only pivot')
    x[:,10]=x[:,9]
    try:stable(g,f,x,y)
    except ValueError:pass
    else:raise ValueError('Target dropped')
    return tr.fixture() and src.controls()

def execute(d,rec):
    k=rec['args'][0]
    g,f,x,y=extract(k)
    raw,removed=stable(g,f,x,y)
    values=raw[:,0]
    need(len(values)==rec['parameters']['frame']['people'],'Coverage')
    res=st.summary(values,'trial-'+k)
    return dict(source=k,arm='bias',names=['win','loss','gain_scale','gain_loss'],people=len(values),
                trials=len(g),redundant_nuisance=removed,candidate=res.tolist(),draws=2000,human_fold=True,release=False)
