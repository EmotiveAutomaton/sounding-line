"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""
from . import week19_bind as b
from .week19_wash_primary import review,FILES as base_files
from .week19_run import need
from .week19_history import release_check
import pandas as pd
import numpy as np
from hashlib import sha256
from scipy.linalg import svd

FILES=base_files+['week19_wash_primary.py']
HUMAN=True
PEAK=2

def canonical(x):
    unique=set(x.dropna().unique())
    need(unique=={-1,1} or unique=={0,1},'Signed choice')
    return x.astype(float).replace(0.,-1.)

def residual_fit(N,y,x):
    U,s,_=svd(N,full_matrices=False,lapack_driver='gesvd')
    basis=U[:,s>s[0]*1.e-10]
    adj=x-basis@(basis.T@x)
    need(np.dot(adj,adj)>1.e-9,'No contrast information')
    return float(adj@y/(adj@adj))

def fixture():
    g=np.arange(25,dtype=float)
    x=np.sin(g)
    m=np.stack([np.ones_like(g),g,g],axis=1)
    return abs(residual_fit(m,2*g+3*x,x)-3.)<1.e-10

def standard(a):
    return (a-np.average(a))/max(1.e-10,np.sqrt(np.mean((a-a.mean())**2)))

def rebuild(src):
    is_c=src=='c1'
    if is_c:
        keys=['subject_id','session_id','run_id','trial_id']
        fields='choice stimulus strength rt sr_mapping pupil_raw prev_choice drug prev_correct'.split()
        p=b.one('c1','df.csv')
    else:
        keys=['subjnr','sessionnr','blocknr','trialnr']
        fields='resp stim coherence rt baseline_pupil decision_pupil feedback_pupil correct'.split()
        p=b.one('urai')
    df=pd.read_csv(p,usecols=keys+fields).sort_values(keys)
    u=set(df[keys[0]])
    need(release_check(u,[] if is_c else [u]),'Unavailable pool')
    need(not df.duplicated(keys).any(),'Duplicate clock')
    start='pupil_raw' if is_c else 'baseline_pupil'
    valid=df[fields].notna().all(axis=1)&df.rt.gt(0)
    emit=valid.copy()
    df['prior_complete']=df.rt.gt(0)&df[start].notna() if is_c else valid
    by=df.groupby(keys[:3],sort=False)
    for gap in (1,2):
        emit &= by[keys[-1]].diff(gap).eq(gap) & by.prior_complete.shift(gap).eq(True)
        df['base'+str(gap)]=by[start].shift(gap)
    if not is_c:
        df['last']=by.resp.shift()
        df['prev_correct']=by.correct.shift()
    allowed=df.loc[emit]
    seen=[]
    for _,f in allowed.groupby(keys[0],sort=True):
        pieces=[]
        for sub in ([f[f.drug.eq(c)] for c in [0,1]] if is_c else [f]):
            def a(key):return np.asarray(sub[key],dtype=float)
            def sign(key):return canonical(sub[key]).to_numpy()
            time=standard(np.arange(len(sub),dtype=float))
            tonic=standard(a(start))
            prev=sign('prev_choice' if is_c else 'last')
            success=a('prev_correct')
            adj=[np.ones(len(sub)),time,time**2,standard(a('base1')),standard(a('base2')),
                 standard(a('rt')),prev,success,tonic]
            if is_c:
                adj += [sign('stimulus')*a('strength'),a('sr_mapping'),prev*a('sr_mapping'),prev*success]
                x=tonic*prev
                y=sign('choice')
            else:
                phasic=standard(a('decision_pupil'))
                adj += [sign('stim')*prev*a('coherence'),phasic]
                x=tonic*phasic
                y=np.where(sign('resp')==prev,0.,1.)
            pieces.append(residual_fit(np.stack(adj,axis=1),y,x))
        seen.append(pieces[0]-pieces[1] if is_c else -pieces[0])
    need(len(seen)==len(u),'Missing subject')
    return np.array(seen),len(allowed)

def execute(d,rec):
    src=rec['parameters']['arm']
    x,support=rebuild(src)
    seed=sha256(('W19-v1/wash-empirical/'+src+'/t').encode()).digest()[:16]
    r=np.random.default_rng(int.from_bytes(seed,'big'))
    n=len(x)
    indices=r.integers(n,size=(2000,n))
    t=[]
    mu=float(sum(x)/n)
    for sample in x[indices]:
        a=sum(sample)/n
        sd=np.sqrt(sum((sample-a)**2)/(n*(n-1)))
        need(sd>1.e-12,'Degenerate draw')
        t.append((a-mu)/sd)
    scale=np.sqrt(sum((x-mu)**2)/(n*(n-1)))
    lo,hi=np.percentile(t,[2.5,97.5])
    return dict(source=src,summary=[mu,float(mu-hi*scale),float(mu-lo*scale)],n=n,support=support,
                target='universe',release=False,human_fold=True)
