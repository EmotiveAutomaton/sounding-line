"""Reassign complete style profiles in the original independent-context galleries.

DESIGN CHECK (2026-12-12). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: under the null the paired advantage is
within the band from dealing profiles. Under the alternative it is higher.
Failure direction: moving a calibration donor into a tested role can inflate
identification. Keep the three rotating roles and deal within each role once
per draw, using the same assignments for style and context.
Verdict bands per arm, exhaustive: gone inside or below the upper bound,
otherwise inconclusive without a matching bundled simulation.
"""
from pathlib import Path

import numpy as np

from runners.stage14.common import read
from . import week3_dr1_context as old, week11_topup_taud as audit, week11_topup_worlds as worlds

DIRECTORY=audit.ROOT.parent/'drive-week3-20261025/DR1-context-human'
PUBLIC=audit.STAGE/'DRIVE/DR1_CONTEXT_HUMAN_20261029.json'


def galleries(rows,writers,seed):
    rows=sorted(rows,key=lambda r:r['session'])
    folds=old.crossfit.writer_folds(rows,seed)
    arms=[]
    for index in range(3):
        donors,scored,rosters,probes=old.crossfit.scopes(rows,{'style':writers},folds,index)
        x,slices=old.base.feature_matrix(scored)
        ids,group,_,_=old.base.split(scored)
        context=old.crossfit.independent_context(donors,slices)(scored,x,{})
        gallery=rosters['style'];use=[ids.index(w) for w in gallery]
        matrices=[old.base.means(values,group,ids)[use,:,slices['style']] for values in (x,context)]
        arms.append((gallery,[gallery.index(w) for w in probes['style']],matrices))
    return folds,arms


def advantage(arms,mapping):
    scores=[]
    for gallery,probes,matrices in arms:
        indices=[gallery.index(mapping[w]) for w in gallery]
        actual,context=[np.asarray(old.base.pmap.identify(p[:,0,:],p[indices,1,:])['scores']) for p in matrices]
        scores.extend((actual-context)[probes])
    return float(np.mean(scores))


def design():
    record=read(PUBLIC); plan=read(DIRECTORY/'PLAN.json');terminal=read(DIRECTORY/'COMPLETE.json')
    pins={DIRECTORY/'PLAN.json':record['plan_sha256'],DIRECTORY/'COMPLETE.json':record['completion_sha256'],
          DIRECTORY/'output/SUMMARY.json':terminal['outputs']['output/SUMMARY.json']}
    pins.update({Path(p):h for p,h in plan['pins'].items()})
    rows=old.constructed_rows('person')
    writers=sorted({r['writer'] for r in rows})
    _,arms=galleries(rows,writers,old.CONFIG['seed'])
    if advantage(arms,{w:w for w in writers})<=0:raise ValueError('Known-person context advantage disappeared')
    return dict(source='CoAuthor. Original independent prompt-context and session-style profiles',operations=['execute'],
                cap=1200,peak=2.4,requires=['TAUD-class','TAUD-SL-CA5r'],
                inputs=[Path(__file__),PUBLIC,Path(old.__file__),Path(old.base.__file__),Path(old.crossfit.__file__),*pins],expected=pins)


def run(unit,directory):
    plan=read(DIRECTORY/'PLAN.json')
    rows,writers=old.load(plan['inputs'],plan['config'])
    folds,arms=galleries(rows,writers,plan['config']['seed'])
    score=advantage(arms,{w:w for w in writers})
    prior=read(DIRECTORY/'output/SUMMARY.json')['independent_context']['real_minus_context']
    if len(writers)!=prior['writers'] or not np.isclose(score,prior['effect'],rtol=0,atol=1e-12):
        raise ValueError('Original style-versus-context comparison differs')
    rng=np.random.default_rng(43);null=[]
    for _ in range(200):
        mapping={}
        for role in range(3):
            same=[w for w in writers if folds[w]==role]
            mapping.update(zip(same,rng.permutation(same)))
        null.append(advantage(arms,mapping))
    band=np.quantile(null,[.025,.975])
    worlds.summary(directory,unit,people=len(writers),original=dict(effect=score,ci95=[prior['ci_low'],prior['ci_high']]),
        null95=band,excess=score-band[1],reading='gone' if score<=band[1] else 'could not say',
        world='No supplied simulation matches this role-preserving whole-profile reassignment.',
        limit='Each writer was tested once in a reduced gallery. Prompt and recording conditions can still contribute to style.')
