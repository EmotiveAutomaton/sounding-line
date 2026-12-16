"""An exploratory comparison on identical middle reports in diary 0057.

DESIGN CHECK (2026-12-16)
Lessons read: LESSONS §§2–5, L73, L132 and CONTROLS §1.
Gates, null/alternative/direction: under the null the earlier and later
sources have the same association with middle anger, so the difference centers
on zero. Under the alternative, later criticism relative to being ignored
has a larger association and the earlier minus later contrast stays negative.
Under either, reversing all triplets must reverse the estimate. Pair before
testing eligibility to prevent a missing report from inventing a neighbor.
Verdict bands per arm, exhaustive: a negative interval retains the observed
direction, a positive interval reverses it, touching zero is unresolved.
An incomplete bank, a void fit or fewer than 20 people with comparisons
cannot resolve it. Exclusion and the linear scale are descriptive context.
"""
from pathlib import Path
import pandas as pd
import numpy as np
from runners.stage14.common import filehash,atomic
from . import week11_r44_aq2 as parent
from .week11_r44_aq2 import bind, F, SHORT, PRIMARY
from .week11_r44_common import design_for,summary,op,bundle_file,result,gear

FOCAL=['int_angry','int_excluded']


def design(unit):
    if unit!='U28-AQ2-extra-middle':raise ValueError(unit)
    note=gear.AUTHORITY.with_name('AQ_FOLLOWUPS_2026-12-16.md')
    pins=bind.sources()
    for p in (note,Path(parent.__file__),bundle_file('ops/op_pairs.py')):pins[p]=filehash(p)
    return design_for('Diary 0057, identical middle reports in same-day triplets',
                      ['U28-AQ2-clean','U28-AQ2-other','U31-AQ3-next'],pins,cap=900,peak=3)


def triplets(f,k,floors):
    x=f.loc[f.interaction.eq(1)].reset_index(drop=True)
    ok=bind.clock.pairs(x)
    valid=ok&ok.shift(-1,fill_value=False)
    v=x[[*F,k]]
    a=pd.concat([x[['id']],v.shift(1).add_prefix('prior_'),v.add_prefix('center_'),
                 v.shift(-1).add_prefix('next_')],axis=1)
    clean=a.loc[valid].dropna()
    clean=clean.loc[bind.clean(clean,'center_',floors)].reset_index(drop=True)
    names=['src_'+name for name in SHORT]+['held_'+name for name in SHORT[:2]]
    return [(clean,names,[side+name for name in F]+['center_'+name for name in F[:2]],'center_'+k)
            for side in ('prior_','next_')]


def describe(item):
    z=item['contrasts'][PRIMARY]['ordered']
    if 'unavailable' in z or 'lo' not in z.get('difference',{}):return 'not estimable'
    if min(item[v]['counts']['strata_in_pairs'] for v in ('forward','mirror'))<20:
        return 'too few people with comparisons'
    band=z['difference']
    if band['hi']<0:return 'negative direction retained'
    if band['lo']>0:return 'direction reversed'
    return 'unresolved'


def fixture():
    rng=np.random.default_rng(12)
    n=960
    f=pd.DataFrame(rng.integers(1,5,(3*n,6)),columns=F)
    f['id']=np.repeat(np.arange(120),24)
    f['day']=np.tile(np.repeat(np.arange(8),3),120)
    f['interaction']=1
    f['int_angry']=1
    f.loc[1::3,bind.BAD]=1
    f.loc[1::3,'int_angry']=np.clip(3+f.status_criticised.to_numpy()[2::3]-
        f.status_ignored.to_numpy()[2::3]+rng.integers(-2,3,n),1,6)
    floors=dict.fromkeys(bind.BAD,1)
    f.loc[0,'comfort']=np.nan
    f.loc[4,'status_ignored']=2
    f.loc[8,'day']=99
    targets=triplets(f,'int_angry',floors)
    a,b=targets
    assert a[0] is b[0] and len(a[0])==n-3
    assert a[0].iloc[0]['prior_comfort']==f.loc[9,'comfort']
    operator=op('pairs')
    c=parent.compare(operator,targets,4)
    r=parent.compare(operator,targets[::-1],4)
    x=c['contrasts'][PRIMARY]['ordered']['difference']
    y=r['contrasts'][PRIMARY]['ordered']['difference']
    assert x['est']<0 and np.allclose([x['est'],x['lo'],x['hi']],[-y['est'],-y['hi'],-y['lo']])
    assert describe(c)=='negative direction retained' and describe(r)=='direction reversed'
    x['hi']=0
    assert describe(c)=='unresolved'
    del x['lo']
    assert describe(c)=='not estimable'
    return dict(planted=True,missing_preserved=True,mirrored_interval=True,shared_target=True,zero_unresolved=True)


def run(unit,directory,mode):
    f=bind.load_frame()
    b=result(parent.BIND)['cells']
    if bind.bind(f)!=b:raise ValueError('Source changed')
    floors={k:v['floor'] for k,v in b['levels'].items()}
    operator=op('pairs')
    cells={}
    for k in FOCAL:
        sets=triplets(f,k,floors)
        if len(sets[0][0])==0:
            cells[k]=dict(description='no complete triplets',people_union=0)
            continue
        item=parent.compare(operator,sets,200,lambda i:atomic(directory/'METER.json',dict(feeling=k,draw=i)))
        if item['forward']['counts']['rows']!=item['mirror']['counts']['rows']:
            raise ValueError('Different targets')
        item['description']=describe(item)
        cells[k]=item
    summary(directory,unit,cells=cells,decision='descriptive',limit=parent.LIMIT+
            ' Requiring reports on both sides selects people and days with frequent interactions. '
            'This exploratory comparison does not revise the original rule.')
