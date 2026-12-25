"""Repair the held-actor aggregation without changing the fitted folds.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, creating a silent control
from an absent actor biases a contrast toward zero. Under the alternative it
can also dilute a real difference. The failure direction is downward precision
or a shifted location. Reject any unsupported denominator or nonzero placeholder.
Verdict bands per arm, exhaustive: refuse anything but the exact two
catalogues. Keep whole actors within each edition. Descriptive only.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import REPO,read,filehash,freeze
from .week15 import require,digest
from . import week17_comparisons as base
w=base.w
UNITS=['W17-DERIVE-2-contrast-actor']
MEMORY,FORECAST=base.MEMORY,base.FORECAST
PARENTS=base.PARENTS


def inputs(u):
    require(u in UNITS,'Scope')
    return base.inputs(u)+[Path(base.__file__),w.DESIGN/'ACTOR_SUPPORT.md',
        REPO/'tests/test_week17_derive_sources.py',w.RAW/u/'FAILED.json',w.RAW/u/'COST.json']


def supported(edition,n,s):
    n=np.asarray(n)
    s=np.asarray(s)
    expected=([60]*24 if edition=='Speech' else [0]+[44]*23)
    require(edition in ('Speech','Song') and sorted(n)==expected and
            s.shape==(24,8) and np.isfinite(s).all() and (s[n==0]==0).all(),'Actor exposure')
    keys=np.flatnonzero(n>0)
    return [(int(j),) for j in keys],n[keys],s[keys]


def ready():
    base.ready()
    u=UNITS[0]
    require(read(w.RAW/u/'FAILED.json')['cost_sha256']==filehash(w.RAW/u/'COST.json')
            and not (w.RAW/u/'COMPLETE.json').exists(),'First attempt')
    for i,name in enumerate(('Speech','Song')):
        weights=[m for x in base.original('actor') for m in x[i]['weights']]
        require(sorted(weights)==([60]*24 if i==0 else [0]+[44]*23),'Archive support differs')


def fixture(u):
    require(u in UNITS,'Scope')
    k,n,x=supported('Song',[44]*23+[0],np.zeros((24,8)))
    require(len(k)==23 and sum(n)==1012,'False exposure')
    return dict(speech=24,song=23,full_roster=24)


def compute():
    cells=base.original('actor')
    out={}
    for i,name in enumerate(('Speech','Song')):
        require(all(x[i]['edition']==name for x in cells),'Changed edition')
        n=[m for x in cells for m in x[i]['weights']]
        x=[t for a in cells for t in a[i]['totals']]
        keys,n,x=supported(name,n,x)
        out[name]=base.aggregate(keys,n,x,list(range(1,8)),17182501+i,equal=True)
    return out


def assemble(u,d,token,replay=False):
    p=d/'cell-compare.json'
    if not replay:
        a=compute()
        require(a==compute(),'Contrast replay')
        freeze(p,dict(unit=u,review=token,data=a,sha=digest(a),release=False))
    rec=read(p)
    require(rec['unit']==u and rec['review']==token and not rec['release'] and
            rec['sha']==digest(rec['data']) and [rec['data'][n]['blocks'] for n in ('Speech','Song')]==[24,23],
            'Changed actor results')
    return dict(unit=u,sample=2,rows=[dict(checked=True,release=False)],
                limit='Original held folds. Speech and song have different actor coverage. No public cells.')
