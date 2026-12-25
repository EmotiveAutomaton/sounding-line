"""Two-way film holdouts for the registered DERIVE-2 prediction comparison.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: shared films or raters inflate transfer.
Target imputation or shifted clocks can shrink it. Fit on neither held factor.
Verdict bands per arm, exhaustive: hold missing crossings, stale or unqualified
inputs. Otherwise preserve every partition for the descriptive parent only.
"""
from pathlib import Path
from collections import defaultdict
from itertools import islice
import numpy as np

from runners.stage14.common import REPO,now,read,atomic,freeze,filehash
from .week15 import digest,require
from . import week17 as w,week17_gate as gate,week17_film as film
from . import week17_joint_records as auth

bank=film.bank
PARENTS=film.PARENTS
MEMORY,FORECAST=5,5400
UNITS=['W17-DERIVE-2-crossfilm-'+str(i+1) for i in range(9)]
KEYS='Standards Controlled Suddenly GoalsOther Stop Undo Oppose Care Command Anger Fear Sad Pride WarmHeartedness'.split()


def ready():
    film.ready()
    auth.engineering(film.UNITS[0])


def inputs(u):
    require(u in UNITS,'Scope')
    d=auth.engineering(film.UNITS[0])
    return [Path(x.__file__) for x in (film,bank,film.dyn,film.ridge,auth,gate)]+[
        w.DESIGN/'CROSSFILM.md',REPO/'tools/week17_companion_slots.py',
        REPO/'tests/test_week17_dialog_temporal.py',d/'COMPLETE.json',d/'CHECKS.json',d/'cell-index.json']


def masks(units,ok,nfilm,nworker):
    """Exclude both strips from training. Predict on the actual intersection."""
    levels=[]
    for i,n in enumerate((nfilm,nworker)):
        unique=np.unique(units[ok,i])
        require(len(unique)>=n,'Insufficient groups')
        levels.append([np.isin(units[:,i],unique[k::n]) for k in range(n)])
    seen=np.zeros(len(units),int)
    for a in levels[0]:
        for b in levels[1]:
            train=ok & ~a & ~b
            test=ok & a & b
            require(test.any() and train.sum()>15 and all(not set(units[train,j])&set(units[test,j])
                    for j in (0,1)),'Crossed leakage')
            seen+=test
            yield train,test
    require(np.array_equal(seen,ok.astype(int)),'Unassigned rows')


def paths(x,t,h):
    y,b,z,extra=bank.paths(x,t,h)
    return y,b,z,islice(extra,10)


def predict(data,keys,part,progress):
    pairs=list(masks(keys,np.ones(len(keys),bool),3,3))
    outer,test=pairs[part]
    loss=np.zeros((10,6,6))
    base=np.zeros((6,data['future'].shape[1]))
    axes=np.zeros(6)
    for k,(training,validation) in enumerate(masks(keys,outer,3,2)):
        progress(k)
        y,r,a,extra=paths(data,training,validation)
        error=y-r
        base+=np.square(error).sum(1)
        axes+=np.square(y-a).sum((1,2))
        sse=np.square(error).sum((1,2))
        for j,z in extra:
            loss[j-1]+=sse[:,None]+np.square(z).sum((1,2))-2*error.reshape(6,-1)@z.reshape(6,-1).T
    progress(6)
    best=int(base.sum(1).argmin())
    variance=base[best]/outer.sum()
    require(np.isfinite(loss).all() and np.min(variance)>1.e-12,'Scale')
    y,r,a,extra=paths(data,outer,test)
    def cost(z):
        return (2.5*np.log1p(np.square(y-z)/(2*variance))).mean(1)
    ref=cost(r[best])
    gains=[ref-cost(a[axes.argmin()])]
    for j,z in extra:
        b,c=divmod(int(loss[j-1].T.argmin()),6)
        gains.append(ref-cost(r[c]+z[b]))
    g=np.stack(gains,1)
    require(g.shape==(test.sum(),11) and np.isfinite(g).all(),'Output')
    out=[]
    for k in np.unique(keys[test],axis=0):
        mask=(keys[test]==k).all(1)
        out.append(dict(panel=k.tolist(),n=int(mask.sum()),totals=g[mask].sum(0).tolist()))
    return out

def color(blocks,n):
    """Constrained three-coloring using incidence only. No responses."""
    blocks=sorted({tuple(sorted(b)) for b in blocks})
    require(all(len(b)>=3 for b in blocks),'No complete rater design')
    by=[[] for _ in range(n)]
    for j,row in enumerate(blocks):
        for i in row:
            by[i].append(j)
    rng=np.random.default_rng(171605)
    # Min-conflict recoloring with deterministic restarts. Require exact coverage.
    for trial in range(64):
        assignment=np.arange(n)%3
        rng.shuffle(assignment)
        for step in range(100):
            holes=[(row,g) for row in blocks for g in range(3) if all(assignment[i]!=g for i in row)]
            if not holes:
                return assignment
            row,g=holes[rng.integers(len(holes))]
            def penalty(k):
                old=assignment[k]
                return sum(1 for j in by[k] if sum(assignment[t]==old for t in blocks[j])==1)-sum(
                    1 for j in by[k] if not any(assignment[t]==g for t in blocks[j]))
            ix=min(row,key=lambda k:penalty(k)+rng.uniform(-.6,.6))
            assignment[ix]=g
    raise ValueError('No full crossed coverage, inspect rater incidence')


def panel(key,who):
    # The negative marker is outside 0..100. Leave a gap instead of clipping it.
    raw=np.stack([v for i,v in key if who[i]])
    keep=np.isfinite(raw)&(raw>=0)&(raw<=100)
    n=keep.sum(0)
    return np.divide(np.where(keep,raw,0.).sum(0),n,out=np.full(len(n),np.nan),where=n>0)


def matrix():
    d=auth.engineering(film.UNITS[0])
    cells=[]
    for j in range(14):
        x=read(d/('cell-film-%02d.json'%j))['records']
        data=defaultdict(list)
        for i,(field,v) in x:
            if field in KEYS:
                data[field].append((i,np.asarray(v,float)))
        cells.append([data[k] for k in KEYS])
    group=color([[i for i,_ in item] for rows in cells for item in rows],44)
    history=[]
    target=[]
    keys=[]
    for i,rows in enumerate(cells):
        for part in range(3):
            mat=np.stack([panel(item,group==part) for item in rows],axis=1)
            end=np.arange(15,len(mat)-5)
            x=mat[end[:,None]+np.arange(-15,1)]
            y=mat[end+5,9:14]
            valid=np.isfinite(x).all((1,2))&np.isfinite(y).all(1)
            require(valid.sum()>=16,'Insufficient windows')
            history.append(x[valid])
            target.append(y[valid])
            keys.extend([[i,part]]*int(valid.sum()))
    raw=np.concatenate(history)
    latest=raw[:,-1]
    return (dict(history=raw,appraisal=latest[:,:4],action=np.c_[latest[:,4:6].mean(1),latest[:,6:9]],
                 future=np.concatenate(target)),np.array(keys),digest(group.tolist()))


def fixture(u):
    require(u in UNITS,'Fold')
    keys=np.repeat(np.array(list(np.ndindex(14,3))),10,axis=0)
    for tr,te in masks(keys,np.ones(len(keys),bool),3,3):
        list(masks(keys,tr,3,2))
    return dict(crossed=9,predict=5,items=14)


def assemble(u,d,token,replay=False):
    path=d/'cell-held.json'
    if not replay:
        ready()
        x,k,groups=matrix()
        def tick(step):
            atomic(d/'WORK.json',dict(at=now(),step=step,total=7))
        rows=predict(x,k,UNITS.index(u),tick)
        data=dict(rows=rows,groups=groups,scope='film5')
        freeze(path,dict(unit=u,token=token,data=data,sha=digest(data)))
    r=read(path)
    a=r['data']
    require(r['unit']==u and r['token']==token and r['sha']==digest(a),'Replay')
    for row in a['rows']:
        require(len(row['totals'])==11 and np.isfinite(row['totals']).all() and row['n']>=16,'Missing gain')
    return dict(unit=u,sample=sum(k['n'] for k in a['rows']),rows=[dict(verified=True)],
                limit='One held-film and held-rater block. No partition, rater or per-film release.')
