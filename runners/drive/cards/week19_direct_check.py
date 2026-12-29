"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""
from . import week19_bind as b
from .week19_direct_primary import review,FILES as base_files
from .week19_run import need
from .week19_history import release_check
import pandas as pd
import numpy as np
from hashlib import sha256
from scipy.linalg import svd

FILES=base_files+['week19_direct_primary.py']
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

def rebuild(src,labels):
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
    if not is_c:
        for name in ['feedback_pupil','coherence','rt']:
            df['last_'+name]=by[name].shift(1)
    allowed=df.loc[emit]
    seen={name:[] for name in labels}
    for _,rows in allowed.groupby(keys[0],sort=True):
        results=[]
        for sub in ([rows[rows.drug==1],rows[rows.drug==0]] if is_c else [rows]):
            def vec(name):return sub[name].to_numpy(dtype=float)
            def sign(name):return canonical(sub[name]).to_numpy()
            t=standard(np.arange(len(sub)))
            common=[np.ones(len(t)),standard(vec('rt')),t*t,t]
            if is_c:
                raw=vec('pupil_raw')
                more=[standard(raw),vec('strength')*sign('stimulus'),vec('sr_mapping'),vec('prev_correct')]
                record={}
                if 'tonic' in labels:record['tonic']=sum(raw)/len(t)
                if 'serial' in labels:
                    record['serial']=-residual_fit(np.stack(common+more,axis=1),sign('choice'),sign('prev_choice'))
                results.append(record)
            else:
                base=standard(vec('base1'))
                controls=common+[standard(vec('base2')),base,standard(vec('baseline_pupil'))]
                for name in labels:
                    if name=='carry':
                        last=sign('last')
                        feedback=standard(vec('last_feedback_pupil'))
                        x=base*feedback
                        y=-1.*(last!=sign('resp'))
                        context=controls+[last*sign('stim')*vec('coherence'),last,vec('prev_correct'),
                                  standard(vec('last_rt')),feedback,standard(abs(vec('last_coherence')))]
                    else:
                        x=-standard(abs(vec('coherence')))
                        y=standard(vec(name+'_pupil'))
                        context=controls
                    seen[name].append(residual_fit(np.column_stack(context),y,x))
        if is_c:
            for name in labels:seen[name].append(results[0][name]-results[1][name])
    need(all(len(v)==len(u)for v in seen.values()),'Census')
    return seen,len(allowed)
def execute(d,rec):
    pp=rec['parameters']
    src=pp['source']
    seen,support=rebuild(src,pp['check']['endpoints'])
    n=len(next(iter(seen.values())))
    code=int.from_bytes(sha256(('W19-v1/direct-empirical/'+src).encode()).digest()[:16],'big')
    draws=np.random.default_rng(code).integers(0,n,(2000,n))
    result={}
    for name,v in seen.items():
        x=np.asarray(v)
        mu=float(sum(x)/n)
        scale=np.sqrt(sum((x-mu)**2)/(n*(n-1)))
        t=[]
        for b in draws:
            s=x[b]
            m=sum(s)/n
            sd=np.sqrt(sum((s-m)**2)/(n*(n-1)))
            need(sd>1.e-12,'Degenerate draw')
            t.append((m-mu)/sd)
        low,high=np.percentile(t,[2.5,97.5])
        result[name]=[mu,float(mu-high*scale),float(mu-low*scale)]
    return dict(source=src,n=n,target='universe',support=support,summary=result,human_fold=True,release=False)
