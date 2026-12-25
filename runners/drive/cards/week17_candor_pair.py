"""Home-only, lower-resolution CANDOR replication with the frozen W17 text model.

DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, a split speaker network or
target leakage biases gain in the positive direction. Under the alternative,
singleton centering can attenuate the effect. Restrict to repeated eligible
speakers and keep every connected speaker in one outer fold.
Verdict bands per arm, exhaustive: refuse custody, linkage or replay failures.
Suppress sparse, unsupported and flat arms. Retain only gated descriptive
contrasts on W. No reportable scalar leaves this operator.
"""
from pathlib import Path
from collections import Counter
import os
import numpy as np
from runners.stage14.common import REPO,read,freeze,filehash,now,atomic
from .week15 import require,digest
from . import week17_candor_text as text,week17_ridge as model

voice,v,w=text.voice,text.v,text.w
PARENTS=voice.PARENTS
UNITS=['W17-DERIVE-candor']
DOC=w.DESIGN/'CANDOR_PAIR.md'
MEMORY,FORECAST=9,4400
NAMES=['change','arousal','how_enjoyable','i_like_you','you_like_me','i_think_your_status',
       'you_think_my_status','partner_liking','partner_status']


def inputs(u):
    require(u in UNITS,'Scope')
    d=v.auth.engineering(text.UNITS[0])
    return text.inputs(text.UNITS[0])+[DOC,Path(text.__file__),Path(model.__file__),
            REPO/'tests/test_week17_candor_pair.py',d/'COMPLETE.json',d/'CHECKS.json',d/'cell-text.json']


def ready():
    text.ready()
    d=v.auth.engineering(text.UNITS[0])
    cell=read(d/'cell-text.json')
    require(cell['data']['accepted'] and not cell['data']['release'] and
            digest(cell['data'])==cell['sha'],'Ordered source proof')


def targets(a,reverse):
    require(a.ndim==2 and a.shape[1]==8 and len(a)==len(reverse) and
            np.array_equal(reverse[reverse],np.arange(len(a))) and np.all(reverse!=np.arange(len(a))),
            'Partner alignment')
    return np.c_[a[:,1]-a[:,0],a[:,2:],a[reverse,4],a[reverse,6]]


def draw(gains,groups,seed):
    values=np.asarray(gains)
    _,idx=np.unique(groups,return_inverse=True)
    n=np.bincount(idx)
    sums=np.bincount(idx,weights=values)
    require(len(n)>=11 and np.isfinite(values).all(),'Bootstrap support')
    rng=np.random.default_rng(seed)
    draws=[]
    for _ in range(20):
        ids=rng.integers(len(n),size=(100,len(n)))
        scores=sums[ids].sum(1)/n[ids].sum(1)
        freq=np.bincount(ids[0],minlength=len(n))
        require(np.isclose(scores[0],(freq@sums)/(freq@n),rtol=1.e-10,atol=1.e-14),'Cluster draw')
        draws.extend(scores)
    lo,hi=np.quantile(draws,[.025,.975])
    if not hi>lo:
        return dict(hold='Flat')
    return dict(mean=float(values.mean()),low=float(lo),high=float(hi),draws=len(draws))


def partitions(panel,groups,folds):
    """Keep the entire connected component as a single categorical key."""
    def codes(labels):
        lookup={key:j for j,key in enumerate(sorted(set(labels)))}
        return np.fromiter((lookup[key] for key in labels),dtype=np.int64,count=len(labels))
    who=codes([a for _,a in panel])
    group=codes([groups[k] for k,_ in panel])
    fold=np.asarray([folds[k] for k,_ in panel])
    require(who.shape==group.shape==fold.shape==(len(panel),),'Scalar speaker, group and fold required')
    return who,group,fold


def select(mask,sp,g,fold):
    require(mask.ndim==1 and mask.shape==sp.shape==g.shape==fold.shape,'Misaligned grouping vectors')
    counts=Counter(sp[mask].tolist())
    ok=mask & np.array([counts[i]>=2 for i in sp])
    if ok.sum()<250 or len(set(sp[ok]))<11 or len(set(g[ok]))<11 or len(set(fold[ok]))!=5:
        return None
    for i in set(fold[ok]):
        require(not set(sp[ok&(fold==i)]) & set(sp[ok&(fold!=i)])
                and not set(g[ok&(fold==i)]) & set(g[ok&(fold!=i)]),'Crossed component')
    return ok


def evaluate(x,z,y,sp,g,fold,seed):
    ok=select(np.isfinite(y),sp,g,fold)
    if ok is None:
        return dict(hold='Insufficient repeated, connected support')
    if any(np.ptp(y[ok & (fold!=i)])==0 for i in set(fold[ok])):
        return dict(hold='Constant training target')
    gain,_,_,var,choices=model.speech(x[ok],z[ok],y[ok,None],sp[ok],g[ok],fold[ok])
    require((var>0).all() and np.isfinite(gain).all() and len(choices)==5,'Model variance')
    return draw(gain,g[ok],seed)


def fixture(u):
    require(u in UNITS,'Unknown unit')
    y=targets(np.arange(32.).reshape(4,8),np.array([1,0,3,2]))
    require(y.shape==(4,9) and np.all(y[:,0]==1) and y[0,7]==12 and y[0,8]==14,'Direction')
    sp=np.repeat(np.arange(150),2)
    panel=[(j,j//2) for j in range(300)]
    parts=partitions(panel,{j:('component',j//4) for j in range(300)},{j:j//4%5 for j in range(300)})
    require(all(np.array_equal(x,y) for x,y in zip(parts,(sp,sp//2,sp//2%5))),'Tuple key fixture')
    keep=select(np.ones(300,bool),*parts)
    require(keep.all() and select(np.arange(300)<249,sp,sp//2,sp//2%5) is None,'Support')
    return dict(folds=5,numeric=len(voice.ENDPOINTS),draws=2000,release=False)


def pass_once(d,encode,phase):
    import pyarrow as pa
    import pyarrow.parquet as pq
    root=Path(os.environ['SOUNDING_LINE_DATA_ROOT'])
    meter=v.wc.sealed.ReadBudget(root,maximum=v.wc.sealed.MAX_READ_BYTES//2)
    audio=voice.features(meter,d)
    support=Counter(p for (k,p),a in audio.items() if a is not None)
    lexical={}
    seen=set()
    for pair,line,seconds,good in text.read_sides(meter,d,'Local lexical model '+str(phase)):
        require(pair not in seen and pair in audio,'Voice linkage')
        seen.add(pair)
        if good and audio[pair] is not None and support[pair[1]]>=2:
            features=text.raw.view.lexical([dict(transcript=line)],seconds,encode)
            require(features.shape==(389,) and np.isfinite(features).all(),'Frozen text feature')
            lexical[pair]=features
    require(set(audio)==seen and len(seen)==3312,'Full-key coverage')
    atomic(d/'WORK.json',dict(at=now(),stage='Matched folds',passage=phase))
    data=v.checked(root,meter,'private/candor/processed/surveys/survey.parquet',v.c.EDITION)
    with pq.ParquetFile(pa.BufferReader(data)) as src:
        keys=voice.clock.KEYS
        allowed=keys+voice.ENDPOINTS
        table=src.read(columns=allowed,use_threads=False)
        require(table.column_names==allowed and table.num_rows==3312,'Restricted projection')
        people=list(zip(*(table[k].to_pylist() for k in keys),strict=True))
        require(v.c.structure(people)==read(v.c.SHAPE)['sizes'],'Connected roster')
        scores=np.column_stack([table[k].to_numpy(zero_copy_only=False).astype(float) for k in voice.ENDPOINTS])
        require(not np.isinf(scores).any(),'Invalid survey field')
    indices={p:j for j,p in enumerate(people)}
    require(len(indices)==len(people) and {(k,a) for k,a,b in people}==seen,'Key equality')
    reverse=np.array([indices[k,b,a] for k,a,b in people])
    outcomes=targets(scores,reverse)
    groups,folds,_=v.graph.link([(i,k,a,int(a>b),int(a<b)) for i,(k,a,b) in enumerate(people)])
    rows=[j for j,(k,a,b) in enumerate(people) if (k,a) in lexical]
    panel=[people[j][:2] for j in rows]
    require(panel,'No lexical support')
    who,g,f=partitions(panel,groups,folds)
    x=np.array([lexical[p] for p in panel])
    z=np.array([audio[p] for p in panel])
    out={}
    for j,label in enumerate(NAMES):
        atomic(d/'WORK.json',dict(at=now(),stage='Nested validation',passage=phase,step=j))
        out[label]=evaluate(x,z,outcomes[rows,j],who,g,f,17182700+j)
    return dict(results=out,charged=meter.charged,release=False)


def assemble(u,d,token,replay=False):
    v.c.home()
    p=d/'cell-paired-speech.json'
    if not replay:
        try:
            encode=text.raw.view.encoder()
            first=pass_once(d,encode,1)
            require(first==pass_once(d,encode,2),'Private replay mismatch')
            freeze(p,dict(review=token,data=first,sha=digest(first)))
        except Exception as e:
            lines=[str(t.lineno) for t in __import__('traceback').extract_tb(e.__traceback__)
                   if Path(t.filename).name.startswith('week')]
            raise RuntimeError('Home-only speech check '+str(lines)+' '+type(e).__name__) from None
    record=read(p)
    x=record['data']
    require(record['review']==token and record['sha']==digest(x) and set(x['results'])==set(NAMES)
            and not x['release'] and 0<2*x['charged']<=v.wc.sealed.MAX_READ_BYTES,'Private proof')
    return dict(unit=u,sample=1,rows=[dict(charged=2*x['charged'],passes=2,release=False)],
               limit='Home-only one-second measurements. Historical review required for any release.',
               status='held' if all('hold' in r for r in x['results'].values()) else 'descriptive')
