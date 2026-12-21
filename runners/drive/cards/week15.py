"""Week 15. A fresh CPU registration with a fixed denominator for the main sheet."""
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
    os.environ[key]='1'
os.environ['CUDA_VISIBLE_DEVICES']=''
from pathlib import Path
import importlib, json
from runners.stage14.common import REPO, read, filehash, freeze
from . import week14 as prior
from .week14 import require, rng, digest, report, seed

STATE=REPO/'.agent-state/drive-20261221/week15'
RAW=REPO/'results/phase_2_4_stage_15/raw/drive-week15-20261221'
PUB=RAW.parents[1]/'WEEK15'
DESIGN=REPO/'docs/design/stage-15/week15'
SHEET=DESIGN/'SHEET_2026-12-21.md'
SHA='27e119842f64b0ac3383b3068bb50a738db5945954ea1fa2d229cd083bf971d0'
BIND='PARETO-bind CALLOUT-stack-bind CALLOUT-menu-bind ARROW-bind PREEMPT-bind COOL-bind CALLOUT-horizon-bind'.split()
UNITS={}
def unit(u,m,parents='',peak=3,cap=900,forecast=120):
    require(u not in UNITS,'Duplicate unit')
    UNITS[u]=(m,peak,cap,forecast,tuple(parents.split()))
unit('BIND','bind',peak=2)
for u in BIND:
    unit(u,'bind',peak=5 if u in (BIND[1],BIND[5]) else 3)
unit('PARETO-anchor','pareto','PARETO-bind')
unit('PARETO-ceiling','pareto','PARETO-anchor')
unit('PARETO-mediator-cal','mediate','PARETO-ceiling',4,30000,12000)
unit('PARETO-mediator','mediate','PARETO-mediator-cal')
unit('ARROW-place-cal','place','ARROW-bind',4,10000,4000)
unit('ARROW-place','place','ARROW-place-cal',4,4800,1200)
unit('CALLOUT-stack-cal','stack','CALLOUT-stack-bind',6,30000,12000)
unit('CALLOUT-stack','stack','CALLOUT-stack-cal',6)
unit('CALLOUT-stack-null','stack','CALLOUT-stack',6,12000,6000)
unit('PARETO-separate','split','PARETO-anchor')
unit('PARETO-separate-null','split','PARETO-separate',3,15000,4000)
unit('ARROW-lag-base','lag','ARROW-bind')
unit('ARROW-lag-cal','lag','ARROW-lag-base',4,24000,9000)
unit('PREEMPT-cal','preempt','PREEMPT-bind',4,24000,9000)
unit('ARROW-lag','lag','ARROW-lag-cal',4,5000,1400)
unit('PREEMPT-table','preempt','PREEMPT-bind')
unit('PREEMPT-diary','preempt','PREEMPT-table PREEMPT-cal')
unit('CALLOUT-revert','edits','CALLOUT-stack-bind',5)
unit('COOL-edits','edits','COOL-bind',5,3600,1000)
for name,parent in zip('mediator stack lag preempt separate place ceiling'.split(),
        'PARETO-mediator CALLOUT-stack ARROW-lag PREEMPT-diary PARETO-separate ARROW-place PARETO-ceiling'.split()):
    unit('CHECK15-'+name,'check_'+name,parent,6,9000,3000)
for n in 'advocate ask accept reject misdirect'.split():
    unit('PARETO-'+n,'offers','PARETO-anchor' if n=='reject' else 'PARETO-mediator',4,3600,900)
unit('CALLOUT-reject-talk','offers','PARETO-anchor')
unit('CALLOUT-menu','writing','CALLOUT-menu-bind',4,3600,800)
unit('CALLOUT-horizon','horizon','CALLOUT-horizon-bind',4,3600,800)
unit('ARROW-persist','diary','ARROW-bind')
unit('ARROW-lag-0056','diary','ARROW-bind')
unit('PREEMPT-0056','diary','PREEMPT-bind')
unit('COOL-reaccept','edits','COOL-bind',5)
unit('ARROW-tally','tally','ARROW-bind',5,40000,16000)
MAIN=tuple(UNITS)
for u in ('PARETO-mediator','CALLOUT-stack','ARROW-lag','PREEMPT-diary'):
    for half in 'AB':unit(u+'-half-'+half,'halves',u,6,5400,1000)
for name,parent in [('CALLOUT-menu-grid','CALLOUT-menu'),('CALLOUT-stack-k2','CALLOUT-stack'),
                    ('CALLOUT-stack-k8','CALLOUT-stack'),('PARETO-mediator-sum','PARETO-mediator'),
                    ('PARETO-mediator-proportional','PARETO-mediator'),('COOL-edits-half','COOL-edits'),
                    ('COOL-edits-double','COOL-edits'),('PREEMPT-tempo','CALLOUT-menu-bind'),('COOL-schola','BIND')]:
    unit(name,'reserve',parent,6,7200,3000)

def mod(u):
    return importlib.import_module('.week15_'+UNITS[u][0],__package__)

def completed(u):
    cand=[d for d in (RAW/u,RAW/(u+'-repair1')) if (d/'COMPLETE.json').exists()]
    require(len(cand)<=1,'Duplicate terminal')
    return cand[0] if cand else None

def result(u):
    d=completed(u)
    t=read(d/'COMPLETE.json')
    require(t['unit']==u and t['verified'] and t['result_sha256']==filehash(d/'RESULT.json')
            and t['cost_sha256']==filehash(d/'COST.json'),'Invalid terminal')
    return read(d/'RESULT.json')

def pins(u):
    from . import week11_income_gear as old
    from runners.stage14 import common
    m=mod(u)
    docs=[SHEET,DESIGN/'DESIGN.md',STATE/'T0.json',REPO/'tools/week15_block.py',Path(__file__),
          Path(prior.__file__),Path(m.__file__),old.RULING,Path(old.__file__),Path(old.kernel.__file__),
          Path(old.resources.__file__),Path(common.__file__)]
    for p in UNITS[u][-1]:
        result(p)
        docs.extend([completed(p)/'COMPLETE.json',completed(p)/'RESULT.json'])
    ps={str(p):filehash(p) for p in docs}
    require(ps[str(SHEET)]==SHA and ps[str(old.RULING)]==old.RULING_SHA256,'Changed authority')
    for path,expected in m.inputs(u).items():
        f=Path(path)
        actual=filehash(f)
        require(not expected or actual==expected,'Source mismatch '+f.name)
        ps[str(f.resolve())]=actual
    return ps

def fixture(u):
    require(u in UNITS,'Unlisted')
    return mod(u).fixture(u)
