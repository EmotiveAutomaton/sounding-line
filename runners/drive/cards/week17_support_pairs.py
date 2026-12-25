"""Actor-partner arms for SOCIAL-4, with cluster uncertainty.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: alignment errors and cyclic missing days
can inflate and mask associations. Require exact partner and lead keys.
Verdict bands per arm, exhaustive: refuse wrong source or controls. Withhold
under-supported, unidentifiable or degenerate comparisons. Otherwise describe
only the observed association and its limitations in the parent report.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import expit
from runners.stage14.common import REPO,now,read,filehash,atomic,freeze
from .week15 import digest,require
from . import week17 as w, week17_bind as bind, week17_gate as gate,week17_coef as coef

PARENTS=[w.HOLM,'SOCIAL-4-cal','SOCIAL-bind']
UNITS=['W17-SOCIAL-4-pairs-'+v for v in ('hassles','daily1','daily2')]
MEMORY,FORECAST=4,2400
SHA=['29c10803b3dad6c74d953b42120ea34b5d5f1248a88a91d090840f7731ddf7fe',
     'd827ed030f45f8aef5d2447c2790a65fc820f9a4dd977514c83fe4f2362e1266',
     '6e03277c57dea4f5f86e62b0a3da87e540676fd929b54ab413e97fd6800bf8dc']


def ready():
    require(gate.audit('SOCIAL-4')['passed'],'Calibration')
    gate.authenticated(w.HOLM)


def source(i):
    slug='levavi-francy-dyadic-diary' if i else 'couples-daily-hassles'
    path=bind.one(slug,'study%d_data.sas7bdat'%i if i else 'ESM data_disclosing daily hassles.sav')
    base=bind.folder(slug)
    require(path.resolve().is_relative_to(base.resolve()),'Escaped source')
    return path,base


def inputs(u):
    i=UNITS.index(u)
    f,base=source(i)
    require(filehash(f)==SHA[i],'File identity')
    item=read(gate.authenticated('SOCIAL-bind')[0]/'RESERVATION.json')['review']
    pins=read(w.STATE/'reviews'/item['review'])['pins']
    files=[base/'SOURCE.json',base/'REPORTING_R48.md']
    for p in files:
        require(pins[str(p.resolve())]==filehash(p),'Metadata changed')
    return files+[f,Path(bind.__file__),Path(coef.__file__),Path(gate.__file__),
                  w.DESIGN/'SUPPORT_PAIRS.md',REPO/'tools/week17_companion_slots.py',
                  REPO/'tests/test_week17_support_pairs.py']


def joins(x):
    require(not x.duplicated(['couple','id','day']).any() and
            not x[['couple','id','day']].isna().any().any(),'Uncertain day')
    require(x.groupby('couple').id.nunique().max()==2,'Dyad')
    if 'sexact' in x:
        nxt=x[['couple','id','day','sexact']].rename(columns={'sexact':'lead'})
        nxt.day-=1
        x=x.merge(nxt,on=['couple','id','day'],how='left',validate='1:1')
    other=x.merge(x,on=['couple','day'],suffixes=('','_other'))
    both=other[other.id!=other.id_other].copy()
    require(not both.duplicated(['couple','id','day']).any(),'Duplicate partner')
    return both


def band(label,estimate,draws,n):
    lo,hi=np.quantile(draws,[.025,.975])
    if n<11 or hi-lo<1.e-10 or not np.isfinite([lo,hi,estimate]).all():
        return dict(term=label,withheld=True)
    return dict(term=label,estimate=float(estimate),low=float(lo),high=float(hi),groups=int(n))


def within(x,target,term,cov):
    fields=['couple','id',target,term]+cov
    z=x[fields].dropna()
    g=z.couple.to_numpy()
    ids=pd.factorize(pd.MultiIndex.from_frame(z[['couple','id']]))[0]
    label=term+' to '+target
    if len(np.unique(g))<11:
        return dict(term=label,withheld=True)
    a,b=coef.partial(z[term],z[target],[z[k] for k in cov],g,(ids,))
    if (b>1e-10).sum()<11:
        return dict(term=label,withheld=True)
    est,draws=coef.draws(np.random.default_rng(171641),a,b)
    return band(label,est,draws,(b>1e-10).sum())


def case_pairs(x,target,fields):
    """All same-person discordant days, difference is event minus non-event."""
    a=x[['id','couple',target]+fields].dropna()
    require(set(a[target].unique())<={0,1},'Binary target')
    blocks=[]
    groups=[]
    for (c,_),z in a.groupby(['couple','id']):
        vals=z[fields].to_numpy(dtype=float)
        cases=z[target].to_numpy()==1
        if cases.all() or not cases.any():
            continue
        block=(vals[cases,None,:]-vals[~cases][None,:,:]).reshape(-1,len(fields))
        blocks.append(block)
        groups.extend([c]*len(block))
    if not blocks:
        return None,None
    return np.concatenate(blocks),np.unique(groups,return_inverse=True)[1]


def fit(x,weight,start):
    """Unpenalized pair-conditional logit. Reject separation and flat directions."""
    beta=start.copy()
    for _ in range(35):
        q=expit(-(x@beta))
        h=x.T@((weight*q*(1-q))[:,None]*x)
        if np.linalg.cond(h)>1.e10:
            return None
        step=np.linalg.solve(h,x.T@(weight*q))
        beta+=step
        if np.max(abs(step))<1e-8 and np.max(abs(beta))<40:
            return beta
    return None


def logit(frame,target,focus,controls,tick):
    fields=focus+controls
    x,g=case_pairs(frame,target,fields)
    held=[dict(term=k+' to '+target,withheld=True) for k in focus]
    if x is None or g.max()+1<11:
        return held
    n=int(g.max()+1)
    spread=x.std(axis=0)
    if np.any(spread<1.e-8):
        return held
    x=x/spread
    point=fit(x,np.ones(len(g)),np.zeros(x.shape[1]))
    if point is None:
        return held
    draws=[]
    rng=np.random.default_rng(171642)
    for j in range(2000):
        if j%100==0:
            tick(target,j)
        counts=np.bincount(rng.integers(n,size=n),minlength=n)
        b=fit(x,counts[g],point)
        if b is None:
            return held
        draws.append(b/spread)
    return [band(k+' to '+target,point[i]/spread[i],np.array(draws)[:,i],n) for i,k in enumerate(focus)]


def reader(i):
    import pyreadstat
    path,_=source(i)
    op=pyreadstat.read_sas7bdat if i else pyreadstat.read_sav
    meta=op(str(path),metadataonly=True)[1]
    wanted='couple id '
    if i==0:
        wanted+='trial speak listen down nerv angr moclose closet'
    else:
        wanted+='diaryday rfpos rfneg conflict sexact '
        wanted+=('poms1 poms3 poms5 poms8 poms9 poms10 poms11 poms12 poms13' if i==1 else 'ppr')
    cols=[n for n in meta.column_names if n.lower() in wanted.split()]
    require(len(cols)==len(wanted.split()),'Unmapped field')
    if i==1:
        keys=[meta.column_names_to_labels['poms'+str(j)].casefold() for j in (1,3,5,8,9,10,11,12,13)]
        require(keys=='cheerful lively hopeless annoyed resentful vigorous angry discouraged sad'.split(),'Item identities')
    a,_=op(str(path),usecols=cols)
    a.columns=a.columns.str.lower()
    a=a.rename(columns={('diaryday' if i else 'trial'):'day'})
    require(len(a)==(18048,1745,5590)[i] and a.couple.nunique()==(100,44,86)[i],'Source size')
    a=a.dropna(subset=['id','couple','day']).copy()
    require((a.day%1==0).all(),'Clock')
    if i:
        a=a[a.day>=0]
        require(set(a.conflict.dropna().unique())=={0,1},'Conflict')
    z=joins(a)
    require(z.couple.nunique()>=11,'Overlap')
    return z


def calculate(i,x,tick):
    if i==0:
        x=x[x.speak_other.notna()].copy()
        x['vulnerability']=(x.down_other+x.nerv_other)/2
        x['disclosed']=x.vulnerability*x.speak_other
        x['hostility']=x.angr_other*x.speak_other
        focus=['disclosed','hostility']
        controls=['vulnerability','angr_other','speak_other','day','down','angr','nerv']
        return [within(x,y,k,[c for c in focus if c!=k]+controls) for y in ['listen','moclose','closet'] for k in focus]
    x['phase_sin']=np.sin(2*np.pi*x.day/7)
    x['phase_cos']=np.cos(2*np.pi*x.day/7)
    controls=['day','phase_sin','phase_cos','conflict','conflict_other']
    if i==1:
        def mean(cols):
            return x[['poms'+str(k)+'_other' for k in cols]].mean(1,skipna=False)
        x['sad']=mean([5,12,13])
        x['vulnerable']=x.sad*(1-x.conflict_other)
        x['angry']=mean([8,9,11])
        x['cheerful']=x.poms1_other
        x['energy']=mean([3,10])
        focus=['vulnerable','angry','cheerful']
        controls+=['energy','sad','poms3','poms10']
        care='rfpos'
    else:
        x['vulnerable']=x.rfneg_other
        focus=['vulnerable','rfpos_other']
        controls+=['rfneg']
        care='ppr'
    rows=[within(x,care,k,[v for v in focus if v!=k]+controls) for k in focus]
    x['care_centered']=x[care]-x.groupby(['couple','id'])[care].transform('mean')
    x['vulnerability_care']=x.vulnerable*x.care_centered
    for target in ['sexact','lead']:
        rows+=logit(x,target,focus+['care_centered','vulnerability_care'],controls,tick)
    return rows


def fixture(u):
    require(u in UNITS,'Source')
    a=np.array([[1.],[1.],[-1.]])
    require(abs(fit(a,np.ones(3),np.zeros(1))[0]-np.log(2))<1e-8,'Conditional odds')
    return dict(conditional=True,shift=1,draws=2000)


def assemble(u,d,token,replay=False):
    i=UNITS.index(u)
    f=d/'cell-pairs.json'
    if not replay:
        ready()
        def tick(step,j):
            atomic(d/'WORK.json',dict(at=now(),step=step,draw=j))
        tick('clock',0)
        x=reader(i)
        rows=calculate(i,x,tick)
        cell=dict(rows=rows,sample=len(x),couples=int(x.couple.nunique()))
        freeze(f,dict(unit=u,token=token,source=SHA[i],data=cell,sha=digest(cell)))
    r=read(f)
    a=r['data']
    require(r['unit']==u and r['token']==token and r['source']==SHA[i] and r['sha']==digest(a),'Replay')
    require(len(a['rows'])==(6,13,10)[i] and len({k['term'] for k in a['rows']})==len(a['rows']),'Term inventory')
    for row in a['rows']:
        if not row.get('withheld'):
            require(11<=row['groups']<=a['couples'] and row['low']<row['high'] and
                    np.isfinite(row['estimate']),'Disclosure')
    return dict(unit=u,sample=a['sample'],rows=[dict(verified=True)],
                limit='Local dyad descriptions. Diary phase is not weekday. No direct fatigue or desire item.')
