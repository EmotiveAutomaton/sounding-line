"""U12. Distinct-day halves, exposure and repair.

DESIGN CHECK (2026-12-15)
Lessons read: LESSONS on planted answers, L73 and L132.
Gates, null/alternative/direction: under the null, more observations should
steady weights and the fixed-world exposure slope should be nonpositive.
Trait confounding, a random jump and unrecorded severity can bias the slope
upward. Require fewer than two calls in twenty for each and keep the
registered order of the two fits. For repair, trait confounding can push
the late magnitude down without learning. Test that null separately.
Under the alternative learning should increase movement with exposure and
reduce the magnitude after repair. Require at least 16 detections at a rate.
Verdict bands per arm, exhaustive: failure of either control or sensitivity
closes its arm. A directional interval beyond the margin meets it, an
opposite or zero estimate excluding the recoverable effect misses, and
every overlap or unsupported case is undecided. Forecasts are descriptive.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from runners.stage14.common import filehash
from . import week11_r44_clock as clock
from .week11_r44_common import summary,check,design_for,bundle_file,result,interval,op

FEATURES=clock.diary.FEATURES
RATES=(.02,.05,.1)
CELLS=['fixed','trait','jump','patch',*RATES]


def design(u):
    requires={'U12-build':['U12-clock'],'U12-cal':['U12-build'],
              'U12-c':['U12-build'],'U12-a':['U12-cal'],'U12-b':['U12-cal']}[u]
    pins=clock.pins('U12-clock')
    for path in (Path(clock.__file__),bundle_file('ops/op_weights.py')):
        pins[path]=filehash(path)
    if u=='U12-c':
        from . import week11_r44_learning_read as forecasts
        path=Path(forecasts.__file__)
        pins[path]=filehash(path)
    return design_for('OpenESM 0057 day and partner structure, six feature marginals and made diaries',requires,pins,cap=40000)


def frame(real=False):
    f,_=clock.answered('0057',[*FEATURES,*clock.diary.PARTNERS]+(['int_pleasure'] if real else []))
    f=f[f.interaction.eq(1)].dropna(subset=FEATURES+(['int_pleasure'] if real else [])).copy()
    f['kind']=f[clock.diary.PARTNERS].bfill(axis=1).iloc[:,0]
    f['half']=clock.weights.halves(f)[1]
    f['pid']=pd.factorize(f.id)[0]
    f['ord']=f.groupby('pid').cumcount()
    f['day_index']=f.groupby('pid').day.rank(method='dense').astype(int)-1
    return f.reset_index(drop=True)


def layout(f):
    n=f.pid.nunique()
    p=f.pid.to_numpy()
    counts=np.bincount(p)
    if not np.array_equal(p,np.repeat(np.arange(n),counts)):
        raise ValueError('Unsorted people')
    day=f.day_index.to_numpy()
    next_index=f.groupby(['pid','kind']).ord.shift(-1)
    ix=np.arange(len(f))
    same=ix+next_index.fillna(-1).to_numpy(int)-f.ord.to_numpy()
    gap=f[['pid','day','half']].drop_duplicates().groupby(['pid','half']).day.median().unstack().reindex(columns=[0,1])
    return dict(n=n,p=p,days=day,duration=f.groupby('pid').day_index.max().to_numpy()+1,
                valid=next_index.notna().to_numpy(),same=same,half=f.half.to_numpy(),
                gap=(gap[1]-gap[0]).to_numpy(),freq=np.array([f[c].value_counts(normalize=True).reindex(range(1,7),fill_value=0) for c in FEATURES]),
                order=[np.flatnonzero(f.ord.to_numpy()==i) for i in range(counts.max())])


def generate(a,cell,rng):
    n,p=a['n'],a['p']
    x=np.column_stack([rng.choice(np.arange(1,7),len(p),p=q) for q in a['freq']])
    trait=rng.normal(size=n)
    beta=np.array([4.,4.,-4.,-3.,-3.,-3.])+rng.normal(0,1.5,(n,6))
    start=rng.integers(a['duration'])
    after=a['days']>=start[p]
    severity=np.ones(len(p))
    if cell=='patch':
        selected=rng.permutation(n)[:n//2]
        patch=after&np.isin(p,selected)
        prob=1-a['freq'][2,0]
        if 2*prob>1:
            raise ValueError('Cannot double frequency')
        hit=patch&(rng.random(len(p))<2*prob)
        x[patch,2]=1
        x[hit,2]=rng.choice(np.arange(2,7),hit.sum(),p=a['freq'][2,1:]/prob)
        severity[patch]=1.5
    if cell=='trait':
        beta[:,2]=-4+1.25*trait
        j=np.flatnonzero((x[:,2]>1)&a['valid']&(rng.random(len(p))<1/(1+np.exp(-trait[p]))))
        x[a['same'][j],2]=1
        x[a['same'][j],0]=5
    slopes=beta[p].copy()
    if cell=='jump':
        j=rng.integers(6,size=n)
        slopes[np.flatnonzero(after),j[p[after]]]+=rng.normal(0,5,n)[p[after]]
    if cell in RATES:
        target=beta+rng.normal(0,5,(n,6))
        target[:,2]=0
        update=np.zeros(len(p),bool)
        update[a['same'][a['valid']&(x[:,2]>1)]]=True
        repair=update&(x[:,2]==1)&(x[:,:2].max(axis=1)>=4)
        for ix in a['order']:
            persons=p[ix]
            slopes[ix]=beta[persons]
            occasions=x[ix]>1
            feedback=target[persons]+rng.normal(0,2,(len(ix),6))
            feedback[:,2]=np.where(repair[ix],0,-5)
            occasions[:,2]|=repair[ix]
            beta[persons]+=cell*occasions*(feedback-beta[persons])
    scaled=x.astype(float)-1
    scaled[:,2]*=severity
    y=np.clip(40+(slopes*scaled).sum(axis=1)+rng.normal(0,13,len(p)),0,100)
    return x,y


def slope(y,x,controls,idx,rng,B):
    X=np.column_stack((np.ones(len(x)),x,controls))
    cluster=np.unique(idx,return_inverse=True)[1]
    n=cluster.max()+1
    if n<20:
        raise ValueError('Too few eligible people')
    terms=X[:,:,None]*np.column_stack((X,y))[:,None,:]
    sums=np.zeros((n,*terms.shape[1:]))
    np.add.at(sums,cluster,terms)
    def solve(t):
        return (np.linalg.pinv(t[...,:-1])@t[...,-1:])[...,1,0]
    draws=[]
    for j in range(0,B,100):
        mult=rng.multinomial(n,np.full(n,1/n),size=min(B-j,100))
        draws.extend(solve((mult@sums.reshape(n,-1)).reshape(-1,*sums.shape[1:])))
    return dict(**interval(solve(sums.sum(axis=0)),draws),people=n)


def fits(a,x,y,rng,operator,B):
    p,h=a['p'],a['half']
    # Only the kept departures enter this operator. Internal repeat/shuffle
    # diagnostics are unused; whole-person intervals are drawn below.
    r=operator.run(y,x,p,h,min_half=3,keep_people=True,B=20,n_shuffle=2,seed=0)['people']
    ids=np.asarray(r['id'],int)
    delta=np.asarray(r['delta'])[0]
    diff=np.abs(delta[1]-delta[0]).ravel()
    counts=np.zeros((2,a['n'],6))
    np.add.at(counts,(h,p),x>1)
    early,late=np.log1p(counts[:,ids])
    hold=np.repeat(np.column_stack((a['gap'][ids],r['rows'])),6,axis=0)
    index=np.repeat(ids,6)
    out={}
    for key,cov in [('exposure',hold),('rise',np.column_stack((hold,(late-early).ravel())))]:
        out[key]=slope(diff,late.ravel(),cov,index,rng,B)
    eligible=(h==0)&(x[:,2]>1)&a['valid']
    follow=x[a['same'][eligible]]
    repair=(follow[:,2]==1)&(follow[:,:2].max(axis=1)>=4)
    total=np.bincount(p[eligible],minlength=a['n'])[ids]
    success=np.bincount(p[eligible],weights=repair,minlength=a['n'])[ids]
    ok=total>0
    magnitude=np.abs(delta[:,:,2]+r['w'][0][2])
    out['repair']=slope(magnitude[1,ok],success[ok]/total[ok],magnitude[0,ok],ids[ok],rng,B)
    out['repair']['pairs']=total.sum()
    return out


def choose(rows,part):
    checks=['trait'] if part=='repair' else CELLS[:4]
    def count(k):
        return rows[str(k)][part]['passes']
    ok=all(count(c)<2 for c in checks)
    if part!='repair':
        ok=ok and rows['fixed'][part]['median']<=0
    rate=next((v for v in RATES if count(v)>=16),None)
    return dict(eligible=bool(ok and rate),rate=rate,control=bool(ok),
                margin=max([0]+[rows[str(k)][part]['margin'] for k in checks]))


def fixture():
    from . import week11_r44_learning_read as forecasts
    forecasts.fixture()
    a=np.arange(30.)
    fit=slope(2*a+1,a,np.cos(a),np.arange(30),np.random.default_rng(1),40)
    assert np.isclose(fit['est'],2.)
    entries={str(k):{'exposure':dict(passes=18 if k in RATES else 0,median=-1,margin=.1)} for k in CELLS}
    assert choose(entries,'exposure')['eligible']
    entries['patch']['exposure']['passes']=2
    assert not choose(entries,'exposure')['eligible']
    return dict(slope=2,patch_two_of_twenty_refused=True,distinct_day_split=clock.weights.fixture())


def run(u,directory,mode):
    rng=np.random.default_rng(0)
    operator=op('weights')
    if u in ('U12-a','U12-b','U12-c'):
        from . import week11_r44_learning_read
        return week11_r44_learning_read.run(u,directory)
    f=frame()
    a=layout(f)
    cells={}
    build=u=='U12-build'
    for cell in CELLS:
        samples=[fits(a,*generate(a,cell,rng),rng,operator,200) for _ in range(1 if build else 20)]
        row={}
        for name in ('exposure','rise','repair'):
            sign=-1 if name=='repair' else 1
            values=[s[name] for s in samples]
            estimates=[s['est'] for s in values]
            row[name]=dict(worlds=len(values),median=np.median(estimates),
                           passes=sum(int(s['hi']<0 if sign<0 else s['lo']>0) for s in values),
                           margin=np.quantile(np.asarray(estimates)*sign,.95))
        cells[str(cell)]=row
    gates={} if build else {k:choose(cells,k) for k in ('exposure','rise','repair')}
    selected=next((k for k in ('exposure','rise') if not build and gates[k]['eligible']),None)
    summary(directory,u,cells=cells,gates=gates,selected=selected,people=a['n'],reports=len(f),
            decision='constructed pilot' if build else 'calibrated gates',
            limit='Whole people are resampled. Exposure uses log of one plus count. Stable traits, jumps and an unobserved severity shift compete with learning. Same kind does not establish the same partner.')
