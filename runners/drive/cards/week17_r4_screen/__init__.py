"""Filing-only membership check on the two paired diary extensions.
DESIGN CHECK (2026-12-28)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, an identical repeated
roster does not split a released population. Under the alternative, a
large marginal count can still leave a small complement or intersection.
A wrong row order can incorrectly release or suppress a cell.
Verdict bands per arm, exhaustive: reject changed counts or fingerprints.
Any nonempty piece below eleven prevents release. A missing witness
leaves the decision unresolved pending exhaustive historical review.
No contrasts, member lists, subgroup counts or human estimates leave this check.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import read, freeze, REPO
from ..week15 import digest, require
from .. import week17 as w, week17_r4 as ext, week17_play_size as size
from .. import week17_diary_disclosure as disc, week17_nonfung_1 as nf

UNIT = 'W17-R4-diary-membership'
PARENTS = ['EXT-PLAY','EXT-GAP']


def inputs(u):
    require(u==UNIT, 'Unknown audit')
    return [*size.inputs(size.UNIT), *disc.inputs(disc.UNIT),
            Path(size.__file__), Path(disc.__file__), Path(ext.__file__),
            REPO/'tools/week17_r4_screen.py', w.DESIGN/'R4_SCREEN.md',
            *[w.completed(k)/'cell-proof.json' for k in PARENTS]]


def original():
    for name in PARENTS:
        d=w.completed(name)
        t=read(d/'COMPLETE.json')
        require(ext.assemble(t['unit'],d,t['review'],True)==read(d/'RESULT.json'),
                'Original checkpoint')
    return True


def descriptions(key):
    rows=read(w.completed(key)/'cell-proof.json')['data']['rows']
    return {row['label']: row for row in rows if row['status']=='descriptive'}


def exposure(z, suffix, rotating):
    who,g=np.unique(z.who,return_inverse=True)
    x,p,b=(ext.coef.z(z[name+suffix]) for name in ('x','pleasant','base'))
    age=z['age'+suffix].to_numpy()
    cov=[p,p*p,b,z['dt'+suffix].to_numpy(),np.exp(-.45*age)*b]
    if rotating:
        cov.append(age)
    _,power=ext.coef.partial(x,np.zeros_like(x),cov,g,(g,))
    return set(who[power>1.e-10])


def play():
    data=descriptions('EXT-PLAY')
    frame=size.play.main.load('0076')
    source,_=size.old.sources()
    old=size.old
    earlier=pd.read_csv(source,sep='\t',usecols=old.KEYS+[old.FOCUS,old.SIZE]+old.ITEMS,
                        dtype={'id':str},keep_default_na=False,na_values=['NA'])
    rated,n=old.prepare(earlier)
    require(rated.id.nunique()==174 and len(rated)==11136 and n==173, '0076 history')
    names=['approach','self-esteem','productivity']
    target={}
    for i,z in enumerate(ext.play_frames(frame)):
        name=names[i]
        if name not in data:
            continue
        actors=exposure(z,'_f',i>0)&exposure(z,'_r',i>0)
        row=data[name]
        require(row['people']==len(actors) and row['observations']==len(z) and
                digest(list(zip(z.who.tolist(),z.time.tolist())))==row['membership'], '0076 members')
        target[name]=actors
    if 'pooled' in data:
        require(len(target)==3,'Pool')
        target['pooled']=set.union(*target.values())
    require(set(target)==set(data),'Missing carry term')
    return {k:size.size_check(rated,v) for k,v in target.items()}


def split(universe,history,actors):
    require(actors<=universe and len(actors)>=11 and all(p<=universe for p in history),'Roster')
    layers={}
    for x in universe:
        layers.setdefault(tuple(x in part for part in history),set()).add(x)
    return 'small split' if size.witness([universe,*history,*layers.values()],actors) else 'unresolved'


def gap():
    data=descriptions('EXT-GAP')
    f=pd.read_table(nf.m.key.inventory()['prompt'],usecols=nf.m.COLUMNS['prompt'],dtype={'id':str})
    f['created_esm']=pd.to_datetime(f.created_esm,utc=True)
    tables=dict(nf.components('prompt',f))
    order=sorted({k for z in tables.values() for k in z.cluster})
    folds={k:i%5 for i,k in enumerate(order)}
    history=size.play.prior('0057',f,disc.reports.publishable())
    require(history,'No historical masks')
    evidence={}
    for name,row in data.items():
        z=tables[name]
        parts=z.cluster.map(folds)
        cutoff={i:z.loc[parts!=i,'elapsed'].median() for i in range(5)}
        near=z.elapsed<=parts.map(cutoff)
        halves=z.loc[near],z.loc[~near]
        a,b=[set(x.loc[x.groupby('who').x.transform('nunique')>=2,'who']) for x in halves]
        members=a&b
        slices=[x.loc[x.who.isin(members)] for x in halves]
        signatures=[digest(x[['origin','after']].astype(int).values.tolist()) for x in slices]
        require(len(members)==row['people'] and digest(signatures)==row['membership']
                and [len(x) for x in slices]==[row['near_rows'],row['far_rows']], '0057 members')
        evidence[name]=split(set(f.id),history,members)
    return evidence


def fixture(u):
    require(u==UNIT,'Audit scope')
    a=set(range(25))
    b=set(range(25,50))
    require(split(a|b,[a],a)=='unresolved' and
            split(a|b,[b],a|{25})=='small split' and
            split(a|b,[a],a-{2})=='small split', 'Intersection control')
    return dict(membership=True, release=False)


def assemble(u,d,token,replay=False):
    p=d/'cell-support.json'
    if not replay:
        freeze(p,dict(unit=u,review=token,play=play(),gap=gap(),release=False))
    result=read(p)
    require(result['unit']==u and result['review']==token and not result['release'], 'Identity')
    for k,ref in zip(('play','gap'),PARENTS):
        require(set(result[k])==set(descriptions(ref)) and
                set(result[k].values())<={'small split','unresolved'}, 'Unsafe receipt')
    return dict(unit=u,sample=1,rows=[dict(checked=True,release=False)],
                limit='Membership only. No scientific release.')
