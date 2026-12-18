"""Exploratory diagnostics on the completed synthetic grid. No threshold changes."""
from pathlib import Path
from runners.stage14.common import read, filehash
from . import week12 as w, week12_map as grid
from .week11_r44_common import ROOT, check, result, summary


def design(u):
    if w.name(u) != 'X23-extra-gates':
        raise ValueError(u)
    parents = [*grid.grid_units(), w.PREFIX+'X23-map']
    pins = {}
    for p in parents:
        term = ROOT/p/'COMPLETE.json'
        proof = read(term)
        if not proof['verified'] or proof['unit'] != p:
            raise ValueError(p)
        pins[term] = filehash(term)
        pins[term.with_name('execute_SUMMARY.json')] = proof['results']['execute_SUMMARY.json']
    return w.plan('Released X23 simulation pass counts and map', pins, parents, 120, 1,
                  [Path(grid.__file__),w.SHEET.with_name('FOLLOWUPS_2026-12-18.md')])


def failures(values, n):
    if len(values)!=7 or not all(0<=v<=n for v in values):
        raise ValueError('Invalid cell counts')
    bad = {name for name, value in zip(grid.WORLDS[:4],values[:4]) if 10*value>n}
    if 5*values[6]<4*n:
        bad.add('sensitivity')
    if not (values[4]<=values[5]<=values[6] and values[4]<values[6]):
        bad.add('rise')
    return bad


def fixture():
    assert failures([2,2,2,2,3,3,16],20)==set()
    assert failures([3,0,0,0,18,17,15],20)=={'fixed','rise','sensitivity'}
    assert failures([0,0,0,0,17,17,17],20)=={'rise'}
    assert failures([0,0,0,3,0,1,20],20)=={'patch'}
    return dict(inclusive=True, overlap=True, plateau=True, one_control=True)


def run(u,d,mode):
    tables = [result(p) for p in grid.grid_units()]
    rows = grid.calculate(tables)
    if rows != result(w.PREFIX+'X23-map')['rows']:
        raise ValueError('Original map mismatch')
    q = []
    for detector in grid.DETECTORS:
        layouts = {}
        for table in tables:
            for cell in table['cells']:
                key = tuple(cell['seed'][:3])
                layouts.setdefault(key,{})[cell['world']] = cell['passes'][detector]
        n, = {t['draws'] for t in tables}
        vectors = [[cell[k] for k in grid.WORLDS] for cell in layouts.values()]
        bad = [failures(v,n) for v in vectors]
        if len(bad)!=40:
            raise ValueError('Incomplete diagnostic grid')
        def emit(label,val,den=40,unit='layouts'):
            q.append(dict(label=detector+' / '+label,val=val,n=den,unit=unit))
        emit('Detected learning at 0.1',sum('sensitivity' not in b for b in bad))
        emit('Clean on all four controls',sum(not b.intersection(grid.WORLDS[:4]) for b in bad))
        emit('Pass before requiring rising recovery',sum(b<={'rise'} for b in bad))
        emit('Pass all requirements',sum(not b for b in bad))
        for condition in (*grid.WORLDS[:4],'sensitivity','rise'):
            emit('Fail '+condition,sum(condition in b for b in bad))
            emit('Additional passes if only '+condition+' omitted',sum(b=={condition} for b in bad))
        for j,world in enumerate(grid.WORLDS):
            emit('Mean pass fraction in '+world,sum(v[j] for v in vectors)/(40*n),40*n,'simulated diaries')
    summary(d,u,quantities=q,decision='description',
            seen='Exploratory. X23-map had no qualifying length. Each requirement is checked separately here.',
            sample='Each detector has 40 layouts across five durations, four sample sizes and two sampling rates. The same simulated diaries are scored by all three detectors.',
            source='The five verified Week 12 X23 count tables and the exact reconstructed map.',
            method='At learning rate 0.1 require 80% detection, at most 10% calls in each control, and rising recovery across rates. Count overlapping failures, then count layouts failing each requirement alone.',
            limit='These counts describe one simulated learning rule. Omitting a requirement illustrates a failure mode and does not qualify a design.')
