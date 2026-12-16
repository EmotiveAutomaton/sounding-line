"""Canonical D38 null. Keep menus of one session together within their writer.

DESIGN CHECK (2026-12-15)
Lessons read: LESSONS L73 and L132 on order and direction.
Gates, null/alternative/direction: under the null moving whole session
phase labels inside writers can reproduce a chance gradient. Under the
alternative the adjusted interval can exceed the absolute chance band.
Failure direction: treating menus as independent would narrow the band
and increase apparent retention. Verdict bands per arm, exhaustive: an
interval beyond the band is kept, an interval contained in it is gone,
and overlap is inconclusive. A singular fit cannot count as a copy.
"""
import numpy as np
import pandas as pd
from runners.stage14.common import read,filehash
from . import week11_topup_audit_corrections as old
from .week11_r44_common import design_for,result,summary

CONTROLS=['length','position','count']


def design():
    from pathlib import Path
    ref=old.design()
    pins={p:filehash(p) for p in [*ref['inputs'],Path(__file__)]}
    pins.update(ref['expected'])
    return design_for(ref['source'],['TAUD-SL-D38','UNUL-SL-D33'],pins,cap=7200,peak=1.8)


def binding(frame):
    session=frame.groupby(['writer','session'],sort=False).ngroup().to_numpy()
    meta=frame[['writer','session','late']].drop_duplicates()
    if len(meta)!=len(set(session)):
        raise ValueError('Session straddles phases')
    return session,meta.late.to_numpy(),list(meta.groupby('writer',sort=False).indices.values())


def shuffled(plan,rng):
    session,phase,groups=plan
    deal=phase.copy()
    for ii in groups:
        deal[ii]=rng.permutation(phase[ii])
    return deal[session]


def fixture():
    f=pd.DataFrame(dict(writer=[1,1,2,1,2,2,1],session=[1,1,3,2,4,4,2],late=[1,1,0,0,1,1,0]))
    plan=binding(f)
    rng=np.random.default_rng(44)
    changed=False
    for _ in range(10):
        s=shuffled(plan,rng)
        changed|=not np.array_equal(s,f.late)
        assert s[0]==s[1] and s[3]==s[6] and s[4]==s[5]
        assert s[0]+s[3]==s[2]+s[4]==1
    assert changed
    return True


def frame():
    plan=read(old.BASE/'PLAN.json')
    clocks={}
    for s in read(plan['inputs']['sessions']):
        ds=s['rows']
        if not ds:
            continue
        starts={r['session_time'] for r in ds}
        if len(starts)!=1 or s['end_at']<min(starts) or s['session'] in clocks:
            raise ValueError('Ambiguous session clock')
        clocks[s['session']]=(np.log1p((s['end_at']-min(starts))/1000),
                              np.array(sorted(r['ordinal'] for r in ds)))
    rows=[]
    for p in sorted((old.BASE/'output/writers').glob('*.json')):
        writer=read(p)
        for event in writer['events']:
            if event['primary']['eligible']:
                length,ords=clocks[event['session']]
                rows.append(dict(writer=writer['writer'],session=event['session'],late=int(event['phase']=='late'),
                                 gradient=event['primary']['gradient'],length=length,count=np.log1p(len(ords)),
                                 position=np.searchsorted(ords,event['ordinal'],side='right')/len(ords)))
    f=pd.DataFrame(rows)
    return f.loc[f.groupby('writer').late.transform('nunique').eq(2)].reset_index(drop=True)


def run(unit,directory,verdict):
    f=frame()
    ref=result('TAUD-SL-D38')
    n=f.writer.nunique()
    def estimate():
        blocks=old.normal_matrices(f,CONTROLS)
        if len(blocks)!=n:
            raise ValueError('Writer dropped in permutation')
        value=old.estimate(blocks,range(n))
        if value is None or not np.isfinite(value):
            raise ValueError('Unestimable phase coefficient')
        return value
    base=ref['adjusted']
    if n!=ref['people'] or len(f)!=ref['events'] or not np.isclose(estimate(),base['effect'],rtol=0,atol=1e-12):
        raise ValueError('Historical adjusted support or fit differs')
    perm=binding(f)
    rng=np.random.default_rng(0)
    values=[]
    for _ in range(200):
        f['late']=shuffled(perm,rng)
        values.append(estimate())
    m=np.quantile(np.abs(values),.95)
    summary(directory,unit,decision=verdict(*base['ci95'],m),
            cells=dict(people=n,events=len(f),estimate=base['effect'],interval=base['ci95'],
                       copies=len(values),margin=m,median=np.median(values)),
            limit='Reassigning phase inside writers keeps each session intact. Session length and count remain end-of-session controls.')
