"""Week 14 fixed unit registry. No legacy queue alias and no remote device."""
import argparse
import hashlib
import importlib
import json
import os
from pathlib import Path

for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[key] = '1'
os.environ['CUDA_VISIBLE_DEVICES'] = ''
from runners.stage14.common import REPO, read, filehash, freeze

STATE = REPO/'.agent-state/drive-20261219/week14'
DESIGN = REPO/'docs/design/stage-15/week14'
RAW = REPO/'results/phase_2_4_stage_15/raw/drive-week14-20261219'
PUB = RAW.parents[1]/'WEEK14'
SHEET = DESIGN/'SHEET_2026-12-19.md'
SHEET_HASH = 'c8279460756a18bccb51cedb12f820f0dbb79323cdb60baa4be243584101d91d'

# Whole reviewed shards. Separate entry points for depth and controls.
UNITS={
 'BIND':('bind',1,300,8,()), 'CLOCK':('bind',1,300,8,()),
 'OVERLAY-game':('game',6,9000,320,()),
 'PARAGON-discover':('diary',3,3600,110,()),
 'PARAGON-acts':('diary',3,3600,110,()),
 'REPAIR-paired0057':('diary',3,3600,110,()),
 'LOOK-postlead':('look',4,7200,300,()),
 'BST2009':('bst',1,300,15,()),
 'PARAGON-transfer':('diary',3,3600,110,()),
 'OVERLAY-stationary':('stationary',4,42000,32000,('OVERLAY-game',)),
 'CHECK14-game':('audit',5,2400,130,('OVERLAY-game',)),
}
INITIAL=tuple(UNITS)
for name in ('exchange','common'):
    UNITS['OVERLAY-'+name]=('stationary',4,42000,32000,('OVERLAY-game',))
for name,mod in [('PARAGON-stability','stability'),('LOOK-switch','switch'),('SPOTLIGHT-coauthor','writing'),('REPAIR-role','role'),('DYAD-casino','casino')]:
    UNITS[name]=(mod,3,24000,1800,())
def mod(u):
    return importlib.import_module('.week14_'+UNITS[u][0],__package__)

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
    docs = [SHEET, DESIGN/'DESIGN.md', REPO/'tools/week14_block.py', Path(__file__),
            Path(m.__file__), old.RULING, Path(old.__file__), Path(old.kernel.__file__),
            Path(old.resources.__file__), Path(common.__file__)]
    docs.extend([DESIGN/'FIELDS.md',Path(__file__).with_name('week14_common.py')])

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
        if Path(__file__).with_name('week14_'+UNITS[u][0]+'.py').exists(): print(u,json.dumps(fixture(u),sort_keys=True))
        else: print(u,'unbuilt')

if __name__=='__main__':
    main()
