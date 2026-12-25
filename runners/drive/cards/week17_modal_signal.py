"""Paired lexical and acoustic prediction. Preserve the scheduled support.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: never transfer an exclusion between
horizons or train on held speaker components. Keep the matched baseline.
Verdict bands per arm, exhaustive: hold failed gates or degenerate fits,
reject a missing group, keep remaining descriptions private for review.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import read,freeze,atomic,now
from .week15 import require,digest
from . import week17_modal_words as words

w=words.w
c=words.ctrl
PARENTS=c.PARENTS
MEMORY,FORECAST=4,300
GRID={f'W17-DERIVE-2-M15-at{h}-{j}':(h,j) for h in (1,5) for j in range(4)}
UNITS=list(GRID)


def inputs(u):
    require(u in GRID,'Forecast')
    return words.voice.inputs(words.voice.UNITS[0])+words.sources()+[Path(words.__file__)]+(
           words.audio.outputs(c.UNITS+words.UNITS+words.voice.UNITS)+
           [w.RAW/k/'cell-lexical.json' for k in words.UNITS])


def join(records,keep):
    second=np.empty((1065,2,14))
    used=[]
    basis=set()
    require(len(records)==5,'Batch count')
    for i,x in enumerate(records):
        require(x['batch']==words.audio.offsets(i) and x['keep']==keep and not x['unsupported'],
                'Clock or eligibility')
        basis.add(x['axes'])
        used+=x['batch']
        second[x['batch']]=np.asarray(x['values'])
    require(len(basis)==1 and sorted(used)==list(range(1065)) and np.isfinite(second).all(),
            'Projection or coverage')
    return second.reshape(-1,14)


def lexical(keep):
    rows=[]
    for u in words.UNITS:
        d=words.auth.engineering(u)
        require(words.assemble(u,d,read(d/'COMPLETE.json')['review'],True)==read(d/'RESULT.json'),
                'Lexical replay')
        rows.append(read(d/'cell-lexical.json')['record'])
    return join(rows,keep)


def ready():
    keep=words.ready()
    lexical(keep)
    return keep


def fixture(u):
    h,j=GRID[u]
    z=np.arange(42*2*14).reshape(4,21,14)
    a=words.voice.data(z,h)
    require(np.array_equal(a['history'],z[:,:16]) and np.array_equal(a['future'],z[:,15+h]),
           'Horizon')
    return dict(h=h,fold=j,method=15)


def assemble(u,d,token,replay=False):
    h,j=GRID[u]
    p=d/'cell-modal-fit.json'
    g=c.c.layout()
    sizes=words.voice.assignment(g,j)
    keep=read(w.RAW/words.UNITS[0]/'cell-lexical.json')['record']['keep']
    methods=[15] if h in keep else []
    if not replay:
        def tick(i):
            atomic(d/'WORK.json',dict(at=now(),inner=i,fold=j,horizon=h))
        tick(-1)
        if methods:
            second=lexical(keep)
            approved=read(w.RAW/words.audio.UNITS[0]/'cell-paired.json')['methods']
            x=words.voice.measurements(approved)
            data=words.voice.data(x,h)
            data['modality']=second
            result=c.forecast(data,g,j,tick)
        else:
            result=dict(hold='No eligible method')
        words.voice.validate(result,methods,sizes)
        freeze(p,dict(unit=u,review=token,methods=methods,data=result,sha=digest(result)))
    r=read(p)
    require(r['review']==token and r['unit']==u and r['methods']==methods
            and r['sha']==digest(r['data']),'Forecast assignment')
    words.voice.validate(r['data'],methods,sizes)
    return dict(unit=u,sample=sum(sizes.values()),rows=[dict(h=h,fold=j,methods=methods,
                hold=r['data'].get('hold'),checkpoint=r['sha'])],
                limit='Assignment count only. Require all held groups for each paired estimate.')
