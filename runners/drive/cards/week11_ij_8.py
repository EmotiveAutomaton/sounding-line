"""AQ8. Previous ratings and the next decision.

DESIGN CHECK (2026-12-16)
Lessons read: LESSONS §§2–5, L73 and L132, CONTROLS §1.
Gates, null/alternative/direction: Under a scalar null an earlier overall rating
can matter, while the alternative retains attribute coefficients. The direction of failure is as follows.
dropping incomplete meetings before shifting invents adjacency.
Verdict bands per arm, exhaustive: use at least four attributes and 3000 original
pairs or close. Report point estimates and intervals only, with no word.
"""
from zipfile import ZipFile
import hashlib,io
import pandas as pd
from . import week11_ij as ij,week11_ih_8 as prior
from .week11_r44_common import check,op

ATTR='attr sinc intel fun amb shar'.split()
def design(unit):
    v=ij.cells('AQ8-bind')['meetings']
    if v['adjacent_pairs']<3000 or not set(ATTR+['like','dec']).issubset(v['held_ratings']):raise ValueError('Invalid meeting panel')
    return ij.design_for(unit,'First meetings, consecutive dates inside rater and wave',prior.s.pins('T71-bind'),
                         ['AQ8-bind'],[prior,prior.s,prior.s.dating],cap=900,peak=2)

def pairs(x):
    keys=['iid','wave']
    x=x.sort_values(keys+['order']).copy()
    if x.duplicated(keys+['order']).any():raise ValueError('Duplicate meeting')
    y=x[ATTR+['like']].shift().add_prefix('earlier_')
    ok=x[keys].eq(x[keys].shift()).all(axis=1)&x.order.diff().eq(1)
    return pd.concat([x,y],axis=1)[ok].dropna()

def fixture():
    x=pd.DataFrame(dict(iid=1,wave=[1,1,1,1,2],order=[1,2,3,5,1],dec=1,like=[3,4,None,6,5]))
    for k in ATTR:x[k]=5
    z=pairs(x)
    assert len(z)==1 and z.iloc[0].earlier_like==3
    return dict(previous_only=True,no_gap_bridge=True)

def run(unit,d,mode):
    _,path,rec=prior.s.dating.source()
    with ZipFile(path) as z:raw=z.read(rec['csv_member'])
    if hashlib.sha256(raw).hexdigest()!=rec['csv_sha256']:raise ValueError('Keyed source changed')
    use=['iid','wave','order','dec','like']+ATTR
    x=pd.read_csv(io.BytesIO(raw),encoding='latin1',usecols=use)
    z=pairs(x)
    v=dict(people=z.iid.nunique(),pairs=len(z),bound_pairs=ij.cells('AQ8-bind')['meetings']['adjacent_pairs'])
    if len(z)<3000:raise ValueError('Earlier ratings support changed')
    for i in [1,2]:
        earlier=['earlier_like']+(['earlier_'+c for c in ATTR] if i==2 else [])
        names=ATTR+['like','order']+earlier
        a=op('pairs').run(z.dec,z[names],z.iid,x_names=names,linear=False)
        if a['void']:raise ValueError(a['reason'])
        v['fit'+str(i)]=dict(counts=a['counts'],**{k:a['coef'][k] for k in earlier})
    ij.finish(d,unit,v)
