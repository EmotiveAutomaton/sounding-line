"""R1. Continue the passing controls under their original data-generating laws.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, repeating a seed can bias
the estimated false-pass frequency in either direction and understate uncertainty.
Under the alternative, combining doses can conceal weak recovery. Retain the original
200 calls and append exactly 800 disjoint panel indices within each world.
Verdict bands per arm, exhaustive: refuse any change of controls, seed schedule or
parentage. Hold an incomplete world. Record complete worlds as sensitivity only.
"""
from pathlib import Path
from importlib import import_module
from runners.stage14.common import REPO,read,freeze,atomic,filehash,now
from .week15 import digest,require
from . import week17 as w,week17_bank as bank,week17_gate as gate,week17_r1_addendum as addition

DOC=w.DESIGN/'R1_CONTINUATION.md'
PARENTS=[w.HOLM,*w.COMPANIONS]
MEMORY,FORECAST=6,10000
BANKS=('DERIVE-1','DERIVE-2','SOCIAL-1','SOCIAL-2','SOCIAL-3','SOCIAL-4','PERSON-3','PERSON-4','NONFUNG-1')
OPS={k:import_module('.week17_cal_'+k.lower().replace('-','_'),__package__) for k in BANKS}
GRID={f'W17-R1-repeat-{k}-{label}':(k,label,dose) for k,op in OPS.items() for label,dose in op.WORLDS}
UNITS=list(GRID)


def origin(k):
    return 'W17-'+k+'-cal'


def history(d,unit,label,dose,checks):
    rows=[]
    for first in [0,1,*range(10,200,10)]:
        p=d/f'cell-{label}-{first:03d}.json'
        require(checks[p.name]==filehash(p),'Original checkpoint drift')
        x=read(p)
        require((x['unit'],x['label'],x['dose'],x['start'])==(unit,label,dose,len(rows))
                and x['simulation_sha256']==digest(x['tests']),'Mismatched selection chunk')
        rows.extend(x['tests'])
    require(len(rows)==200 and all(type(x['call']) is bool for x in rows),'Original decisions')
    return rows


def prefix(k,label,dose):
    d,done,checks=gate.authenticated(k+'-cal')
    report=read(d/'RESULT.json')
    require(report['decision']['passed'],'Ineligible control')
    rows=history(d,origin(k),label,dose,checks['files'])
    current=[r for r in report['rows'] if r['world']==label]
    require(len(current)==1 and current[0]['calls']==sum(x['call'] for x in rows)
            and current[0]['dose']==dose and current[0]['panels']==200,'Changed call count')
    return rows


def plan():
    """Source and identity audit, with zero fresh data generation."""
    accepted={k for k in w.STUDIES if read(w.completed(k+'-cal')/'RESULT.json')['decision']['passed']}
    require(accepted==set(BANKS) and len(GRID)==sum(len(op.WORLDS) for op in OPS.values()),'Passing list drift')
    result={}
    for k,m in OPS.items():
        d=gate.authenticated(k+'-cal')[0]
        require([(r['world'],r['dose']) for r in read(d/'RESULT.json')['rows']]==m.WORLDS,'World change')
        for label,dose in m.WORLDS:
            result[k+'-'+label]=digest(prefix(k,label,dose))
    return result


def ready():
    # Admission always rechecks current intake and the registered reserve dependencies.
    addition.inputs(addition.UNIT)
    for code in PARENTS:
        gate.authenticated(code)
    require(set(BANKS)=={k for k in w.STUDIES if
        read(w.completed(k+'-cal')/'RESULT.json')['decision']['passed']},'Controls changed')


def inputs(u):
    k,label,dose=GRID[u]
    d=w.completed(k+'-cal')
    return [DOC,REPO/'tools/week17_observed_slots.py',REPO/'tests/test_week17_reserve_bank.py',
            Path(bank.__file__),Path(gate.__file__),Path(OPS[k].__file__),
            *addition.inputs(addition.UNIT),*OPS[k].inputs(origin(k)),
            *(d/f for f in ('RESULT.json','COST.json','CHECKS.json','COMPLETE.json')),
            *(d/f'cell-{label}-{j:03d}.json' for j in (0,1,*range(10,200,10)))]


def segment(d,token,u,start,evaluate,replay):
    k,label,dose=GRID[u]
    require(200<=start<1000 and start%10==0,'Extension boundary')
    p=d/f'cell-extra-{start:03d}.json'
    if not replay:
        rows=[evaluate(label,dose,i,bank.rng(origin(k),label,i)) for i in range(start,start+10)]
        freeze(p,dict(unit=u,review=token,start=start,rows=rows,sha=digest(rows)))
    blob=read(p)
    require(blob['unit']==u and blob['review']==token and blob['start']==start and
            len(blob['rows'])==10 and digest(blob['rows'])==blob['sha'] and
            all(type(r['call']) is bool for r in blob['rows']),'Extension changed')
    return blob['rows']


def fixture(u):
    k,label,dose=GRID[u]
    stream=[bank.rng(origin(k),label,i).bytes(16) for i in range(1000)]
    require(len(set(stream))==1000 and bank.rng(origin(k),label,200).bytes(16)==stream[200],
            'Reused panel')
    return dict(first=200,last=999,retained=200,label=label,dose=dose)


def assemble(u,d,token,replay=False):
    k,label,dose=GRID[u]
    if not replay:
        ready()
    rows=prefix(k,label,dose)
    op=OPS[k]
    evaluate=op.panel
    if k=='DERIVE-1' and not replay:
        layout=op.layout()
        evaluate=lambda *a:op.panel(layout,*a)
    if k=='DERIVE-2' and not replay:
        op.bind()
    inherited=digest(rows)
    for j in range(200,1000,10):
        if not replay:
            atomic(d/'WORK.json',dict(at=now(),completed=j-200,total=800))
        rows.extend(segment(d,token,u,j,evaluate,replay))
    require(len(rows)==1000 and all(set(r)==set(rows[0]) for r in rows),'Diagnostics changed')
    stats={k:bank.stats([r[k] for r in rows]) for k in sorted(set(rows[0])-{'call'})}
    return dict(unit=u,sample=1000,rows=[dict(world=label,dose=dose,calls=sum(v['call'] for v in rows),
                diagnostics=stats,retained=inherited,added=800)],limit='Exact-law extension only. '
                'Bootstrap and measurement-reliability variants are separate. No change to earlier tests.')
