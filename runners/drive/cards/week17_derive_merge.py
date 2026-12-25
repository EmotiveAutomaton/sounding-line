"""DERIVE-2 final paired comparison manifest, local to W.

DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, post hoc ranking across
unmatched tasks biases the top gain in the positive direction. Under the
alternative, smoothing over dissimilar clocks can obscure conditional response.
Keep source-specific ties, rivals, static predictions and coverage holds.
Verdict bands per arm, exhaustive: halt on review drift, absent retries,
incorrect comparisons or ties. Descriptive only. Never select a global winner.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import REPO,read,freeze,filehash
from .week15 import require,digest
from . import week17_derive_board as old,week17_source_join as retained
from .week17_derive_board import UNITS,MEMORY,FORECAST,PARENTS,order,source,one,two,w,ballot
DOC=w.DESIGN/'DERIVE_RETAINED.md'


def inputs(u):
    out=old.inputs(u)+[Path(old.__file__),Path(retained.__file__),Path(retained.short.__file__),DOC,
                      w.DESIGN/'RETAINED_FORECAST.md',w.DESIGN/'MARKED.md',
                      REPO/'tests/test_week17_derive_merge.py',REPO/'tools/week17_final_slots.py']
    for v in retained.short.UNITS:
        out.extend(w.RAW/v/x for x in ['COMPLETE.json','CHECKS.json','RESULT.json','cell-layout.json'])
    return out


def ready():
    old.ready()
    require(retained.UNITS==list(ballot.UNITS) and len(retained.short.UNITS)==10,'Roster')
    require(max(retained.ready().values())<=10,'Retained ballot calibration')


def ballot_size(stamp,r):
    # Each singleton comment accounts for exactly one excluded marked vote.
    singletons=stamp['records']-stamp['eligible']
    n=stamp['comments']-singletons
    require(0<=singletons<stamp['comments'] and 2*n<=stamp['eligible'] and
            r['comments']==n and r['eligible']==stamp['eligible'] and
            11<=r['people']<=stamp['raters'] and r['draws']==2000 and n>=11,
            'Incorrect retained assignment')
    return n


def matrix():
    panels={}
    for mod,name in ((one,'cell-compare.json'),(two,'cell-board.json')):
        for u in mod.UNITS:
            d=source(u)
            cell=read(d/name)
            code=mod.GRID[u]
            require(cell['unit']==u and not cell['release'] and digest(cell['data'])==cell['sha'],'Panel identity')
            table={}
            for key,record in cell['data'].items():
                if 'hold' in record:
                    table[key]=dict(hold=record['hold'])
                    continue
                tab=record.get('table',record)
                ties=order(tab)
                if code=='culture' and key=='2':
                    table[key]=dict(role='register change',reference=filehash(d/name))
                else:
                    table[key]=dict(ranks=ties,reference=filehash(d/name))
            require(code not in panels and table,'Missing archive')
            panels[code]=table
    require(set(panels)==set(one.ARMS)|set(two.ARMS),'Archive inventory')
    static=[]
    stamp=retained.layout_summary()
    null=retained.ready()
    require(max(null.values())<=10,'Retained control failed')
    for k,u in enumerate(ballot.UNITS):
        d=source(u)
        cell=read(d/'cell-votes.json')
        r=cell['data']
        require(cell['unit']==u and digest(r)==cell['sha'] and ballot.GRID[u]==k,'Ballot identity')
        if 'hold' not in r:
            ballot_size(stamp,r)
            require(r['people']==82 and all(len(r[g])==2 and all(t.get('withheld') or
                    (t['low']<t['high'] and np.isfinite([t['mean'],t['low'],t['high']]).all())
                    for t in r[g]) for g in ('comment','rater')),'Ballot estimates')
        require('hold' not in r and cell['null']==digest(null) and
                cell['review']==read(d/'COMPLETE.json')['review'],'Wrong static source')
        static.append(dict(m=11,primary=k==0,reference=filehash(d/'cell-votes.json'),held='hold' in r))
    require(len(static)==5,'Ballot coverage')
    return dict(scope='within source and horizon',panels=panels,static=static,
                release=False,protected=False,universal_rank=False)


def fixture(u):
    require(u in UNITS,'Scope')
    row=dict(mean=[.2,.1],low=[.0,-.1],high=[.4,.2])
    ties=order(dict(order=['drift','axes'],methods={'1':row,'5':row,'9':dict(hold='No data')}))
    require(ties==[[1,5]],'Tie drift')
    require(ballot_size(dict(records=52,eligible=50,comments=22,raters=16),
                 dict(comments=20,eligible=50,draws=2000,people=15))==20,'Singleton audit')
    return dict(ties=True,scope=15,universal=False,singletons=True)


def assemble(u,d,token,replay=False):
    two.private.home()
    p=d/'cell-ranking.json'
    if not replay:
        data=matrix()
        require(data==matrix(),'Unstable ordering')
        freeze(p,dict(unit=u,review=token,data=data,sha=digest(data)))
    saved=read(p)
    data=saved['data']
    require(saved['unit']==u and saved['review']==token and digest(data)==saved['sha']
            and not data['release'] and not data['universal_rank'],'Manifest changed')
    return dict(unit=u,sample=len(data['panels'])+1,status='descriptive',
                rows=[dict(release=False,checked=True)],limit='Descriptive ordering on supported horizons only. '
                    'The static ballot prediction is separate. No global winner or private release.')
