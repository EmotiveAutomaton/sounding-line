"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""Synthetic winner labels under a fixed, unlabelled reply layout."""
from .week19_run import LOCAL,STAGE,need,read,freeze,sha,now,atomic
from . import week19_reply_frame as frame
from .week19_reconcile import local
from .week19_kernel import rng,summarize
import json,hashlib
from collections import defaultdict
import numpy as np
from zipfile import ZipFile
HUMAN=False
PEAK=3
FILES=frame.FILES+['week19_reply_frame.py','week19_kernel.py']
SPEC=dict(doses=[.15,.25,.40],gate_dose=.25,recovery=170)
def verify_frame():
    d=LOCAL/'r3-frame'
    row=local(d.name)
    raw=read(d/'RESULT.json')
    need(row['tag']==d.name and read(d/'REVIEW.json')['module']=='reply_frame'
         and sha(d/'STRUCTURE.json')==raw['structure'] and not raw['human_fold'],'R3 frame receipt')
    st=read(d/'STRUCTURE.json')
    need(st['ready']==raw['eligible']==(st['resolved'] and st['history'] and st['support']) and
         st['support']==(st['groups']>=11),'R3 frame disposition')
    return row['terminal'],st
def review(args):
    need(args==['cmv'],'Source')
    terminal,st=verify_frame()
    need(st['ready'],'Person, disclosure or support hold')
    return dict(terminal=terminal,geometry=st['geometry'],rule=SPEC)
def encode(triples,lengths,n):
    groups=frame.components(triples)
    lookup={};g=np.array([lookup.setdefault(group,len(lookup))for group in groups])
    people,authors=np.unique([v[0] for v in triples],return_inverse=True)
    component=np.empty(len(people),dtype='int64')
    component[authors]=g
    need((component[authors]==g).all(),'Component boundary')
    account={a:i for i,a in enumerate(sorted({k for t in triples for k in t}))}
    trio=np.array([[account[v]for v in t]for t in triples])
    need(len(account)<=n and len(np.unique(g))>=11,'Cluster frame')
    size=np.array([len(set(trio[g==j].ravel()))for j in np.unique(g)])
    need(size.sum()==len(account),'Crossed groups')
    return dict(n=n,op=authors,group=component,trio=trio,size=size,log=np.log(np.array(lengths)))
def layout(expected):
    path=frame.src.one('cmv','winning-args-corpus.zip')
    need(sha(path)==frame.ARCHIVE,'Archive')
    candidates=defaultdict(list);known=set()
    with ZipFile(path) as arc:
        header=json.loads(arc.read('winning-args-corpus/conversations.json'))
        with arc.open('winning-args-corpus/utterances.jsonl') as lines:
            for line in lines:
                if not line.strip():continue
                r=json.loads(line)
                name=str(r.get('user') or '').strip().casefold()
                text=r.get('text')
                if name in frame.OMIT or not isinstance(text,str) or text.strip().casefold() in frame.BAD:continue
                known.add(name)
                k=r['root']
                if r['reply-to']!=k or r['meta'].get('success') is None or r['meta'].get('edited'):continue
                if r['user']==header[k]['op-userID']:continue
                sig,n=frame.features(text)
                candidates[k].append((name,n,sig))
    triples=[];lengths=[]
    for k,items in candidates.items():
        poster=str(header[k]['op-userID'] or '').strip().casefold()
        if poster not in known:continue
        for i,j in frame.pair(items):
            a,x,_=items[i];b,y,_=items[j]
            if poster not in (a,b):
                triples.append((poster,a,b));lengths.append((x,y))
    need(len(known)==expected['universe'] and len(triples)==expected['pairs'] and
         hashlib.sha256(json.dumps(lengths).encode()).hexdigest()==expected['geometry'],'Unlabelled replay')
    data=encode(triples,lengths,len(known))
    need(len(data['size'])==expected['groups'],'Repeat groups')
    return data
def contributions(data,y):
    op=data['op']
    # Remove the fitted within-pair log length effect with an intercept.
    dx=np.diff(data['log'],axis=1).ravel()
    dy=np.subtract(y[:,0],y[:,1])
    c=dx-dx.mean()
    if c@c>1.e-12:dy=dy-dx*((c@dy)/(c@c))
    return np.bincount(data['group'],np.bincount(op,dy)/np.bincount(op))
def test(data,y):
    sums=contributions(data,y);size=data['size'];n=data['n']
    mu=sums.sum()/n
    v=((sums-size*mu)**2).sum()+(n-sum(size))*mu**2
    return sums.sum()/np.sqrt(v*len(sums)/(len(sums)-1)) if v>0 else 0.
def panel(data,idx):
    r=rng('cmv','reply',idx)
    ids=data['trio'];p=len(ids);m=ids.max()+1
    base=r.normal(size=(p,2))
    rival=(r.normal(size=m)[ids[:,0],None]+.35*r.normal(size=m)[ids[:,1:]]
           +.25*(data['log']-data['log'].mean())+base)
    def compute(x):return test(data,(x>0).astype(float))
    return [abs(compute(base)),abs(compute(rival)),
            *(compute(rival+np.array([t,0.])) for t in SPEC['doses'])]
def fixture():
    a=encode([(i,i+16,i+32)for i in range(16)],[(4,4)]*16,64)
    x=np.tile([1.,0.],(16,1))
    return bool(test(a,x)>2 and test(a,x[:,::-1])< -2 and test(a,np.zeros_like(x))==0 and
                len(panel(a,0))==5 and panel(a,0)==panel(a,0))
def execute(d,rec):
    ref=read(LOCAL/'r3-frame/STRUCTURE.json')
    data=layout(ref)
    a={}
    for i in range(200):
        a[i]=list(map(float,panel(data,i)))
        if i%20==19:atomic(d/'STEP.json',dict(at=now(),completed=i+1))
    decision=summarize(a,SPEC)
    freeze(d/'STRUCTURE.json',dict(statistics=list(a.values()),decision=decision))
    return dict(release=False,human_fold=False,structure=sha(d/'STRUCTURE.json'),eligible=decision['pass_gate'])
