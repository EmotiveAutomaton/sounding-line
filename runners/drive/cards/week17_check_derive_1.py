"""CHECK17-DERIVE-1 independent raw graph, projection, SVD fits and paired draw reconstruction.DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.

"""
from pathlib import Path
from collections import defaultdict
import hashlib
import numpy as np
import pandas as pd
from scipy import linalg
from runners.stage14.common import read,freeze,filehash
from .week15 import require,digest
from . import week17_gate as gate,week17_voice_readout as raw

ALPHA=np.array([np.inf,1000,250,50,10,1])


def inputs(u):
    return gate.protocol()+raw.inputs()+[Path(gate.__file__),Path(raw.__file__)]


def roster():
    f,mt,ma=raw.sources()
    ids=pd.read_csv(f,dtype=str,usecols=['file_id'])['file_id'].tolist()
    edges=defaultdict(set)
    speaker={}
    for key in ids:
        v,s,i,p=key.split('_')
        person=(v[1:],p[1:])
        session=('session',v[1:],s[1:])
        edges[session].add(person)
        edges[person].add(session)
        speaker[key]=person
    classes={}
    for key in edges:
        if key in classes:
            continue
        connected=set()
        pending=[key]
        while pending:
            node=pending.pop()
            if node in connected:
                continue
            connected.add(node)
            pending.extend(edges[node]-connected)
        label=min(k for k in connected if len(k)==3)
        classes.update(dict.fromkeys(connected,label))
    mapping={}
    pairs=defaultdict(set)
    for root in [ma,mt]:
        for v in read(root)['files']:
            p=Path(v['path'])
            t=p.parent.name
            if p.name.startswith('._') or t not in ('1P-IS','transcript','audio','vad'):
                continue
            require((t,p.stem) not in mapping,'Nonunique raw key')
            mapping[t,p.stem]=v
            if t=='vad':
                pairs[p.stem[:-len(p.stem.split('_')[-1])]].add(p.stem)
    items=sorted(key for tag,key in mapping if tag=='1P-IS')
    require(len(items)==491,'Census')
    labels={key:classes[speaker[key]] for key in items}
    loads=defaultdict(int)
    for label in labels.values():
        loads[label]+=1
    position=np.zeros(5,dtype=int)
    assigned={}
    for label in sorted(loads,key=lambda g:(-loads[g],hashlib.sha256(repr(g).encode()).digest())):
        j=int(position.argmin())
        assigned[label]=j
        position[j]+=loads[label]
    out=[]
    for key,label in labels.items():
        if not all(mapping.get((t,key),{}).get('bytes',0)>0 for t in ('1P-IS','audio','transcript','vad')):
            continue
        partner,=pairs[key[:-len(key.split('_')[-1])]]-{key}
        require(classes[speaker[partner]]==label,'Wrong component')
        if mapping['vad',partner]['bytes']:
            out.append((key,speaker[key],label,assigned[label],partner))
    require(out and sum(k=='audio' for k,side in mapping)==129370,'Wrong audio edition')
    return mapping,out


def joined():
    mapping,items=roster()
    _,meta,audio=raw.sources()
    encode=raw.view.encoder()
    axes=raw.axes(encode)
    seen=defaultdict(list)
    def extract(name,k):
        v=mapping[name,k]
        f=(raw.bind.BASE/v['path']).resolve()
        expected=audio.parent if name=='audio' else meta.parent
        require(f.is_relative_to(expected.resolve()) and f.stat().st_size==v['bytes'],'Wrong path')
        data=f.read_bytes()
        require(hashlib.sha256(data).hexdigest()==v['sha256'],'Bad file digest')
        return raw.view.audio(data) if name=='audio' else raw.view.lines(data)
    for k,p,g,j,other in items:
        row=raw.measure(extract('1P-IS',k),extract('transcript',k),extract('vad',k),extract('vad',other),
                        extract('audio',k),encode,axes)
        if row is not None:
            seen[p].append((k,p,g,j,*row))
    return sorted(row for batch in seen.values() if len(batch)>1 for row in batch)


def standard(x,train):
    value=x-x[train].mean(0)
    rms=np.sqrt((value[train]**2).mean(0))
    rms[rms<=1e-10]=1.
    return value/rms


def paths(text,voice,y,train,test):
    # Fit the feature basis, projected nuisance space and canonical directions from scratch.
    dense=text[:,:-5]-text[train,:-5].mean(0)
    directions=linalg.svd(dense[train],full_matrices=False,lapack_driver='gesvd')[2][:16].T
    x=standard(np.hstack((text[:,-5:],dense@directions)),train)
    def residual(v):
        return v-x@linalg.pinv(x[train],rtol=1.e-9)@v[train]
    z=standard(residual(standard(voice,train)),train)
    target=y-y[train].mean(0)
    def decorrelation(a):
        val,vec=linalg.eigh(np.eye(a.shape[1])+a[train].T@a[train])
        return (vec/np.sqrt(val))@vec.T
    root=decorrelation(z)
    cov=root@z[train].T@target[train]@decorrelation(target)
    u=linalg.svd(cov,full_matrices=True,lapack_driver='gesvd')[0][:,:2]
    add=np.hstack([z,(z@root@u)*x[:,2:3]])
    add=standard(residual(add-add[train].mean(0)),train)
    def ridge(a):
        u,s,vh=linalg.svd(a[train],full_matrices=False,lapack_driver='gesvd')
        left=a[test]@vh.T
        right=u.T@target[train]
        return np.array([(left*(s/(s*s+alpha)))@right for alpha in ALPHA])
    return ridge(x),ridge(add),target[test]


def score(rows):
    names,sp,cl,f,t,v,y,_=zip(*rows)
    f=np.array(f)
    y=np.stack(y)
    t=np.stack(t)
    v=np.stack(v)
    for s in set(sp):
        mask=[i for i,w in enumerate(sp) if w==s]
        v[mask]-=v[mask].mean(0)
    delta=np.empty(len(f))
    for outer in sorted(set(f)):
        tr=f!=outer
        loss=np.zeros((6,6,y.shape[1]))
        for inner in sorted(set(f[tr])):
            a,b,h=paths(t,v,y,tr&(f!=inner),f==inner)
            for j in range(6):
                loss[j]+=np.square(h-(a+b[j])).sum(axis=1)
        base=int(loss[0].sum(1).argmin())
        j,i=divmod(int(loss.sum(2).argmin()),6)
        var=loss[0,base]/tr.sum()
        require(np.isfinite(var).all() and min(var)>1.e-14,'Invalid training variance')
        a,b,h=paths(t,v,y,tr,~tr)
        delta[~tr]=np.mean(((h-a[base])**2-(h-a[i]-b[j])**2)/var,axis=1)*.5
    order=sorted(set(cl))
    sums=np.array([sum(v for v,k in zip(delta,cl) if k==g) for g in order])
    size=np.array([cl.count(g) for g in order])
    idx=np.random.default_rng(2026122301).integers(len(order),size=(2000,len(order)))
    samples=sums[idx].sum(1)/size[idx].sum(1)
    return dict(status='estimated',estimate=float(np.mean(delta)),tail=int(np.sum(samples<=0)),draws=samples.tolist(),
                lower=float(np.percentile(samples,2.5)),upper=float(np.percentile(samples,97.5)),requirements=True)


def trial(rows):
    people=len(set(r[1] for r in rows))
    groups=len(set(r[2] for r in rows))
    form=dict(lead='DERIVE-1',solver='independent',people=people,groups=groups,kind='closed',
              sides=len(rows),status='unsupported',requirements=False,membership=digest([r[0] for r in rows]),
              fold_hash=digest([r[3] for r in rows]))
    if len(rows)>=250 and people>=11 and groups>=11 and len(set(r[3] for r in rows))==5:
        form.update(score(rows))
    return form


def fixture(u):
    v=np.random.default_rng(991)
    n=270
    x=v.standard_normal((n,21))
    z=v.standard_normal((n,8))
    y=z[:,:4]+.1*v.standard_normal((n,4))
    a=paths(x,z,y,np.arange(n)>=54,np.arange(n)<54)
    y[:54]+=100
    b=paths(x,z,y,np.arange(n)>=54,np.arange(n)<54)
    require(np.array_equal(a[0],b[0]) and np.array_equal(a[1],b[1]),'Test row leak')
    return dict(held=True,pairs=36,**raw.fixture())


def assemble(u,d,token,replay=False):
    require(gate.barrier()['DERIVE-1']['passed'],'Check may not read targets')
    path=d/'cell-independent.json'
    if not replay:
        record=trial(joined())
        freeze(path,dict(token=token,primary=record,digest=digest(record)))
    data=read(path)
    require(data['token']==token and digest(data['primary'])==data['digest'],'Check mismatch')
    result=data['primary']
    return dict(unit=u,sample=result['sides'],rows=[dict(status=result['status'])],primary=result,
                limit='Independent reconstruction and estimates. Uses the same frozen acoustic and lexical instrument.')
