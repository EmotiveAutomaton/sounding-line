"""AQ13. Ordered paired contrasts with one joint resampling bank per comparison.

DESIGN CHECK (2026-12-16)
Lessons read: LESSONS §§2–5, L73 and L132, CONTROLS §1.
Gates, null/alternative/direction: under null and alternative a replay with
identical rows and draws reproduces all 27 coordinates. Failure direction: independent draws
could enlarge a paired interval and hide real separation.
Verdict bands per arm, exhaustive: perfect agreement opens AQ13, any
mismatch stops it. Verify all 27 replay coordinates.
Never estimate a joint difference on different pairs. A failed bank has no
interval. No directional reading on 0057. Smaller route is the sheet's cuts.
"""
import numpy as np
from runners.stage14.common import atomic
from . import week11_r44_aq2 as old, week11_ih_diary as di, week11_ij as ij
from .week11_r44_common import op, result, interval, check

matrices,draw=old.matrices,old.draw
A,S='int_angry','int_ashamed'
C={'criticised_less_ignored':{'src_criticised':1,'src_ignored':-1},
   'sidelined_less_ignored':{'src_sidelined':1,'src_ignored':-1}}
Q1,Q2=C

def design(unit):
    if ij.key(unit)!='AQ13-replay-0057':raise ValueError(unit)
    return ij.design_for(unit,'0057 Wave 1 interactions, ordered AQ2 replay',di.pins(False),
                         ['U28-AQ2-all','U28-AQ2-bind','U10-clock'],[old,di],peak=3)

def load(k):
    features,feelings=(di.FIVE,di.TWELVE) if k=='0056' else (di.FEATURES,di.aq2.FEELINGS)
    f=di.sequence(k,features+feelings+di.KINDS)
    x=f.loc[f.interaction.eq(1)].copy()
    if not x[features+feelings].stack().isin(range(1,7)).all():
        raise ValueError('Response levels changed')
    x['kind']=x[di.KINDS].bfill(axis=1).iloc[:,0]
    return x,di.paired(x,features+feelings+['kind']),features,feelings

def split(x,feelings,cut,features):
    base=x.dropna(subset=[p+k for p in ('a_','b_') for k in features+list(feelings)])
    if cut=='other':base=base.loc[di.aq2.other(base)]
    if cut not in ('all','other','clean'):raise ValueError(cut)
    out={k:[] for k in feelings}
    for src,tgt in [('a_','b_'),('b_','a_')]:
        part=base
        held=features
        if cut=='clean':
            part=base.loc[base[[tgt+k for k in di.BAD]].eq(1).all(axis=1)]
            held=[k for k in features if k not in di.BAD]
        cols=[src+k for k in features]+[tgt+k for k in held]
        names=[p+k.removeprefix('status_') for p,ls in [('src_',features),('held_',held)] for k in ls]
        for k in feelings:out[k].append((part,names,cols,tgt+k))
    return out

def fit(operator,side,chosen,contrasts):
    y,x,ids,names=draw(side,chosen)
    z=operator.run(y,x,ids,x_names=names,contrasts=contrasts,linear=False)
    if z['void']:raise ValueError('Void ordered fit: '+z['reason'])
    return z

def compare(operator,sets,contrasts,n,progress=None):
    mats={k:matrices(v) for k,v in sets.items()}
    N,={m[1] for m in mats.values()}
    rng=np.random.default_rng(0)
    pts={k:[fit(operator,side,None,contrasts) for side in sides] for k,(sides,_) in mats.items()}
    def delta(pair,leg):
        return pair[0]['contrast'][leg]['est']-pair[1]['contrast'][leg]['est']
    bank={k:{leg:[] for leg in contrasts} for k in mats}
    for j in range(n):
        chosen=rng.integers(0,N,N)
        for k,(sides,_) in mats.items():
            pair=[fit(operator,side,chosen,contrasts) for side in sides]
            for leg in contrasts:bank[k][leg].append(delta(pair,leg))
        if progress and (j+1)%10==0:progress(j+1)
    out={'people':N,'draws':n,'results':{}}
    for k,pair in pts.items():
        out['results'][k]={}
        for leg in contrasts:
            z=delta(pair,leg)
            out['results'][k][leg]=dict(forward=pair[0]['contrast'][leg],mirror=pair[1]['contrast'][leg],
                difference=interval(z,bank[k][leg]) if n else {'est':z})
    if len(pts)==2:
        a,b=pts
        out['joint']={}
        for leg in contrasts:
            z=delta(pts[a],leg)-delta(pts[b],leg)
            out['joint'][leg]=interval(z,np.subtract(bank[a][leg],bank[b][leg])) if n else {'est':z}
    out['support']={k:s['counts'] for k,s in zip(('forward','mirror'),next(iter(pts.values())))}
    return out

def fixture():
    x=old.invented(2)
    x['a_'+S]=x['a_'+A]
    x['b_'+S]=x['b_'+A]
    x.loc[x.index[0],'a_'+S]=np.nan
    sets=split(x,[A,S],'all',di.FEATURES)
    assert len(sets[A][0][0])==len(x)-1
    z=compare(op('pairs'),sets,C,4)
    assert all(v==0 for v in z['joint'][Q1].values())
    assert z['results'][A][Q1]['difference']['est']>0
    return dict(same_pairs=True,same_draws=True,zero_joint=True,planted_sign=True)

def run(unit,d,mode):
    f,x,features,_=load('0057')
    di.check_prior(x)
    target=result('U28-AQ2-all')['cells']
    cells={}
    for k in di.aq2.PRIMARY:
        z=compare(op('pairs'),split(x,[k],'all',features),{Q1:C[Q1]},200,
                  lambda j:atomic(d/'METER.json',dict(feeling=k,draw=j)))
        actual=z['results'][k][Q1]
        ref=target[k]['contrasts'][Q1]['ordered']
        for side in ('forward','mirror','difference'):
            for field in ('est','lo','hi'):
                if actual[side][field]!=ref[side][field]:raise ValueError((k,side,field,'replay mismatch'))
        cells[k]=z
    ij.finish(d,unit,cells,'exact replay',coordinates=27)
