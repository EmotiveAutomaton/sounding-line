"""Time-use eligibility and activity neighbors for AQ3.

DESIGN CHECK (2026-12-16)
Lessons read: LESSONS §§2–5 and CONTROLS §1. Gates, null/alternative/direction:
both mechanisms permit missing neighbors. A gap must stay missing, conflicting
companions must never become alone, and reversing the comparison must exchange
the two neighbors. Verdict bands per arm, exhaustive: missing source or clock
closes the fit. At least 500 eligible forward pairs opens A and B. Fewer opens
only B. No directional test is attached to the count.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from runners.stage14.common import filehash
from . import week11_r44_survey as survey, week11_r44_aq2_bind as authority
from .week11_r44_common import check, design_for, summary

atus=survey.s.atus
KEYS=atus.KEYS
RATINGS=['happy','sad','stress','tired','pain','meaning']
KINDS=['company','alone','skilled','television','body']
LIMIT=('Feelings were rated the next day. A feeling can be about what is coming, which the mirror '
       'answers only in part. Sad and stressed are kinds of feeling, not needs. A day’s schedule '
       'scripts much of what follows. Unknown or conflicting companions are missing, and the figures '
       'describe the rated sample, unweighted.')


def sources():
    pins=survey.pins('U31-bind')
    for p in (Path(__file__),Path(survey.__file__),Path(authority.__file__)):
        pins[p]=filehash(p)
    return {**pins,**authority.authorities()}


def design(unit):
    if unit!='U31-AQ3-bind':raise ValueError(unit)
    return design_for('Rated episodes in four US time-use surveys and their adjacent activities',
                      ['U31-bind'],sources(),cap=900,peak=4)


def join(rated,act,who):
    if act.duplicated(KEYS).any() or rated.duplicated(KEYS).any():
        raise ValueError('Nonunique diary activity')
    data=rated.copy()
    for prefix,step in [('after',1),('before',-1)]:
        link=rated[KEYS].copy()
        link['TUACTIVITY_N']+=step
        v=link.merge(act,on=KEYS,how='left',sort=False,validate='one_to_one')
        persons=who.merge(link,on=KEYS,how='inner',validate='many_to_one')
        known=persons.groupby(KEYS,sort=False).TUWHO_CODE.agg(survey.classify)
        by=pd.DataFrame(known.tolist(),index=known.index,columns=['company','alone']).reset_index()
        v=v.merge(by,on=KEYS,how='left',sort=False,validate='one_to_one')
        code=v.TRCODE.astype('Int64').astype('string').str.zfill(6)
        data[prefix+'_family']=code.str[:2].to_numpy()
        data[prefix+'_clock']=hour(v.TUSTARTTIM).to_numpy()
        for k in KINDS:
            if k in ('company','alone'):vals=v[k].astype(float)
            else:vals=code.str.startswith(tuple(survey.CODES[k])).astype(float)
            data[prefix+'_'+k]=vals.to_numpy()
    current=rated[KEYS].merge(act,on=KEYS,how='left',sort=False,validate='one_to_one')
    if not np.array_equal(current.TRCODE.to_numpy(),rated.TRCODE.to_numpy()):
        raise ValueError('Activity and ratings disagree')
    data['hour']=hour(current.TUSTARTTIM).to_numpy()
    return data


def hour(values):
    fields=values.astype('string').str.extract(r'^(\d{1,2}):([0-5]\d)(?::[0-5]\d)?$')
    h=fields[0].astype(float)
    return h.where(h.between(0,23))


def load_frame():
    rated=survey.episodes()
    if (len(rated),rated.person.nunique())!=(121644,41295):
        raise ValueError('U31 support changed')
    out=[]
    for year,spec in atus.sources()[0].items():
        act=atus.read_source(spec['act'],[*KEYS,'TRCODE','TUSTARTTIM'])
        who=atus.read_source(spec['who'],[*KEYS,'TUWHO_CODE'])
        out.append(join(rated[rated.year.eq(year)].reset_index(drop=True),act,who))
    return (pd.concat(out,ignore_index=True).rename(columns={'WU'+k.upper():k for k in RATINGS})
            .sort_values(['person','TUACTIVITY_N'],kind='stable').reset_index(drop=True))


def within(people):
    a=np.asarray(people)
    if np.any(a[1:]<a[:-1]):raise ValueError('Unordered people')
    idx=np.arange(len(a))
    pieces=[]
    for delta in range(1,int(pd.Series(a).value_counts().max()) if len(a) else 1):
        l=idx[:-delta][a[:-delta]==a[delta:]]
        pieces.append((l,l+delta))
    if not pieces:return idx[:0],idx[:0]
    return tuple(map(np.concatenate,zip(*pieces)))


def matches(y,indices):
    left,right=indices
    dh,ds,dt=(y[left,:3]-y[right,:3]).T
    use=(dh==0)&(ds*dt<0)
    high=ds[use]>0
    i,j=left[use],right[use]
    return np.where(high,i,j),np.where(high,j,i)


def bind(x):
    people=x.person.to_numpy()
    i,j=matches(x[RATINGS].to_numpy(float),within(people))
    result=dict(episodes=len(x),people=x.person.nunique(),clock='TUSTARTTIM',
                valid_start=int(x.hour.notna().sum()),matched=len(i),matched_people=len(np.unique(people[i])))
    for side in ('after','before'):
        family=x[side+'_family']
        available=family.notna()
        readable=x[side+'_company'].notna().to_numpy()
        eligible=readable[i]&readable[j]
        totals=pd.DataFrame({'family':family,'known':readable}).groupby('family').known.agg(['size','sum'])
        result[side]=dict(held=available.sum(),readable=readable.sum(),
            people=x.loc[available,'person'].nunique(),readable_people=x.loc[readable,'person'].nunique(),
            valid_start=x.loc[available,side+'_clock'].notna().sum(),
            two_or_more=x.loc[available].groupby('person').size().ge(2).sum(),
            by_family={k:dict(held=int(r['size']),readable=int(r['sum'])) for k,r in totals.iterrows()},
            matched=eligible.sum(),matched_people=len(np.unique(people[i[eligible]])))
    a=result['after']
    result['bound']=bool(a['held'] and a['readable'] and a['valid_start']==a['held'] and result['valid_start']==len(x))
    result['form_a']=bool(result['bound'] and a['matched']>=500)
    return result


def fixture():
    frame=pd.DataFrame(dict(TUCASEID=[1,1,1,2,2],TUACTIVITY_N=[1,2,4,1,2],TRCODE=[110101,120303,50101,50101,50101],
                      TUSTARTTIM=['00:01:00','04:00','12:03','23:59','10:00']))
    who=pd.DataFrame(dict(TUCASEID=[1,1,1,1,2],TUACTIVITY_N=[1,2,2,4,2],TUWHO_CODE=[18,54,18,21,22]))
    rated=frame.drop(columns='TUSTARTTIM').assign(person=frame.TUCASEID,happy=3,sad=[4,0,4,2,2],stress=[1,4,4,5,6],pain=1,tired=0,meaning=2)
    x=join(rated,frame,who)
    b=bind(x)
    assert b['matched']==1 and b['after']['held']==2 and b['before']['readable']==1
    assert x.after_television.iloc[0]==1 and pd.isna(x.after_company.iloc[0]) and pd.isna(x.after_skilled.iloc[1])
    assert x.before_alone.iloc[1]==1 and b['after']['matched']==0 and not b['form_a']
    assert x.hour.tolist()==[0,4,12,23,10]
    return dict(no_bridging=True,conflicts_missing=True,clock=True,equal_happiness=True)


def run(unit,directory,mode):
    b=bind(load_frame())
    summary(directory,unit,cells=b,decision='descriptive' if b['bound'] else 'void',limit=LIMIT)
