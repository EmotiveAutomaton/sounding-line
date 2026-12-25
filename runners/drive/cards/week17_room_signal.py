"""W17 DERIVE-2. Hold out whole rooms for the meeting M15 comparison.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null a target-dependent
language map would bias gains upward. Under the alternative duplicated
actors across folds could increase apparent precision. Preserve the
exact forecast order, masks and meeting boundary at every fit.
Verdict bands per arm, exhaustive: preserve exclusions and variance holds,
stop for invalid coverage and retain qualified records for paired review.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import now,read,freeze,atomic,filehash
from .week15 import require,digest
from . import week17_room_words as words

c=words.c
w=c.w
PARENTS=c.PARENTS
MEMORY,FORECAST=6,600
GRID={u.replace('-room-','-jointfit-'):v for u,v in c.room.GRID.items()}
UNITS=list(GRID)


def inputs(u):
    require(u in GRID,'Forecast')
    return words.inputs(words.UNITS[0])+[Path(words.__file__),Path(words.lex.voice.__file__)]+(
        words.terminals(words.UNITS)+[w.RAW/k/'cell-room-words.json' for k in words.UNITS])


def join(mask):
    (g,_,_,take),_=c.layout()
    if mask=='strict':
        g=np.unique(g[take,0],return_inverse=True)[1][:,None]
    return g


def data(h,mask):
    src,ids=c.room.samples(h,mask)
    signals=[]
    for ix,u in enumerate(words.UNITS):
        d=c.auth.engineering(u)
        rec=read(d/'cell-room-words.json')['data']
        audio=c.auth.engineering(words.audio.UNITS[ix])
        for room in rec['rooms']:
            j=room['j']
            f=audio/f'room-{j:02d}.npz'
            p=d/f'prefix-{j:02d}.npy'
            require(filehash(f)==room['source'] and filehash(p)==room['sha'],'Clock match')
            with np.load(f,allow_pickle=False) as z:
                _,strict=c.clock(z['barred'],z['warning'])
            y=np.load(p,allow_pickle=False)
            signals.append((y[strict] if mask=='strict' else y).reshape(-1,14))
    x=np.concatenate(signals)
    require(np.array_equal(ids,join(mask)) and x.shape==src['future'].shape and np.isfinite(x).all(),
            'Mask or meeting order')
    src['modality']=x
    return src,ids


def ready():
    keep=words.ready()
    bases=set()
    n=0
    for u in words.UNITS:
        d=c.auth.engineering(u)
        result=read(d/'RESULT.json')
        require(words.assemble(u,d,read(d/'COMPLETE.json')['review'],True)==result,'Prefix drift')
        rec=read(d/'cell-room-words.json')['data']
        require(rec['keep']==keep,'Exclusion mismatch')
        bases.add(rec['basis'])
        n+=result['sample']
    require(len(bases)==1 and n==len(join('original')),'Basis or support')
    return keep


def fixture(u):
    h,mask,fold=GRID[u]
    g=np.repeat(np.arange(16),5)[:,None]
    sizes=words.lex.voice.assignment(g,fold)
    require(sizes=={j:5 for j in range(fold,16,4)},'Group split')
    return dict(fold=fold,h=h,mask=mask,method=15)


def assemble(u,d,token,replay=False):
    h,mask,k=GRID[u]
    p=d/'cell-jointfit.json'
    eligible=read(w.RAW/words.UNITS[0]/'cell-room-words.json')['data']['keep']
    method=[15] if [mask,h] in eligible else []
    sizes=words.lex.voice.assignment(join(mask),k)
    if not replay:
        def tick(i):
            atomic(d/'WORK.json',dict(at=now(),inner=i,h=h,fold=k,mask=mask))
        tick(-1)
        result=(c.m.forecast(*data(h,mask),k,tick) if method else dict(hold='No eligible method'))
        words.lex.voice.validate(result,method,sizes)
        freeze(p,dict(unit=u,review=token,method=method,data=result,sha=digest(result)))
    r=read(p)
    require(r['unit']==u and r['review']==token and r['method']==method and
            r['sha']==digest(r['data']),'M15 fold drift')
    words.lex.voice.validate(r['data'],method,sizes)
    return dict(unit=u,sample=sum(sizes.values()),rows=[dict(h=h,mask=mask,fold=k,methods=method,
           hold=r['data'].get('hold'),checkpoint=r['sha'])],
           limit='Assigned coverage only. Require every meeting once before parent review.')
