"""Registered Wave 1 fields. Build pairs on answer clocks before filtering."""
from pathlib import Path
import numpy as np
import pandas as pd
from runners.stage14.common import read, filehash
from . import week11_r44_clock as clock, week11_r44_aq2_bind as aq2
from . import week11_ih as ih

prev=clock.diary.previous
FEATURES=aq2.FEATURES
BAD=aq2.BAD
KINDS=aq2.PARTNERS
FIVE=[c for c in FEATURES if c!='comfort']
TWELVE=[c for c in aq2.FEELINGS if c not in ('int_excluded','int_lonely')]


def pins(both):
    out=clock.pins('U27-bind' if both else 'U12-clock')
    for path in (Path(__file__),Path(clock.__file__),Path(aq2.__file__)):
        out[path]=filehash(path)
    return {**out,**aq2.authorities()}


def volume(f,unit='pairs'):
    return {unit:len(f),'people':int(f.id.nunique())}


def marginal(f,c,levels=None):
    if c not in f:
        return dict(held=False)
    x=f[c].dropna()
    count=x.value_counts().sort_index()
    if levels is not None:
        if not x.isin(levels).all():
            raise ValueError('Unregistered response level for '+c)
        count=count.reindex(levels,fill_value=0)
    return dict(held=True,answers=len(x),people=f.loc[f[c].notna(),'id'].nunique(),missing=len(f)-len(x),
                levels=[dict(level=v,count=int(n),share=ih.fraction(n,len(x))) for v,n in count.items()])


def sequence(k,cols):
    if ih.common.result('U10-clock')['decision']!='answered':
        raise ValueError('Clock changed')
    f,_=clock.answered(k,cols)
    prev.validate(f[['id','interaction','day']],k)
    return f.reset_index(drop=True)


def paired(f,cols):
    x=f.loc[f.interaction.eq(1)].reset_index(drop=True)
    table=pd.concat([x[['id']],x[cols].shift().add_prefix('a_'),x[cols].add_prefix('b_')],axis=1)
    return table.loc[clock.pairs(x)].reset_index(drop=True)


def check_prior(x):
    if volume(x)!=ih.common.result('U28-AQ2-bind')['cells']['adjacent']:
        raise ValueError('AQ2 adjacency changed')
