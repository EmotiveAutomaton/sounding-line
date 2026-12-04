"""Person-specific diary fits under the originally registered SET5 count table.

DESIGN CHECK (2026-12-03). Lessons read: LESSONS §§3–5.
Under the null, held-out group slopes perform as well as pooled personal ones
and repeat intervals can straddle the registered bar. Under the alternative,
pooled personal slopes improve predictions and the corrected repeat clears
the bar. The three bands are exhaustive. A failed directional control,
an unsupported cell or a non-admitted setting cannot score the prediction.
"""
from pathlib import Path
import re
import numpy as np
import pandas as pd
from runners.stage14.common import read
from . import week9_local as local, week9_ratings as ratings, week9_r40 as common
from . import week8_diary_items as items, week9_r40_status_clock as clock

FEELINGS={'0039':['depressed'],'0064':['sad','angry','afraid','interested'],
          '0056':['int_sad','int_proud','int_ashamed','int_angry'],
          '0057':['int_sad','int_proud','int_ashamed','int_angry'],
          '0072':['parent_sad','parent_angry','parent_afraid','did_interesting'],
          '0062':['sad_daily','angry_daily','afraid_daily'],
          '0063':['down','anxious','inspired'],'0070':['sad','angry','fearful'],
          'ewhvs':['negative','positive']}
EVENTS=['beh_criticism','status_admired','status_respected','status_upstaged']
GATE=common.gear.AUTHORITY.with_name('SET1.md')


def member(unit):
    if not unit.startswith('SET5-fits-') or unit[10:] not in FEELINGS:
        raise ValueError('Unknown SET5 diary')
    return unit[10:]


def fields(m):
    return list(dict.fromkeys([*FEELINGS[m],*(k for g in items.NEEDS[m].values() for k in g),
                              *(EVENTS if m in ('0056','0057') else [])]))


def design(unit):
    m=member(unit)
    if m=='ewhvs':
        paths,pins=ratings.inputs(ratings.DIARY,['data study 2.dat','data dictionary.docx','01_descriptive statistics.R'])
    else:
        _,_,paths,pins=items.binding(m,fields(m))
    return local.design('SET5','Neubauer Study 2 ratings' if m=='ewhvs' else 'openESM '+m,
             [*paths,Path(__file__),Path(items.__file__),Path(ratings.__file__),Path(clock.__file__),
              Path(clock.diary.__file__),GATE,common.gear.ADDENDUM,common.gear.SECOND_BUNDLE],pins,15000,2.2)


def admitted(dimensions,count):
    # Use the nearest registered count at or below observed support. When the
    # number of predictors lacks a simulation use the weaker bracketing values.
    grid={}
    for line in GATE.read_text(encoding='utf8').splitlines():
        if not line.startswith('| Diary,'):
            continue
        key,day,*cells=[x.strip() for x in line.strip('|').split('|')]
        k={'one':1,'two':2,'four':4}[key.split(', ')[1].split()[0]]
        point=int(day.split()[0])
        grid[k,point]=[float(re.search(r'\d+\.\d+',c).group()) if re.search(r'\d+\.\d+',c) else None for c in cells[:3]]
    ks=[dimensions] if dimensions in (1,2,4) else ([2,4] if dimensions==3 else [])
    values=[]
    for k in ks:
        pts=[t for n,t in grid if n==k and t<=count]
        if not pts:return []
        values.append(grid[k,max(pts)])
    return [s for i,s in enumerate(('level','dial','share')) if values and
            all(v[i] is not None and v[i]>=.70 for v in values)]


def fixture():
    assert 'level' in admitted(1,14) and 'dial' not in admitted(1,56)
    assert admitted(4,6)==[] and 'share' not in admitted(4,120)
    y=pd.Series([3.,2.,6.,5.]); x=pd.Series([1.,2.,4.,5.]); person=pd.Series([1,1,2,2])
    a=x-x.groupby(person).transform('mean'); b=y-y.groupby(person).transform('mean')
    assert (a*b).sum()<0
    return dict(complete_count_grid=True,within_person_shortfall_direction=True,original_day_parity=True)


def load(m):
    if m=='ewhvs':
        f,_=ratings.neubauer()
        spec=read(ratings.folder(ratings.DIARY)/'SCHEMA.json')
        for label,short in [('autonomy','aut'),('competence','com'),('relatedness','rel')]:
            groups=spec['daily_need_items']
            f[label]=f[groups[short+'_sat']].mean(axis=1,skipna=False)-f[groups[short+'_dis']].mean(axis=1,skipna=False)
        for label,stem in [('negative','na'),('positive','pa')]:
            f[label]=f[[stem+str(i) for i in range(1,6)]].mean(axis=1,skipna=False)
        return f.rename(columns={'day':'ordinal'}),{'needs':['autonomy','competence','relatedness']},(1,5),'relatedness'
    if m in ('0056','0057'):
        f=clock.diary.frame_for(m,fields(m))
    else:
        f,_=items.load(m,fields(m))
    f=f.dropna(subset=['ordinal']).copy()
    if m=='0062':
        ambiguous=f.duplicated(['id','ordinal'],keep=False)
        f=f.loc[~f.id.isin(f.loc[ambiguous,'id'])].copy()
    for label,components in items.NEEDS[m].items():
        f[label]=-f[list(components)].mul(pd.Series(components)).mean(axis=1,skipna=False)
    blocks={'needs':list(items.NEEDS[m])}
    if m in ('0056','0057'):
        # The respect composite is the exact mean of two event columns.
        blocks['events']=EVENTS
    control='respect' if m in ('0056','0057') else ('competence' if m=='0070' else 'belonging')
    return f,blocks,items.BOUNDS[m],control


def original_support(m,frame,need):
    counts=dict(people=frame.id.nunique(),occasions=len(frame),diary=m)
    proof=fixture()
    pair=frame[[FEELINGS[m][0],need]].dropna()
    z=pair-pair.groupby(frame.loc[pair.index,'id']).transform('mean')
    denom=np.square(z[need]).sum()
    slope=float(-(z[need]*z.iloc[:,0]).sum()/denom) if denom>0 else None
    proof['bad_feeling_on_shortfall']=slope
    eligible=(m!='0062' or counts['people']>6) and slope is not None and slope>0
    return counts,proof,eligible


def run(unit,directory,mode):
    m=member(unit)
    frame,blocks,span,need=load(m)
    counts,proof,eligible=original_support(m,frame,need)
    if not eligible:
        local.summary(directory,mode,counts,proof,dict(disposition='could not say',reason='insufficient valid clock or directional control'))
        return
    local.summary(directory,mode,counts,proof,fit(m,frame,blocks,span))


def fit(m,frame,blocks,span):
    out={}
    inv=local.bundle.operator('settings_inv')
    for group,columns in blocks.items():
        for feeling in FEELINGS[m]:
            f=frame[['id','ordinal',feeling,*columns]].dropna().sort_values(['id','ordinal'],kind='stable')
            if f.empty:
                out[group+'/'+feeling]=dict(disposition='no complete pairs')
                continue
            X=(f[columns]-f.groupby('id')[columns].transform('mean')).to_numpy(float)
            people=pd.factorize(f.id,sort=True)[0]; y=f[feeling].to_numpy(float)
            half=(f.ordinal.to_numpy(int)%2)
            n=float(f.groupby('id').size().median())
            candidates=admitted(len(columns),n)
            scores=[('own_group',None,'pooled_slopes_beat_group',None)]
            for key in candidates:
                names=['share_'+str(i) for i in range(len(columns))] if key=='share' else [key]
                scores.extend((k,k,'repeats',.5) for k in names)
            r=local.slopes(y,X,people,half,scores)
            if 'dial' in candidates and r['decisions']['dial']['verdict']=='met':
                r['decisions']['dial_at_.7']=local.bundle.operator('person_slopes').verdict(r,'dial','repeats',bar=.7)
            floor=float(np.mean(y==span[0]))
            dst=dict(complete_people=int(np.unique(people).size),median_occasions=n,columns=columns,
                     scored_settings=candidates,floor_share=floor,plain=r,plain_descriptive=floor>.2)
            if floor>.2:
                fit=inv.run(y,X,people,half=half,robust=True,scale=(*span,1),B=2000,seed=39)
                dst['censored']=dict(repeat=fit['repeat'],narrowing=fit['mean_narrowing'],
                                      mean_ess=fit['mean_ess'],scored_settings=candidates)
            out[group+'/'+feeling]=dst
    return out

