"""Fit free weights for today and seven previous calendar days in each diary.

DESIGN CHECK (2026-12-12). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: under the null, the newest day has a
positive effect and independent older days have none. Under the alternative
an older contribution goes the other way. Failure direction: bridging a
missing calendar day gives distant observations higher weight at short lags.
The largest apparent negative lag in each null diary sets one margin for
its seven comparisons. All seven uncertainty bounds must exclude that
size before calling a miss, and the source must recover a planted reversal.
Verdict bands per arm, exhaustive: met, missed or could not say, including
unreliable same-day direction, too few informative people or shuffled hits.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import filehash,freeze,read
from . import week11_bundle as bundle, week11_cal4 as cal4
from . import week11_topup_lattice as lattice, week11_topup_worlds as worlds
from .week11_topup_gear import ROOT

K=8
FIRST=K-1
RATE=.5


def design(unit):
    source=unit.rsplit('-',1)[-1]
    prefix='T52-cal-' if '-cal-' in unit else 'T52-'
    if source not in lattice.PAIRS or unit!=prefix+'calendar1-'+source:
        raise ValueError(unit)
    authority=ROOT/'T52-list/execute_SUMMARY.json'
    if read(authority)['cells'][source]['decision']!='eligible':
        raise ValueError('Diary did not pass the consecutive-day binding')
    paths=lattice.edition(lattice.diary.diary(source))
    prior=bundle.materialize(); calibration='-cal-' in unit
    return dict(source='OpenESM diary '+source+', same-occasion daily need and feeling means',
                cap=30000 if calibration else 2200,peak=1.9,operations=['execute'],
                inputs=[*paths,*prior,authority,Path(lattice.__file__),Path(lattice.diary.__file__),
                        Path(cal4.__file__),Path(bundle.__file__),Path(worlds.__file__)],
                expected={**paths,**prior},requires=['T52-list'] if calibration else ['T52-list','T52-cal-calendar1-'+source])


def calendar(source):
    need,feeling=lattice.PAIRS[source]
    f=lattice.diary.get(source,['id','day',need,feeling]+(['interaction'] if source=='0056' else []))
    if source=='0056':f=f[f.interaction.eq(1)]
    f=f.dropna(subset=['id','day',need,feeling])
    if not np.isfinite(f[['day',need,feeling]].to_numpy(float)).all() or f.day.mod(1).ne(0).any():
        raise ValueError('Nonfinite pair or noninteger day')
    daily=f.groupby(['id','day'],as_index=False,sort=True)[[need,feeling]].mean()
    signal,feeling_value,who,lengths=pack_days(daily,need,feeling)
    info=read(ROOT/'T52-list/execute_SUMMARY.json')['cells'][source]
    if (int(np.sum(lengths-FIRST)),len(set(who)))!=(info['windows'],info['people_with_window']):
        raise ValueError('Calendar differs from the frozen binding')
    return signal,feeling_value,who,lengths


def pack_days(daily,need,feeling):
    starts=daily.id.ne(daily.id.shift()) | daily.day.diff().ne(1)
    runs=[g for _,g in daily.groupby(starts.cumsum(),sort=False) if len(g)>=K]
    who=pd.factorize(pd.Index([g.id.iloc[0] for g in runs]),sort=True)[0]
    lengths=np.array([len(g) for g in runs])
    shape=(len(runs),int(lengths.max()))
    signal=np.zeros(shape); feeling_value=np.zeros(shape)
    for i,g in enumerate(runs):
        signal[i,:len(g)]=g[need];feeling_value[i,:len(g)]=g[feeling]
    return signal,feeling_value,who,lengths


def layout(who,lengths):
    after=np.broadcast_to(np.arange(1,int(lengths.max())+1),(len(who),int(lengths.max())))
    keep=after[:,FIRST:]<=lengths[:,None]
    rows=np.nonzero(keep)[0]
    return after,keep,who[rows],rows


def fit(op,signal,after,keep,y,people,runs,draws,seed):
    # Padding is strictly after the last observed day in every run. It never
    # contributes a fitted row, a lag, a tail or a within-run shuffle value.
    blocks=op.features(signal[:,:,None],after,RATE,K=K,first=FIRST)
    x=np.concatenate((blocks['lags'],blocks['tail']),axis=2)[keep]
    point,boot,_,_,n,_=op._fit_rows(y[:,FIRST:][keep],x,people,runs,draws,np.random.default_rng(seed))
    with np.errstate(invalid='ignore',divide='ignore'):
        ratio=point[1:K]/point[0];sample=boot[:,1:K]/boot[:,:1]
    if not np.isfinite(point[:K]).all() or not np.isfinite(sample).all():return None
    weights=np.quantile(boot[:,:K],[.025,.975],axis=0)
    intervals=np.quantile(sample,[.025,.975],axis=0)
    return dict(people=n,weights=point[:K],weight_lo=weights[0],weight_hi=weights[1],
                ratios=ratio,ratio_lo=intervals[0],ratio_hi=intervals[1])


def compact(result):
    if result is None:return None
    return dict(anchor=float(result['weight_lo'][0]),negative=max(0.,-float(min(result['ratios']))),
                upper=float(min(result['ratio_hi'])),lower=float(min(result['ratio_lo'])))


def shuffled(op,signal,y,who,lengths,design,seed,count,draws):
    after,keep,people,runs=design
    valid=after<=lengths[:,None]
    summaries=[]
    for i in range(count):
        rng=np.random.default_rng([seed,7,i])
        # Padding has infinite keys, hence never exchanges with observed days.
        order=np.argsort(np.where(valid,rng.random(valid.shape),np.inf),axis=1,kind='stable')
        probe=np.take_along_axis(signal,order,axis=1)
        summaries.append(compact(fit(op,probe,after,keep,y,people,runs,draws,[seed,8,i])))
    return summaries


def crossing(summary,margin):
    return bool(summary and summary['anchor']>0 and summary['upper'] < -margin)


def reading(result,reference,margin,sensitive,informative):
    if result is None or margin is None or informative<30 or result['anchor']<=0:
        return 'could not say'
    if any(x is None for x in reference) or sum(crossing(x,margin) for x in reference)>.1*len(reference):
        return 'could not say'
    if crossing(result,margin):return 'met'
    if sensitive and result['lower'] > -margin:return 'missed'
    return 'could not say'


def fixture():
    daily=pd.DataFrame({'id':[1]*16+[2]*9,'day':[*range(8),*range(10,18),*range(9)],
                        'need':np.arange(25),'feeling':np.arange(25)})
    _,_,keys,spans=pack_days(daily,'need','feeling')
    assert keys.tolist()==[0,0,1] and spans.tolist()==[8,8,9]
    op=bundle.operator('kernel');rng=np.random.default_rng(178)
    n=39;t=19;who=np.arange(n);lengths=np.full(n,t)
    x=rng.uniform(size=(n,t));y=2*x-.8*np.roll(x,1,axis=1)+rng.normal(0,.1,x.shape)
    after,keep,person,run=layout(who,lengths)
    a=fit(op,x,after,keep,y,person,run,80,[3,0])
    original=op.kernel(y,x[:,:,None],after,who,who%2,RATE,K=K,lobe_from=1,first=FIRST,B=80,n_shuffle=0,seed=3)
    assert np.allclose(a['weights'],original['streams'][0]['w']['est'])
    assert np.allclose(a['weight_lo'],original['streams'][0]['w']['lo'])
    lengths[0]=11;after,keep,person,run=layout(who,lengths)
    before=fit(op,x,after,keep,y,person,run,40,[1,0]);x[0,11:]=900;y[0,11:]=-900
    after_fit=fit(op,x,after,keep,y,person,run,40,[1,0])
    assert np.allclose(before['weights'],after_fit['weights']) and a['weights'][1]<0<a['weights'][0]
    return dict(equal_length_bundle_reconstruction=True,missing_days_split_runs=True,
                padded_values_excluded=True,signed_plant=True)


def run(unit,directory,mode):
    source=unit.rsplit('-',1)[-1];op=bundle.operator('kernel')
    signal,y,who,lengths=calendar(source);design=layout(who,lengths)
    after,keep,people,runs=design
    informative=len(set(who[lengths>K]))
    counts=dict(people=len(set(who)),informative_people=informative,runs=len(who),windows=int(keep.sum()))
    limit='The day averages use paired reports. Calendar gaps restart the history. Short runs and noisy single-item needs limit the size of an older contribution that can be detected.'
    if '-cal-' in unit:
        mod=cal4.load('round43_kernel_every',bundle.BASE/'pf_kernel_every.py')
        mod.P,mod.T=signal.shape
        cases={}
        for i,strength in enumerate(mod.FS):
            cells=[]
            for rep in range(100):
                checkpoint=directory/f'world-{i}-{rep:03d}.json'
                if checkpoint.exists():
                    saved=read(checkpoint)
                    if (saved['strength'],saved['rep'])!=(strength,rep):raise ValueError('Checkpoint identity differs')
                else:
                    seed=5000+100*i+rep
                    X,Y,_=mod.world(np.random.default_rng([42,5000,i,rep]),strength)
                    fit0=fit(op,X[:,:,0],after,keep,Y,people,runs,mod.B,[seed,0])
                    null=shuffled(op,X[:,:,0],Y,who,lengths,design,seed,mod.NSHUF,mod.B_SHUF)
                    saved=dict(strength=strength,rep=rep,value=compact(fit0),shuffles=null)
                    freeze(checkpoint,saved)
                cells.append(saved)
            cases[strength]=cells
        anchored=[r['value']['negative'] for r in cases[0.] if r['value'] and r['value']['anchor']>0]
        margin=float(np.quantile(anchored,.95)) if len(anchored)>=80 else None
        cells={str(f):dict(worlds=len(c),anchored=sum(bool(r['value'] and r['value']['anchor']>0) for r in c),
                    met=sum(reading(r['value'],r['shuffles'],margin,True,informative)=='met' for r in c))
               for f,c in cases.items()}
        powers=[f for f in mod.FS if f>0 and cells[str(f)]['met']>=80]
        worlds.summary(directory,unit,**counts,margin=margin,cells=cells,smallest_recovered=min(powers) if powers else None,
                       source_has_power=bool(powers and cells['0.0']['met']<=10),limit=limit)
        return
    calibration=read(ROOT/('T52-cal-calendar1-'+source)/'execute_SUMMARY.json')
    if any(calibration[k]!=v for k,v in counts.items()):raise ValueError('Source calendar changed after calibration')
    actual=fit(op,signal,after,keep,y,people,runs,2000,[42,0])
    null=shuffled(op,signal,y,who,lengths,design,42,200,200)
    margin=calibration['margin']; observed=compact(actual)
    verdict=reading(observed,null,margin,calibration['source_has_power'],informative)
    worlds.summary(directory,unit,**counts,fit=actual,reading=verdict,margin=margin,
                   smallest_recovered=calibration['smallest_recovered'],shuffles=len(null),
                   shuffled_crossings=sum(crossing(t,margin) for t in null) if margin is not None else None,limit=limit)


check=worlds.check
