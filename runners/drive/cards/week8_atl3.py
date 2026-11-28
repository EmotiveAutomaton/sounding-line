"""Run the unvisited all-source atlas cells in their original order.

DESIGN CHECK (2026-11-28). Lessons read: LESSONS §§2–5. Under the null a
split may change sign. Under the alternative the same interval sign recurs.
The failure direction is counting an old checkpoint twice or treating a
pooled half as a source estimate. Verdict bands, exhaustive: agreement in
at least eight splits or fewer. Across-cell correlations are descriptive.
"""
from collections import defaultdict
from pathlib import Path

import numpy as np

from . import week8_atl2 as atlas
from . import week8_atlas_halves as model
from runners.stage14.common import atomic, filehash, freeze, read
from tools.week8_atlas_coverage import AUDIT, checkpoint_receipt

UNIT = 'ATL3-remaining-all-source-cells'
OLD = atlas.gear.ROOT / atlas.UNIT


def roster():
    order, private, items = atlas.frozen_roster()
    sequence = []
    for i, key in enumerate(order):
        if i < len(private):
            sequence.append(private[i])
        sequence.append(key)
    audit = read(OLD / AUDIT)
    verified = checkpoint_receipt(OLD, sequence)
    if (verified['checksums'] != audit['checksums'] or verified['reached'] != audit['reached']
            or audit['terminal_sha256'] != filehash(OLD / 'FAILED.json')):
        raise ValueError('ATL2 checkpoints differ from their filed coverage')
    old = sequence[:len(audit['checksums'])]
    pending = [key for key in sequence[len(old):] if key[2] == 'all']
    if len(pending) != 554 or len(set(pending) | {k for k in old if k[2]=='all'}) != 970:
        raise ValueError('Remaining atlas cells differ from the registered 554')
    return old, pending, items


def design(unit):
    if unit != UNIT:
        raise ValueError('Unknown atlas continuation')
    _, pending, _ = roster()
    base = atlas.design(atlas.UNIT)
    from tools import week8_atlas_coverage
    return dict(**{**base, 'inputs':[*base['inputs'], atlas.gear.ADDENDUM, Path(atlas.__file__),
                                    Path(week8_atlas_coverage.__file__), OLD/AUDIT, OLD/'FAILED.json'],
                   'cap':60000, 'source':f'{len(pending)} unvisited all-source atlas cells'})


def estimates(diaries, items, split, side, batch):
    groups = defaultdict(list)
    for member, event, feeling, reason in items:
        if reason in atlas.STATIC_VOID:
            continue
        person, events, feelings = diaries.load(member)
        if event not in events or feeling not in feelings:
            continue
        owners = diaries.halves(member,split)[side]
        values = model.fit_half(person,events[event],feelings[feeling],owners,
                                model.seed(member,split,side,'bootstrap'),batch=batch)
        if values is not None and np.isfinite(values).all():
            groups[member].append(values)
    return model.pooled(groups.values()), {k:float(np.median([v[0] for v in vs])) for k,vs in groups.items()}


def measure(diaries, items, batch):
    pairs = []
    source = defaultdict(lambda: [None]*10)
    for split in range(10):
        (a,sa),(b,sb) = [estimates(diaries,items,split,h,batch) for h in (0,1)]
        pairs.append([a,b])
        for member in sa.keys() & sb.keys():
            source[member][split] = [sa[member],sb[member]]
    directions = [model.direction(a) if model.direction(a)==model.direction(b) else 0 for a,b in pairs]
    return dict(splits=10, defined_both=sum(a is not None and b is not None for a,b in pairs),
                same_clear=sum(bool(x) for x in directions), both_positive=directions.count(1),
                both_negative=directions.count(-1), paired_intervals=pairs, source_halves=dict(source))


def reliability(cells):
    pairs = defaultdict(lambda: [[] for _ in range(10)])
    for cell in cells:
        for member, readings in cell.items():
            for i, pair in enumerate(readings):
                if pair is not None:
                    pairs[member][i].append(pair)
    report = {}
    for member, splits in pairs.items():
        corrs = []
        for values in splits:
            arr = np.asarray(values)
            if len(arr)<2 or np.any(np.ptp(arr,axis=0)==0):
                corrs.append(None)
            else:
                corrs.append(float(np.corrcoef(arr.T)[0,1]))
        average = float(np.mean(corrs)) if all(r is not None for r in corrs) else None
        report[member] = dict(cells_per_split=[len(v) for v in splits], correlations=corrs,
                              mean=average, spearman_brown=2*average/(1+average)
                              if average is not None and 1+average>1e-10 else None)
    return report


def old_halves(old, items):
    resolvable = []
    unavailable = 0
    for i,key in enumerate(old):
        if key[2]!='all':
            continue
        sources = {m for m,_,_,r in items[key] if r not in atlas.STATIC_VOID}
        if len(sources)!=1:
            unavailable += 1
            continue
        cell = read(OLD/'verified_cells'/f'{i:04}.json')
        halves = [None if a is None or b is None else [a[0],b[0]] for a,b in cell['paired_intervals']]
        resolvable.append({next(iter(sources)):halves})
    return dict(by_source=reliability(resolvable), prior_cells_without_single_source=unavailable)


def fixture():
    cells = [{'invented':[[i,2*i] for _ in range(10)]} for i in range(5)]
    assert np.isclose(reliability(cells)['invented']['spearman_brown'],1)
    cells[0]['invented'][0] = None
    assert reliability(cells)['invented']['cells_per_split']==[4]+[5]*9
    assert reliability(cells[:1])['invented']['spearman_brown'] is None
    proof = atlas.fixture()
    assert len(roster()[1])==554
    return dict(original_operator=proof, remaining=554, calibration='positive, missing and undefined splits')


def run(unit, directory, mode):
    if (unit,mode)!=(UNIT,'execute'):
        raise ValueError('Unregistered atlas operation')
    old,pending,items=roster()
    original = old_halves(old,items)
    freeze(directory/'PRIOR_SOURCE_HALVES.json',original)
    dest = directory/'verified_cells'
    dest.mkdir(exist_ok=False)
    first, second = atlas.OriginalDiaries(), atlas.OriginalDiaries()
    for i,key in enumerate(pending):
        a=measure(first,items[key],16)
        b=measure(second,items[key],11)
        if a!=b:
            raise ValueError('Independent source or split replay differs')
        freeze(dest/f'{i:04}.json',dict(event=key[0],feeling=key[1],scope=key[2],**a))
        atomic(directory/'ATLAS_PROGRESS.json',dict(verified=i+1,planned=len(pending)))
    audit=checkpoint_receipt(directory,pending)
    freeze(directory/'ATLAS_COMPLETE.json',audit)
    freeze(directory/'SOURCE_HALVES.json',reliability(read(dest/p)['source_halves'] for p in audit['checksums']))


def check(unit,directory):
    _,pending,_=roster()
    audit=checkpoint_receipt(directory,pending)
    if len(audit['checksums'])!=554 or audit!=read(directory/'ATLAS_COMPLETE.json'):
        raise ValueError('Final atlas coverage does not bind')
    dest=directory/'verified_cells'
    computed=reliability(read(dest/p)['source_halves'] for p in audit['checksums'])
    if computed!=read(directory/'SOURCE_HALVES.json'):
        raise ValueError('Source reliability differs')
    return {name:filehash(directory/name) for name in ('ATLAS_COMPLETE.json','SOURCE_HALVES.json','PRIOR_SOURCE_HALVES.json')}
