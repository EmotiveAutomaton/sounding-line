"""Whole-meeting DERIVE-2 forecasts from non-overlapping histories.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: activity in another room, or the actor's
own signal entering an apparent room average, inflates transmission.
Estimate conditional forecasts only, without claims about speakers' intent.
Verdict bands per arm, exhaustive: exclude failed controls, withhold sparse
or degenerate folds and require complete meeting holdouts for any summary.
Separate nominal and warning-free clock support.
"""
from pathlib import Path
from itertools import islice
import numpy as np
from runners.stage14.common import REPO,now,read,atomic,freeze,filehash
from .week15 import digest,require
from . import week17 as w,week17_dialogue_series as g

auth=g.auth
bank=g.sim.bank
PARENTS=g.PARENTS
MEMORY,FORECAST=6,1200
GRID={f'W17-DERIVE-2-room-{h}-{mask}-{k}':(h,mask,k)
      for mask in ('original','strict') for h in (1,5) for k in range(4)}
UNITS=list(GRID)


def ready():
    selected=g.ready()
    n=0
    for u in g.UNITS:
        d=auth.engineering(u)
        require(g.assemble(u,d,read(d/'COMPLETE.json')['review'],True)==read(d/'RESULT.json'),'Grid replay')
        result=read(d/'cell-acoustic-grid.json')['data']
        require(result['decision']==digest(selected),'Eligibility mismatch')
        n+=result['decoded']
    require(n==330,'Source grid incomplete')
    return selected


def inputs(u):
    require(u in GRID,'Part')
    files=[Path(g.__file__),Path(g.sim.__file__),Path(auth.__file__),Path(bank.__file__),
           Path(bank.dyn.__file__),Path(bank.m.__file__),Path(g.rooms.__file__),
           w.DESIGN/'ROOM_CLOCKS.md',w.DESIGN/'ROOM_FORECASTS.md',
           REPO/'tests/test_week17_room_forecasts.py',REPO/'tools/week17_meeting_slots.py',REPO/'tools/week17_room_successor.py']
    for unit in g.UNITS:
        d=auth.engineering(unit)
        files.extend(d/n for n in ('COMPLETE.json','cell-acoustic-grid.json','CHECKS.json'))
    return files


def origins(x,barred,warning,strict):
    require(len(x)>=4 and x.ndim==3 and x.shape[2]==14 and
            barred.shape==warning.shape==(x.shape[1],),'Shape')
    # Same 16 seconds of history for both outcomes. No shared second
    # between origins, even in the one-second analysis.
    width=x.shape[1]//21
    idx=np.arange(width*21).reshape(-1,21)
    past=barred|(warning if strict else False)
    idx=idx[~past[idx].any(1)]
    return x[:,idx].transpose(1,0,2,3)


def samples(h,mask):
    actors=[]
    responders=[]
    rooms=[]
    future=[]
    for u in g.UNITS:
        d=auth.engineering(u)
        rows=read(d/'cell-acoustic-grid.json')['data']['rooms']
        for j,entry in enumerate(rows):
            if 'hold' in entry:
                continue
            p=d/f'room-{j:02d}.npz'
            require(entry['sha']==filehash(p),'Feature drift')
            with np.load(p,allow_pickle=False) as a:
                x=origins(a['bins'],a['barred'],a['warning'],mask=='strict')
            if not len(x):
                continue
            n,m=x.shape[:2]
            own=x[:,:,:16,:]
            other=(own.sum(1,keepdims=True)-own)/(m-1)
            require(np.allclose(other[:,0],own[:,1:].mean(1)),'Actor contribution')
            actors.append(own.reshape(n*m,16,14))
            responders.append(other.reshape(n*m,16,14))
            rooms.append(np.full((n*m,1),len(rooms),dtype=int))
            future.append(x[:,:,15+h,:].reshape(n*m,14))
    if len(rooms)<11:
        return None
    a,b=np.concatenate(actors),np.concatenate(responders)
    # M9 and M11 use generic placeholders in the common feature iterator.
    # They are not used in model selection or saved.
    return dict(history=a,other=b,room=b[:,-8:].mean(1),future=np.concatenate(future),
        role=np.where(a[:,-1].sum(1)>b[:,-1].sum(1),1.,-1.),
        ratings=a[:,-1],appraisal=a[:,-3,:5],action=a[:,-2,:5]),np.concatenate(rooms)


def estimate(src,ids,fold,methods,tick):
    outer=list(bank.folds(ids,np.ones(len(ids),bool),True))
    tr,te=outer[fold]
    require(not set(ids[tr,0])&set(ids[te,0]),'Room overlap')
    a=np.zeros((6,14))
    b=np.zeros(6)
    losses={j:np.zeros((6,6)) for j in methods}
    for i,(t,v) in enumerate(bank.folds(ids,tr,False)):
        require(not set(ids[t,0])&set(ids[v,0]) and not np.any(te&(v|t)),'Inner overlap')
        tick(i)
        y,x,two,add=bank.paths(src,t,v)
        e=y-x
        a+=np.square(e).sum(1)
        b+=np.square(y-two).sum((1,2))
        sq=np.square(e).sum((1,2))
        for j,z in islice(add,14):
            if j in methods:
                losses[j]+=sq[:,None]+np.square(z).sum((1,2))-2*e.reshape(6,-1)@z.reshape(6,-1).T
    tick(3)
    k=int(a.sum(1).argmin())
    var=a[k]/tr.sum()
    require(np.isfinite(a).all() and np.isfinite(b).all() and np.isfinite(list(losses.values())).all(),'Selection')
    if np.any(var<=1.e-12):
        return dict(hold='Degenerate common variance')
    y,x,two,add=bank.paths(src,tr,te)
    def cost(p):
        return 2.5*np.log1p(np.square(y-p)/(2*var)).mean(1)
    ref=cost(x[k])
    scores=[ref-cost(two[b.argmin()])]
    for j,z in islice(add,14):
        if j in methods:
            second,first=divmod(int(losses[j].T.argmin()),6)
            scores.append(ref-cost(x[first]+z[second]))
    z=np.stack(scores,1)
    require(z.shape==(te.sum(),len(methods)+1) and np.isfinite(z).all(),'Coverage')
    return dict(n=len(z),rooms=[dict(group=int(r),n=int((ids[te,0]==r).sum()),
                 gain=z[ids[te,0]==r].mean(0).tolist()) for r in np.unique(ids[te,0])])


def fixture(u):
    require(u in GRID,'Unit')
    x=np.arange(4*65*14).reshape(4,65,14)
    a,b=np.zeros(65,bool),np.zeros(65,bool)
    a[0]=True
    b[21]=True
    y=origins(x,a,b,True)
    require(y.shape==(1,4,21,14) and np.array_equal(y[0],x[:,42:63]) and
            len(origins(x,a,b,False))==2,'Clock or hold')
    return dict(history=16,horizons=[1,5],overlap=0)


def assemble(u,d,token,replay=False):
    h,mask,k=GRID[u]
    path=d/'cell-forecast.json'
    if not replay:
        methods=ready()[h]
        def tick(i):
            atomic(d/'WORK.json',dict(at=now(),inner=i,fold=k,horizon=h))
        tick(-1)
        sample=samples(h,mask) if methods else None
        if sample is None:
            result=dict(hold='Insufficient eligible methods or meetings')
        else:
            result=estimate(*sample,k,methods,tick)
        record=dict(h=h,mask=mask,fold=k,methods=methods,result=result)
        freeze(path,dict(unit=u,review=token,record=record,sha=digest(record)))
    row=read(path)
    data=row['record']
    require(row['review']==token and row['unit']==u and digest(data)==row['sha']
        and (data['h'],data['mask'],data['fold'])==(h,mask,k),'Identity')
    result=data['result']
    if 'hold' not in result:
        require(sum(r['n'] for r in result['rooms'])==result['n'] and
            all(len(r['gain'])==len(data['methods'])+1 and np.isfinite(r['gain']).all()
                for r in result['rooms']),'Output')
    return dict(unit=u,sample=1,rows=[dict(fold=k,screened=True,scored='hold' not in result)],
        limit='One whole-meeting fold. No participant publication or protected result.')
