"""DERIVE-2, missing measurements on the original held call clock.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, unequal observation masks can favor the extra block and inflate gain. Under the alternative, lost channels attenuate recovery. Failure direction: upward bias under either null disqualifies a method above ten calls per 200. Downward attenuation weakens sensitivity. Test both directions on the fixed masks with identical forecasts and eligibility.
Verdict bands per arm, exhaustive: stop on provenance, fold or support drift. Hold a degenerate scale. Exclude every method failing either null under either weighting. No human fit or export in this block.
"""
from itertools import islice
from hashlib import sha256
from pathlib import Path
import os

import numpy as np
from scipy.special import ndtr
from runners.stage14.common import REPO, now, read, filehash, freeze, atomic
from .week15 import digest, require
from . import week17_call_signal as signal, week17_call_support as support

c=signal.c
bank=c.bank
w=c.w
PARENTS=c.PARENTS
MEMORY,FORECAST=5,4800
UNITS=[f'W17-DERIVE-2-observed-bank-{i}' for i in range(5)]
DOC=w.DESIGN/'CALL_OBSERVED.md'
TEST=REPO/'tests/test_week17_observed_bank.py'
SUP=REPO/'tools/week17_observed_slots.py'
GRID=list(c.GRID.values())


def metadata():
    return Path(os.environ['SOUNDING_LINE_DATA_ROOT'])/'_handoffs/repo-requests/DC-20261225-W17-DERIVE-2-CANDOR/RETURN.md'


def inputs(u):
    require(u in UNITS,'Unknown mask partition')
    d=w.RAW/support.UNIT
    return (support.inputs(support.UNIT)+[Path(support.__file__),DOC,TEST,SUP,metadata()]
            +[d/n for n in ('cell-support.json','COMPLETE.json','COST.json','CHECKS.json','RESULT.json','RESERVATION.json')])


def ready():
    c.home()
    require(metadata().is_absolute() and filehash(metadata())=='8027ad8f46c8f21df31fb8ff49e6fb120168e5de40659ece2c457376e61727b9','Changed handoff')
    support.original()
    d=signal.auth.engineering(support.UNIT)
    mask=read(d/'cell-support.json')
    require(not mask['release'] and mask['support']['history'] and not any(mask['support']['infinite'])
            and (mask['support']['first'] or mask['support']['fifth']), 'Different missingness')
    keep=signal.ready()
    require(set(keep)=={'1','5'} and any(keep.values()) and len(GRID)==len(set(GRID))==20, 'Selection')
    return keep


def paths(src,t,v):
    """Return zero *loss contribution* only where an outcome is absent."""
    raw=src['history']
    avail=np.isfinite(raw)
    require(avail[:,:,3].all() and avail[t].any((0,1)).all(), 'History support')
    # An unavailable predictor contributes no centered evidence. Retain its
    # indicator in the shared baseline, including availability of the partner.
    means=np.nanmean(raw[t],axis=(0,1))
    scale=np.nanstd(raw[t],axis=(0,1))
    z=np.divide(raw-means,np.where(scale>1.e-10,scale,1.),out=np.zeros_like(raw),where=avail)
    features=ndtr(z)
    features[:,:,3]=raw[:,:,3]
    flags=np.c_[avail[:,-1,:3],avail[:,:,:3].mean(1)]
    common=np.c_[flags,flags[np.arange(len(flags))^1]]
    x=bank.m.scale(np.c_[features[:,-1],common],t)
    axes=bank.dyn.coordinates(bank.m.scale(features[:,-1],t),t,2)
    dual=bank.m.scale(np.c_[axes,common],t)
    y=src['future']
    ok=np.isfinite(y)
    require(ok[:,3].all() and np.all(ok[t].sum(0)>10) and np.all(ok[v].sum(0)>10),'Channel coverage')
    mu=np.nanmean(y[t],axis=0)
    sd=np.nanstd(y[t],axis=0)
    residual=np.divide(y-mu,np.where(sd>1.e-10,sd,1.),out=np.zeros_like(y),where=ok)
    def predict(a):
        pred=np.zeros((6,int(v.sum()),4))
        for j in range(4):
            fit=t & ok[:,j]
            test=v & ok[:,j]
            path=bank.m.ridgepath(a-a[fit].mean(0),residual[:,j:j+1],fit,test)
            pred[:,ok[v,j],j]=path[:,:,0]
        return pred
    def additions():
        data=c.pack(features,residual)
        project=np.linalg.pinv(x[t],rcond=1.e-9)
        for j,a in islice(bank.dyn.features(data,t),13):
            if j in c.METHODS:
                a=bank.m.scale(a,t)
                a-=x@(project@a[t])
                a[:,a[t].std(0)<1.e-8]=0
                yield j,predict(bank.m.scale(a,t))
    return residual[v],predict(x),predict(dual),additions()


def estimate(src,ids,fold,methods,tick):
    outer=c.splits(ids)
    tr,te=outer[fold]
    require(not set(ids[tr,0])&set(ids[te,0]),'Call overlap')
    a=np.zeros((6,src["future"].shape[1]))
    b=np.zeros(6)
    losses={j:np.zeros((6,6)) for j in methods}
    for i,(t,v) in enumerate(bank.folds(ids,tr,False)):
        require(not set(ids[t,0])&set(ids[v,0]) and not np.any(te&(v|t)),'Inner overlap')
        tick(i)
        y,x,two,add=paths(src,t,v)
        e=y-x
        a+=np.square(e).sum(1)
        b+=np.square(y-two).sum((1,2))
        sq=np.square(e).sum((1,2))
        for j,z in islice(add,13):
            if j in methods:
                losses[j]+=sq[:,None]+np.square(z).sum((1,2))-2*e.reshape(6,-1)@z.reshape(6,-1).T
    tick(3)
    k=int(a.sum(1).argmin())
    var=a[k]/np.isfinite(src['future'][tr]).sum(0)
    require(np.isfinite(a).all() and np.isfinite(b).all() and np.isfinite(list(losses.values())).all(),'Selection')
    if np.any(var<=1.e-12):
        return dict(hold='Degenerate common variance')
    y,x,two,add=paths(src,tr,te)
    def cost(p):
        return 2.5*np.log1p(np.square(y-p)/(2*var)).sum(1)/np.isfinite(src['future'][te]).sum(1)
    ref=cost(x[k])
    scores=[ref-cost(two[b.argmin()])]
    for j,z in islice(add,13):
        if j in methods:
            second,first=divmod(int(losses[j].T.argmin()),6)
            scores.append(ref-cost(x[first]+z[second]))
    z=np.stack(scores,1)
    require(z.shape==(te.sum(),len(methods)+1) and np.isfinite(z).all(),'Coverage')
    labels,order,counts=np.unique(ids[te,0],return_inverse=True,return_counts=True)
    means=np.stack([np.bincount(order,weights=q)/counts for q in z.T],axis=1)
    return dict(labels=labels,counts=counts,means=means)



class Validated:
    """A valid element with a nonfinite payload is a producer inconsistency."""
    def __init__(self,source):
        self.source=source
        self.schema_arrow=source.schema_arrow

    def iter_batches(self,**kwargs):
        import pyarrow as pa
        import pyarrow.compute as pc
        for batch in self.source.iter_batches(**kwargs):
            for col in batch.columns[3:]:
                if pa.types.is_floating(col.type):
                    require(pc.all(pc.fill_null(pc.is_finite(col),True)).as_py(),'Non-null nonfinite value')
            yield batch


def measure(ids):
    clock=signal.clock

    import pyarrow as pa
    import pyarrow.parquet as pq
    c.home()
    root = Path(os.environ['SOUNDING_LINE_DATA_ROOT'])
    require(root.is_absolute(), 'Archive path')
    meter = c.graph.sealed.ReadBudget(root, maximum=c.graph.sealed.MAX_READ_BYTES//2)

    def source(relative, expected):
        data = meter.reserve(root/'private'/relative).read_bytes()
        require(sha256(data).hexdigest() == expected, 'Changed edition')
        return pa.BufferReader(data)

    try:
        with pq.ParquetFile(source('candor/processed/surveys/survey.parquet',c.EDITION)) as f:
            frame = f.read(columns=clock.KEYS, use_threads=False)
            require(frame.column_names == clock.KEYS and not any(v.null_count for v in frame.columns),
                    'Key columns')
            pairs = list(zip(*(v.to_pylist() for v in frame.columns),strict=True))
            require(c.structure(pairs) == read(c.SHAPE)['sizes'], 'Component support')
        with pq.ParquetFile(source('candor-w16-acoustics/prosody_seconds.parquet',clock.AUDIO)) as f:
            index = signal.schedule(pairs,clock.decode(f),ids)
            x = signal.extract(Validated(f),index)
        require(meter.charged == read(w.RAW/clock.UNITS[0]/'cell-alignment.json')['charged'],
                'Byte accounting')
    except Exception:
        raise ValueError('Home-only call read held. Check custody, channel types, keys and timing on W.') from None
    require(support.classify(x)==read(w.RAW/support.UNIT/'cell-support.json')['support'],
            'Mask provenance')
    return x,meter.charged

def partition(i):
    require(0<=i<5,'Unknown partition')
    return range(i*40,(i+1)*40)


def panel(ids,mask,h,label,dose,i):
    # Reuse the original invented world exactly. Change only its observation masks and estimator.
    values=c.generate(ids,label,dose,i)
    prefix=sha256(np.ascontiguousarray(values[:,:16],dtype='<f8').tobytes()).hexdigest()
    values[~mask]=np.nan
    data=c.pack(values[:,:16],values[:,15+h])
    out=[estimate(data,ids,j,c.METHODS,lambda _:None) for j in range(5)]
    if any('hold' in z for z in out):
        return dict(index=i,prefix=prefix,hold='Unstable scale')
    labels=np.concatenate([r['labels'] for r in out])
    counts=np.concatenate([r['counts'] for r in out])
    require(np.array_equal(np.sort(labels),np.arange(ids.max()+1)) and
            np.array_equal(counts,np.bincount(ids[:,0])[labels]),'Missing component')
    v=np.vstack([r['means'] for r in out])
    return dict(index=i,prefix=prefix,mean=np.average(v,axis=0,weights=counts).tolist(),
                equal=v.mean(0).tolist())


def fixture(u):
    i=UNITS.index(u)
    g=np.repeat(np.arange(35),4)[:,None]
    x=c.generate(g,'dialog1-k8-low',.35,4)
    x[::3,::2,:2]=np.nan
    x[1::4,3::4,2]=np.nan
    tr,te=c.splits(g)[1]
    def prediction():
        y,b,a,f=paths(c.pack(x[:,:16],x[:,16]),tr,te)
        return [a,b]+[v for _,v in f]
    before=prediction()
    x[te,16:]+=5
    require(len(before)==11 and all(np.array_equal(y,q) and np.isfinite(q).all()
            for y,q in zip(before,prediction(),strict=True)), 'Held target leakage')
    require(np.all(before[1][:,~np.isfinite(x[te,16])]==0),'Missing outcome was scored')
    return dict(part=i,checked=True,first=partition(i).start,last=partition(i).stop-1)


def assemble(u,d,token,replay=False):
    part=UNITS.index(u)
    idx=partition(part)
    rows=[]
    if not replay:
        ids=c.layout()
        x,charged=measure(ids)
        mask=np.isfinite(x)
        del x
        require(mask[:,:,3].all() and 0<charged<=c.graph.sealed.MAX_READ_BYTES//2,'Charge or mask')
        freeze(d/'cell-usage.json',dict(charged=charged,unit=u,review=token,release=False))
    usage=read(d/'cell-usage.json')
    require(usage['unit']==u and usage['review']==token and not usage['release']
            and usage['charged']==read(w.RAW/support.UNIT/'cell-support.json')['charged'],'Mask read')
    prefix={}
    for j,(h,label,dose) in enumerate(GRID):
        items=[]
        for i in range(idx.start,idx.stop,5):
            path=d/f'cell-grid-{j:02d}-{i:03d}.json'
            if not replay:
                atomic(d/'WORK.json',dict(at=now(),completed=j*40+i-idx.start,total=800))
                result=[panel(ids,mask,h,label,dose,k) for k in range(i,i+5)]
                freeze(path,dict(unit=u,review=token,grid=j,rows=result,sha=digest(result)))
            obj=read(path)
            require(obj['unit']==u and obj['review']==token and obj['grid']==j
                    and digest(obj['rows'])==obj['sha'] and
                    [r['index'] for r in obj['rows']]==list(range(i,i+5)),'Changed panel')
            items.extend(obj['rows'])
        key=label.split('-')[1]
        check=digest([r['prefix'] for r in items])
        require(check==prefix.setdefault(key,check),'Unpaired history')
        valid=[r for r in items if 'hold' not in r]
        row=dict(h=h,label=label,dose=dose,n=len(items),held=len(items)-len(valid),prefix=check)
        for field in ('mean','equal'):
            a=np.array([r[field] for r in valid],float).reshape(-1,1+len(c.METHODS))
            require(np.isfinite(a).all(),'Nonfinite gain')
            row[field]=dict(calls=(a[:,1:]>=.005).sum(0).tolist(),total=a.sum(0).tolist())
        rows.append(row)
    require(len(rows)==20 and len(set(prefix.values()))==6,'Grid incomplete')
    return dict(unit=u,sample=800,rows=rows,limit='Private synthetic sensitivity only. Join all five parts before qualification.')
