"""Reconstruct the registered revision roster and separate the reader's file from its key."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import secrets

import numpy as np
from runners.stage14.common import freeze, read, filehash
from . import week11_topup_gear as gear

DATA = gear.REPO/'results/arg_baselines/events.json'
PREVIOUS = gear.REPO/'results/arg_recovery'
ARMS = ('recovery', 'blind')
PINS = {DATA: '7b07e0c2c88bb0499c94fed1d3ddf812a87816b6f37055aded0994fd781f5996'}
for arm, partial, summary in [
    ('recovery','a07bb3f45b198d93d06e4b76cdd4f8893b3950c1f7c20ed58b65a703d2e4990f','ad253bdd47e0304bbf88ccc76d57565965e2d88191a8c73e09f9c4dec5a321a8'),
    ('blind','6bdf32fa22388c72389ee19f3d6310de5eaca6e5eb3becfef2bf6b8ad6630b62','ec09962c309e5b62194c33a8cc795ceb65f2e002ab3632580d45fb667f7594cd')]:
    PINS[PREVIOUS/f'fine_k4ub_{arm}_partial.jsonl'] = partial
    PINS[PREVIOUS/f'fine_k4ub_{arm}.json'] = summary


def design(unit):
    if unit != 'T92-export':
        raise ValueError(unit)
    return dict(inputs=[*PINS, gear.REPO/'runners/run_arg_recovery.py'], expected=PINS,
                source='Held ArgRewrite balanced eight-purpose recovery, workstation handoff',
                cap=450, peak=.15, operations=['execute'])


def balanced(events):
    counts = Counter(e['fine'] for e in events)
    labels = sorted(label for label, n in counts.items() if n >= 30)
    pool = [e for e in events if e['fine'] in labels]
    rng = np.random.default_rng(23)
    rng.permutation([e['fine'] for e in pool])  # original draw before truth balancing
    n = min(counts[label] for label in labels)
    result = []
    for label in labels:
        group = [e for e in pool if e['fine'] == label]
        result.extend(group[i] for i in rng.permutation(len(group))[:n])
    return result


def blind(records, salt):
    rows, key = [], []
    for index, event in enumerate(records):
        eid = sha256(salt + index.to_bytes(8,'big')).hexdigest()
        rows.append(dict(id=eid, old=event['old'], new=event['new']))
        key.append(dict(id=eid, source_index=index, author=event['author'], purpose=event['fine']))
    return sorted(rows, key=lambda r:r['id']), key


def fixture():
    toy = [dict(fine=label, author=i%7, old='alpha', new='beta') for label, n in [('x',30),('y',34),('z',2)]
           for i in range(n)]
    rows = balanced(toy)
    assert Counter(e['fine'] for e in rows) == {'x':30,'y':30}
    public, key = blind(rows, b'invented')
    assert len({r['id'] for r in public}) == len(key) == 60
    assert all(set(r) == {'id','old','new'} for r in public)
    assert [r['id'] for r in public] != [r['id'] for r in key]
    return dict(sample_and_blinding=True, independent_order=True)


def run(unit, directory, mode):
    design(unit)
    rows = balanced(read(DATA)['events'])
    if len(rows) != 616 or len({e['author'] for e in rows}) != 86:
        raise ValueError('Historical roster did not reconstruct')
    for arm in ARMS:
        path = PREVIOUS/f'fine_k4ub_{arm}_partial.jsonl'
        old = sorted((json.loads(l) for l in path.read_text('utf8').splitlines()), key=lambda r:r['i'])
        if len(old) != len(rows) or any(o['i']!=i or o['truth']!=e['fine'] or o['author']!=e['author']
                                        for i,(o,e) in enumerate(zip(old,rows))):
            raise ValueError('Historical author/purpose roster differs in '+arm)
        acc = sum(o['truth']==o['pick'] for o in old)/len(old)
        if acc != read(PREVIOUS/f'fine_k4ub_{arm}.json')['accuracy']:
            raise ValueError('Historical control differs')
    public, key = blind(rows, secrets.token_bytes(32))
    for name, data in [('reader.jsonl',public),('local-key.jsonl',key)]:
        with (directory/name).open('x',encoding='utf8', newline='\n') as f:
            for row in data:
                f.write(json.dumps(row,ensure_ascii=False,allow_nan=False)+'\n')
    freeze(directory/'execute_SUMMARY.json', dict(unit=unit,events=616,authors=86,
           columns=['id','old','new'],reader_sha256=filehash(directory/'reader.jsonl'),
           local_key_sha256=filehash(directory/'local-key.jsonl'), historical_rosters_checked=list(ARMS)))


def check(unit, directory):
    info = read(directory/'execute_SUMMARY.json')
    rows = [json.loads(l) for l in (directory/'reader.jsonl').read_text('utf8').splitlines()]
    key = [json.loads(l) for l in (directory/'local-key.jsonl').read_text('utf8').splitlines()]
    if (any(set(r)!= {'id','old','new'} or not all(isinstance(v,str) for v in r.values()) for r in rows)
        or len(rows)!=616 or len({r['id'] for r in rows})!=616
        or {r['id'] for r in key} != {r['id'] for r in rows}
        or len({r['author'] for r in key})!=86 or info['reader_sha256']!=filehash(directory/'reader.jsonl')
        or info['local_key_sha256']!=filehash(directory/'local-key.jsonl')):
        raise ValueError('Blind handoff failed integrity check')
    return {name:filehash(directory/name) for name in ('execute_SUMMARY.json','reader.jsonl','local-key.jsonl')}
