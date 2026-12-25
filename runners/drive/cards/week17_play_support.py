"""Reconcile existing PLAY contributors for reporting. No new response model.

DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: a marginal roster can hide a small difference
in either direction. Require the original support and agreement on every actor.
Verdict bands per arm, exhaustive: fail on changed identities, denominators or
dispatch. A small nonempty piece blocks the affected view. Otherwise retain
the eligibility decision locally for the historical review. Never release here.
"""
from collections import Counter
from pathlib import Path
import numpy as np
from runners.stage14.common import REPO, freeze, read, filehash
from .week15 import digest, require
from . import week17 as w, week17_gate as gate, week17_diary_disclosure as masks
from . import week17_social_2 as main, week17_check_social_2 as other

UNIT = 'W17-PLAY-support-audit'
PARENTS = ['SOCIAL-2','CHECK17-SOCIAL-2']
SPEC = main.spec


def inputs(u):
    require(u == UNIT, 'Wrong filing diagnostic')
    return [*main.inputs('W17-'+PARENTS[0]), *other.inputs('W17-'+PARENTS[1]),
            *(Path(m.__file__) for m in (main,other,masks,masks.bind,masks.desc,masks.reports)),
            *(masks.add.completed(k)/name for k in [*masks.add.LEADS,masks.add.HOLM]
              for name in ('COMPLETE.json','RESULT.json','CHECKS.json','COST.json')),
            *(w.completed(k)/name for k in PARENTS for name in
              ('COMPLETE.json','RESULT.json','CHECKS.json','COST.json')),
            w.DESIGN/'PLAY_SUPPORT.md', REPO/'tools/week17_play_support.py',
            REPO/'tests/test_week17_play_support.py']


def original():
    data = [read(gate.authenticated(k)[0]/'RESULT.json')['primary'] for k in PARENTS]
    a,b = data
    require(a['solver']=='primary' and b['solver']=='independent' and
            all(v['support']==a['support'] and v['membership']==digest(a['support'])
                and v['fold_hash']==digest(SPEC.SEEDS) and v['status']=='estimated' for v in data),
            'Unmatched prior support')
    return a['support']


def first(k, j, frame):
    who, g = np.unique(frame.who, return_inverse=True)
    x,p,z = [main.c.z(frame[col]) for col in ('x','pleasant','base')]
    if 'dt' in frame:
        age=frame.age.to_numpy()
        controls=[p,p*p,z,frame.dt.to_numpy(),np.exp(-.45*age)*z]
        if k=='0076' and j:
            controls.append(age)
        term=x
    else:
        controls=[x,z,p,p*p,p**3,z*z]
        term=x*z
    # Only exposure variation is needed. The response vector is identically zero.
    _,power = main.c.partial(term,np.zeros_like(x),controls,g,(g,))
    ids=set(who[power>1.e-10])
    stamp=digest(list(zip(frame.who.tolist(),frame.time.round(5).tolist())))
    return ids,dict(rows=len(frame),people=len(ids),keys=stamp)


def second(k, j, rows):
    people = sorted({r[0] for r in rows})
    pos = np.searchsorted(people,[r[0] for r in rows])
    require(np.all(np.diff(pos)>=0), 'Unsorted independent diary')
    x,p,z = (np.array([r[i] for r in rows],float) for i in (2,4,5))
    x,p,z = ((a-a.mean())/max(1.e-12,a.std()) for a in (x,p,z))
    if len(rows[0])==6:
        design=[x*z,x,z,p,p**2,p**3,z**2]
    else:
        dt,age = (np.array([r[i] for r in rows],float) for i in (6,7))
        design=[x,p,p**2,z,dt,z*np.exp(-.45*age)]
        if k=='0076' and j>0:
            design.append(age)
    design=np.column_stack(design)
    starts=np.r_[0,np.flatnonzero(np.diff(pos))+1]
    lengths=np.diff(np.r_[starts,len(pos)])
    design-=np.repeat(np.add.reduceat(design,starts,axis=0)/lengths[:,None],lengths,axis=0)
    x=design[:,0]
    controls=design[:,1:]
    residue=x-controls@(other.pinv(controls,rtol=1.e-10)@x)
    power=np.bincount(pos,residue**2)
    ids={people[i] for i in np.flatnonzero(power>1.e-10)}
    stamp=digest([(r[0],float(np.round(r[1],5))) for r in rows])
    return ids,dict(rows=len(rows),people=len(ids),keys=stamp)


def members(k, frame, rows):
    require(frame.id.notna().all() and all(str(v).strip() for v in frame.id.unique()),
            'Source identity missing')
    groups = set(frame.id)
    found=[]
    proof=[]
    for j,(a,b) in enumerate(zip(main.prepare(k,frame),other.collect(k,rows),strict=True)):
        one, stamp = first(k,j,a)
        require(one<=groups and len(one)>=11 and (one,stamp)==second(k,j,b),
                'Contributor or transition discrepancy')
        proof.append(stamp)
        found.append(one)
    require(len(found)=={'0076':4,'0057':1,'0075':2}[k],'Wrong number of components')
    return groups,found,proof


def prior(k,frame,allowed):
    seen=[]
    for lead in masks.add.LEADS:
        _,old=masks.reports.proof(lead)
        for i,row in enumerate(old['rows']):
            if row['source']!=k or not allowed[lead,i]:
                continue
            require(k in masks.ALIASES,'New overlapping source')
            earlier=masks.bind.table(k)
            require(earlier.id.astype(str).tolist()==frame.id.astype(str).tolist(), 'Prior source order')
            labels=masks.desc.groups(earlier.id)
            for field in ('membership','other'):
                if field in row:
                    a,b=masks.prior_mask(frame,labels,masks.ALIASES[k],row['universe'],row[field])
                    require(a==b,'Unexpected cluster key')
                    seen.append(a)
    return seen


def safe(universe, groups):
    require(groups and all(set(x)<=universe for x in groups),'Unknown member')
    pieces=[universe]
    for g in groups:
        pieces=masks.divide(pieces,g)
        if pieces is None:
            break
    counts=Counter(tuple(x in g for g in groups) for x in universe)
    require((pieces is not None)==(min(counts.values())>=11),'Signature mismatch')
    return pieces is not None and all(len(x)>=11 for x in groups)


def assess(k, universe, found, earlier):
    carry=found[:-1] if k=='0076' else found
    union=set.union(*carry)
    return dict(source=k, components=safe(universe,earlier+carry),
                carry=safe(universe,earlier+[union]),
                attenuation=safe(universe,earlier+found[-1:]) if k=='0076' else None,
                joint=safe(universe,earlier+found))


def fixture(u):
    require(u==UNIT,'Wrong fixture')
    for k in SPEC.IDS:
        x=SPEC.artificial(k)
        universe,found,_=members(k,x,x.to_dict('records'))
        assess(k,universe,found,[])
    require(safe(set(range(22)),[set(range(11))]) and
            not safe(set(range(21)),[set(range(11))]),'Exact support floor')
    return dict(checked=True,public=False)


def assemble(u,d,token,replay=False):
    require(u==UNIT,'Scope')
    p=d/'cell-support.json'
    expected=original()
    if not replay:
        allowed=masks.reports.publishable()
        output=[]
        for k, row in zip(SPEC.IDS,expected,strict=True):
            x=main.load(k)
            universe, contributors, proof=members(k,x,other.load(k))
            require(proof==row,'Recorded support changed')
            output.append(assess(k,universe,contributors,prior(k,x,allowed)))
        freeze(p,dict(review=token,parents=digest(expected),data=output,sha=digest(output),release=False))
    checkpoint=read(p)
    items=checkpoint['data']
    require(checkpoint['review']==token and checkpoint['parents']==digest(expected)
            and checkpoint['sha']==digest(items) and not checkpoint['release']
            and tuple(x['source'] for x in items)==SPEC.IDS
            and all(set(x)=={'source','components','carry','attenuation','joint'}
                    and all(type(x[g]) is bool for g in ('components','carry','joint'))
                    and (type(x['attenuation']) is bool if x['source']=='0076'
                         else x['attenuation'] is None) for x in items), 'Changed screen')
    return dict(unit=UNIT,sample=len(items),rows=[dict(checked=True,release=False)],
                limit='Local eligibility only. Older release histories remain separate. No scores.')
