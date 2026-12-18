"""Week 12 diary bindings. Count before estimating associations.

DESIGN CHECK. LESSONS sections 2 to 5 and CONTROLS section 1.
Null and alternative both keep adjacent answered interactions before exclusions.
A missing role never becomes a different one. At least 80 paired respondents
opens the partner subset. Smaller counts close only that subset. No reading.
"""
from pathlib import Path
import pandas as pd
import numpy as np
from . import week12 as w, week11_ih_diary as di, week11_r44_diary as trait
from .week11_r44_common import summary,check

ROLE = di.KINDS[0]
CRIT, ANGER, RESPECT = 'status_criticised','int_angry','status_respected'
SEEN = {'EXPO':'Earlier work compared traits with mean ratings and predicted negative emotionality from features. Ratings and their shares are descriptions.',
        'X21':'Earlier reports compared respect with anger, counted role returns and fitted the selection of the next role. Diary 0057 is exploratory. Roles usually do not identify a person.'}


def design(u):
    expo = w.name(u).startswith('EXPO')
    pins = di.pins(True)
    if expo:
        for k in ('U11-bind','U11-bind-0056'):
            pins.update(trait.pins(k))
    return w.plan('OpenESM Wave 1, 0057 and 0056 answered clocks and first role slot',
                  pins,['U10-clock'],extra=[Path(trait.__file__)])


def measures(f, scores):
    reports = f.loc[f.interaction.isin([1,2])]
    inter = reports.loc[reports.interaction.eq(1)].copy()
    if not inter[ROLE].dropna().isin(di.prev.PARTNER).all():
        raise ValueError('Unknown role')
    if not inter[CRIT].dropna().isin(range(1,7)).all():
        raise ValueError('Unknown criticism level')
    groups = inter.groupby('id')
    counts = reports.groupby('id').size().to_frame('answered')
    counts['contacts'] = groups.size().reindex(counts.index,fill_value=0)
    counts['e1'] = counts.contacts/counts.answered
    role = inter[ROLE]
    counts['e2'] = role.eq(5).where(role.notna()).groupby(inter.id).mean()
    counts['e3'] = groups[ROLE].nunique().where(groups[ROLE].count().gt(0))
    counts['e5'] = role.between(1,4).where(role.notna()).groupby(inter.id).mean()
    for name,col in [('e4',CRIT),('e6','beh_help')]:
        if col in inter:
            if not inter[col].dropna().isin(range(1,7)).all():
                raise ValueError('Unknown response level')
            counts[name] = inter[col].gt(1).where(inter[col].notna()).groupby(inter.id).mean()
    counts.loc[counts.contacts.lt(10),[k for k in counts if k.startswith('e') and k!='e1']] = np.nan
    return counts.loc[counts.answered.ge(10)].join(scores.dropna(how='all'),how='inner',validate='1:1')


def expo(k):
    cols = [ROLE,CRIT]
    path = di.prev.diary(k)
    if 'beh_help' in pd.read_csv(path,sep='\t',nrows=0).columns:
        cols.append('beh_help')
    f = di.sequence(k,cols)
    f['id'] = f.id.astype(str)
    return measures(f,trait.scores(k))


def quartiles(f):
    return {k:dict(people=int(f[k].count()),quartiles=f[k].dropna().astype(float).quantile([.25,.5,.75]).tolist())
            for k in sorted(f) if k in ('e1','e2','e3','e4','e5','e6','contacts','answered') and f[k].count()}


def paired(f):
    x = f.loc[f.interaction.eq(1)].copy()
    x['index_case'] = x[CRIT].gt(1) & x[ANGER].ge(x.groupby('id')[ANGER].transform('mean')+1)
    x['group'] = np.select([x[ROLE].eq(6),x[ROLE].isin([7,8,9])],['partner','family'],'other')
    following = x.groupby('id')[['answered',CRIT,RESPECT,ROLE,ANGER]+(['comfort'] if 'comfort' in x else [])].shift(-1)
    x['minutes'] = (following.answered-x.answered)/60
    x['same'] = x[ROLE].eq(following[ROLE]).where(x[ROLE].notna()&following[ROLE].notna())
    x = pd.concat([x,following.add_prefix('next_')],axis=1)
    index = x.loc[x.index_case]
    return index,index.loc[index.minutes.gt(0)&index.minutes.le(1440)].copy()


def x21(k):
    return paired(di.sequence(k,[ROLE,CRIT,ANGER,RESPECT]+(['comfort'] if k=='0057' else [])))


def warm(p,key):
    return p.loc[p['next_'+CRIT].eq(1)&p['next_'+key].ge(4)&p.same.notna()]


def groups(p):
    for tag in ['all','partner','family','other']:
        yield tag,p if tag=='all' else p.loc[p.group.eq(tag)]


def support(p):
    out = {}
    for tag,z in groups(p):
        same,other = z.loc[z.same.eq(True)],z.loc[z.same.eq(False)]
        out[tag] = dict(both=len(set(same.id)&set(other.id)))
        for label,cell in [('same',same),('other',other)]:
            out[tag][label] = dict(**di.volume(cell),median_minutes=cell.minutes.median() if len(cell) else None)
    return out


def fixture():
    f = pd.DataFrame(dict(id=['a']*12,interaction=[1]*10+[2]*2,answered=np.arange(12)*3600.,
                         int_angry=[6,1,6]+[1]*9,status_criticised=[2,1,3]+[1]*9,status_respected=5))
    f[ROLE] = [6,6,6,5]+[1]*8
    z = measures(f,pd.DataFrame({'trait':[1]},index=['a']))
    assert np.isclose(z.e1.iloc[0],10/12) and z.e2.iloc[0]==.1 and z.e3.iloc[0]==3
    index,p = paired(f)
    assert len(index)==2 and support(warm(p,RESPECT))['partner']['both']==1
    f.loc[1,ROLE] = np.nan
    assert len(warm(paired(f)[1],RESPECT))==1
    f.loc[1,'answered'] = 86401
    assert len(paired(f)[1])==1
    return dict(cross_midnight_allowed=True,over_day_excluded=True,unknown_never_other=True,forms=12)


def run(u,d,mode):
    family = w.name(u).split('-')[0]
    out = {}
    for k in ['0057','0056']:
        if family=='EXPO':
            f=expo(k)
            out[k]=dict(people=len(f),no_other_form=int(f.e1.eq(1).sum()),measures=quartiles(f),
                        traits={j:int(f[j].count()) for j in f if j[0].isupper()},
                        unavailable=[v for v in ('e1','e2','e3','e4','e5','e6') if v not in f])
        else:
            index,p=x21(k)
            out[k]=dict(index=di.volume(index,'reports'),pairs=di.volume(p),
                        missing_role=int(p.same.isna().sum()),
                        warmth={key:support(warm(p,key)) for key in [RESPECT]+(['comfort'] if k=='0057' else [])})
    summary(d,u,decision='description',seen=SEEN[family],diaries=out,
            limit='One wave of self-reports. A role outside the partner group cannot establish identity.')
