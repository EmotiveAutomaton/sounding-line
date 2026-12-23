"""Paired behavior under recorded drug and placebo conditions
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: a broken join under the null can cause a false positive.
Reversed key order under the alternative risks a false negative.
The failure direction for a lower bound that is too high is false retention.
Check source pins, timing, labels and invented positive cases.
Verdict bands per arm, exhaustive: reject bad keys, withhold thin or
undocumented contrasts, otherwise report descriptions with no decision.
"""
import numpy as np
import pandas as pd

from . import week16_r46 as core
from .week15 import require

UNIT='WASH-pharmaco'
LIMIT='These within-person summaries depend on classified events and recorded assignments. They cannot establish a neurotransmitter mechanism, a time course or a treatment recommendation.'


def inputs(u):
    require(u=='W16-'+UNIT,'Wrong operator')
    return core.inputs(u)


AMP=('Placebo','10 mg','20 mg')
CAB=('Placebo','Cab')
CHOICE=('placebo','L-dopa','haloperidol')
TYPES=('directed','random','exploitation')
GO=('PST correct feedback','Go hits','NoGo correct rejection')
PST=('Training correct responses','Test correct responses','Positive feedback')
LABELS=tuple(k+' · '+drug+' minus placebo (pp)' for arms,keys in
             [(AMP,GO),(CAB,PST),(CHOICE,TYPES)] for k in keys for drug in arms[1:])


def assignments(a,arms):
    prefix='Sess' if arms==AMP else 'sess'
    cols=[prefix+str(j+1)+'_Drug' for j in range(len(arms))]
    require(a.participant_id.notna().all() and a.participant_id.is_unique,'Assignment keys')
    a=a.dropna(subset=cols)
    require(all(set(row)==set(arms) for row in a[cols].itertuples(index=False,name=None)),'Assignment')
    t=a.set_index('participant_id')[cols].copy()
    t.columns=['ses-%02d'%(j+1) for j in range(len(cols))]
    return t.rename_axis(columns='session').stack().rename('drug').reset_index()


def paired(x,arms):
    y=x.loc[:,list(arms)].dropna()
    require(np.isfinite(y.values).all() and y.ge(0).all().all() and y.le(100).all().all(),'Range')
    d=y.iloc[:,1:].sub(y.iloc[:,0],axis=0)
    require(np.allclose(d.sum(0),y.iloc[:,1:].sum(0)-y.iloc[:,0].sum()),'Pairing arithmetic')
    return d


def fixture(u):
    a=pd.DataFrame(dict(participant_id=['x','y','z'],sess1_Drug=['Cab','Placebo',None],
                        sess2_Drug=['Placebo','Cab','Cab']))
    m=assignments(a,CAB)
    require(len(m)==4 and m[m.session=='ses-01'].set_index('participant_id').drug.to_dict()==
            dict(x='Cab',y='Placebo'),'Visit mapping')
    x=pd.DataFrame({'Cab':[45,70,90],'Placebo':[25,70,np.nan]})
    require(paired(x,CAB).Cab.tolist()==[20,0],'Direction and missing pairs')
    return dict(placebo=True,order=True,dropped=True)


def contrasts(y,key,arms,n):
    return core.averages(key,y,[key+' · '+k+' minus placebo (pp)' for k in arms[1:]],n)


def events(data,arms):
    slug='amphetamine-rl-ds003987' if arms==AMP else 'cabergoline-pst-ds004532'
    files={p.name:p for p in data[slug]}
    m=assignments(pd.read_csv(files['participants.tsv'],sep='\t'),arms)
    cols=['participant_id','session','source_row','file_index','trial_type']
    a=pd.read_csv(files['events.tsv'],sep='\t',usecols=cols)
    require(len(a)==(210560 if arms==AMP else 116777) and len(m)==(69 if arms==AMP else 54)
            and a[cols[:-1]].notna().all().all() and not a.duplicated(cols[:-1]).any(),'Event identity')
    a=a.merge(m,on=cols[:2],validate='m:1')
    t=a.trial_type.fillna('')
    if arms==AMP:
        checks=[(t.eq('32 PST: Correct FB'),t.eq('39 PST: Incorrect FB')),
                (t.str.fullmatch(r'1[1-5] 5CCPT: Go Response: Hit'),
                 t.str.fullmatch(r'4[1-5] 5CCPT: Go Response: Incorrect Button')|
                 t.eq('80 5CCPT: Go Non-Response: Miss')),
                (t.eq('30 5CCPT: NoGo Non-Response: CR'),t.str.fullmatch(r'6[1-5] 5CCPT: NoGo Response: FA'))]
    else:
        checks=[(t.str.fullmatch(k+r' Resp: (?:left|right),correct'),
                 t.str.fullmatch(k+r' Resp: (?:left|right),incorrect')) for k in ('Trn','Test')]
        checks.append((t.eq('FB: +1'),t.eq('FB: 0')))
    rows=[]
    for key,(pos,neg) in zip(GO if arms==AMP else PST,checks,strict=True):
        require(not (pos&neg).any(),'Ambiguous event')
        scored=a.assign(hit=pos.astype(float))[pos|neg].groupby(['participant_id','drug']).hit
        y=paired(scored.mean().unstack().reindex(columns=arms)*100,arms)
        if len(y)>=11:
            count=int(scored.size().unstack().loc[y.index].sum().sum())
            rows.extend(contrasts(y,key,arms,count))
    return rows


def bandit(data):
    p,=[v for v in data['chakroun-ldopa-haloperidol-vzs63'] if v.name=='data_Figure_5.txt']
    a=pd.read_csv(p,sep=' ')
    keys=['subject','drug','block']
    require(len(a)==31*3*6*3 and not a.isna().any().any() and a.subject.nunique()==31
            and a.block.nunique()==6 and set(a.drug)==set(CHOICE) and set(a['choice-type'])==set(TYPES)
            and not a.duplicated(keys+['choice-type']).any() and a['% choices'].between(0,100).all()
            and np.allclose(a.groupby(keys)['% choices'].sum(),100),'Choice partition')
    rows=[]
    for k in TYPES:
        v=a[a['choice-type']==k]
        y=paired(v.groupby(keys[:2])['% choices'].mean().unstack(),CHOICE)
        rows.extend(contrasts(y,k,CHOICE,len(v)))
    return rows


def assemble(u,d,token,replay=False):
    return core.run(u,d,token,replay,{'amphetamine':lambda x:events(x,AMP),'cabergoline':lambda x:events(x,CAB),'bandit':bandit},LABELS,LIMIT)
