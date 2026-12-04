"""Registered split-roster and within-rater null checks from the Round 40 addendum.

DESIGN CHECK (2026-12-04). Lessons read: LESSONS §§3–5.
Gates, null/alternative/direction: under the null, a within-rater shuffle
preserves each yes rate but breaks the link to interests. Under the alternative
the positive interest coefficient clears zero more often on original pairs.
Splitting the source before building consensus would change the predictor.
Fixed groups retain their partner lookup. A mixed-rater shuffle fails the count check.
Verdict bands per arm, exhaustive: positive lower limit meets, negative upper
limit misses, overlap is undecided and missing support is unscored.
"""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import numpy as np
import pandas as pd

from . import week9_r40 as common, week9_r40_dating as dating, week9_spd4 as compatibility
from .week9_spd1 import followup_counts

SPLITS={f'HLF1-{card}-rater-half{half}':(card,half) for card in ('SPD1','SPD2','SPD4') for half in (0,1)}
SHUFFLE='NUL10-SPD4-within-rater'


def half(value):
    return sha256(str(value).encode('utf8')).digest()[0]%2


def design(unit):
    card='SPD4' if unit==SHUFFLE else SPLITS[unit][0]
    parent=card+('-compatibility' if card=='SPD4' else '-keyed')
    info=compatibility.design(parent) if card=='SPD4' else dating.design(card,parent)
    extra=[Path(__file__),Path(compatibility.__file__),Path(dating.__file__).with_name('week9_spd1.py')]
    return common.design(info['source'],[*info['inputs'],*extra],info['expected'],
                         15000 if unit==SHUFFLE else 4000,1.,requires=[parent])


def shuffled(values,groups,rng):
    out=values.copy()
    for positions in groups:
        out[positions]=rng.permutation(values[positions])
    return out


def fixture():
    a=np.array([1.,0.,1.,0.,0.,1.]); groups=[np.array([0,2,5]),np.array([1,3,4])]
    y=shuffled(a,groups,np.random.default_rng(40))
    assert np.array_equal(a,y) and half(1)==sha256(b'1').digest()[0]%2
    b=np.tile([0.,1.],10)
    swapped=shuffled(b,[np.arange(len(b))],np.random.default_rng(40))
    assert sorted(swapped)==sorted(b) and np.any(swapped!=b)
    return dict(dating.fixture(),compatibility_fixture=compatibility.fixture(),within_person_counts=True,
                fixed_identifier_bytes=True,full_partner_lookup=True)


def run(unit,directory,mode):
    if unit==SHUFFLE:
        from runners.stage14.common import read
        work=compatibility.panel(compatibility.load(compatibility.FIELDS)).reset_index(drop=True)
        truth=read(common.gear.ROOT/'SPD4-compatibility'/'execute_SUMMARY.json')['readings']['model']
        def decision(model):
            if 'terms' not in model:return 'unsupported'
            v=model['terms']['int_corr']
            return 'met' if v['lo']>0 else ('missed' if v['hi']<0 else 'undecided')
        rng=np.random.default_rng(40)
        values=work.y.to_numpy(copy=True)
        groups=list(work.groupby('iid').indices.values())
        counts=Counter()
        for _ in range(200):
            work['y']=shuffled(values,groups,rng)
            counts[decision(dating.fit(work,['int_corr','gap','product']))]+=1
        return common.finish(directory,dict(people=truth['people'],occasions=truth['occasions'],shuffles=200),
                             fixture(),dict(original=decision(truth),shuffle_decisions=dict(counts)))
    card,which=SPLITS[unit]
    if card=='SPD4':
        panel=compatibility.panel(compatibility.load(compatibility.FIELDS))
        panel=panel.loc[panel.iid.map(half).eq(which)]
        z=dict(model=dating.fit(panel,['int_corr','gap','product']))
        counts=dict(people=panel.iid.nunique(),occasions=len(panel))
    else:
        f=dating.read_fields(card); selected=f.iid.notna() & f.iid.map(half).eq(which)
        # Keep all partner ratings and partner covariates for SPD2, but only
        # the selected raters' decisions are eligible for its fitted contrast.
        if card=='SPD2':
            f.loc[~selected,'dec']=np.nan
            z=dating.analyze(card,f)
        else:
            f=f.loc[selected].copy()
            for key in ('attr','shar'):
                f[key]=f[key].where(f[key].between(1,10))
            z=dating.analyze(card,f)
            supp=followup_counts(f)
            if min(supp['eligible_yes'],supp['eligible_no'])==0:
                z['later']=dict(status='unsupported: one documented response category')
            z['followup_support']=supp
        counts=dict(people=int(f.loc[f.dec.notna(),'iid'].nunique()),occasions=int(f.dec.notna().sum()))
    common.finish(directory,counts,fixture(),z)
