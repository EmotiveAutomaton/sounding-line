"""File locks and local checkpoints. No shared estimation or matching code.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.
"""
from pathlib import Path
from runners.stage14.common import read,filehash,freeze
from . import week17_addendum as w,week17_addendum_bind as b
from .week15 import require,digest

NOTE=w.DESIGN/'LD_LE_FALLBACKS.md'
LEGS={'3':b.A,'4':b.B}


def nulls():
    gates={}
    for k in w.CALS:
        d=w.completed(k)
        tests=read(d/'RESULT.json')
        require(all(filehash(d/f)==h for f,h in read(d/'CHECKS.json')['files'].items()),'Calibration drift')
        null=[e for e in tests['rows'] if e['dose']==0]
        require(len(null)==2 and all(e['panels']==200 and e['calls']<=10 for e in null),'Null gate failed')
        require(k.endswith('2b-cal') or sum(e['calls'] for e in null)<=18,'Null pool')
        gates[k]=tests['decision']['passed']
    require(gates==dict(zip(w.CALS,[False,False,True])),'Review branch against calibration')
    return gates


def inputs(u):
    nulls()
    k=u[-1]
    return [Path(__file__),Path(b.__file__),NOTE,*b.inputs('W17-NONFUNG-'+k+'-bind')]


def freeze_result(u,d,token,replay,source,compute):
    p=d/('cell-'+source+'.json')
    if not replay:
        out=compute()
        freeze(p,dict(token=token,unit=u,source=source,result=out,check=digest(out)))
    chunk=read(p)
    require((chunk['unit'],chunk['token'],chunk['source'])==(u,token,source)
            and chunk['check']==digest(chunk['result']),'Changed fallback')
    return chunk['result']


def execute(u,d,token,replay,fn):
    nulls()
    rows=[]
    for s in LEGS[u[-1]]:
        def calc():
            b.validate(s)
            if s=='film':
                row,_=b.film()
                require(row['complete_item_sets']==0,'Crossed design changed')
                return [dict(source=s,status='separate raters')]
            return fn(s,b.table(s))
        rows.extend(freeze_result(u,d,token,replay,s,calc))
    require({x['source'] for x in rows}==set(LEGS[u[-1]]),'Missing source')
    return dict(unit=u,held=True,primary=None,sample=len(rows),rows=rows,
                limit='Failed synthetic recovery. Fallback descriptions only, no protected estimate.')


def floor(row,groups,universe):
    # Local only. Retain arbitrary integer membership for joint disclosure tests.
    members=sorted(set(int(v) for v in groups))
    require(set(members)<=set(range(universe)),'Out of scope')
    if len(members)<11 or 0<universe-len(members)<11:
        return False
    row.update(groups=len(members),membership=members,universe=int(universe))
    return True
