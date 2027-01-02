"""Recount saved DICES simulations and reconcile aggregate tables on W.

DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
A bad source binding, missing alternative, or duplicate control can create
false agreement under both the null and alternative. Require exact coverage
and paired decisions, and identical thresholds for every item distribution.
Refuse any mismatch. This audit cannot change a scientific decision.
"""
import csv
from datetime import datetime
import math

from . import week20_run as run
from . import week20_anchor as anchor
from . import week20_curve as continuous
from .week20_source import completed, need, read, sha
import numpy as np


def recover(model, name, prefix):
    cfg = model.registration()
    audit = read(run.STAGE/f'DICES_{name}_AUDIT.json')
    need(audit['registration'] == model.SEAL and audit['id'] == cfg['id']
         and audit['design'] == cfg['design'] and audit['parent_audit'] == cfg['parent_audit']
         and audit['exact_call_agreement'] and not audit['human_fold'] and not audit['release']
         and audit['versions'] == model.versions(), 'Result provenance')
    for key in ('worlds', 'axes', 'mixes'):
        need(audit[key] == cfg[key], 'Index mismatch')
    panels, gaps = {}, []
    cpu = 0.
    need(len(audit['attempts']) == 5, 'Attempt count')
    for shard in range(5):
        tag = f'{prefix}-cal-{shard}'
        d = run.LOCAL/tag
        meta = audit['attempts'][tag]
        lib, review = run.verify(d)
        out = completed(tag)
        need(lib is model and review['args'] == ['cal', str(shard)] and not review['human_fold']
             and not (d/'FAILED.json').exists() and out['registration'] == model.SEAL
             and out['verified'] and not out['human_fold'] and not out['release'], 'Attempt')
        for key, stem in [('terminal','BLOCK_DONE'), ('usage','EXECUTE_JOB_USAGE'),
                          ('review','REVIEW'), ('result','RESULT')]:
            need(meta[key] == sha(d/(stem+'.json')), 'Digest')
        owner = read(d/'OWNER.json')
        start = read(d/'START.json')
        native = read(d/'NATIVE.json')
        terminal = read(d/'BLOCK_DONE.json')
        use = read(d/'EXECUTE_JOB_USAGE.json')
        need(owner['native'] == start['native'] == native['owner']
             and owner['review'] == native['review'] == meta['review'] == terminal['review']
             and start['review'] == meta['review'] and native['threads'] == 1 and not native['gpu']
             and meta['reviewed'] == review['at'] and meta['start'] == start['at']
             and meta['stop'] == terminal['at'] and terminal['result'] == meta['result']
             and terminal['usage'] == meta['usage'], 'Native launch or terminal')
        times = [datetime.fromisoformat(r['at']) for r in (review,owner,start,native,terminal)]
        need(times == sorted(times) and use['exit_code'] == 0
             and use['includes_all_descendants_and_exited_processes']
             and use['cpu_seconds'] == meta['cpu_seconds'], 'Usage')
        cpu += use['cpu_seconds']
        ids = list(range(shard,200,5))
        need(set(out['files']) == set(map(str,ids))
             and review['parameters']['indices'] == ids, 'Index coverage')
        batch = []
        for j in ids:
            p = d/'work'/f'p{j:04}.json'
            need(sha(p) == out['files'][str(j)] and j not in panels, 'Duplicate or changed panel')
            item = read(p)
            need(item['index'] == j and 0 <= item['gap'] < 1.e-8, 'Reader disagreement')
            batch.append(item['gap'])
            panels[j] = item['values']
        need(max(batch) == meta['max_gap'] == out['max_gap'], 'Replay precision')
        gaps.extend(batch)
    data = np.array([panels[i] for i in range(200)])
    need(data.shape == (200,5,15,2,2,4) and np.isfinite(data).all()
         and np.array_equal(data[:,1,6:9],data[:,1,9:12])
         and np.array_equal(data[:,1,12],data[:,1,13])
         and max(gaps) == audit['maximum_absolute_gap']
         and cpu == audit['worker_tree_cpu_seconds'], 'Panel coverage')
    return cfg, audit, data


def band(count):
    # Wilson interval in count units, by inversion of the score test.
    q = 1.959963984540054**2
    mu = (2*count+q)/(2*(1+q/200))
    half = math.sqrt(q*(count*(200-count)/200+q/4))/(1+q/200)
    return round(max(0.,mu-half),2), round(min(200.,mu+half),2)


def verify(model, name, prefix):
    cfg, audit, data = recover(model,name,prefix)
    views = [('', 'conditions', 'qualified', ())]
    if model is continuous:
        need(audit['joint_threshold'] == cfg['joint']
             and audit['marginal_threshold'] == cfg['marginal'], 'Error control')
        views = [('Joint screen · ', 'conditions', 'qualified', (cfg['joint'],)),
                 ('Marginal screen · ', 'marginal', 'marginal_qualified', (cfg['marginal'],))]
    worlds = ['Item alone', 'Item and context', 'Neutral width']
    for key in ('Preference','Sensitivity about mix mean','Sensitivity about fixed zero'):
        worlds.extend(f'{key} {dose:.2f}' for dose in cfg['dose'])
    worlds.extend(['Both about mix mean', 'Both about fixed zero', 'Proportional'])
    expected = {}
    for lead, cells, qualified, args in views:
        for k, ax in enumerate(cfg['axes']):
            counts = {}
            for j, mix in enumerate(cfg['mixes']):
                tab = model.decide(data[:,j,:,k],*args)
                counts[mix] = tab
                need(not np.any(tab['invalid']), 'Invalid uncertainty')
                label = ['Lower','Balanced','Higher','Left skew','Right skew'][j]
                source = ['Peers','External'][k]
                for metric, called in [('preference','preference'),('sensitivity','sensitivity'),
                                       ('joint','both')]:
                    for world, value in zip(worlds,tab[metric],strict=True):
                        expected[f'{lead}{source} · {label} · {world} · detected {called}'] = value
            need(counts == audit[cells][ax] and
                 all(v['qualified'] for v in counts.values()) == audit[qualified][ax], 'Gate')
    need(audit['decisions_checked'] == len(views)*data[...,3].size, 'Decision count')
    path = run.REPO/'docs/exchange/r48'/(cfg['id']+'.csv')
    with path.open(encoding='utf8',newline='') as f:
        rows = list(csv.DictReader(f))
    need(len(rows) == len(expected) == 450*len(views), 'Table size')
    for row in rows:
        count = expected.pop(row['quantity'])
        need(count == int(row['estimate']) and row['size'] == row['observations'] == '200'
             and row['reading'] == 'control' and row['unit'] == 'simulated panels'
             and band(count) == (float(row['lower']), float(row['upper'])), 'Table mismatch')
    need(not expected, 'Missing row')
    print(cfg['id'], len(rows), 'verified aggregate rows')


if __name__ == '__main__':
    verify(anchor, 'ANCHOR', 'anchor')
    verify(continuous, 'CONTINUOUS', 'curve')
