"""W17-PERSON-1-shape. Three partitions of one synthetic calibration.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null unequal numbers of prompts can
inflate false positive calls above 12 or 10. Under the alternative they can
increase false negatives and depress recovery below 165 at the middle dose.
Verdict bands per arm, exhaustive: reject incomplete banks, flag each missed
threshold, otherwise record sensitivity only. No human or protected call.
"""
from collections import Counter
from pathlib import Path
import time

import numpy as np

from runners.stage14.common import REPO, filehash, read, freeze, now
from .week15 import digest, require
from . import week17 as w, week17_cal_person_1 as cal

UNIT = 'W17-PERSON-1-shape'
PARTS = [UNIT+'-part'+str(n) for n in range(3)]
ROOT = w.STATE/'person-shape'
LAYOUT = ROOT/'lengths.json'
SPEC = w.DESIGN/'PERSON_SHAPE.md'
SOURCE = w.STATE/'stage3'/'d6f43cc1324cc44f2c28b5233ddd540659f505257f7ac444ac74fc49fbcef306.json'
LIMIT = ('Synthetic sensitivity to the eligible number and imbalance of diary prompts. '
         'No inference about people or why they answered. Original gate retained.')


def schedule(n):
    require(n in range(3), 'Unknown partition')
    return [(label, dose, i) for j, (label, dose) in enumerate(cal.WORLDS)
            for i in range(200) if (200*j+i) % 3 == n]


def prompt_counts(static, prompts, items):
    """Only availability and design keys. Return no identifier or trait value."""
    require(static.id.is_unique and static.id.notna().all() and
            set(static.id) == set(prompts.id), 'Roster mismatch')
    ok = static[items].notna().all(axis=1)
    require(static.loc[ok, items].isin(range(1, 6)).all().all(), 'Unknown baseline code')
    keep = set(static.id[ok])
    sub = prompts.loc[prompts.id.isin(keep)]
    require(sub.created_esm.notna().all() and not sub.duplicated(['id','created_esm']).any()
            and sub.interaction.isin([1, 2]).all(), 'Missing clock, duplicate or unknown route')
    lengths = Counter(sub.id)
    require(set(lengths) == keep and keep, 'Empty diary')
    return dict(people=len(static), total=len(prompts), eligible=len(keep),
                social=int((sub.interaction == 1).sum()), tasks=int((sub.interaction == 2).sum()),
                frequencies=[list(pair) for pair in sorted(Counter(lengths.values()).items())])


def validate_distribution(v):
    require([v[k] for k in ('people','total','eligible','social','tasks')] ==
            [2272,64810,1645,30586,19629], 'Unexpected source coverage')
    freq = v['frequencies']
    require(all(type(a) is int and type(b) is int and min(a,b)>0 for a,b in freq)
            and [a for a,b in freq] == sorted({a for a,b in freq})
            and sum(b for a,b in freq)==1645 and sum(a*b for a,b in freq)==50215,
            'Diary length counts')
    return np.repeat(*np.asarray(freq).T)


def prepare_layout():
    import pandas as pd
    from . import week17_bind as bind
    from . import week17_trait_spec as spec
    for key in w.BINDS:
        w.completed(key)
    pair = read(SOURCE)
    require(digest(pair) == SOURCE.stem and pair['keys'] == ['PERSON-1','CHECK17-PERSON-1']
            and len(pair['reviews']) == 2, 'Source review identity')
    files = [bind.one('openesm-0057', p).resolve() for p in ('*static.tsv','*ts.tsv')]
    def verify():
        hashes = {str(p):filehash(p) for p in files}
        require(all(rec['sources'].get(p)==h for rec in pair['reviews'] for p,h in hashes.items()),
                'Unreviewed source')
        return list(hashes.values())
    hashes = verify()
    opts = dict(sep='\t', dtype={'id':str})
    counts = prompt_counts(pd.read_csv(files[0], usecols=['id', *spec.ITEMCOL], **opts),
                           pd.read_csv(files[1], usecols=spec.OBS, **opts), spec.ITEMCOL)
    validate_distribution(counts)
    require(verify() == hashes, 'Input changed during count')
    freeze(LAYOUT, dict(counts, hashes=hashes, source=SOURCE.stem, operator=filehash(Path(__file__))))
    return counts['eligible'], counts['social']+counts['tasks']


def inputs(u):
    require(u in [*PARTS, UNIT], 'Unknown calibration')
    paths = [SPEC, SOURCE, LAYOUT, w.DESIGN/'PERSON_1.md', REPO/'tools/week17_shape.py',
             REPO/'tests/test_week17_shape.py', *[Path(m.__file__) for m in (cal,cal.b,cal.m,cal.tobit,cal.c)],
             Path(__file__).with_name('week17_trait_spec.py'), Path(__file__).with_name('week17_bind.py')]
    if u == UNIT:
        for part in PARTS:
            d = terminal(part)
            paths.extend(d/f for f in ('COMPLETE.json','COST.json','RESULT.json','CHECKS.json'))
    return paths


def synthetic_diary(r, lengths, label, dose):
    """Vary only the number of occasions assigned to each synthetic person."""
    n, rows = len(lengths), int(sum(lengths))
    truth, observed, halo = cal.traits(r, n, 3)
    g = np.repeat(np.arange(n), lengths)
    cues = r.normal(size=(rows,5))
    weights = cal.rotate(truth[:,:5])
    arrows = cal.rotate(truth[:,5:].reshape(n,2,5).mean(1))
    domain = truth.reshape(n,3,5).mean(1)
    baseline = .30*domain[g] if label=='domains' else 0.
    effect = (weights[g]+arrows[g]*cues)/np.sqrt(2.)
    y = baseline+.35*halo[g]+.4*cues+dose*effect+r.normal(size=(rows,5))
    out = y.sum(1)/np.sqrt(5)+.4*r.normal(size=n)[g]
    return observed[g], cues, np.maximum(0,out-np.quantile(out,.8)), g


def panel(key, lengths):
    label,dose,i = key
    r = cal.b.rng(UNIT,label,i)
    x,cues,y,g = cal.generate(r,706,706,2,label,dose)
    folds = np.r_[r.permutation(205)%10,r.permutation(501)%10]
    primary,transfer = cal.bfas(x,cues,y,(g>=205).astype(int),folds)
    order = r.permutation(lengths)
    x,cues,y,g = synthetic_diary(r,order,label,dose)
    require(np.array_equal(np.bincount(g),order) and np.count_nonzero(y)==10043, 'Support or floor')
    diary,tau = cal.diary_score(x,cues,y,g,(r.permutation(1645)%5)[g])
    require(np.isfinite(tau) and tau>0, 'Intercept')
    sample = r.integers(706,size=(2000,706))
    survey_draw = primary[sample].mean(1)
    transfer_draw = transfer[sample].mean(1)
    diary_draw = cal.b.resample(r,diary,np.arange(1645))
    return dict(transfer=float(transfer.mean()), diary=float(diary.mean()),
                joint=float((primary.mean()+diary.mean())/2),
                transfer_lower=float(np.quantile(transfer_draw,.025)),
                diary_lower=float(np.quantile(diary_draw,.025)),
                joint_lower=float(np.quantile((survey_draw+diary_draw)/2,.025)))


FIELDS = ('transfer','diary','joint')


def summarize(cells):
    require(len(cells)==1000 and len({(a['world'],a['index']) for a in cells})==1000, 'Panel coverage')
    rows = []
    for label,dose in cal.WORLDS:
        group = sorted((c for c in cells if c['world']==label), key=lambda x:x['index'])
        require([c['index'] for c in group]==list(range(200)) and all(c['dose']==dose for c in group),
                'Incomplete condition')
        values = [c['result'] for c in group]
        counts = {}
        means = {}
        for f in FIELDS:
            gains = np.array([v[f] for v in values])
            low = np.array([v[f+'_lower'] for v in values])
            require(np.isfinite(gains).all() and np.isfinite(low).all(), 'Nonfinite diagnostic')
            counts[f] = int(np.sum((gains>=.005)&(low>0)))
            require(counts[f]==sum(v[f]>=.005 and v[f+'_lower']>0 for v in values),
                    'Independent count mismatch')
            means[f] = float(gains.mean())
        rows.append(dict(world=label,dose=dose,panels=200,calls=counts,mean=means,
                         timing=group[0]['cpu'],forecast=group[0]['cpu']*200))
    gates = {}
    for f in FIELDS:
        a,b,c,d,e = [r['calls'][f] for r in rows]
        gates[f] = cal.b.gate([dict(dose=r['dose'],calls=r['calls'][f]) for r in rows],
                              pool=20,cap=[12,10],thresholds={3:165})
        require(gates[f]['passed']==(a<=12 and b<=10 and a+b<=20 and c<=d<=e and d>=165),
                'Decision mismatch')
    return rows,gates

def fixture(u):
    require(u in [UNIT,*PARTS], 'Scope')
    planned = [task for p in range(3) for task in schedule(p)]
    require(len(set(planned))==len(planned)==1000 and
            [len(schedule(p)) for p in range(3)]==[334,333,333], 'Shard collision')
    for name,dose in cal.WORLDS:
        a = synthetic_diary(np.random.default_rng(13),[3,3,3,2,2],name,dose)
        b = cal.generate(np.random.default_rng(13),5,13,3,name,dose)
        require(all(np.array_equal(x,y) for x,y in zip(a,b)), 'Generator drift')
    return dict(cal.fixture(u), shape=True, coverage=1000)


def terminal(unit):
    candidates = [d.parent for d in w.RAW.glob(unit+'*/COMPLETE.json')
                  if d.parent.name==unit or d.parent.name.removeprefix(unit+'-repair').isdigit()]
    require(unit in [*PARTS,UNIT] and len(candidates)==1, 'Missing or duplicate completion')
    d = candidates[0]
    done = read(d/'COMPLETE.json')
    res = read(d/'RESERVATION.json')
    item = res['review']
    review = w.STATE/'reviews'/item['review']
    require(done['verified'] and item['unit']==done['unit']==unit and item['attempt']==d.name
            and item['hash']==done['review']==filehash(review) and not (d/'FAILED.json').exists(),
            'Unverified completion')
    for name in ('result','checks','cost'):
        require(done[name+'_sha256']==filehash(d/(name.upper()+'.json')), 'Bad output hash')
    cost = read(d/'COST.json')
    require(cost['reservation_sha256']==filehash(d/'RESERVATION.json') and
            cost['usage_sha256']==filehash(d/'EXECUTE_JOB_USAGE.json') and
            cost['cpu_seconds']==read(d/'EXECUTE_JOB_USAGE.json')['cpu_seconds'], 'Charge')
    checks = read(d/'CHECKS.json')
    require(checks['replayed'] and checks['files']=={p.name:filehash(p) for p in d.glob('cell-*.json')},
            'Replay mismatch')
    return d


def read_cell(d, u, token, task):
    label,dose,i = task
    rec = read(d/f'cell-{label}-{i:03d}.json')
    require((rec['unit'],rec['token'],rec['world'],rec['dose'],rec['index'])==(u,token,label,dose,i)
            and rec['sha']==digest(rec['result']) and rec['cpu']>0, 'Checkpoint mismatch')
    return rec


def assemble(u,d,token,replay=False):
    spec = read(LAYOUT)
    require(spec['operator']==filehash(Path(__file__)) and spec['source']==SOURCE.stem,'Shape capsule')
    lengths = validate_distribution(spec)
    if u==UNIT:
        cells = []
        roots = []
        for j,part in enumerate(PARTS):
            src = terminal(part)
            proof = read(src/'COMPLETE.json')
            require(len(list(src.glob('cell-*.json')))==len(schedule(j)), 'Extra panels')
            cells.extend(read_cell(src,part,proof['review'],k) for k in schedule(j))
            roots.append(filehash(src/'COMPLETE.json'))
        rows,gates = summarize(cells)
        link = dict(unit=u,token=token,parts=roots,panels=digest(cells))
        if not replay:
            freeze(d/'cell-join.json',link)
        require(read(d/'cell-join.json')==link, 'Join changed')
        return dict(unit=u,sample=len(cells),rows=rows,checks=gates,limit=LIMIT,parts=roots)
    tasks = schedule(PARTS.index(u))
    times = []
    for key in tasks:
        label,dose,i = key
        if not replay:
            start = time.process_time()
            result = panel(key,lengths)
            freeze(d/f'cell-{label}-{i:03d}.json',
                   dict(unit=u, token=token, world=label, dose=dose, index=i,
                        result=result, sha=digest(result), cpu=time.process_time()-start))
        times.append(read_cell(d,u,token,key)['cpu'])
        if len(times)==17 and not replay:
            freeze(d/'PILOT.json',dict(at=now(),n=17,first=times[0],cpu=sum(times),
                                       projected=sum(times)*len(tasks)/17))
    require(len(list(d.glob('cell-*.json')))==len(tasks), 'Wrong part count')
    return dict(unit=u,sample=len(tasks),rows=[dict(panels=len(tasks),cpu=sum(times),timing=times[0])],
                limit='Execution partition only. Join all three before review.')
