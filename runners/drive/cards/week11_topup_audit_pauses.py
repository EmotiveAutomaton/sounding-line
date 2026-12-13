"""Repeat the original D17 writer-intraclass estimator on 200 dealt session weights.

DESIGN CHECK (2026-12-12). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: independent session weights give a null
intraclass correlation near zero. The alternative puts the original estimate
above the cross-writer band. Failure direction: mismatched session counts bias the between-writer estimate upward and can give a false positive.
Verdict bands per arm, exhaustive: failure to reproduce the source is void;
at or below the dealt upper bound is gone; above the bound without a known
source-matched simulator is could not say.
"""
from collections import defaultdict
from pathlib import Path
import numpy as np

from runners.stage14.common import read
from . import timing_d17 as original, week11_topup_worlds as worlds, week11_topup_taud as audit

PUBLIC=audit.STAGE/'DRIVE/D17-complete.json'
SOURCE=audit.ROOT.parent/'drive-wave-20261017-w1/D17-retry-resume-20261018'


def deals(groups):
    pool=np.concatenate(groups)
    cuts=np.cumsum([len(g) for g in groups])[:-1]
    rng=np.random.default_rng(43)
    return [original.icc(np.split(rng.permutation(pool),cuts)) for _ in range(200)]


def design():
    hashes=read(PUBLIC)['verification']
    completion=SOURCE/'COMPLETE.json'
    weights='output/D17_WEIGHTS.json'
    pins={completion:hashes['complete_sha256'],SOURCE/'PLAN.json':hashes['plan_sha256'],
          SOURCE/weights:read(completion)['outputs'][weights]}
    groups=[[i,i+.01,i-.01] for i in range(16)]
    if original.icc(groups)<=np.quantile(deals(groups),.975):raise ValueError('Constructed stable-writer check failed')
    return dict(source='Original D17 per-character timing roster and verified slow-pause mixture weights',
                cap=300,peak=.3,operations=['execute'],requires=['TAUD-class','TAUD-SL-D12-accept'],
                inputs=[Path(__file__),Path(original.__file__),PUBLIC,*pins],expected=pins)


def run(unit,d):
    rows=read(SOURCE/'output/D17_WEIGHTS.json');summary=read(PUBLIC)
    by_writer=defaultdict(list)
    for row in rows:by_writer[row['writer']].append(row['slowest_weight'])
    groups=[by_writer[w] for w in sorted(by_writer) if len(by_writer[w])>=2]
    point=original.icc(groups);sessions=sum(map(len,groups))
    if (len(groups)!=summary['writers'] or sessions!=summary['sessions']
            or not np.isclose(point,summary['effect'],rtol=0,atol=1e-12)):
        raise ValueError('The source roster or its ICC differs from the original')
    lo,hi=np.quantile(deals(groups),[.025,.975])
    worlds.summary(d,unit,people=len(groups),sessions=sessions,deals=200,
                   original=dict(effect=point,ci95=[summary['ci_low'],summary['ci_high']]),null95=[lo,hi],excess=point-hi,
                   reading='gone' if point<=hi else 'could not say',
                   world='No matched bundle world for the source’s slow-pause mixture-weight intraclass estimator was verified.',
                   limit='The measure is the fitted share of the slowest pause component in a session. Several writing activities can contribute to that component.')
