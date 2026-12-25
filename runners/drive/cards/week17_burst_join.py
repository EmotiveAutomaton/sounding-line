"""Stage-four burst assembly with checked admission and private output only.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: excluding a failed source or including a
duplicate can shift either sign. Preserve the full arm and endpoint inventory.
Verdict bands per arm, exhaustive: hold any malformed or uncontrolled job,
carry all suppressed terms forward and retain valid local descriptions only.
"""
from pathlib import Path
import math
from runners.stage14.common import REPO,read,filehash,freeze
from .week15 import require,digest
from . import week17 as w,week17_gate as gate,week17_joint_records as auth
from . import week17_conversation as dialogue,week17_support_pairs as pairs

UNITS=['W17-SOCIAL-4']
PARENTS=[w.HOLM,'SOCIAL-bind','SOCIAL-4-cal']
MEMORY,FORECAST=2,60
PARTS=[(op,u,cell,n) for op,cell,total in ((dialogue,'conversation',[5,2]),(pairs,'pairs',[6,13,10]))
       for u,n in zip(op.UNITS,total,strict=True)]


def ready():
    gate.authenticated(w.HOLM)
    require(gate.audit('SOCIAL-4')['passed'],'Failed calibration')
    require(len({u for op,u,cell,n in PARTS})==5,'Incomplete arms')


def inputs(u):
    require(u in UNITS,'Scope')
    out=[Path(m.__file__) for m in (dialogue,pairs,auth,gate)]
    for _,k,cell,_ in PARTS:
        d=auth.engineering(k)
        res=read(d/'RESERVATION.json')
        out.extend(d/f for f in ('COMPLETE.json','RESULT.json','COST.json','CHECKS.json','cell-'+cell+'.json'))
        out.extend([w.STATE/'reviews'/res['review']['review'],w.STATE/'blocks'/res['block']/'BLOCK_DONE.json'])
    return out+[w.DESIGN/'CONVERSATION.md',w.DESIGN/'SUPPORT_PAIRS.md',w.DESIGN/'SOCIAL_4_JOIN.md',
                REPO/'tools/week17_companion_slots.py',REPO/'tests/test_week17_burst_join.py']


def audit(row):
    if row.get('withheld'):
        require(set(row)=={'term','withheld'},'Suppression lost')
        return False
    require(row.get('n',row.get('groups',0))>=11 and row['high']>row['low'] and
            all(math.isfinite(row[k]) for k in ('low','high','estimate')),'Support')
    return True


def rebuild():
    ready()
    rows=[]
    for op,k,cell,n in PARTS:
        d=auth.engineering(k)
        c=read(d/'COMPLETE.json')
        reservation=read(d/'RESERVATION.json')
        review=read(w.STATE/'reviews'/reservation['review']['review'])
        require(review['pins'][str(Path(op.__file__).resolve())]==filehash(Path(op.__file__)),'Changed runner')
        block=w.STATE/'blocks'/reservation['block']
        detail=read(block/'BLOCK_DONE.json')
        require(detail['plan']==filehash(block/'PLAN.json') and detail['states'][k]=='complete','Plan')
        require(op.assemble(k,d,c['review'],replay=True)==read(d/'RESULT.json'),'Arm verification')
        values=read(d/('cell-'+cell+'.json'))['data']
        terms=values['rows' if cell=='pairs' else 'terms']
        require(len(terms)==n==len({x['term'] for x in terms}),'Term inventory')
        supported=sum(audit(row) for row in terms)
        rows.append(dict(arm=k,terms=n,eligible=supported,terminal=filehash(d/'COMPLETE.json'),
                         source=digest(values),release=False))
    return rows


def fixture(u):
    ready()
    require(u in UNITS and not audit(dict(term='missing',withheld=True)) and
            audit(dict(term='test',n=11,estimate=0.,low=-1.,high=1.)),'Floor')
    return dict(arms=5,terms=36,hold_private=True)


def assemble(u,d,token,replay=False):
    path=d/'cell-coverage.json'
    rows=rebuild()
    require(sum(x['terms'] for x in rows)==36,'Scope')
    data=dict(unit=u,token=token,rows=rows,sha=digest(rows))
    if not replay:
        freeze(path,data)
    require(read(path)==data,'Assembly changed')
    return dict(unit=u,sample=len(rows),rows=rows,
                limit='Local descriptions only. No direct fatigue adjustment or calendar-weekday measure. No causal inference or reading on desire. No public release before R48 review.')
