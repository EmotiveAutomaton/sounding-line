"""PLAY carryover and concurrent Meaning. Primary implementation using keyed frame joins.DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.

"""
from pathlib import Path
import numpy as np
import pandas as pd
from runners.stage14.common import freeze,read
from .week15 import digest,require
from . import week17_play as spec,week17_coef as c,week17_paired as paired


def inputs(u):
    return spec.inputs()+[Path(c.__file__),Path(paired.__file__)]


def load(k):
    df=pd.read_table(spec.path(k),usecols=spec.SCHEMAS[k].split(),dtype={'id':str})
    t=spec.CLOCKS[k]
    df[t]=pd.to_datetime(df[t],utc=True,errors='raise')
    return df


def prepare(k,df):
    t=spec.CLOCKS[k]
    if k=='0076':
        df=df[df.id.isin(df.loc[df.interaction_playful.notna(),'id'])]
        require(not df.duplicated(['id','day','beep']).any(),'Duplicate scheduled prompt')
        keys=['id','day','beep']
    else:
        require(df[t].notna().all(),'Unordered diary')
        keys=['id','day',t]
    df=df.sort_values(keys,kind='stable').reset_index(drop=True)
    df['time']=df[t].astype('datetime64[ns, UTC]').astype('int64')/3.6e12
    df.loc[df[t].isna(),'time']=np.nan
    unique=df.time.notna()&~df.duplicated(['id','time'],keep=False)
    ok=df.id.eq(df.id.shift(-1))&unique&unique.shift(-1,fill_value=False)&(df.time.shift(-1)>df.time)
    if k=='0075':
        ok &= df.day.shift(-1).sub(df.day).eq(1)
        require(not df.duplicated(['id','day']).any(),'Duplicate study day')
        exposed=df.played24hr.eq('Yes')
        next_off=df.played24hr.eq('No').shift(-1,fill_value=False)
        play=df.gaming_progress+df.gaming_relationships-df.gaming_toxic
        pleasure=df.affective_valence
        targets=[df.needs_competence_satisfied,df.needs_relatedness_satisfied-df.needs_relatedness_frustrated]
    else:
        ok &= df.day.eq(df.day.shift(-1))
        if k=='0076':
            ok &= df.beep.shift(-1).sub(df.beep).eq(1)
            play,pleasure=df.interaction_playful,df.interaction_pleasant
            targets=[df.want_other_people,df.self_esteem,df.productive]
        else:
            play,pleasure=df.fun,df.occup_pleasure
            targets=[df.occup_success]
        exposed=play.notna()
        next_off=(play<play.groupby(df.id).transform('median')).shift(-1,fill_value=False)
    selected=ok&exposed&next_off
    dt=df.time.shift(-1)-df.time
    parts=[]
    for j,target in enumerate(targets):
        prior=target
        elapsed=dt
        if k=='0076' and j:
            # Retain the last observed rotating item, not a synthetic t response.
            take=target.notna()&unique
            prior=target.where(take).groupby(df.id).ffill()
            elapsed=df.time.shift(-1)-df.time.where(take).groupby(df.id).ffill()
        data=pd.DataFrame(dict(who=df.id,time=df.time,outcome=target.shift(-1),x=play,pleasant=pleasure,
                       base=prior,dt=dt,age=elapsed))
        parts.append(data.loc[selected].dropna().copy())
    if k=='0076':
        a=pd.DataFrame(dict(who=df.id,time=df.time,outcome=df.interaction_meaningful,x=play,pleasant=pleasure,
                            base=df.want_other_people))
        parts.append(a.loc[unique].dropna().copy())
    return parts


def cohort(k,df):
    parts=prepare(k,df)
    keys=sorted(set.union(*(set(x.who) for x in parts)))
    positions=dict(zip(keys,range(len(keys))))
    estimates=[]
    support=[]
    for j,data in enumerate(parts):
        g=data.who.map(positions).to_numpy()
        ids,num=np.unique(g,return_counts=True)
        require((num>=2).sum()>=11,'Insufficient repeated people')
        x,y,p,z=[c.z(data[v]) for v in ('x','outcome','pleasant','base')]
        if 'dt' in data:
            h=data.dt.to_numpy()
            age=data.age.to_numpy()
            cov=[p,p*p,z,h,np.exp(-.45*age)*z]
            if k=='0076' and j:
                cov.append(age)
            term=x
        else:
            cov=[x,z,p,p*p,p**3,z*z]
            term=x*z
        numer,denom=c.partial(term,y,cov,g,(g,))
        # No singleton contributes within-person information.
        require((denom>1.e-10).sum()>=11,'Insufficient independent exposure variation')
        aligned=np.zeros((2,len(keys)))
        aligned[:,ids]=np.stack([numer,denom])
        estimates.append(aligned)
        support.append(dict(rows=len(g),people=int((denom>1.e-10).sum()),
                       keys=digest(list(zip(data.who.tolist(),data.time.round(5).tolist())))))
    pairs=paired.paired(np.random.default_rng(spec.SEEDS[k]),*estimates)
    carry=paired.combine(pairs[:-1] if k=='0076' else pairs)
    return carry,pairs[-1] if k=='0076' else None,support


def trial(frames):
    packs=[cohort(k,frames[k]) for k in spec.IDS]
    effect,values=paired.combine([p[0] for p in packs])
    a=packs[0][1]
    lo,hi=paired.bounds((effect,values))
    support=[p[2] for p in packs]
    people=min(row['people'] for cohort0 in support for row in cohort0)
    primary=dict(lead='SOCIAL-2',solver='primary',status='estimated',kind='closed',people=people,
        groups=people,fold_hash=digest(spec.SEEDS),membership=digest(support),support=support,
        requirements=bool(paired.bounds(a)[1]<0),lower=float(lo),upper=float(hi),estimate=float(effect),
        draws=values.tolist(),tail=int(np.sum(values<=0)))
    rows=[]
    for label,pair in zip([*spec.IDS,'attenuation','pooled'],[*(v[0] for v in packs),a,(effect,values)]):
        b0,b1=paired.bounds(pair)
        rows.append(dict(component=label,estimate=pair[0],lower=float(b0),upper=float(b1)))
    return primary,rows


def fixture(u):
    a={k:spec.artificial(k) for k in spec.IDS}
    record,rows=trial(a)
    require(record['requirements'] and record['lower']>0,'Missing planted carry or attenuation')
    return dict(planted=True,subjects=96,alignment=record['membership'])


def assemble(u,d,token,replay=False):
    require(spec.g.barrier()['SOCIAL-2']['passed'],'Calibration refusal')
    dest=d/'cell-play.json'
    if not replay:
        record,rows=trial({k:load(k) for k in spec.IDS})
        freeze(dest,dict(token=token,primary=record,rows=rows,checksum=digest([record,rows])))
    obj=read(dest)
    require(token==obj['token'] and obj['checksum']==digest([obj['primary'],obj['rows']]),'Receipt')
    return dict(unit=u,primary=obj['primary'],sample=obj['primary']['people'],rows=obj['rows'],
                limit='Observed transitions and sparse rotating items. No randomized entry into play.')
