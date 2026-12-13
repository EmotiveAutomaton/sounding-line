"""Control the original EV1 within-session word-pause contrast for word position.

DESIGN CHECK (2026-12-12). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: under the null, position accounts for a
positive departure slope. Under the alternative the adjusted slope stays
positive. Failure direction: a changing pause rate during a session can
make the estimated slope higher than its true value.
Verdict bands per arm, exhaustive: an upper bound at or below zero removes
the original support. Without a matched simulator any other bound is
inconclusive under this audit's rule.
"""
from pathlib import Path

import numpy as np

from runners.stage14.common import read
from . import engine_departure_pauses as original, timing_stats as stats
from . import week11_topup_taud as audit, week11_topup_worlds as worlds

BASE = audit.ROOT.parent/'drive-ev1-pauses-v1'
PUBLIC = audit.STAGE/'DRIVE/EV1_PAUSES_V1.json'


def centre_position(index,cells):
    values = np.log1p(np.asarray(index,float))
    for ix in cells:
        values[ix] -= values[ix].mean()
    return values


def design():
    receipt = BASE/'COMPLETE.json'
    hashes = read(PUBLIC)['verification']
    pins = {receipt:hashes['complete_sha256'],BASE/'PLAN.json':hashes['plan_sha256']}
    pins.update({BASE/p:h for p,h in read(receipt)['outputs'].items()
                 if p in ('output/DETAIL.json.gz','output/SUMMARY.json')})
    v = centre_position([1,2,50,50],[np.array([0,1]),np.array([2,3])])
    if not (v[0]<0<v[1] and np.array_equal(v[2:],[0,0])):
        raise ValueError('The within-session position fixture failed')
    return dict(source='EV1 exact scored-word roster, original word positions and verified writing-pause fit',
                operations=['execute'],cap=480,peak=1.,requires=['TAUD-class','TAUD-SL-D38'],
                inputs=[Path(__file__),Path(original.__file__),Path(stats.__file__),PUBLIC,*pins],expected=pins)


def run(unit,directory):
    rows = original.gzread(BASE/'output/DETAIL.json.gz')['rows']
    saved = read(BASE/'output/SUMMARY.json')
    x,y,writers,cells = original.arrays(rows)
    baseline = stats.fit(stats.sufficient(x,y,writers))[0]
    if len(rows)!=saved['scored_rows'] or not np.isclose(baseline,saved['primary']['effect'],rtol=0,atol=1e-10):
        raise ValueError('Original conditional departure fit differs')
    pos = centre_position([r['index'] for r in rows],cells)
    groups = stats.sufficient(np.column_stack([x,pos]),y,writers)
    point,_ = stats.fit(groups)
    rng = np.random.default_rng(saved['seed'])
    draws = [stats.fit([groups[i] for i in rng.integers(len(groups),size=len(groups))])[0]
             for _ in range(saved['bootstrap_draws'])]
    interval = np.quantile(draws,[.025,.975])
    old = saved['primary']
    worlds.summary(directory,unit,people=len(groups),words=len(rows),
                   original=dict(effect=old['effect'],ci95=[old['ci_low'],old['ci_high']]),
                   adjusted=dict(effect=point,ci95=interval),reading='gone' if interval[1]<=0 else 'could not say',
                   world='The session fixed effects already absorb full session length and count. No source-sized null world for the position-adjusted fit was verified.',
                   limit='Only scored words that survived to the final text enter this comparison. A longer pause can reflect several activities.')
