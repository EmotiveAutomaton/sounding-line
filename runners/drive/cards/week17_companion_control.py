"""Week 17 closed controls. Count each registered artificial world before disclosure.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null a duplicate source can exaggerate
support. Under the alternative a missing clock can hide a contribution. Count
whole source families and inspect coverage before considering any estimate.
Verdict bands per arm, exhaustive: stop on drift or disagreement. A demonstrated
support failure supplies no estimate. Otherwise require the registered paired
measurement, controls and six-position review before interpretation.
"""
from pathlib import Path
from runners.stage14.common import REPO, read, filehash, freeze
from .week15 import require, digest
from . import week17 as w, week17_gate as gate

from . import week17_joint_records as auth

NAMES = ('PERSON-2','PERSON-5','PERSON-6','NONFUNG-2','WASH-2')


def inputs(u):
    require(u[4:] in NAMES,'Unassigned control')
    return [*gate.protocol(),Path(gate.__file__),Path(auth.__file__),auth.DOC,
            REPO/'tools/week17_wave.py',auth.TEST]


def verify(bits):
    require(len(bits)==200 and all(v in (0,1) for v in bits),'Incomplete or nonbinary world')
    return sum(int(v) for v in bits)>10


def refusal(k):
    require(k in NAMES,'Wrong study')
    decision=gate.audit(k)
    d,done,proof=gate.authenticated(k+'-cal')
    require(not decision['passed'] and decision['reasons'],'Eligible study needs a real data runner')
    rows=[]
    for label in decision['worlds']:
        found=sorted(d.glob('cell-'+label+'-*.json'))
        bits=[]
        for f in found:
            item=read(f)
            require(item['start']==len(bits) and item['dose']==0 and
                    item['token']==done['review'] and item['label']==label,'Panel mismatch')
            bits.extend(row['call'] for row in item['tests'])
        fail=verify(bits)
        require(fail==('call '+label+' null' in decision['reasons']),'Decision mismatch')
        rows.append(dict(control=label,panels=len(bits),calls=sum(map(int,bits)),refused=fail))
    require(any(r['refused'] for r in rows),'No refusal')
    return decision,rows


def fixture(u):
    require(u[4:] in NAMES and verify([1]*11+[0]*189) and
            not verify([1]*10+[0]*190),'Control threshold')
    return dict(boundary=True,humans=False)


def assemble(u,d,token,replay=False):
    decision,rows=refusal(u[4:])
    data=dict(token=token,parent=decision['receipt'],rows=rows,human_reads=0)
    if not replay:
        freeze(d/'cell-control.json',data)
    require(read(d/'cell-control.json')==data,'Control replay')
    return dict(unit=u,sample=decision['panels'],rows=rows,status='held',
                limit='Synthetic checks only. Keep individual world dispositions. No human inference.')
