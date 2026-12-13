"""Within-person timing controls for the six green ES1 rows on the original diaries.

Design check (December 13). On each old complete-case panel, shuffle entire
outcome vectors among the same person's occasions and retain the original
predictors. Preserve missingness-based eligibility, scaling and contrasts.
Replay the native point before any deals. Compare each point with its own
two-sided deal reference. A matched source-sized simulation is required to
call a contrast kept. The original intervals supply the precision of each fit.
"""
from pathlib import Path

import numpy as np

from runners.stage14.common import filehash, read
from . import week6_es_v2 as es, week11_topup_taud as audit, week11_topup_worlds as worlds

OLD = audit.ROOT.parent / 'drive-week6-20261115'
RUNS = {
    'TAUD-SL-ES1a-0057': 'ES1-primary-ab-0057-full-continuation-1-20261117',
    'TAUD-SL-ES1c-0057': 'ES1-secondary-c-0057-20261117',
    'TAUD-SL-ES1e-0057': 'ES1-secondary-e-0057-admission-recovery-1-20261117',
    'TAUD-SL-ES1a-0056': 'ES1-replication-a-0056-20261117',
    'TAUD-SL-ES1c-0056': 'ES1-replication-c-0056-20261117',
}
TABLE = 'TAUD-SL-ES1-table-0057'


def parents(unit):
    if unit != TABLE:
        return [OLD/RUNS[unit]]
    runs = sorted(p.parent for p in OLD.glob('ES1-secondary-table-*-0057*/COMPLETE.json'))
    names = [read(p/'PLAN.json')['config']['panel_config']['panel'] for p in runs]
    if sorted(names) != sorted('table_'+f for f in es.core.FEELINGS):
        raise ValueError('Incomplete or duplicate original table panels')
    return runs


def eligible(people, xs, ys):
    panels = []
    for person in people:
        a = np.column_stack([person['ratings'][k] for k in (*xs,*ys)])
        a = a[np.isfinite(a).all(axis=1)]
        if len(a) >= 10:
            a -= a.mean(axis=0)
            panels.append((a[:,:len(xs)],a[:,len(xs):]))
    return panels


def permuted_fit(groups, rng=None):
    xx = sum(x.T @ x for x,y in groups)
    yy = sum((y*y).sum(axis=0) for x,y in groups)
    xy = sum(x.T @ (y if rng is None else rng.permutation(y,axis=0)) for x,y in groups)
    return (np.linalg.solve(xx,xy) * np.sqrt(np.diag(xx)[:,None]/yy)).T


def fixture():
    rng = np.random.default_rng(13)
    people=[]
    for i in range(5):
        x=rng.normal(size=13);y=1.25*x+rng.normal(size=13)
        people.append(dict(days=np.arange(13),ratings={'x':x,'y':y}))
    people[0]['ratings']['y'][0]=np.nan
    groups=eligible(people,('x',),('y',))
    original=es.core.joint_fit(es.core.panel_stats(people,('x',),('y',)))
    if not np.allclose(permuted_fit(groups),original) or sum(len(x) for x,y in groups)!=64:
        raise ValueError('Complete-case regression fixture differs')
    if np.allclose(permuted_fit(groups,rng),original):
        raise ValueError('Constructed within-person shuffle retained the alignment')


def design(unit):
    fixture()
    pins={}
    for folder in parents(unit):
        term=read(folder/'COMPLETE.json')
        if not term['fresh_process_verified'] or term['status']!='COMPLETE':
            raise ValueError('Original ES1 run incomplete')
        pins[folder/'COMPLETE.json']=filehash(folder/'COMPLETE.json')
        for name in ('PLAN.json','output/execute/ENGINE_RESULT.json','output/execute/SCOPE.json'):
            pins[folder/name]=term['outputs'][name]
        plan=read(folder/'PLAN.json');ins=plan['inputs']
        for key in ('metadata','source_admission'):
            pins[Path(ins[key+'_path'])]=ins[key+'_sha256']
        pins[Path(ins['source_path'])]=plan['config']['panel_config']['source_pin']['sha256']
        for path,h in plan['pins'].items():
            if Path(path).name in {Path(m.__file__).name for m in (es,es.core,es.handler,es.source,es.core.original)}:
                pins[Path(path)]=h
    return dict(source='OpenESM original ES1 interaction diary and verified named panel',
                peak=2.0, cap=1800*len(parents(unit)), operations=['execute'], requires=['TAUD-class'],
                expected=pins, inputs=[*pins,Path(__file__)])


def run(unit,d):
    result=[]
    for folder in parents(unit):
        plan=read(folder/'PLAN.json')
        intake,panel=es.load(plan['inputs'],plan['config'])
        spec=es.handler.bind_config(panel,intake)
        frames=es.source.selected_frames(plan['inputs']['source_path'],panel['source_pin'],panel['member'],
                                         'ES1',panel['missing_tokens'])
        people,_=es.source.interaction_people(frames,panel['member'],panel['missing_tokens'])
        groups=eligible(people,spec['x'],spec['y'])
        old=read(folder/'output/execute/ENGINE_RESULT.json')
        def contrast(beta):
            if unit==TABLE:
                return beta[0]
            v=es.core.es1_contrasts(beta,spec['y'])
            return np.array([v[key] for key in old['names']])
        observed=contrast(permuted_fit(groups))
        if (not np.allclose(observed,old['point'],atol=1e-9,rtol=0)
                or len(groups)!=read(folder/'output/execute/SCOPE.json')['eligible_people']):
            raise ValueError('Original point or eligible roster mismatch')
        rng=np.random.default_rng(43)
        null=np.array([contrast(permuted_fit(groups,rng)) for _ in range(200)])
        if not np.isfinite(null).all():
            raise ValueError('Undefined shuffle')
        for j,name in enumerate(old['names']):
            if unit!=TABLE and name!=unit.split('-')[2][-1]:
                continue
            result.append(dict(panel=panel['panel'],contrast=name,estimate=observed[j],interval=old['interval'][j],
                               null95=np.quantile(null[:,j],[.025,.975]),people=len(groups),
                               occasions=sum(len(x) for x,y in groups)))
    if not result:raise ValueError('No original contrast bound')
    worlds.summary(d,unit,panels=result,deals=200,reading='could not say',
                   limit='The reference preserves personal ratings and breaks their pairing with occasions. The bands are pointwise. No matching source-sized simulation is registered for the original ES1 contrasts.')
