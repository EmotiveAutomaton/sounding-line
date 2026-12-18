"""HARD interaction diary fits, from the original numeric projection.

DESIGN CHECK. LESSONS sections 3 to 5 and CONTROLS section 1.
The point must round to the filed third decimal. A departure either way
requires inspection. Demand the original counts and full rank. Split checks
compare signs only. No interval is inferred from lost bootstrap draws.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from runners.stage14.common import read
from . import week12 as w,week12_inventory as inv
from .week11_r44_common import check,summary

EVENTS=['status_'+k for k in ('admired','criticised','ignored','respected','upstaged','sidelined')]
TARGET={'a':'int_ashamed','c':'int_angry','e':'int_envious'}
VECTORS={'a':[0,1,-1,0,0,0],'c':[0,1,-.5,0,0,-.5],'e':[0,0,0,0,1,0]}
WORDS={'a':'shame on criticism less ignoring','c':'anger on criticism less the mean of ignoring and sidelining',
       'e':'envy on being upstaged, conditional on the other five ratings'}


def details(bound):
    name,leg,fit,ref,pins,_,_=bound
    kind,member=name[6:].split('-')
    plan,=[p for p in pins if p.name=='PLAN.json']
    cfg=read(plan)['config']['panel_config']
    panel='primary_ab' if member=='0057' and kind=='a' else kind
    assert cfg['panel']==panel and cfg['member']==member and cfg['missing_tokens']==['','NA']
    source,=[p for p in pins if p.name==member+'_ryvkina_ts.tsv']
    assert pins[source]==cfg['source_pin']['sha256']
    return kind,member,panel,source


def design(u):
    from . import week12_hard as hard
    bound=hard.bind(u)
    details(bound)
    _,_,fit,_,pins,public,review=bound
    return w.plan(fit['source'],pins,[hard.LIST],1800,1.5,
                  [Path(__file__),Path(inv.__file__),Path(hard.__file__),public,review])


def prepare(frame,kind,joint):
    cols=[*EVENTS,TARGET[kind]]
    subset=cols+(['int_lonely'] if joint else [])
    f=frame.loc[frame.id.notna() & frame.interaction.eq(1),['id','day',*subset]].dropna(subset=subset)
    if not f[subset].apply(lambda z:z.between(1,6)).all().all():raise ValueError('Unbound scale')
    return f[f.groupby('id').id.transform('size')>=10][['id','day',*cols]]


def periods(f):
    day=f[['id','day']].drop_duplicates().copy()
    if day.day.isna().any() or not ((day.day%1==0)&(day.day>0)).all():raise ValueError('Day key unavailable')
    count=day.groupby('id').day.transform('size')
    day['late']=day.groupby('id').day.rank()>(count+1)//2
    split=f.merge(day[count>=2],on=['id','day'],how='inner',validate='many_to_one')
    pieces=[]
    for late in (False,True):
        side=split[split.late==late].drop(columns='late')
        pieces.append(side[side.groupby('id').id.transform('size')>=10])
    common=set(pieces[0].id).intersection(pieces[1].id)
    return [piece[piece.id.isin(common)] for piece in pieces]


def grams(frame,kind):
    cols=[*EVENTS,TARGET[kind]]
    centered=frame[cols]-frame.groupby('id')[cols].transform('mean')
    pieces=[]
    for _,g in centered.groupby(frame.id):
        a=g.to_numpy(float)
        pieces.append(a.T@a)
    if not pieces:raise ValueError('Empty comparison')
    return np.stack(pieces)


def estimate(matrix,kind):
    root=np.sqrt(np.diag(matrix))
    if np.min(root)<=0:raise ValueError('Constant term')
    corr=matrix/np.outer(root,root)
    if np.linalg.matrix_rank(corr[:-1,:-1])<6:raise ValueError('Rank loss')
    beta=np.linalg.solve(corr[:-1,:-1],corr[:-1,-1])
    return float(beta@VECTORS[kind])


def fixture():
    rng=np.random.default_rng(451)
    raw=pd.DataFrame(rng.uniform(1,6,size=(89,6)),columns=EVENTS)
    raw['id']=['101']*40+['202']*40+['303']*9
    raw['day']=np.tile([1,2,7,9,15],18)[:89]
    raw['interaction']=1
    raw['int_lonely']=2.
    for k,index in [('a',1),('c',1),('e',4)]:
        raw[TARGET[k]]=raw[EVENTS[index]]
        f=prepare(raw,k,k=='a')
        assert len(f)==80 and f.id.nunique()==2
        assert abs(estimate(grams(f,k).sum(0),k)-1)<1e-10
        left,right=periods(f)
        assert len(left)==48 and len(right)==32 and left.day.max()<right.day.min()
    raw.loc[0,'int_lonely']=np.nan
    assert len(prepare(raw,'a',True))==79 and len(prepare(raw,'a',False))==80
    return dict(three_known_contrasts=True,complete_cases=True,ten_reports=True,odd_days=True)

def run(u,d,mode):
    from . import week12_hard as hard
    bound=hard.bind(u)
    _,leg,fit,ref,_,_,_=bound
    kind,member,panel,source=details(bound)
    joint=panel=='primary_ab'
    cols=['id','day','interaction',*EVENTS,TARGET[kind]]+(['int_lonely'] if joint else [])
    df=pd.read_csv(source,sep='\t',usecols=cols,dtype={'id':str},na_values=['','NA'],keep_default_na=False)
    f=prepare(df,kind,joint)
    if (f.id.nunique(),len(f))!=(ref['people'],ref['observations']):
        raise ValueError('Different panel size')
    old=ref['estimate']
    rows=[dict(label='Filed estimate',val=old,n=ref['people'],iv=ref['interval'],obs=len(f))]
    method='Center the six simultaneous status items and the outcome within person, then solve the pooled correlation equations for '+WORDS[kind]+'.'
    if joint:method+=' Loneliness is also required on the original common panel.'
    if leg=='replay':
        grams_by_person=grams(f,kind)
        count=len(grams_by_person)
        value=estimate(grams_by_person.sum(0),kind)
        rng=np.random.default_rng(453)
        dist=[]
        for _ in range(2000):
            weights=np.bincount(rng.integers(count,size=count),minlength=count)
            dist.append(estimate(np.einsum('i,ijk->jk',weights,grams_by_person),kind))
        rows.append(dict(label='Independent replay',val=value,n=count,obs=len(f),iv=np.quantile(dist,[.025,.975])))
        decision='reproduces' if hard.classify(value,old,False) else 'differs'
        basis='Compare the third decimal. A separate 95% interval uses 2,000 whole-person resamples.'
    else:
        if leg=='halves':
            group=f.id.map(hard.half)
            halves=[f[group==side] for side in (0,1)]
            labels=['Person half zero','Person half one']
            basis='Hash the original person key, then compare each sign with the original.'
        elif leg=='early':
            halves=periods(f)
            labels=['Earlier days','Later days']
            basis='Split distinct observed days within person, assigning the middle day to the earlier half. Retain the same people with ten complete reports on each side. Compare signs only.'
        else:raise ValueError('Unknown split')
        for label,part in zip(labels,halves,strict=True):
            rows.append(dict(label=label,val=estimate(grams(part,kind).sum(0),kind),n=part.id.nunique(),obs=len(part)))
        decision='sign kept' if all(np.sign(x['val'])==np.sign(old) for x in rows[1:]) else 'sign changed'
    summary(d,u,source=fit['source'],sample='OpenESM '+member+', at least ten complete interaction reports per person.',
            method=method,decision=decision,basis=basis,quantities=rows,
            limit='The same people rated the event and the feeling in the same report. The replay shares that design.')
