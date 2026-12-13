"""Revisit the canonical D38 later-minus-earlier acceptance gradient.

DESIGN CHECK (2026-12-12). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: under the null, a longer session or a
different position can explain the original comparison. Under the alternative,
a positive later-session contrast survives holding those columns fixed.
Failure direction: treating every event equally can give prolific writers a
higher weight than the original equal-writer analysis.
Verdict bands per arm, exhaustive: nonpositive upper bound is gone. With no
matched source-sized world a positive or overlapping interval is could not
say. Failed support or a non-estimable adjustment is reported as such.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import read
from . import week11_topup_taud as audit, week11_topup_worlds as worlds

BASE = audit.ROOT.parent/'drive-wave-20261017-w1/D38-canonical'
PUBLIC = audit.STAGE/'DRIVE/D38-canonical.json'


def normal_matrices(frame, controls):
    """Within-writer normal equations with the original phase/session/event weights."""
    by_writer = []
    for _, group in frame.groupby('writer'):
        if group.late.nunique() != 2:
            continue
        sessions = group.groupby('late').session.transform('nunique')
        events = group.groupby(['late','session']).late.transform('size')
        w = (1 / (2 * sessions * events)).to_numpy()
        x = group[['late',*controls]].to_numpy(float)
        y = group.gradient.to_numpy()
        x = x - w @ x
        y = y - w @ y
        by_writer.append((x.T @ (w[:,None] * x), x.T @ (w * y)))
    return by_writer


def estimate(blocks, indices):
    xx = sum(blocks[i][0] for i in indices)
    xy = sum(blocks[i][1] for i in indices)
    if np.linalg.matrix_rank(xx) != len(xy):
        return None
    return float(np.linalg.solve(xx,xy)[0])


def design():
    original = read(PUBLIC)['verification']
    manifest = BASE/'COMPLETE.json'
    pins = {manifest:original['complete_sha256'], BASE/'PLAN.json':original['plan_sha256']}
    pins.update({BASE/f:h for f,h in read(manifest)['outputs'].items()
                 if f.startswith('output/writers/') and f.endswith('.json')})
    plan = read(BASE/'PLAN.json'); source = Path(plan['inputs']['sessions'])
    pins[source] = plan['pins'][str(source)]
    f = pd.DataFrame(dict(writer=[1]*4+[2]*2,session=[1,1,1,2,3,4],late=[0,0,0,1,0,1],gradient=[0,0,0,2,0,4]))
    base = normal_matrices(f,[])
    if not np.isclose(estimate(base,[0,1]),3):
        raise ValueError('Equal-writer weighting did not reconstruct the known contrast')
    return dict(source='Canonical D38 selected-menu outcomes and contemporaneous session clocks',
                operations=['execute'],cap=600,peak=.8,requires=['TAUD-class','TAUD-SL-D33'],
                inputs=[Path(__file__),PUBLIC,*pins],expected=pins)


def run(unit, directory):
    plan = read(BASE/'PLAN.json')
    sessions = {}
    for session in read(plan['inputs']['sessions']):
        decisions = session['rows']
        if not decisions:
            continue
        starts = {row['session_time'] for row in decisions}
        if len(starts) != 1 or session['end_at'] < min(starts):
            raise ValueError('Inconsistent source clock')
        sessions[session['session']] = (np.log1p((session['end_at']-min(starts))/1000),
                                         np.array(sorted(row['ordinal'] for row in decisions)))
    rows = []
    for f in sorted((BASE/'output/writers').glob('*.json')):
        writer = read(f)
        for event in writer['events']:
            if not event['primary']['eligible']:
                continue
            length,ordinals = sessions[event['session']]
            rows.append(dict(writer=writer['writer'],session=event['session'],late=int(event['phase']=='late'),
                             gradient=event['primary']['gradient'],length=length,count=np.log1p(len(ordinals)),
                             position=np.searchsorted(ordinals,event['ordinal'],side='right')/len(ordinals)))
    frame = pd.DataFrame(rows)
    reference = read(PUBLIC)
    base = normal_matrices(frame,[])
    adjusted = normal_matrices(frame,['length','position','count'])
    n = len(base)
    point = estimate(base,range(n))
    if n != reference['primary']['writers'] or not np.isclose(point,reference['primary']['effect'],rtol=0,atol=1e-12):
        raise ValueError('Control-free refit differs from the canonical equal-writer contrast')
    rng = np.random.default_rng(plan['config']['seed'])
    effect = estimate(adjusted,range(n))
    draws = [estimate(adjusted,rng.integers(0,n,n)) for _ in range(plan['config']['bootstrap'])]
    finite = [value for value in draws if value is not None]
    interval = np.quantile(finite,[.025,.975]) if effect is not None and len(finite)==len(draws) else None
    reading = 'gone' if interval is not None and interval[1]<=0 else 'could not say'
    eligible = frame.groupby('writer').late.transform('nunique').eq(2)
    worlds.summary(directory,unit,people=n,events=int(eligible.sum()),original=reference['primary'],
                   adjusted=dict(effect=effect,ci95=interval),valid_bootstraps=len(finite),bootstraps=len(draws),
                   reading=reading,world='No source-sized made world is registered for the adjusted canonical contrast.',
                   limit='Only writers with a supported event in both halves contribute. Total session length and count are known at the end of the session.')
