"""W17 DERIVE-2, paired four-channel acoustic controls at one and five seconds.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, a recurring partner
can inflate gains. Under the alternative, missing clock alignment can
hide transfer. Both partners and every repeat must stay together.
Verdict bands per arm, exhaustive: stop on changed custody, shapes,
variance or coverage. Drop methods above the null threshold. Keep all
remaining controls descriptive pending matched timing and support.
"""
from collections import Counter
from hashlib import sha256
from itertools import islice
import os
from pathlib import Path
import numpy as np
from runners.stage14.common import REPO,read,filehash,now,freeze,atomic
from .week15 import require,digest
from . import week17_dyad_control as c,week17_side_graph as graph

w,bank,gate=c.w,c.bank,c.gate
PARENTS=[w.HOLM,'DERIVE-2-cal','DERIVE-bind','SOCIAL-bind']
MEMORY,FORECAST=4,3000
DOC=w.DESIGN/'CALL_CONTROLS.md'
TEST=REPO/'tests/test_week17_call_control.py'
SUP=REPO/'tools/week17_call_slots.py'
SHAPE=w.STATE/'inspections'/'call4-private-geometry.json'
GRID={u.replace('-paired-','-call4-'):v for u,v in c.GRID.items()}
UNITS=list(GRID)
METHODS=(2,3,4,5,6,7,10,12,13)
EDITION='1002f2f06e2651180c38ed27c66145ca4f3a6fd8bb4833af351c76d2f6c45f39'


def home():
    meta=read(graph.CUSTODY)
    require(graph.host.machine()==meta['machine'] and
            meta['owner']==read(w.STATE/'T0.json')['owner'],'Home workstation required')


def source_code():
    return [Path(m.__file__) for m in (c,bank,bank.b,bank.m,bank.dyn,gate,graph,graph.host,
            graph.sources,graph.prior,graph.prior.bind,graph.sealed)]+[DOC,TEST,SUP,graph.CUSTODY]


def inputs(u):
    require(u in GRID,'Unknown clock part')
    return source_code()+[SHAPE]


def structure(keys):
    """Two independently reconstructed partitions. Keep sizes in packing order only."""
    pairs=set(keys)
    require(len(keys)==len(pairs) and all(a and b and a!=b and (k,b,a) in pairs
            for k,a,b in pairs),'Pair coverage')
    rows=[(i,k,a,int(a>b),int(a<b)) for i,(k,a,b) in enumerate(keys)]
    groups,assigned,_=graph.link(rows)
    counts=Counter(groups.values())
    sizes=sorted(counts.values(),reverse=True)
    require(sorted(Counter(assigned.values()).values())==sorted(pack_folds(sizes)[1]),'Fold loads')
    return sizes


def pack_folds(sizes):
    loads=[0]*5
    parts=[]
    for n in sizes:
        i=int(np.argmin(loads))
        loads[i]+=n
        parts.append(i)
    return np.array(parts),loads


def prime():
    """No survey outcomes. Hold all counts in the local private inspection."""
    home()
    for code in PARENTS:
        gate.authenticated(code)
    def pins():
        return [filehash(f) for f in source_code()+[Path(__file__)]]
    before=pins()
    if not SHAPE.exists():
        import pyarrow as pa
        import pyarrow.parquet as pq
        root=Path(os.environ['SOUNDING_LINE_DATA_ROOT'])
        require(root.is_absolute(),'Data root')
        meter=graph.sealed.ReadBudget(root)
        try:
            src=root/'private'/'candor'/'processed'/'surveys'/'survey.parquet'
            raw=meter.reserve(src).read_bytes()
            require(sha256(raw).hexdigest()==EDITION,'Source custody')
            cols=['conversation_id','user_id','partner_id']
            with pq.ParquetFile(pa.BufferReader(raw)) as f:
                frame=f.read(columns=cols,use_threads=False)
                require(frame.column_names==cols and all(c.null_count==0 for c in frame.columns),'Key schema')
                sizes=structure(list(zip(*(frame[k].to_pylist() for k in cols),strict=True)))
            require(sum(sizes)==1656 and min(sizes)>0 and before==pins(),'Roster or source drift')
        except Exception:
            raise ValueError('Private source held. Inspect workstation custody, key pairs and coverage.') from None
        freeze(SHAPE,dict(sizes=sizes,release=False,inputs=before,charged=meter.charged))
    record=read(SHAPE)
    if record['inputs']!=before:
        # Pre-score correction. Require the first key reader and design
        # exactly as archived and all other acquisition inputs unchanged.
        originals={Path(__file__):SHAPE.with_suffix('.pilot.py'),DOC:SHAPE.with_suffix('.pilot.md')}
        require(record['inputs']==[filehash(originals.get(p,p)) for p in source_code()+[Path(__file__)]]
                and record['inputs'][-1]==filehash(originals[Path(__file__)]),'Original pins')
    require(before==pins(),'Geometry provenance')
    return ready()


def layout():
    home()
    data=read(SHAPE)
    sizes=data['sizes']
    require(not data['release'] and 0<data['charged']<=graph.sealed.MAX_READ_BYTES
        and sizes==sorted(sizes,reverse=True) and min(sizes)>0 and sum(sizes)==1656,'Geometry')
    return np.repeat(np.arange(len(sizes)),2*np.array(sizes))[:,None]


def splits(ids):
    ns=np.bincount(ids[:,0])
    require((ns>0).all() and not (ns%2).any() and np.array_equal(ids[::2],ids[1::2]),'Partial call')
    part,loads=pack_folds(ns)
    require(min(loads)>0,'Empty test')
    row=part[ids[:,0]]
    return [(row!=i,row==i) for i in range(5)]


def ready():
    g=layout()
    bank.bind()
    state=read(gate.authenticated('DERIVE-2-cal')[0]/'RESULT.json')['decision']['methods']
    require(len(GRID)==20 and state['dialog1-M01']['status']=='DISQUALIFIED_ON_NULL'
       and all(state[f'dialog1-M{j:02d}']['status']=='CALIBRATED_NULL' for j in METHODS),'Earlier gate')
    for tr,te in splits(g):
        for t,v in bank.folds(g,tr,False):
            require(not (te & (t|v)).any() and not set(g[t,0]) & set(g[v,0]),'Inner split')
    return g


def estimate(src,ids,fold,methods,tick):
    outer=splits(ids)
    tr,te=outer[fold]
    require(not set(ids[tr,0])&set(ids[te,0]),'Call overlap')
    a=np.zeros((6,src["future"].shape[1]))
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
        for j,z in islice(add,13):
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
    for j,z in islice(add,13):
        if j in methods:
            second,first=divmod(int(losses[j].T.argmin()),6)
            scores.append(ref-cost(x[first]+z[second]))
    z=np.stack(scores,1)
    require(z.shape==(te.sum(),len(methods)+1) and np.isfinite(z).all(),'Coverage')
    labels,order,counts=np.unique(ids[te,0],return_inverse=True,return_counts=True)
    means=np.stack([np.bincount(order,weights=q)/counts for q in z.T],axis=1)
    return dict(labels=labels,counts=counts,means=means)


def pack(raw,y):
    n=len(raw)
    require(raw.shape==(n,16,4) and n%2==0 and y.shape==(n,4),'Call shape')
    peer=raw[np.arange(n)^1]
    return dict(history=raw,other=peer,future=y,role=np.sign(raw[:,-1,3]-peer[:,-1,3]),
        # Iterator passes M9 and M11. Neither placeholder contributes a score.
        ratings=raw[:,-1],appraisal=raw[:,-3],action=raw[:,-2])


def generate(g,label,dose,i):
    n=len(g)
    require(n%2==0 and np.array_equal(g[::2],g[1::2]),'Broken pair')
    tag=label.split('-')[1]
    r=np.random.default_rng(28122500+i+1000*['smooth','axes','k4','k8','k10','k14'].index(tag))
    k=2 if tag=='axes' else 4 if tag=='smooth' else int(tag[1:])
    angle=np.arange(4)*2*np.pi/4
    load=np.stack([np.sin(angle),np.cos(angle)]) if k==2 else np.linalg.qr(np.cos(np.pi*(np.arange(k)[:,None]+.5)*np.arange(4)/k))[0]
    # Connectedness controls splits. A radial shock spans one conversation,
    # never every conversation in its transitive speaker network.
    radial=np.repeat(np.sqrt(r.chisquare(4,size=(n//2,1,1))/4),2,axis=0)
    z=r.normal(size=(n,21,k))
    for t in range(1,21):
        z[:,t]=.73*z[:,t-1]+np.sqrt(1-.73**2)*z[:,t]
    x=(z@load+.25*bank.errors((n,21,4),r))/np.sqrt(1+.25**2)
    if dose:
        pulse=r.normal(size=(n,k))@load
        wash=r.normal(size=(n,k))@load
        def inject(x,b,w):
            return (x+w*b)/np.sqrt(1+w*w)
        x[:,13:15]=inject(x[:,13:15],pulse[:,None],1.8)
        x[:,8:16]=inject(x[:,8:16],wash[:,None],1.6)
        for h in (1,5):
            y=inject(x[:,15+h],pulse,dose*np.exp(-.8*(h-1)))
            x[:,15+h]=inject(y,wash[np.arange(n)^1],dose*(1-.83**h))
    observed=np.maximum(x/radial-.940964577235181,0.)
    observed[:,:,3]=observed[:,:,3]>0
    return observed


def panel(g,h,label,dose,i):
    x=generate(g,label,dose,i)
    data=pack(x[:,:16],x[:,15+h])
    out=[estimate(data,g,j,METHODS,lambda _:None) for j in range(5)]
    require(all('hold' not in r for r in out),'Common variance')
    idx=np.concatenate([r['labels'] for r in out])
    counts=np.concatenate([r['counts'] for r in out])
    gains=np.vstack([r['means'] for r in out])
    require(np.array_equal(np.sort(idx),np.arange(g.max()+1))
        and np.array_equal(counts,np.bincount(g[:,0])[idx]),'Coverage')
    return dict(index=i,mean=np.average(gains,axis=0,weights=counts).tolist(),
        equal=gains.mean(0).tolist(),floor=float((x[:,:16]==0).mean()),
        prefix=sha256(np.ascontiguousarray(x[:,:16],dtype='<f8').tobytes()).hexdigest())


def fixture(u):
    require(u in GRID,'Unknown grid')
    g=np.repeat(np.arange(16),4)[:,None]
    x=generate(g,'dialog1-k8-low',.35,3)
    y=generate(g,'dialog1-k8-high',.85,3)
    require(np.array_equal(x[:,:16],y[:,:16]) and not np.array_equal(x[:,20],y[:,20]),
            'Unpaired histories')
    m=pack(x[:,:16],x[:,16])
    require(np.array_equal(m['other'][::2],x[1::2,:16]) and
            np.array_equal(m['other'][1::2],x[::2,:16]),'Joint history')
    return dict(h=GRID[u][0],methods=list(METHODS),panels=200,paired=True)


def assemble(u,d,token,replay=False):
    h,label,dose=GRID[u]
    g=layout()
    rows=[]
    for k in range(0,200,5):
        f=d/f'cell-call-{k:03d}.json'
        if not replay:
            atomic(d/'WORK.json',dict(at=now(),panels=k,total=200))
            chunk=[panel(g,h,label,dose,i) for i in range(k,k+5)]
            freeze(f,dict(unit=u,review=token,data=chunk,sha=digest(chunk)))
        v=read(f)
        require(v['unit']==u and v['review']==token and v['sha']==digest(v['data']) and
            [r['index'] for r in v['data']]==list(range(k,k+5)),'Checkpoint')
        rows.extend(v['data'])
    means,equal=[np.array([z[k] for z in rows]) for k in ('mean','equal')]
    floor=float(np.mean([z['floor'] for z in rows]))
    require(means.shape==equal.shape==(200,len(METHODS)+1) and np.isfinite(means).all()
        and np.isfinite(equal).all() and .74<floor<.86 and len({v['prefix'] for v in rows})==200,'Panel completeness')
    return dict(unit=u,sample=200,rows=[dict(h=h,world=label,panels=200,methods=list(METHODS),
        calls=(means[:,1:]>=.005).sum(0).tolist(),balanced=(equal[:,1:]>=.005).sum(0).tolist(),
        histories=digest([r['prefix'] for r in rows]),mean=means.mean(0).tolist(),
        equal=equal.mean(0).tolist(),floor=floor,layout=filehash(SHAPE))],
        limit='Synthetic whole-component speech qualification. No human contrast or public vote.')
