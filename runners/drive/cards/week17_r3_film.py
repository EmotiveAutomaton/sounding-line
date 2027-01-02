"""W17 R3 itemwise film and viewer transfer with exact delete-five enumeration.
DESIGN CHECK (2026-12-28)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null a reused viewer or evaluator can inflate transfer.
Under the alternative a lost origin can dilute a five-second response. Test exact moments and excluded strips.
The failure direction is false support through leakage or loss of real support
through omission. Preserve all holds, failures, costs and original assignments.
Verdict bands per arm, exhaustive: reject missing or altered support and hold
disagreement. A complete match qualifies for review only. No release here.
"""
import hashlib
import json
from itertools import combinations, islice
from math import comb
from pathlib import Path
import numpy as np
from runners.stage14.common import read
from . import week17_film as film, week17_episode as event, week17_joint_records as auth
from .week15 import require, digest

SCHEMA='d76973c0fe57a8f0a84a52b54aef2c7fbd733ed1826bb86d6883dad7e32dbca1'
DRAWS=comb(44,5)


def columns():
    src=film.inventory(0)
    matches=[k for k in src if k.startswith('derivatives/Annot_') and k.endswith('_stim.json')]
    require(len(matches)==14,'Need all sidecars')
    names=set()
    for key in matches:
        rec=json.loads(film.load(src,key))
        require(rec['SamplingFrequency']==1 and rec['StartTime']==0,'Incorrect clock')
        names.add(tuple(rec['Columns']))
    order,=names
    require(len(set(order))==len(order)==50 and
            hashlib.sha256('|'.join(order).encode()).hexdigest()==SCHEMA,'Provider item roster')
    return order


def inputs():
    files=[Path(m.__file__) for m in (film,event,auth,film.bank,film.dyn,film.ridge)]
    for u in [film.UNITS[0],*event.UNITS]:
        d=auth.engineering(u)
        files.extend([d/'COMPLETE.json',d/'CHECKS.json',*d.glob('cell-*.json')])
    return files+[film.w.DESIGN/n for n in ('FILM.md','STIMULUS.md','TRANSFER.md')]


def waves():
    from collections import defaultdict
    series=defaultdict(list)
    seen=set()
    n=0
    for u in event.UNITS:
        d=auth.engineering(u)
        f=read(d/'cell-stimulus.json')
        a=f['data']
        require(f['unit']==u and digest(a)==f['sha'] and sum(a['coverage'].values())==a['expected'],
                'Clock inventory')
        n+=a['expected']
        for viewer,movie,rows in a['records']:
            key=movie,viewer
            require(key not in seen and 0<=viewer<30,'Duplicate viewer')
            seen.add(key)
            y=np.array(rows,dtype=float)
            require(np.isfinite(y).all() and np.all(np.diff(y[:,0])>0)
                    and np.all(y[:,0]==y[:,0].astype(int)),'Event time')
            series[movie].append((viewer,y))
    require(n==418 and set(series)==set(range(14)),'Aligned stimuli')
    return series


def patterns(ids,draws):
    # A film/item has at most six original contributors. Only its local subset matters.
    return (draws[:,ids].astype(np.int16) @ (1<<np.arange(len(ids)))).astype(np.uint8)


def deletion_batches(n=44,d=5,batch=4096):
    source=combinations(range(n),d)
    while True:
        take=list(islice(source,batch))
        if not take:
            break
        mask=np.zeros((len(take),n),bool)
        mask[np.arange(len(take))[:,None],np.array(take)]=True
        yield mask


def moments(traces,viewers):
    """Per subset and held viewer third: mass, sum x, sum x², sum y, sum xy."""
    k=len(traces)
    require(3<=k<=6 and len(set(v for v,_ in viewers))>=11,'Source support')
    raw=np.asarray(traces,float)
    valid=np.isfinite(raw)&(raw>=0)&(raw<=100)
    sufficient=np.zeros((1<<k,3,9))
    for key in range(1<<k):
        keep=valid & ((key & (1<<np.arange(k)))==0)[:,None]
        den=keep.sum(0)
        x=np.where(keep,raw,0.).sum(0)/np.maximum(den,1)
        histories=np.convolve((den>0).astype(int),np.ones(16,int),'full')[:len(x)]==16
        for viewer,y in viewers:
            end=y[:,0].astype(int)-5
            ok=(end>=15)&(end<len(x))
            good=ok & histories[np.clip(end,0,len(x)-1)]
            z=x[end[good]]
            target=y[good,1:]
            sufficient[key,viewer%3]+=np.r_[len(z),z.sum(),z@z,target.sum(0),z@target]
    return sufficient


def compare(train,test):
    """Separate scalar OLS forecast per channel. Gain over the training mean in squared units."""
    n,s,q=train[...,:3].transpose(2,0,1)
    v=n[...,None]
    y,xy=train[...,3:6],train[...,6:9]
    a,b,c=test[...,:3].transpose(2,0,1)
    safe=np.maximum(n,1)
    ss=q-s*s/safe
    ok=(n>1)&(ss>1.e-10)&(a>0)
    mu=s/safe
    avg=y/np.maximum(v,1)
    beta=(xy-mu[...,None]*y)/np.where(ok,ss,1)[...,None]
    cross=(test[...,6:]-mu[...,None]*test[...,3:6]-
           (b-a*mu)[...,None]*avg)
    total=2*beta*cross-beta**2*(c-2*b*mu+a*mu**2)[...,None]
    require(np.isfinite(total).all(),'Unstable moment')
    return np.where(ok[...,None],total/np.maximum(a,1)[...,None],0),ok


def sweep(lookups,tick):
    # Axis order: deletion, film, held viewer third, moment.
    require(len(lookups)==14,'Missing film')
    count=0
    accepted=np.zeros(14,np.int64)
    avg=np.zeros((14,3))
    squares=np.zeros_like(avg)
    for mask in deletion_batches():
        x=np.stack([table[patterns(ids,mask)] for ids,table in lookups],axis=1)
        z=x.sum(axis=2,keepdims=True)-x
        train=z.sum(axis=1,keepdims=True)-z
        adequate=(x[...,0]>0).all(axis=(1,2))
        score=np.zeros((len(x),14,3))
        for j in range(3):
            value,ok=compare(train[:,:,j],x[:,:,j])
            adequate &= ok.all(axis=1)
            score+=value/3
        accepted+=adequate.sum()
        avg+=score[adequate].sum(axis=0)
        squares+=(score[adequate]**2).sum(axis=0)
        count+=len(x)
        if count%65536==0:
            tick('delete five',count)
    require(count==DRAWS,'Lost deletion')
    return dict(attempted=count,complete=accepted.tolist(),sum=avg.tolist(),squared=squares.tolist())


def run(index,tick):
    film.ready()
    names=columns()
    ann=auth.engineering(film.UNITS[0])
    viewers=waves()
    result={}
    for name in names[5*index:5*index+5]:
        tables=[]
        for j in range(14):
            rec=read(ann/('cell-film-%02d.json'%j))
            require(rec['film']==j and rec['sha']==digest(rec['records']),'Rater input')
            pairs=sorted((i,a) for i,(k,a) in rec['records'] if k==name)
            ids,values=zip(*pairs)
            require(len(ids)==len(set(ids)) and 0<=min(ids)<=max(ids)<44,'Ambiguous rater')
            tables.append((list(ids),moments(values,viewers[j])))
        result[name]=sweep(tables,tick)
    require(len(result)==5,'Incomplete item block')
    return dict(index=index,items=result,release=False)


def fixture():
    masks=np.vstack(list(deletion_batches(8,3,9)))
    require(len(np.unique(masks,axis=0))==56 and np.all(masks.sum(1)==3),'Deletion coverage')
    require(patterns([0,1,2],masks)[0]==7 and patterns([0,1,2],masks)[-1]==0,'Deletion mapping')
    a=np.arange(24.)
    values=np.column_stack([a+5,2*a,3*a,4*a])
    table=moments([a,a,a],[(k,values) for k in range(12)])
    require(np.all(table[0,:,0]==36) and np.all(table[7]==0),'History support')
    train=table[0,0][None,None]
    score,ok=compare(train,train)
    require(ok.all() and np.allclose(score[0,0],np.array([4,9,16])*np.var(a[15:])),'Direct forecast')
    return True
