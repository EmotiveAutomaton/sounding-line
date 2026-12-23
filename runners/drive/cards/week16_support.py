"""Shared binding guardrails. No scoring or data-derived model selection.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise retain audited structure only.
"""
import hashlib
from pathlib import Path
from collections import Counter
import numpy as np
from . import week16 as w
from .week16_inventory import locate, manifest, safe
from .week15 import require, digest
from runners.stage14.common import REPO, read, filehash, freeze


def raw(k,glob):
    root=locate(k)
    files=[x for x in (root/'raw').glob(glob) if safe(x.relative_to(root)) and x.resolve().is_relative_to(root)]
    require(len(files)==1,'Ambiguous selection '+k+' '+glob)
    return files[0]


def pinned(keys,files):
    out=[Path(__file__)]
    for k in keys:
        c=read(w.completed('BIND')/('cell-'+k.replace('/','-')+'.json'))
        base=locate(k)
        for name,h in c['pins'].items():
            p=base/name
            require(filehash(p)==h,'Manifest drift '+k)
            out.append(p)
    for f in files:
        require(f.is_file() and f.stat().st_size>0 and safe(f.name),'Empty or unsafe binding input')
        out.append(f)
    return out


def folds(label,clusters):
    counts=Counter(map(str,clusters))
    keyed=sorted((hashlib.sha256(('W16|'+label+'|'+x).encode()).hexdigest(),n) for x,n in counts.items())
    return dict(groups=len(counts),observations=sum(counts.values()),
                partition=digest([(x,int(x,16)%5,n) for x,n in keyed]))


def count(label,ids,mask=None):
    ids=np.asarray(ids,dtype=object)
    if mask is not None:
        ids=ids[np.asarray(mask,bool)]
    require(all(x is not None and str(x).lower() not in ('','nan','<na>') for x in ids),'Missing cluster key')
    return dict(field=label,**folds(label.partition('.')[0],ids))


def table(label,frame,key,fields):
    require(set(fields+[key])<=set(frame),'Required columns missing '+label)
    data=frame.loc[frame[key].notna()]
    return [count(label+'.'+x,data[key],data[x].notna()) for x in fields]


def bundle(d,token,replay,bind):
    f=d/'cell-support.json'
    if not replay:
        rec=bind()
        freeze(f,dict(token=token,data=rec,checksum=digest(rec)))
    saved=read(f)
    require(saved['token']==token and digest(saved['data'])==saved['checksum'],'Invalid support record')
    rec=saved['data']
    require(len({x['field'] for x in rec['rows']})==len(rec['rows']) and
            all(0<=x['groups']<=x['observations'] and len(x['partition'])==64 for x in rec['rows']),
            'Bad field coverage')
    return rec


def fixture(u):
    a=count('source.x',['a','b','a','c'],[True,True,True,False])
    require(a==count('source.y',['b','a','a']) | {'field':'source.x'} and
            a['groups']==2 and a['observations']==3 and
            a['partition']!=count('source.x',['a','a','c'])['partition'],'Cluster and support canary')
    return dict(order_invariant=True,missing_excluded=True,cluster_multiplicity=True)
