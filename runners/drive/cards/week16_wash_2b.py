"""W16-WASH-2b. Whole-person descriptions on identified participant-dates.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null treating duplicate ratings
as independent visits can bias precision in the positive direction. Under
the alternative a date mismatch can bias a real association in the negative
direction. Require a unique exposure per visit and resample people intact.
Verdict bands per arm, exhaustive: reject changed pairs and numerical faults.
Suppress small cells. No estimate overrides the failed session tests.
"""
from pathlib import Path
from time import process_time
import numpy as np
import pandas as pd

from . import week16 as w,week16_bind_wash as binding,week16_bank as bank,week16_audit as audit
from .week15 import require,digest
from runners.stage14.common import atomic,freeze,read,now


PLAN=w.DESIGN/'WASH_2B.md'
ASSAYS=('progesterone','estradiol','testosterone','cortisol')
LAYOUT={'face':(598,3842,ASSAYS,('health','avg','sexdim','sym')),
        'disgust':(375,2276,('prog','estr','test','cort'),
                   ('pathogen_disgust','moral_disgust','sexual_disgust'))}
GROUP=['oc_id','date']


def sources():
    return [binding.s.raw(k,'*.csv') for k in binding.KEYS[2:4]]


def inputs(u):
    files=sources()
    d=w.completed('WASH-2-cal')
    return [PLAN,Path(binding.__file__),Path(bank.__file__),
            *audit.registered('WASH-bind',files),*binding.s.pinned(binding.KEYS[2:4],files),
            *[d/f for f in ('RESULT.json','COMPLETE.json','CHECKS.json')]]


def days(t,hormones):
    keys=['block','pill',*hormones]
    require(t[GROUP+['manip']].notna().all().all() and t.pill.dropna().isin([0,1]).all(),
            'Unresolved diary or pill code')
    require((t.groupby(GROUP)[keys].nunique(dropna=False)<=1).all().all(),'Conflicting visit')
    v=t.loc[t.pill.eq(0)]
    g=v.groupby(GROUP,sort=True)
    ratings=v.groupby(GROUP+['manip']).rating.mean().unstack()
    return g[list(hormones)].first().join(g.rating.mean().rename('pooled')).join(ratings)


def cohort(label,path):
    people,visits,cols,groups=LAYOUT[label]
    audit.registered('WASH-bind',[path])
    t=pd.read_csv(path,usecols=[*GROUP,'block','pill',*cols,'manip','rating'],low_memory=False)
    ref=read(w.completed('WASH-bind')/'RESULT.json')['rows']
    checks=binding.s.table(label,t,'oc_id',['block','date',*cols,'rating'])
    require(all(c in ref for c in checks) and t.oc_id.nunique()==people
            and t.groupby(GROUP).ngroups==visits and set(t.manip)==set(groups),'Inventory changed')
    return days(t,cols).rename(columns=dict(zip(cols,ASSAYS)))


def normalize(x,y,n):
    """Center each contiguous person, keeping panels in separate rows."""
    start=np.r_[0,n.cumsum()[:-1]]
    def total(a):
        return np.add.reduceat(a,start,axis=-1)
    def scale(a):
        d=a-np.repeat(total(a)/n,n,axis=-1)
        ss=total(d*d)
        require(np.isfinite(ss).all() and (ss>0).all(),'Constant input')
        return d*np.repeat(np.sqrt((n-1)/ss),n,axis=-1)
    z,t=scale(x),scale(y)
    r=total(z*t)/(n-1)
    require(np.max(abs(r))<=1+1e-8,'Correlation outside bounds')
    return z,t,np.clip(r,-1,1)


def combine(k,r):
    """Compress sufficient statistics by visits, independently for each draw."""
    order=np.argsort(k,kind='stable')
    sizes,first,counts=np.unique(k[order],return_index=True,return_counts=True)
    v=r[:,order]
    return sizes,np.broadcast_to(counts,(len(r),len(counts))),np.add.reduceat(v,first,axis=1),np.add.reduceat(v*v,first,axis=1)


def profile(parts,ratio):
    k,n,s,ss=parts
    d=1+np.asarray(ratio).reshape(-1,1)*k
    w=k/d
    a=(n*w).sum(axis=1)
    b=(s*w).sum(axis=1)/a
    df=(n*k).sum(axis=1)-1
    rss=((n-ss)*k+w*ss).sum(axis=1)-a*b*b
    require(np.all(rss>0) and np.isfinite(rss).all(),'Singular random slope')
    return df*np.log(rss/df)+(n*np.log(d)).sum(axis=1)+np.log(a),b


def slope(k,r,bootstrap=None):
    if bootstrap is None:
        parts=combine(k,r)
    else:
        # Each draw is a set of person multiplicities. Never resample rows.
        m=bootstrap
        sizes=np.unique(k)
        panel=(k[:,None]==sizes).astype(float)
        parts=sizes,m@panel,m@(panel*r[:,None]),m@(panel*(r*r)[:,None])
    grid=np.r_[0.,np.logspace(-7,6,28)]
    obj=np.vstack([profile(parts,v)[0] for v in grid])
    j=obj.argmin(axis=0)
    require((j<len(grid)-1).all(),'Variance ratio reached upper grid')
    lo=grid[np.maximum(0,j-1)]
    hi=grid[j+1]
    for _ in range(48):
        left=(2*lo+hi)/3
        right=(lo+2*hi)/3
        take=profile(parts,left)[0]<=profile(parts,right)[0]
        hi=np.where(take,right,hi)
        lo=np.where(take,lo,left)
    v=(lo+hi)/2
    criterion,coef=profile(parts,v)
    baseline,ordinary=profile(parts,0.)
    return np.where(baseline<=criterion,ordinary,coef)


def direct(k,r,ratio):
    """Construct complete residual contrast blocks for the numerical fixture."""
    from scipy.linalg import block_diag
    x,y=[],[]
    blocks=[]
    for size,z in zip(k,r):
        a=np.zeros(size)
        a[0]=np.sqrt(size)
        v=a*z
        v[1]=np.sqrt(size*(1-z*z))
        x.extend(a)
        y.extend(v)
        blocks.append(np.eye(size)+ratio*np.outer(a,a))
    cov=block_diag(*blocks)
    x,y=np.array(x),np.array(y)
    g=np.linalg.solve(cov,x)
    coef=(g@y)/(g@x)
    e=y-x*coef
    df=len(e)-1
    return df*np.log((e@np.linalg.solve(cov,e))/df)+np.linalg.slogdet(cov)[1]+np.log(g@x),coef


def fixture(u):
    k=np.array([2,2,3,4,6,7]*2)
    r=np.tile([.1,.8,-.6,.25,.35,.8],2)
    for v in (0.,.2,1.,9.):
        a,b=profile(combine(k,r[None]),v)
        require(np.allclose([a[0],b[0]],direct(k,r,v),atol=1.e-10,rtol=1.e-10),'Profile check')
    est=slope(k,np.stack([r,-r]))
    require(est[0]>0 and abs(est.sum())<1.e-9,'Signed effects')
    return dict(oracle=True,draws=2000,rivals=200,claim=False)


def interval(x):
    a,b=np.quantile(x,[.025,.975])
    return [float(a),float(b)]


def resample(k,r,key):
    rng=bank.stream('WASH-2b',key,0)
    count=rng.multinomial(len(r),np.full(len(r),1/len(r)),size=2000)
    fixed=slope(k,r[None])[0]
    estimates=slope(k,r,count.astype(float))
    return dict(correlation=[float(r.mean()),*interval(count@r/len(r))],
                slope=[float(fixed),*interval(estimates)])


def rivals(x,y,n,r,key):
    cov=np.dot(x,y)/np.sum(n-1)
    require(abs(cov)<1.,'Perfect dependence')
    smooth=[]
    error=[]
    for i in range(-3,200):
        rng=bank.stream('WASH-2b',key+' controls',i)
        a,b,c,d=rng.normal(size=(4,len(x)))
        g=normalize(a,a*cov+b*np.sqrt(1-cov*cov),n)[2]
        e=normalize(x+.30*c,y+.30*(-.10*c+np.sqrt(.99)*d),n)[2]
        if i>=0:
            smooth.append(g)
            error.append(e)
    def summarize(panel):
        v=np.asarray(panel)
        out={}
        for label,data in [('correlation',v.mean(axis=1)),('slope',slope(n-1,v))]:
            out[label]=[float(data.mean()),*interval(data)]
        return out
    return dict(gaussian=summarize(smooth),noise=summarize(error))


def contrast(panel,assay,target,key):
    subset=panel[[assay,target]].dropna().sort_index()
    require(subset.index.is_unique,'Duplicate person-date')
    sizes=subset.groupby(level=0).nunique()
    keep=sizes.index[(sizes>1).all(axis=1)]
    subset=subset.loc[subset.index.get_level_values(0).isin(keep)]
    n=subset.groupby(level=0).size().to_numpy()
    if len(n)<11:
        return dict(held=True)
    x,y,r=normalize(subset[assay].to_numpy(),subset[target].to_numpy(),n)
    result=resample(n-1,r,key)
    result.update(people=len(n),dates=len(x),controls=rivals(x,y,n,r,key))
    steady=n>=3
    if steady.sum()>=11 and ((~steady).sum()==0 or (~steady).sum()>=11):
        a=r[steady]
        b=bank.stream('WASH-2b',key+' three',0).choice(a,size=(2000,len(a))).mean(axis=1)
        result.update(three=dict(people=len(a),dates=int(n[steady].sum()),
                               correlation=[float(a.mean()),*interval(b)]))
    return result


def assemble(u,d,token,replay=False):
    w.completed(w.HOLM)
    rows=[]
    screen=read(w.completed('WASH-2-cal')/'RESULT.json')
    failed={r['arm'] for r in screen['rows'] if r['arm'] in ('face sessions','disgust sessions')
            and r['panels']==200 and r['limit']==10 and r['calls']>10}
    require(len(failed)==2 and not screen['qualified'],'Recheck session controls')
    for label,path in zip(LAYOUT,sources()):
        panel=None if replay else cohort(label,path)
        for target in ('pooled',*LAYOUT[label][-1]):
            for assay in ASSAYS:
                key='-'.join([label,target,assay])
                f=d/('cell-'+key+'.json')
                if not replay:
                    value=contrast(panel,assay,target,key)
                    freeze(f,dict(token=token,key=key,value=value,sha=digest(value)))
                    atomic(d/'STAGE.json',dict(at=now(),stage=label,count=len(rows)+1,total=36,cpu=process_time()))
                item=read(f)
                require(item['token']==token and item['key']==key and item['sha']==digest(item['value']),
                        'Paired checkpoint mismatch')
                rows.append(dict(source=label,target=target,assay=assay,**item['value']))
    return dict(sample=2000,rows=rows,qualified=False,retain=False,
        limit='Both session shuffles exceeded their false-call allowance. Concurrent ratings and hormone assays '
              'cannot establish a causal effect, a behavioral mechanism or equivalence.')
