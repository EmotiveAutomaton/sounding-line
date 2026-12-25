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
from . import week17_comparisons as one,week17_meeting_board as two
from . import week17_derive_sources as actors,week17_sequence_join as ballot
w=one.w
PARENTS=one.PARENTS
UNITS=['W17-DERIVE-2']
MEMORY,FORECAST=3,210
DOC=w.DESIGN/'DERIVE_BOARD.md'


def source(u):
    d=w.RAW/u
    if u in actors.UNITS or u in ballot.UNITS:
        require((d/'FAILED.json').is_file() and not (d/'COMPLETE.json').exists() and
                read(d/'FAILED.json')['cost_sha256']==filehash(d/'COST.json'),'Failed attempt lost')
        d=w.RAW/(u+'-repair1')
    else:
        one.auth.engineering(u)
    event=read(d/'COMPLETE.json')
    plan=read(d/'RESERVATION.json')
    rev=plan['review']
    root=w.STATE/'blocks'/plan['block']
    design=root/'PLAN.json'
    receipt=read(root/'BLOCK_DONE.json')
    require(event['verified'] and event['unit']==rev['unit']==u and rev['attempt']==d.name
        and event['review']==rev['hash']==filehash(w.STATE/'reviews'/rev['review'])
        and receipt['plan']==filehash(design) and rev in read(design)['items']
        and receipt['states'][u]=='complete' and not (d/'FAILED.json').exists(),'Parent admission')
    for f in ('checks','cost','result'):
        require(filehash(d/(f.upper()+'.json'))==event[f+'_sha256'],'Changed terminal')
    cost=read(d/'COST.json')
    checks=read(d/'CHECKS.json')
    require(cost['usage_sha256']==filehash(d/'EXECUTE_JOB_USAGE.json') and
            cost['reservation_sha256']==filehash(d/'RESERVATION.json') and
            read(d/'EXECUTE_JOB_USAGE.json')['exit_code']==0 and checks['replayed'] and
            checks['files']=={p.name:filehash(p) for p in d.glob('cell-*.json')},'Replay proof')
    return d


def inputs(u):
    require(u in UNITS,'Scope')
    result=[Path(t.__file__) for t in (one,two,actors,ballot,one.auth,one.gate,two.private)]
    result.extend([DOC,one.DOC,two.DOC,w.DESIGN/'ACTOR_SUPPORT.md',w.DESIGN/'RATER_FORECAST.md',
           REPO/'tools/week17_comparison_slots.py',REPO/'tests/test_week17_derive_board.py',two.private.graph.CUSTODY])
    for v in [*one.UNITS,*two.UNITS,*ballot.UNITS]:
        d=source(v)
        result.extend(d/f for f in ('COMPLETE.json','CHECKS.json','RESULT.json','COST.json','RESERVATION.json'))
        result.extend(d.glob('cell-*.json'))
    return result


def ready():
    two.private.home()
    for k in PARENTS:
        one.gate.authenticated(k)
    require(len(set(one.UNITS+two.UNITS+ballot.UNITS))==15,'Partition roster')
    for v in [*one.UNITS,*two.UNITS,*ballot.UNITS]:
        source(v)


def order(x):
    require(x['order']==['drift','axes'],'Incorrect comparison')
    data=x['methods']
    eligible={}
    for tag,row in data.items():
        j=int(tag)
        require(1<=j<=15 and j!=11,'Mismatched dynamic method')
        if 'hold' in row:
            continue
        v,lo,hi=[np.array(row[q],float) for q in ('mean','low','high')]
        require(v.shape==lo.shape==hi.shape==(2,) and np.isfinite([v,lo,hi]).all()
                and (lo<hi).all(),'Invalid paired bounds')
        eligible[j]=float(v[0])
    gains=sorted(set(eligible.values()),reverse=True)
    ties=[sorted(k for k,v in eligible.items() if v==gain) for gain in gains]
    if 'descriptive_ties' in x:
        require(ties==[sorted(r) for r in x['descriptive_ties']],'Order drift')
    return ties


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
    for k,u in enumerate(ballot.UNITS):
        d=source(u)
        cell=read(d/'cell-votes.json')
        r=cell['data']
        require(cell['unit']==u and digest(r)==cell['sha'] and ballot.GRID[u]==k,'Ballot identity')
        if 'hold' not in r:
            require(r['draws']==2000 and r['comments']==57941 and r['people']==82 and
                    all(len(r[g])==2 for g in ('comment','rater')),'Static cohort')
        static.append(dict(m=11,primary=k==0,reference=filehash(d/'cell-votes.json'),held='hold' in r))
    require(len(static)==5,'Ballot coverage')
    return dict(scope='within source and horizon',panels=panels,static=static,
                release=False,protected=False,universal_rank=False)


def fixture(u):
    require(u in UNITS,'Scope')
    row=dict(mean=[.2,.1],low=[.0,-.1],high=[.4,.2])
    ties=order(dict(order=['drift','axes'],methods={'1':row,'5':row,'9':dict(hold='No data')}))
    require(ties==[[1,5]],'Tie drift')
    return dict(ties=True,scope=15,universal=False)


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
