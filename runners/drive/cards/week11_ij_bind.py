"""AQ13. Count complete pairs before reading the replication.

DESIGN CHECK (2026-12-16)
Lessons read: LESSONS §§2–5, L73 and L132, CONTROLS §1.
Gates, null/alternative/direction: Both null and alternative require real adjacent
answers with the five features complete twice. The direction of error from dropping
missing records first bridges reports and overstates support.
Verdict bands per arm, exhaustive: file counts on the complete, quiet and different-kind
subsets for every feeling or hold if either source no longer matches.
"""
import numpy as np
from . import week11_r44_aq13 as a,week11_ij as ij,week11_ih_diary as di
from .week11_r44_common import check

def design(unit):
    if ij.key(unit)!='AQ13-bind-0056':raise ValueError(unit)
    return ij.design_for(unit,'0056 ordered interactions, first wave',di.pins(True),
                         ['AQ13-replay-0057','AQ5-bind','U10-clock'],[a,a.old,di],cap=480,peak=2)

def supports(x,features,feelings):
    out={}
    for cut in ('all','clean','other'):
        out[cut]={}
        for k in feelings:
            sets=a.split(x,[k],cut,features)[k]
            out[cut][k]={side:dict(**di.volume(f),entering_people=int(f.groupby('id')[y].nunique().gt(1).sum()))
                         for (f,_,_,y),side in zip(sets,['forward','mirror'])}
    return out

def fixture():
    x=a.old.invented(2)
    x.loc[x.index[0],'a_int_angry']=np.nan
    z=supports(x,di.FIVE,[a.A])
    assert z['all'][a.A]['forward']['pairs']==len(x)-1
    assert z['other'][a.A]['mirror']['pairs']==0
    assert z['clean'][a.A]['forward']['pairs']<len(x)-1
    return dict(both_complete=True,quiet_side=True,partner_kind=True)

def run(unit,d,mode):
    f,x,features,feelings=a.load('0056')
    levels={k:di.marginal(f,k,range(1,7)) for k in features+[a.A,a.S]}
    z=supports(x,features,feelings)
    joint=a.split(x,[a.A,a.S],'all',features)[a.A][0][0]
    if not ij.cells('AQ5-bind')['interactions']['levels']:raise ValueError('Missing prior levels')
    ij.finish(d,unit,dict(adjacent=di.volume(x),joint=di.volume(joint),cuts=z,levels=levels),'binding filed')
