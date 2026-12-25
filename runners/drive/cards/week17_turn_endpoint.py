"""Session-held forecasts five turns later using approved AnnoMI fields.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: dialogue windows can reuse a response
as history elsewhere. Hold sessions out intact through both stages.
Omit the four intervening turns, never compress a missing key.
Verdict bands per arm, exhaustive: refuse incomplete panels or altered
layouts, hold if nothing survives, leave sparse or flat intervals withheld
and record all remaining descriptions without an additional vote.
"""
from pathlib import Path
import numpy as np

from runners.stage14.common import REPO,read,now,freeze,atomic
from .week15 import digest,require
from . import week17 as w,week17_turn_lag as short,week17_joint_records as auth

PARENTS=short.PARENTS
MEMORY,FORECAST=4,900
bank=short.bank
GRID={f'W17-DERIVE-2-at5-{role}-{i}':(role,i) for role in short.ROLES for i in range(4)}
UNITS=list(GRID)


def ready():
    short.ready()
    coverage={}
    out={}
    for u,(role,label,dose) in short.GRID.items():
        d=auth.engineering(u)
        data=read(d/'RESULT.json')
        require(short.assemble(u,d,read(d/'COMPLETE.json')['review'],True)==data,'Control replay')
        row,=data['rows']
        require(row['schedule']==coverage.setdefault(role,row['schedule']) and row['world']==label
                 and row['role']==role and data['sample']==200,'Roster drift')
        if dose==0:
            out[role,label]=row['calls']
    require(len(out)==4 and len(coverage)==2,'Grid')
    return {role:dict(schedule=coverage[role],methods=[j for i,j in enumerate(short.METHODS)
             if all(out[role,'dialog1-'+name][i]<=10 for name in ('smooth','axes'))])
             for role in short.ROLES}


def inputs(u):
    require(u in GRID,'Scope')
    return short.inputs(short.UNITS[0])+[Path(short.__file__),REPO/'tools/week17_turn_successor.py',
           REPO/'tests/test_week17_turn_endpoint.py',w.DESIGN/'LAG_FORECASTS.md']+[
           w.RAW/k/file for k in short.UNITS for file in ('COMPLETE.json','CHECKS.json','RESULT.json')]


def build(pos,roles,ids,values,role,expected):
    loc=short.windows(pos,roles,ids,short.ROLES.index(role))
    require(digest([s.tolist() for s in loc])==expected,'Different eligibility')
    h,p,t,g=loc
    raw=values[h]
    return dict(history=raw,other=values[p],future=values[t,:10],
         role=roles[h[:,-1]].astype(float),appraisal=raw[:,-1,1:5],
         action=raw[:,-1,5:9],ratings=raw[:,-1,-3:]),g


def observed(role,expected):
    rows=[(k,r,n,v) for n,seq in short.one.streams() for k,r,v in seq]
    pos,actors,sessions,values=zip(*rows)
    require(len(rows)==9699 and len(set(sessions))==133,'Inventory')
    return build(np.asarray(pos),np.array([short.ROLES.index(r) for r in actors]),
                 np.asarray(sessions),np.stack(values),role,expected)


def forecast(x,group,fold,tick,methods):
    from itertools import islice
    def solve(train,test):
        y,r,t,v=bank.paths(x,train,test)
        return y,r,t,{j:z for j,z in islice(v,13) if j in methods}
    outer=list(bank.folds(group,np.ones(len(group),bool),True))
    train,test=outer[fold]
    require(not set(group[train,0])&set(group[test,0]),'Outer leakage')
    err=np.zeros((6,x['future'].shape[1]))
    loss=np.zeros((len(methods),6,6))
    alt=np.zeros(6)
    for i,(t,v) in enumerate(bank.folds(group,train,False)):
        tick(i)
        require(not set(group[t,0])&set(group[v,0]) and not (v&test).any(),'Inner leakage')
        y,r,a,z=solve(t,v)
        err+=np.square(y-r).sum(1)
        alt+=np.square(y-a).sum((1,2))
        for k,j in enumerate(methods):
            loss[k]+=np.square(y-r[:,None]-z[j][None,:]).sum((2,3))
    tick(3)
    base=int(err.sum(1).argmin())
    var=err[base]/train.sum()
    require(np.isfinite(loss).all() and np.isfinite(var).all() and var.min()>1.e-12,'No shared scale')
    y,r,a,z=solve(train,test)
    def cost(p):
        return 2.5*np.log1p(np.square(y-p)/(2*var)).mean(1)
    ref=cost(r[base])
    scores=[ref-cost(a[alt.argmin()])]
    for k,j in enumerate(methods):
        b,c=divmod(int(loss[k].T.argmin()),6)
        scores.append(ref-cost(r[c]+z[j][b]))
    gains=np.stack(scores,1)
    require(np.isfinite(gains).all(),'Nonfinite')
    return [dict(group=int(g),n=int(np.sum(group[test,0]==g)),
                 totals=gains[group[test,0]==g].sum(0).tolist()) for g in np.unique(group[test,0])]


def fixture(u):
    role,fold=GRID[u]
    p=np.arange(240)
    ids=p//60
    loc=short.windows(p,p%2,ids,short.ROLES.index(role))
    expected=digest([x.tolist() for x in loc])
    values=np.repeat(p[:,None],14,axis=1).astype(float)
    data,g=build(p,p%2,ids,values,role,expected)
    require(np.all(data['history'][:,-1,0]+5==data['future'][:,0]) and
            np.all(data['other'][:,-1,0]<data['history'][:,-1,0]),'Horizon')
    return dict(role=role,fold=fold,turns=5)


def assemble(u,d,token,replay=False):
    role,k=GRID[u]
    p=d/'cell-delay-forecast.json'
    if not replay:
        meta=ready()[role]
        accepted=meta['methods']
        def tick(i):
            atomic(d/'WORK.json',dict(at=now(),inner=i,fold=k))
        tick(-1)
        if accepted:
            src,groups=observed(role,meta['schedule']['sha'])
            rows=forecast(src,groups,k,tick,accepted)
        else:
            rows=[]
        rec=dict(role=role,fold=k,meta=meta,rows=rows)
        freeze(p,dict(unit=u,review=token,record=rec,sha=digest(rec)))
    row=read(p)
    a=row['record']
    require(row['review']==token and row['unit']==u and digest(a)==row['sha']
            and (a['role'],a['fold'])==(role,k),'Identity')
    meta=a['meta']
    require(bool(meta['methods'])==bool(a['rows']) and
            len({r['group'] for r in a['rows']})==len(a['rows']) and all(
                len(r['totals'])==len(meta['methods'])+1 and r['n']>0 and np.isfinite(r['totals']).all()
                for r in a['rows']),'Fold coverage')
    return dict(unit=u,sample=meta['schedule']['origins'],rows=[dict(fold=k,
                scored=sum(r['n'] for r in a['rows']))],
                limit='Role-conditioned five-turn eligibility and held-fold contributions only.')
