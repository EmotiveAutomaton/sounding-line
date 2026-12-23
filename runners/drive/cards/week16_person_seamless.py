"""Week 16 PERSON-seamless. Aggregate descriptions in held conversation components.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: a split conversation or a placeholder
trait can create a positive gain under the null or a negative gain under
the alternative. Verify exact keys, component ownership and numeric support.
Verdict bands per arm, exhaustive: hold changed inputs or unsupported cells.
Describe either direction. Do not infer an individual's assigned role or mood.
"""
from collections import Counter,defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re

import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist

from . import week16 as w, week16_audit as audit, week16_bind_speech as sp, week16_support as sup
from .week15 import require
from runners.stage14.common import read

PLAN=w.DESIGN/'PERSON_SEAMLESS.md'
TRAITS=[k+'_raw' for k in ('extraversion','agreeableness','conscientiousness','neuroticism','openness')]
TARGETS=('ipc_a','ipc_b','1P-IS')
SUPPORT=((2280,67461,501,5),(424,3518,44,5),(60,246,11,4))
CODES={'AMCM','AMCN','AMCP','ANCM','ANCP','APCM','APCN','APCP','CGST'}


def sources():
    return [sup.raw(sp.KEYS[0],'assets/'+x+'.csv') for x in ('filelist','interactions','participants')]+[
        sup.manifest(sp.KEYS[1])[0]]


def inputs(u):
    f=sources()
    return [PLAN,Path(sp.__file__),Path(sup.__file__),*audit.registered('PERSON-bind',[f[2]]),
            *audit.registered('SPEECH-bind',f),*sup.pinned(sp.KEYS[:2],f)]


def traits(frame):
    result={}
    seen=set()
    for row in frame[['vendor_id','participant_id',*TRAITS]].itertuples(index=False,name=None):
        key=row[:2]
        require(key not in seen and all(isinstance(k,str) and k.isalnum() for k in key),'Participant key')
        seen.add(key)
        raw=row[2:]
        if all(x=='Undisclosed' for x in raw):
            continue
        require('Undisclosed' not in raw,'Partial trait disclosure')
        z=np.asarray(raw,float)
        require(np.all((z>=1)&(z<=5)),'Invalid domain mean')
        result[key]=z
    return result


def words(data):
    tokens=[]
    count=0
    for line in data.decode('utf-8').splitlines():
        if not line.strip():
            continue
        row=json.loads(line)
        require(set(row)=={'start_ts','end_ts','annotation'} and isinstance(row['annotation'],str)
                and row['annotation'].strip() and all(audit.valid(row[k]) for k in ['start_ts','end_ts']),
                'Annotation schema')
        tokens.extend(re.findall(r'[^\W\d_]+',row['annotation'].casefold()))
        count+=1
    require(tokens and count,'Missing response words')
    return Counter(tokens),count


def annotations(manifest,keys,components):
    root=sup.locate(sp.KEYS[1])
    result={}
    segments=0
    for e in read(manifest)['files']:
        rel=Path(e['path'])
        if rel.parent.name!='1P-IS':
            continue
        key=rel.stem
        require(sup.safe(e['path']) and rel.parts[:2]==('open',sp.KEYS[1]) and rel.suffix=='.json'
                and key in keys and key not in result and 0<e['bytes']<2**20,'First-party inventory')
        p=(root/Path(*rel.parts[2:])).resolve()
        require(p.is_relative_to(root),'Annotation outside holding')
        data=p.read_bytes()
        require(len(data)==e['bytes'] and sha256(data).hexdigest()==e['sha256'],'First-party fingerprint')
        result[key],n=words(data)
        segments+=n
    rows=read(w.completed('SPEECH-bind')/'RESULT.json')['rows']
    require(len(result)==491 and segments==660 and sup.count('1P-IS.annotations',list(result)) in rows
            and sup.count('1P-IS.components',['|'.join(components[k]) for k in result]) in rows,
            'Changed annotation assignment')
    return result


def collect():
    files,inter,part,manifest=sources()
    audit.registered('PERSON-bind',[part])
    audit.registered('SPEECH-bind',[files,inter,part,manifest])
    frame=pd.read_csv(part,dtype=str,keep_default_na=False,usecols=['vendor_id','participant_id',*TRAITS])
    z=traits(frame)
    require(len(z)==2347 and len(frame)==4284,'Numeric coverage changed')
    people=['|'.join(key) for key in zip(frame.vendor_id,frame.participant_id)]
    rows=read(w.completed('PERSON-bind')/'RESULT.json')['rows']
    require(all(sup.count('Seamless.'+col,people) in rows for col in TRAITS),'Changed participant binding')
    files=pd.read_csv(files,dtype=str,usecols=['file_id']).file_id
    require(files.is_unique and len(files)==129370,'Side keys changed')
    groups=sp.components(files)
    prompts=pd.read_csv(inter,dtype=str,usecols=['prompt_hash','ipc_a','ipc_b'])
    prompts.index=prompts.prompt_hash.str.zfill(8)
    require(prompts.index.is_unique and len(prompts)==1312 and
            all(set(prompts[k].dropna())==CODES for k in TARGETS[:2]),'Prompt dictionary')
    roles={k:prompts[k].dropna().to_dict() for k in TARGETS[:2]}
    labels=annotations(manifest,set(files),groups)
    owners={}
    pools={k:defaultdict(list) for k in TARGETS}
    for key in sorted(files):
        _,prompt,person=sp.parse(key)
        if person not in z:
            continue
        group='|'.join(groups[key])
        require(owners.setdefault(person,group)==group,'Split speaker')
        require(prompt in roles['ipc_a'],'Unmatched prompt')
        for k in TARGETS[:2]:
            if prompt in roles[k]:
                pools[k][person].append(Counter({roles[k][prompt]:1}))
        if key in labels:
            pools['1P-IS'][person].append(labels[key])
    return z,owners,pools


def distributions(side_counts):
    out=Counter()
    for values in side_counts:
        total=sum(values.values())
        require(total>0,'Empty observation')
        for key,n in values.items():
            out[key]+=n/total/len(side_counts)
    return out


def encode(profiles,train,lexical):
    if lexical:
        freq=Counter(k for i in train for k in profiles[i])
        keys=sorted(k for k in freq if freq[k]>=2)
    else:
        keys=sorted(CODES)
    require(len(keys)>=2,'Insufficient training support')
    lookup={k:i for i,k in enumerate(keys)}
    y=np.zeros((len(profiles),len(keys)+int(lexical)))
    for i,profile in enumerate(profiles):
        for key,weight in profile.items():
            require(lexical or key in lookup,'Unexpected code')
            y[i,lookup.get(key,len(keys))]+=weight
    require(np.allclose(y.sum(axis=1),1) and np.min(y)>=0,'Profile normalization')
    return y


def splits(profiles,folds,lexical):
    for f in np.unique(folds):
        tr=np.flatnonzero(folds!=f)
        te=np.flatnonzero(folds==f)
        y=encode(profiles,tr,lexical)
        yield tr,te,y[tr],y[te]


def gains(z,parts):
    out=np.zeros(len(z))
    for train,test,ref,target in parts:
        sd=z[train].std(axis=0)
        require(np.all(sd>0),'Constant training trait')
        x=(z-z[train].mean(axis=0))/sd
        weights=np.exp(-cdist(x[test],x[train],'sqeuclidean')/10)
        weights*=len(train)/weights.sum(axis=1,keepdims=True)
        smooth=1/ref.shape[1]
        log_ratio=np.log((weights@ref+smooth)/(ref.sum(axis=0)+smooth))
        out[test]=np.sum(target*log_ratio,axis=1)
    require(np.isfinite(out).all(),'Invalid log score')
    return out


def draws(x,groups,rng):
    _,codes=np.unique(groups,return_inverse=True)
    sizes=np.bincount(codes)
    totals=np.bincount(codes,weights=x)
    indices=rng.integers(len(sizes),size=(2000,len(sizes)))
    return totals[indices].sum(axis=1)/sizes[indices].sum(axis=1)


def rotations():
    rng=np.random.default_rng(16216)
    errors=[]
    for _ in range(200):
        q,r=np.linalg.qr(rng.normal(size=(5,5)))
        q*=np.sign(np.diag(r))
        errors.append(np.linalg.norm(q@q.T-np.eye(5),ord=2))
    require(max(errors)<1e-12,'Rotation not isometric')
    return len(errors)


def reference(z,parts,rng):
    cov=np.cov(z.T)
    scale=np.sqrt(np.diag(cov))
    for key,c in [('smooth',cov),('error',np.outer(scale,scale)*(1.1*np.eye(5)-.1))]:
        chol=np.linalg.cholesky(c)
        yield key,np.array([gains(rng.normal(size=z.shape)@chol.T,parts).mean() for i in range(200)])


def describe(z,owners,pools):
    rows=[]
    for j,k in enumerate(TARGETS):
        p=pools[k]
        ids=sorted(p)
        x=np.array([z[i] for i in ids])
        groups=np.array([owners[i] for i in ids])
        fold=np.array([int(sha256(('W16|1P-IS|'+g).encode()).hexdigest(),16)%5 for g in groups])
        count=(len(ids),sum(len(p[i]) for i in ids),len(set(groups)),len(set(fold)))
        require(count==SUPPORT[j],'Changed speaker, role or component support')
        profiles=[distributions(p[i]) for i in ids]
        parts=list(splits(profiles,fold,k=='1P-IS'))
        score=gains(x,parts)
        def emit(label,estimate,worlds):
            lo,hi=np.quantile(worlds,[.025,.975])
            rows.append(dict(target=k,kind=label,people=count[0],sides=count[1],groups=count[2],
                             point=float(estimate),low=float(lo),high=float(hi),draws=len(worlds)))
        rng=np.random.default_rng(162220+j)
        emit('component',score.mean(),draws(score,groups,rng))
        emit('speaker',score.mean(),draws(score,np.arange(len(score)),rng))
        for key,worlds in reference(x,parts,rng):
            emit(key,worlds.mean(),worlds)
    return dict(sample=len(z),rows=rows,rotations=rotations(),
        limit='Prompt roles are assigned to tasks. No reliable speaker-to-role key is available. '
              'The first-party comparison measures wording, with only eleven independent conversation groups. '
              'It cannot identify an internal state, the cause of a feeling or a preferred social axis.')


def fixture(u):
    result=traits(pd.DataFrame([['00','0001',*['Undisclosed']*5],['00','0002',1,2,3,4,5]],
                               columns=['vendor_id','participant_id',*TRAITS]))
    require(list(result)==[('00','0002')],'Missing traits used')
    rng=np.random.default_rng(16226)
    n=300
    x=rng.normal(size=(n,5))
    y=[{('AMCM' if r>0 else 'APCP'):1} for r in x[:,0]]
    parts=list(splits(y,np.arange(n)%5,False))
    paired=gains(x,parts)
    null=np.array([gains(rng.normal(size=x.shape),parts).mean() for i in range(200)])
    require(paired.mean()>.005 and np.quantile(null,.95)<.005,'Planted gain or null sensitivity')
    return dict(people=n,rotations=rotations(),panels=len(null))


def assemble(u,d,token,replay=False):
    return audit.persist(d,token,replay,lambda:describe(*collect()))
