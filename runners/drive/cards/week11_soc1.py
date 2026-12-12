"""The registered replay and population-size grid for the Round 42 social world.

DESIGN CHECK (LESSONS 2–5). A ladder can appear with identical agents. Reproduce
the supplied seed and rules before comparing population sizes. The results
describe the invented world. No threshold defines a hierarchy in people.
"""
import os
from pathlib import Path
import subprocess
import sys

import numpy as np

from runners.stage14.common import atomic, filehash, read
from . import week11_bundle as bundle

REPLAY = 'SOC1-replay'
GRID = 'SOC1-grid'


def modules():
    pins = bundle.materialize()
    sys.path.insert(0, str(bundle.BASE))
    import pf_social
    import social_world
    for mod in (pf_social, social_world):
        if Path(mod.__file__).resolve() not in pins:
            raise ValueError('Unexpected social-world import')
    return pf_social, social_world


def design(unit):
    if unit not in (REPLAY, GRID, 'SOC1-rules'):
        raise ValueError(unit)
    files = bundle.materialize()
    inputs = [bundle.BASE/n for n in ('pf_social.py','social_world.py','pf_social.txt','pf_social.run2.txt')]
    if unit=='SOC1-rules':
        from . import week11_social_rules as rules
        return dict(inputs=[*inputs,Path(bundle.__file__),Path(rules.__file__)],
                    expected={p:files[p] for p in inputs}, operations=['execute'],
                    source='Round 42 invented social world, one rule varied at a time',
                    peak=1.5,cap=30000,requires=[REPLAY])
    return dict(inputs=[*inputs,Path(bundle.__file__)],expected={p:files[p] for p in inputs},
                operations=['execute','verify'] if unit==REPLAY else ['execute'],
                source='Constructed agents in the supplied Round 42 bundle',peak=.8 if unit==REPLAY else 1.5,
                cap=6000 if unit==REPLAY else 24000,requires=[])


def fixture():
    plan, world = modules()
    frame = dict(n_agents=12,n_rounds=48,n_rep=4,spread=.25,seed=42,k=9)
    a, b = (world.measures(world.simulate(**frame)) for _ in range(2))
    for key in world.MEASURE_KEYS:
        if not np.array_equal(a[key],b[key],equal_nan=True):
            raise ValueError('World failed seeded replay')
    if len(plan.cells())!=len(set(plan.cells())) or len(plan.FORMS)!=6:
        raise ValueError('Unregistered grid')
    from . import week11_social_rules as rules
    return dict(reproducible_measures=len(world.MEASURE_KEYS),forms=len(plan.FORMS),
                invented_agents_only=True,rule_switches=rules.fixture(world))


def grid_cells(plan, world):
    for n in (12,96):
        for spread in plan.SPREADS:
            for form in plan.FORMS:
                if form=='NONE':
                    continue
                for unequal in (0,1):
                    yield ('MAIN',n,spread,form,unequal,world.STATUS_STEP,world.FEAR_STEP),30
    for form in plan.FORMS:
        for unequal in (0,1):
            yield ('ZERO',24,0.,form,unequal,world.STATUS_STEP,world.FEAR_STEP),100


def run(unit,directory,mode):
    plan, world = modules()
    if unit=='SOC1-rules' and mode=='execute':
        from . import week11_social_rules as rules
        return rules.run(directory,plan)
    if unit==REPLAY and mode in ('execute','verify'):
        target = directory/(mode+'_social.txt')
        env = dict(os.environ,PF_OUT=str(target.resolve()),PYTHONDONTWRITEBYTECODE='1')
        subprocess.run([sys.executable,'-B',str(bundle.BASE/'pf_social.py')],env=env,
                       cwd=directory,check=True)
        raw = target.read_bytes()
        original = (bundle.BASE/'pf_social.txt').read_bytes()
        repeat = (bundle.BASE/'pf_social.run2.txt').read_bytes()
        if original!=repeat:
            raise ValueError('The two supplied reference tables differ')
        atomic(directory/(mode+'_SUMMARY.json'),dict(unit=unit,table_sha256=filehash(target),
               supplied_sha256=filehash(bundle.BASE/'pf_social.txt'),matches_bytes=raw==original,
               matches_lines=raw.splitlines()==original.splitlines(),
               data_rows=sum(1 for line in raw.splitlines() if line.startswith((b'MAIN\t',b'BASE\t',b'CONST\t')))))
    elif unit==GRID and mode=='execute':
        rows = []
        for i,(case,reps) in enumerate(grid_cells(plan,world)):
            p = directory/f'grid-{i:03d}.json'
            if p.is_file():
                row = read(p)
                if row['case']!=list(case) or row['worlds']!=reps:
                    raise ValueError('Grid checkpoint differs')
            else:
                plan.N_REP = reps
                row = dict(case=case,worlds=reps,table=plan.run_cell((i,case)))
                atomic(p,row)
            rows.append(row)
        atomic(directory/'execute_SUMMARY.json',dict(unit=unit,seed=42,rounds=plan.T,
               measures=list(world.MEASURE_KEYS),cases=rows,limit='The six rules are invented. Their constants have no human fit.'))
    else:
        raise ValueError((unit,mode))


def check(unit,directory):
    if unit=='SOC1-rules':
        from . import week11_social_rules as rules
        return rules.check(directory,modules()[0])
    if unit==REPLAY:
        paths = [directory/(m+s) for m in ('execute','verify') for s in ('_social.txt','_SUMMARY.json')]
        if paths[0].read_bytes()!=paths[2].read_bytes():
            raise ValueError('The two native tables differ')
        counts = read(paths[1])['data_rows']
        if counts!=len(modules()[0].cells()):
            raise ValueError('Incomplete social-world table')
    elif unit==GRID:
        paths = [directory/'execute_SUMMARY.json']
        if len(read(paths[0])['cases'])!=92:
            raise ValueError('Incomplete registered social grid')
    else:
        raise ValueError(unit)
    return {p.name:filehash(p) for p in paths}
