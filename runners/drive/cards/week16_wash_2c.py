"""W16-WASH-2c. Source-matched aggregate descriptors and a private case check.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null, joining skipped prompts
can give false positive continuity. Under the alternative reverse coding
can bias a signal in the negative direction. Verify time, support and signs.
Verdict bands per arm, exhaustive: reject faults. Suppress small groups
and the entire case. Other comparisons are descriptions only.
"""
from pathlib import Path
from zipfile import ZipFile
from time import process_time

import numpy as np
import pandas as pd

from . import (week16 as w, week16_audit as audit, week16_bank as bank,
               week16_wash_2b as mixed, week16_bind_wash as binding)
from .week15 import require,digest
from runners.stage14.common import atomic,freeze,read,now


PLAN=w.DESIGN/'WASH_2C.md'
EXPOSURES=('coffee','sleep_duration','menstruation','hr_acrophase drift','coffee adjusted')
RATINGS=('positive_energy','state_anxiety')
MM=('log ratio change','STAI1','Total Sleep Time (TST)','log RMSSD change','log RMSSD random slope')
PROXY=['pat_restl','pat_agitate','pat_worry']


def sources():
    return [binding.s.raw(binding.KEYS[i],pat) for i,pat in [(4,'*.zip'),(5,'*.tsv'),(6,'*.zip')]]


def meta():
    return binding.s.locate(binding.KEYS[5])/'DOCUMENTED_METADATA.json'


def inputs(u):
    files=sources()
    cal=w.completed('WASH-2-cal')
    return [PLAN,meta(),Path(binding.__file__),Path(mixed.__file__),Path(bank.__file__),
            *audit.registered('WASH-bind',files),*binding.s.pinned(binding.KEYS[4:7],files),
            *[cal/f for f in ('RESULT.json','COMPLETE.json','CHECKS.json')]]


def rng(key,i=0):
    return bank.stream('WASH-2c',key,i)


def triple(x,v):
    require(np.isfinite(x) and np.isfinite(v).all(),'Invalid simulated interval')
    return [float(x),*mixed.interval(v)]


def pair_scores(x,y,kind):
    """Rows are independent resamples. Retain participant multiplicity."""
    if kind=='change':
        return (y-x).mean(1)
    dx=x-x.mean(1,keepdims=True)
    dy=y-y.mean(1,keepdims=True)
    if kind=='correlation':
        return (dx*dy).sum(1)/np.sqrt((dx*dx).sum(1)*(dy*dy).sum(1))
    require(kind=='slope','Unregistered comparison')
    # A common scale cancels in the restricted profile. Map v to v / (1 + v)
    # to include both the common-variance and pure random-slope endpoints.
    def profile(v):
        fraction=np.asarray(v).reshape(-1,1)
        d=(1-fraction)+fraction*x*x
        singular=(d<=0).any(axis=1)
        d[singular]=1
        weight=1/d
        size=weight.sum(1)
        mx=(weight*x).sum(1)/size
        my=(weight*y).sum(1)/size
        xc=x-mx[:,None]
        yc=y-my[:,None]
        xx=(weight*xc**2).sum(1)
        beta=(weight*xc*yc).sum(1)/xx
        rss=(weight*(yc-beta[:,None]*xc)**2).sum(1)
        df=x.shape[1]-2
        score=df*np.log(rss/df)+np.log(d).sum(1)+np.log(xx*size)
        require(np.isfinite(score).all(),'Singular paired changes')
        score[singular]=np.inf
        return score,beta
    grid=np.r_[0.,1/(1+np.logspace(9,-10,60)),1.]
    ix=np.stack([profile(v)[0] for v in grid]).argmin(0)
    lo,hi=grid[np.maximum(0,ix-1)],grid[np.minimum(len(grid)-1,ix+1)]
    for _ in range(45):
        left,right=(2*lo+hi)/3,(lo+2*hi)/3
        keep=profile(left)[0]<=profile(right)[0]
        lo,hi=np.where(keep,lo,left),np.where(keep,right,hi)
    a,b=profile((lo+hi)/2)
    c,e=profile(grid[ix])
    require(np.isfinite(c).all(),'Unidentified change slope')
    return np.where(c<=a,e,b)


def paired(x,y,key,kind):
    n=len(x)
    require(n==len(y) and n>=11,'Insufficient participants')
    ix=rng(key).integers(n,size=(2000,n))
    sims=pair_scores(x[ix],y[ix],kind)
    value=pair_scores(x[None,:],y[None,:],kind)[0]
    smooth,error=cloud(x,y,key)
    out=dict(estimate=triple(value,sims))
    for label,panel in [('gaussian',smooth),('noise',error)]:
        tests=pair_scores(panel[:,0],panel[:,1],kind)
        out[label]=triple(tests.mean(),tests)
    return out


def cloud(x,y,key):
    z=np.stack([x,y])
    center=z.mean(1,keepdims=True)
    std=z.std(1,ddof=1,keepdims=True)
    root=np.linalg.cholesky(np.cov(z))
    smooth=[]
    noise=[]
    for i in range(-3,200):
        a,b,c,d=rng(key+' rival',i).normal(size=(4,len(x)))
        g=center+root@np.stack([a,b])
        e=z+.30*std*np.stack([c,-.10*c+np.sqrt(.99)*d])
        if i>=0:
            smooth.append(g)
            noise.append(e)
    return np.stack(smooth),np.stack(noise)


def diary_panel(t):
    require(t['id'].notna().all() and t.coffee.isin([0,1]).all()
            and t.menstruation.isin([0,1]).all() and t.positive_energy.isin(range(4)).all(),
            'Diary codes changed')
    t=t.copy()
    t['date']=pd.to_datetime(t.date,format='%Y-%m-%d')
    require(t.date.notna().all() and not t.duplicated(['id','date']).any(),'Duplicate date')
    t=t.sort_values(['id','date'])
    g=t.groupby('id')
    valid=t.hr_acrophase.ge(0)&t.hr_acrophase.lt(24)
    clock=t.hr_acrophase.where(valid)
    dt=clock.groupby(t.id).diff()
    t['hr_acrophase drift']=((dt+12)%24-12).where(g.date.diff().eq(pd.Timedelta(days=1)))
    t['sleep_duration']=t.sleep_duration.where(t.sleep_duration.gt(0))
    require((t.state_anxiety.eq(0)|t.state_anxiety.between(20,80)).all(),'Anxiety coding changed')
    t['state_anxiety']=t.state_anxiety.where(t.state_anxiety.between(20,80))
    return t.set_index(['id','date'])


def residuals(t,rating):
    sub=t[['coffee',rating,*EXPOSURES[1:4]]].dropna()
    parts=[]
    for _,g in sub.groupby(level=0):
        if g.coffee.nunique()<2 or g[rating].nunique()<2:
            continue
        x=np.column_stack([np.ones(len(g)),g.values[:,2:]])
        y=g.values[:,:2]
        beta,_,rank,_=np.linalg.lstsq(x,y,rcond=None)
        errors=y-x@beta
        if len(g)-rank>=2 and np.all(errors.std(0)>1.e-8):
            parts.append(pd.DataFrame(errors,index=g.index,columns=['coffee adjusted',rating]))
    return pd.concat(parts) if parts else pd.DataFrame(columns=['coffee adjusted',rating],index=t.index[:0])


def diary(path):
    cols=['id','date','coffee','sleep_duration','menstruation','hr_acrophase',*RATINGS]
    t=pd.read_csv(path,sep='\t',usecols=cols)
    require(t.id.nunique()==43 and len(t)==3969,'Diary layout changed')
    notes={r['name']:r for r in read(meta())['features']}
    require(notes['coffee']['coding']=='Wording unclear' and
            'Irregular time interval' in notes['state_anxiety']['comments'],'Review response key')
    z=diary_panel(t)
    out=[]
    for rating in RATINGS:
        for name in EXPOSURES:
            panel=residuals(z,rating) if name=='coffee adjusted' else z
            value=mixed.contrast(panel,name,rating,'W16-2c '+rating+' '+name)
            out.append(dict(target=rating,exposure=name,**value))
    both=z[['coffee',*RATINGS]].dropna()
    eligible=both.groupby(level=0).nunique().min(axis=1)>1
    require(eligible.sum()<11,'Common coffee support changed. Verify paired analysis before proceeding')
    return out


def clock(day,ts):
    times=ts.astype(str).str.strip()
    times=times.mask(times.str.count(':')==1,times+':00')
    t=pd.to_timedelta(times,errors='coerce').dt.total_seconds()
    key=pd.to_numeric(day,errors='coerce')
    return (86400*(key-1)+t).where(t.ge(0)&t.lt(86400)&key.isin([1,2]))


def log_rmssd(rr,lo,hi):
    time=clock(rr.day,rr.time).to_numpy()
    ibi=rr.ibi_s.to_numpy(float)
    within=(time>=lo)&(time<hi)
    if np.any(np.diff(time[within])<0):
        return np.nan
    valid=within&(ibi>=.3)&(ibi<=2)
    keep=valid[1:]&valid[:-1]&(np.diff(time)<=3)&(np.diff(time)>=0)
    diff=np.diff(ibi)[keep]
    if len(diff)<30 or not np.any(diff):
        return np.nan
    return .5*np.log(np.mean(diff**2))


def night(sleep,rr):
    first=clock(sleep['Onset Date'],sleep['Onset Time'])
    last=clock(sleep['Out Bed Date'],sleep['Out Bed Time'])
    valid=(last-first).where((last-first)>=7200)
    if not valid.notna().any():
        return np.nan,np.nan
    i=valid.idxmax()
    tst=float(sleep.loc[i,'Total Sleep Time (TST)'])
    if not 0<tst<=valid[i]/60+1:
        return np.nan,np.nan
    return tst,log_rmssd(rr,last[i]-3600,last[i])-log_rmssd(rr,first[i],first[i]+3600)


def ratios(t):
    cols=['Cortisol NORM','Melatonin NORM']
    if len(t)!=2 or set(t.SAMPLES)!={'before sleep','wake up'}:
        return np.full(2,np.nan)
    a=t.set_index('SAMPLES').loc[['before sleep','wake up'],cols].to_numpy(float)
    if not np.isfinite(a).all() or (a<=0).any():
        return np.full(2,np.nan)
    return np.log(a[:,0]/a[:,1])


def paired_inputs(path):
    tables={'RR.csv':['day','time','ibi_s'],'sleep.csv':['Onset Date','Onset Time','Out Bed Date',
            'Out Bed Time','Total Sleep Time (TST)'],'questionnaire.csv':['STAI1'],
            'saliva.csv':['SAMPLES','Cortisol NORM','Melatonin NORM']}
    collected=[]
    with ZipFile(path) as z:
        index={}
        for name in z.namelist():
            f=Path(name)
            if not binding.safe(name) or f.name not in tables:
                continue
            group=index.setdefault(f.parent,{})
            require(f.name not in group,'Duplicate laboratory file')
            group[f.name]=name
        require(len(index)==22 and sum('saliva.csv' in g for g in index.values())==21,
                'Changed laboratory coverage')
        for group in index.values():
            if group.keys()!=tables.keys():
                continue
            def table(k):
                with z.open(group[k]) as stream:
                    return pd.read_csv(stream,usecols=tables[k])
            before,after=ratios(table('saliva.csv'))
            survey=table('questionnaire.csv').STAI1
            if len(survey)!=1 or not survey.between(20,80).all():
                continue
            duration,hrv=night(table('sleep.csv'),table('RR.csv'))
            row=[before,after,float(survey.iloc[0]),duration,hrv]
            if np.isfinite(row).all():
                collected.append(row)
    return np.asarray(collected)


def mmash(path):
    data=paired_inputs(path)
    if len(data)<11:
        return [dict(target=key,held=True) for key in MM]
    x,y,sleep_anxiety,duration,recovery=data.T
    pairs=[(x,y,'change'),(y-x,sleep_anxiety,'correlation'),(y-x,duration,'correlation'),
           (y-x,recovery,'correlation'),(y-x,recovery,'slope')]
    return [dict(target=key,people=len(data),**paired(a,b,'MMASH '+key,kind))
            for key,(a,b,kind) in zip(MM,pairs,strict=True)]


def transitions(t):
    """Use adjacent scheduled prompts, never sorted day counters or cross-night pairs."""
    dt=pd.to_datetime(t.date,format='%d/%m/%y')
    require(dt.is_monotonic_increasing and t.phase.is_monotonic_increasing and
            t[['date','phase','beepno']].notna().all().all() and
            not t.duplicated(['date','beepno']).any() and
            t.beepno.between(1,10).all() and
            ((dt!=dt.shift())|(t.beepno.diff()>0)).all(),'Invalid case calendar')
    require(t.resp_abort.dropna().isin([0,1]).all() and
            all(t[k].dropna().between(1,7).all() for k in PROXY),'Invalid case codes')
    y=t[PROXY].mean(axis=1,skipna=False).where(t.resp_abort.eq(0))
    ok=dt.eq(dt.shift())&t.phase.eq(t.phase.shift())&t.beepno.diff().eq(1)
    return pd.DataFrame(dict(phase=t.phase,x=y.shift().where(ok),y=y))


def stationary(n,g,draws):
    i=g.integers(0,n,size=draws)
    yield i
    for _ in range(1,n):
        i=np.where(g.random(draws)<.05,g.integers(0,n,size=draws),(i+1)%n)
        yield i


def dynamics(x,y):
    good=np.isfinite(x)&np.isfinite(y)
    n=good.sum(axis=-1)
    require((n>=3).all(),'Insufficient valid lag pairs')
    a=np.where(good,x,0.)
    b=np.where(good,y,0.)
    dx=np.where(good,a-(a.sum(-1)/n)[...,None],0.)
    dy=np.where(good,b-(b.sum(-1)/n)[...,None],0.)
    scale=(dx*dx).sum(-1)
    require((scale>0).all(),'Undetermined persistence')
    phi=(dx*dy).sum(-1)/scale
    return np.stack([1-phi,((dy-phi[...,None]*dx)**2).sum(-1)/(n-2)])


def taper(path):
    # Local storage only. The output adapter cannot receive a case result.
    with ZipFile(path) as z:
        members=[f for f in z.namelist() if binding.safe(f) and f.lower().endswith('.csv')]
        require(len(members)==1,'Unverified case table')
        with z.open(members[0]) as f:
            t=pd.read_csv(f,usecols=['date','phase','beepno','resp_abort',*PROXY])
    dt=pd.to_datetime(t.date,format='%d/%m/%y')
    require((dt.max()-dt.min()).days+1==239 and set(t.phase)==set(range(1,6)),'Case phases')
    results={}
    points=[]
    samples=[]
    for phase,frame in transitions(t).groupby('phase'):
        x=frame.x.to_numpy()
        y=frame.y.to_numpy()
        key='stationary '+str(phase)
        point=dynamics(x,y)
        seq=np.column_stack(list(stationary(len(x),rng(key),2000)))
        draws=dynamics(x[seq],y[seq])
        keep=np.isfinite(x)&np.isfinite(y)
        controls=cloud(x[keep],y[keep],key)
        results[str(phase)]=dict(paired=[triple(v,s) for v,s in zip(point,draws)],
            controls=[[triple(series.mean(),series) for series in dynamics(g[:,0],g[:,1])]
                      for g in controls])
        points.append(point)
        samples.append(draws)
    results['reduction_minus_before']=[triple(v,s) for v,s in zip(points[2]-points[1],samples[2]-samples[1])]
    return results


def fixture(u):
    panel=pd.DataFrame({'SAMPLES':['wake up','before sleep'],'Cortisol NORM':[4.,1.],
                        'Melatonin NORM':[2.,1.]})
    require(np.allclose(ratios(panel),[0.,np.log(2.)]),'Swapped samples')
    x=np.linspace(-2,2,25)
    y=.3+.7*x+.05*np.cos(5*x)
    b=pair_scores(x[None],y[None],'slope')[0]
    require(abs(b-.7)<1.e-6 and abs(dynamics(x,y)[0]-.3)<1.e-6,'Planted slope')
    dt=pd.DataFrame(dict(date=['01/01/01']*3+['02/01/01']*3,phase=[1]*5+[2],
                         beepno=[1,2,4,1,2,3],resp_abort=[0]*6))
    for name in PROXY:
        dt[name]=np.arange(1,7)
    require(transitions(dt).x.notna().tolist()==[False,True,False,False,True,False],'Spurious lag')
    require(mixed.fixture(u)['oracle'],'Profile check')
    return dict(oracle=True,draws=2000,rivals=200,claim=False,case_release=False)


def assemble(u,d,token,replay=False):
    w.completed(w.HOLM)
    bank_record=read(w.completed('WASH-2-cal')/'RESULT.json')
    stationary_arm=[r for r in bank_record['rows'] if r['arm']=='stationary AR']
    require(len(stationary_arm)==1 and stationary_arm[0]['panels']==200
            and stationary_arm[0]['calls']<=stationary_arm[0]['limit']==10
            and bank_record['qualified'] is False,'Review calibration disposition')
    m,c,k=sources()
    rows=[]
    for part,(name,source,fn) in enumerate([('diary',c,diary),('mmash',m,mmash),('local',k,taper)]):
        if not replay:
            atomic(d/'STAGE.json',dict(stage=name,at=now(),completed=part,total=3,cpu=process_time()))
        path=d/('cell-'+name+'.json')
        if name=='local':
            store=w.STATE/'local-case'/(token+'.json')
            require(store.resolve().is_relative_to(w.STATE.resolve()),'Local custody')
            private=fn(source)
            if not replay:
                store.parent.mkdir(exist_ok=True)
                freeze(store,dict(token=token,data=private))
            require(read(store)==dict(token=token,data=private),'Private replay mismatch')
            value=dict(private=True)
        else:
            value=fn(source) if not replay else read(path)['value']
        expected=dict(name=name,token=token,value=value,sha=digest(value))
        if not replay:
            freeze(path,expected)
        require(read(path)==expected,'Unverified checkpoint')
        if name!='local':
            rows.extend(dict(source=name,**entry) for entry in value)
    return dict(sample=2000,rows=rows,qualified=False,retain=False,
                limit='Rating labels are incomplete. The two-visit observations cannot establish a stress mechanism. '
                      'There is no individual or treatment inference.')
