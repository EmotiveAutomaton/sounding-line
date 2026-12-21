"""Rebuild body matches and personal diagonal scores from the five projections.
DESIGN CHECK (2026-12-21)
Lessons read: LESSONS sections 2, 3 and 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null wrong posts can recur.
Under the alternative a fresh reconstruction retains all counts and signs.
The failure direction of a repeated post is excess apparent gain.
Verdict bands per arm, exhaustive: hold any differing denominator, sign or
third decimal. Agreement checks the calculation and no causal claim.
"""
from pathlib import Path
from collections import defaultdict,Counter
import datetime as dt
import numpy as np
import pyarrow.parquet as pq
from .week15 import read,result,report,require,completed,STATE,rng,DESIGN

def inputs(u):
    r=read(completed('CALLOUT-stack-bind')/'RESERVATION.json')
    pins=read(STATE/'reviews'/r['review']['review'])['pins']
    files={Path(p):v for p,v in pins.items() if Path(p).name in ('edits.parquet','COLLECTION.json')}
    require(len(files)==6,'Collection')
    return {**files,DESIGN/'STACK.md':None}

def choose(items,k,m):
    unused={i for i,t in enumerate(items) if not t[2]}
    used=[]
    for j,z in enumerate(items):
        if not z[2]:continue
        pool=[i for i in unused if items[i][3]==z[3]]
        if not pool:continue
        q=min(pool,key=lambda i:(abs(items[i][0]-z[0]),i))
        used.extend([j,q])
        unused.remove(q)
        if len(used)==k*2:break
    if len(used)!=k*2:return
    until=max(items[i][0] for i in used)
    ban=set(items[i][1] for i in used)
    later=[i for i,z in enumerate(items) if z[0]>until and z[1] not in ban]
    if all(sum(items[i][2]==v for i in later)>=m for v in [0,1]):
        return used,later

def build(k):
    blocks=[]
    manifest=next(p for p in inputs('') if p.name=='COLLECTION.json')
    for n,z in enumerate(read(manifest)['sources']):
        streams=defaultdict(list)
        changes=[]
        prev=None
        prevprev=None
        def accept(a,q,r,l):
            if not r or not (r['owner_known'] and r['self_edit']):return
            change=len(r['after'])-len(r['before'])
            changes.append(abs(change))
            if not q or q['post']!=r['post'] or q['ts']>=r['ts']:return
            if a and a['post']==r['post'] and a['ts']==q['ts']:return
            if l and l['post']==r['post'] and l['ts']==r['ts']:return
            prompt=int(r['editor']!=q['editor'])
            if prompt and (r['ts']-q['ts']).total_seconds()>30*86400:return
            t=r['ts']
            group=(t.year,(t.month-1)//3,int(np.log2(max(1,len(r['before'])))))
            def form(text):return ''.join(filter(str.isalnum,text.lower()))
            mark=(form(r['after'])==form(r['before']))+2*(change>0)+8*(r['reason']!='other')
            streams[r['editor']].append((t,r['post'],prompt,group,mark,abs(change)))
        old=None
        for batch in pq.ParquetFile(z['projection']).iter_batches(batch_size=1024,use_threads=False):
            for r in batch.to_pylist():
                if r['type']!=5:continue
                r['ts']=dt.datetime.fromisoformat(r['stamp'])
                accept(old,prevprev,prev,r)
                old,prevprev,prev=prevprev,prev,r
        accept(old,prevprev,prev,None)
        median=np.median(changes)
        for _,items in sorted(streams.items()):
            items.sort()
            match=choose(items,k,5 if k==4 else 3)
            if not match:continue
            block=np.zeros((2,2,16))
            for phase,indices in enumerate(match):
                for i in indices:
                    t,post,mode,group,code,mag=items[i]
                    block[phase,mode,code+4*(mag>median)]+=1
            blocks.append((n,block))
    return np.array([r[0] for r in blocks]),np.array([r[1] for r in blocks])

def fixture(u):
    x=[(j,j,j%2,0) for j in range(10)]
    require(choose(x,2,3) and not choose(x[1:],2,3),'Matching')
    return dict(other_posts=True)

def run(u,d):
    k=result('CALLOUT-stack-bind')['k']
    site,b=build(k)
    fold=rng('stack-folds').permutation(len(b))%5
    scores=np.zeros((2,2))
    for j in range(5):
        tr=fold!=j
        rate=np.empty_like(b[:,0])
        for g in np.unique(site):
            ix=tr&(site==g)
            table=b[ix if ix.any() else tr].sum((0,1))+.5
            rate[site==g]=table/table.sum(1)[:,None]
        for a in [0,1]:
            for target in [0,1]:
                vals=[]
                for lam in [.5,1.,2.,4.,8.,16.,32.,64.,128.,512.]:
                    logit=np.log(b[:,0,a]+rate[:,a]*lam)-np.log(rate[:,a])+np.log(rate[:,target])
                    pred=logit-np.logaddexp.reduce(logit,axis=1)[:,None]
                    gain=((pred-np.log(rate[:,target]))*b[:,1,target]).sum(1)
                    vals.append((gain[tr].sum(),gain[~tr].sum()))
                scores[a,target]+=max(vals,key=lambda t:t[0])[1]
    scores/=b[:,1].sum((0,2))
    first=result('CALLOUT-stack')
    ref={k:x for k,x,_ in first['rows']}
    labels=['routine','prompted']
    checks={a+' to '+c+' gain':scores[i,j] for i,a in enumerate(labels) for j,c in enumerate(labels)}
    checks['Diagonal difference']=scores[1,1]-scores[0,0]
    fail=sum(np.sign(ref[k])!=np.sign(v) or round(float(v),3)!=round(ref[k],3) for k,v in checks.items())
    require(len(b)==dict((k,x) for k,x,_ in result('CALLOUT-stack-bind')['rows'])[f'Eligible with k={k} and m={5 if k==4 else 3}'],'Roster')
    return report('Does a fresh owner edit reconstruction give the same comparison?', 'Five original edit projections. Rebuild the owner roster.',
        'Recompute profiles, match indices by timestamp, drop repeated posts and refit the log probability ratios with independent code. Compare both diagonal and both transfer gains and their signed contrast.',
        [['Matched owners',len(b),'site editors'],['Differences',int(fail),'of five checks'],['Later prompted',int(b[:,1,1].sum()),'edits'],['Later routine',int(b[:,1,0].sum()),'edits']],
        'The projection still excludes comments and incomplete histories.',gate='closed' if fail else 'open')
