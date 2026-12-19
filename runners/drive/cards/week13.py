"""Week 13 fixed unit registry. No legacy queue alias and no remote device."""
import argparse
import hashlib
import importlib
import json
import os
from pathlib import Path

for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[key] = '2'
os.environ['CUDA_VISIBLE_DEVICES'] = ''
from runners.stage14.common import REPO, read, filehash, freeze

STATE = REPO/'.agent-state/drive-20261218/week13'
DESIGN = REPO/'docs/design/stage-15/week13'
RAW = REPO/'results/phase_2_4_stage_15/raw/drive-week13-20261218'
PUB = RAW.parents[1]/'WEEK13'
SHEET = DESIGN/'SHEET_2026-12-18.md'
SHEET_HASH = '9fe81f7307b110fe8ad3ea08d64bbf0e36cc12bd006f580a87f0518f697aff5e'
# module, peak GiB, CPU ceiling, whole-shard forecast seconds, dependencies
UNITS = {
    'CW-contract': ('heads', 1, 300, 5, ()),
    'GAME-clock': ('heads', 4, 900, 35, ()),
    'LOOK-bind': ('heads', 1, 600, 15, ()),
    'LOOK-replay': ('heads', 1, 600, 15, ('LOOK-bind',)),
    'GAP-grid': ('heads', 1, 600, 12, ()),
    'SOURCE': ('heads', 1, 600, 12, ()),
    'LEARN-anchor': ('anchor', 4, 4800, 180, ()),
    'RELEASE-identify': ('release', 1, 600, 15, ()),
    'LOOK-made': ('heads', 1, 600, 12, ()),
    'LOOK-start': ('look', 3, 7200, 300, ('LOOK-replay','LOOK-made')),
    'GAME-fit': ('game', 7, 18000, 1600, ('GAME-clock',)),
    'LEARN-event': ('learn', 3, 7200, 450, ('LEARN-anchor',)),
    'RELEASE-stop': ('release', 2, 4800, 90, ('RELEASE-identify',)),
    'CW-probe': ('writer', 6, 4800, 120, ('CW-contract',)),
    'LOOK-worth': ('look', 3, 7200, 450, ('LOOK-replay','LOOK-made')),
    'LOOK-next': ('look', 5, 12000, 900, ('LOOK-replay','LOOK-made')),
    'LOOK-stop': ('look', 5, 7200, 400, ('LOOK-replay','LOOK-made')),
    'GAME-joint': ('game', 7, 24000, 1800, ('GAME-clock',)),
    'GAME-event': ('game', 6, 7200, 350, ('GAME-clock',)),
    'LEARN-map': ('learn', 4, 56000, 3800, ('LEARN-event',)),
    'RELEASE-transfer': ('release', 3, 7200, 480, ('RELEASE-identify',)),
    'RELEASE-power': ('release', 2, 7200, 300, ('RELEASE-identify',)),
    'CHECK': ('audit', 6, 28000, 1800, ()),
}
INITIAL=tuple(UNITS)
# Ranked additional checks have separate receipts. The original denominator stays fixed.
UNITS.update({
    'CHECK-game': ('independent', 7, 16000, 150, ('GAME-fit','GAME-joint')),
    'CHECK-look': ('replay', 5, 12000, 300, ('LOOK-start','LOOK-next','LOOK-stop')),
    'LEARN-width': ('widths', 3, 24000, 480, ('LEARN-map',)),
    'LOOK-horizons': ('horizons', 5, 40000, 1300, ('LOOK-next','LOOK-worth')),
    'GAME-paths': ('paths', 7, 24000, 650, ('GAME-event',)),
    'LEARN-lengths': ('widths', 4, 32000, 700, ('LEARN-width',)),
    'RELEASE-conflict': ('conflict', 3, 24000, 720, ('RELEASE-transfer','RELEASE-power')),
    'LOOK-equivalence': ('resolution', 3, 1800, 60, ('LOOK-start','LOOK-next','CHECK-look')),
    'LOOK-resolution': ('resolution', 5, 72000, 22000, ('LOOK-equivalence',)),
    'LOOK-bracket': ('bracket', 5, 18000, 2600, ('LOOK-resolution',)),
    'SOURCE-stress': ('stress', 1, 300, 5, ('SOURCE',)),
    'LEARN-shifts': ('stress', 1, 600, 10, ('LEARN-lengths','LEARN-event')),
    'LOOK-transfer': ('transfer', 7, 12000, 1500, ('LOOK-horizons','CHECK-look')),
    'CHECK-transfer': ('transfer_check', 4, 1800, 120, ('LOOK-transfer',)),
    'LEARN-tail': ('tail', 1, 600, 15, ('LEARN-shifts','LEARN-lengths')),
    'LEARN-clock': ('tail', 1, 600, 30, ('LEARN-shifts',)),
    'LEARN-pair': ('pair', 1, 600, 15, ('LEARN-tail','LEARN-clock')),
})
def mod(u):
    return importlib.import_module('.week13_'+UNITS[u][0],__package__)

def seed(*keys):
    return int.from_bytes(hashlib.sha256(json.dumps([0,*keys],sort_keys=True).encode()).digest()[:8],'big')

def rng(*keys):
    import numpy as np
    return np.random.default_rng(seed(*keys))

def require(ok, why):
    if not ok:
        raise ValueError(why)

def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,allow_nan=False).encode()).hexdigest()

def completed(u):
    cand=[d for d in (RAW/u,RAW/(u+'-repair1')) if (d/'COMPLETE.json').exists()]
    require(len(cand)<=1,'Duplicate terminal')
    return cand[0] if cand else None

def result(u):
    d=completed(u)
    terminal = read(d/'COMPLETE.json')
    path = d/'RESULT.json'
    require(terminal['unit']==u and filehash(path)==terminal['result_sha256'],'Invalid upstream result')
    return read(path)

def report(question, sample, method, rows, limit, *, reading='Description', **extras):
    require(rows and all(len(row)==3 and isinstance(row[0],str) for row in rows),'Unusable results')
    return dict(question=question,sample=sample,method=method,rows=rows,limit=limit,reading=reading,**extras)

def pins(u):
    from . import week11_income_gear as old
    from runners.stage14 import common
    m = mod(u)
    docs = [SHEET, DESIGN/'DESIGN.md', REPO/'tools/week13_block.py', Path(__file__),
            Path(m.__file__), old.RULING, Path(old.__file__), Path(old.kernel.__file__),
            Path(old.resources.__file__), Path(common.__file__)]
    if u not in INITIAL:docs.append(DESIGN/'CHECKS.md')
    if u in ('LOOK-equivalence','LOOK-resolution'):docs.append(DESIGN/'RESOLUTION.md')
    for parent in UNITS[u][-1]:
        result(parent)
        docs.extend([completed(parent)/'COMPLETE.json',completed(parent)/'RESULT.json'])
    ps={str(p):filehash(p) for p in docs}
    require(ps[str(SHEET)]==SHEET_HASH and ps[str(old.RULING)]==old.RULING_SHA256,'Authority mismatch')
    for p,h in m.inputs(u).items():
        f=Path(p)
        actual=filehash(f)
        require(not h or actual==h,'Registered pin mismatch '+f.name)
        ps[str(f.resolve())]=actual
    return ps

def fixture(u):
    require(u in UNITS,'Unknown unit')
    return mod(u).fixture(u)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--fixture',required=True,choices=['all',*UNITS])
    a=parser.parse_args()
    for u in UNITS if a.fixture=='all' else [a.fixture]:
        print(u,json.dumps(fixture(u),sort_keys=True))

if __name__=='__main__':
    main()
