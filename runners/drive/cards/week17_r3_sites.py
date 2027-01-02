"""W-only R3 language reconstruction from the five original site archives.
DESIGN CHECK (2026-12-28)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null a writer in their own norm can induce transfer.
Under the alternative broken reply chains erase meaningful opportunity. Require source and cluster support.
The failure direction is false support through leakage or loss of real support
through omission. Preserve all holds, failures, costs and original assignments.
Verdict bands per arm, exhaustive: reject missing or altered support and hold
disagreement. A complete match qualifies for review only. No release here.
"""
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
import math
import re
import numpy as np
from runners.stage14.common import read
from .week15 import require, digest
from . import week17_language as first, week17_joint_records as auth

SITES = tuple(first.src.SITES)


def names(tag):
    return next((s for s in re.split('[|<>]',tag) if s.strip()),None)


def norm(a):
    # Stable deleted variance from centered sums of squares.
    n=len(a)-1
    require(n>=11 and a.shape==(n+1,3),'Writer support')
    mean=a.mean(0)
    p=np.clip((a.sum(0)-a)/n,1.e-10,1-1.e-10)
    var=(((a-mean)**2).sum(0)-(a-mean)**2*((n+1)/n))/n
    entropy=-(p*np.log2(p)+(1-p)*np.log2(1-p))
    return (entropy*.5+np.sqrt(np.maximum(var,0))).mean(1)


def project(rooms):
    by_writer=defaultdict(list)
    count=0
    for members in rooms.values():
        authors=sorted(k for k,v in members.items() if v[0]>=3)
        if len(authors)<12:
            continue
        count+=1
        x=np.array([members[w] for w in authors])
        score=norm(x[:,1:4]/x[:,:1])
        for writer,s,row in zip(authors,score,x):
            by_writer[writer].append((s,row[7:10]/(row[0]-1)))
    vectors=[]
    for rows in by_writer.values():
        m=len(rows)//2
        if not m:
            continue
        rows.sort(key=lambda t:t[0])
        if rows[-m][0]-rows[m-1][0]>=1.e-9:
            vectors.append(np.mean([r[1] for r in rows[-m:]],0)-np.mean([r[1] for r in rows[:m]],0))
    return count,np.asarray(vectors)


def update(v,counts,words):
    v[0]+=1
    for j,hits in enumerate(counts):
        v[1+j]+=hits>0
        delta=hits/math.sqrt(words)-v[4+j]
        v[4+j]+=delta/v[0]
        v[7+j]+=delta*(hits/math.sqrt(words)-v[4+j])


def measure(site,d,tick):
    require(site in SITES,'Community')
    first.ready()
    with TemporaryDirectory(dir=d) as work:
        root=Path(work)
        first.src.extraction(site,root)
        heads,answers={},{}
        for i,row in enumerate(first.src.rows(root/'Posts.xml')):
            if i%50000==0:
                tick('posts',i)
            k=int(row['Id'])
            if row['PostTypeId'] in ('1','2'):
                require(k not in heads and k not in answers,'Repeated post')
                if row['PostTypeId']=='1':
                    heads[k]=names(row.get('Tags',''))
                else:
                    answers[k]=int(row['ParentId'])
        require(sum(map(bool,heads.values()))>=.9*len(heads)>0,'Missing tags')
        total=0
        rooms=defaultdict(dict)
        for i,row in enumerate(first.src.rows(root/'Comments.xml')):
            if i%25000==0:
                tick('comments',i)
            p=int(row['PostId'])
            name=heads.get(answers.get(p,p))
            author=int(row.get('UserId') or -1)
            if not name or author<=0:
                continue
            body=row.get('Text','')
            length=sum(1 for _ in first.src.TOKEN.finditer(body))
            if length:
                counts=[sum(1 for _ in pat.finditer(body)) for pat in first.TOKENS]
                update(rooms[name].setdefault(author,[0.]*10),counts,length)
                total+=1
        n,values=project(rooms)
    record=read(auth.engineering(first.UNITS[SITES.index(site)])/'cell-language.json')
    original=record['data']
    require(record['sha']==digest(original) and record['site']==site
            and (total,n,len(values))==(original['comments'],original['rooms'],original['authors']),
            'Opportunity or support mismatch')
    if len(values)<11:
        require(not original['terms'],'Floor disagreement')
        return dict(site=site,held=True,release=False)
    require(values.shape==(len(values),3) and np.isfinite(values).all(),'Invalid contrasts')
    rng=np.random.default_rng(171603)
    mean=values.mean(0)
    draws=[]
    for _ in range(100):
        ids=rng.integers(len(values),size=(20,len(values)))
        draws.extend(values[ids].mean(1))
    low,high=np.percentile(draws,[2.5,97.5],axis=0)
    require(len(draws)==2000 and len(original['terms'])==3,'Bootstrap support')
    for j,row in enumerate(original['terms']):
        require(row['term']==first.NAMES[j],'Term order')
        if row.get('withheld'):
            require(abs(high[j]-low[j])<1.e-10,'Degenerate term')
        else:
            require(np.allclose([mean[j],low[j],high[j]],[row[x] for x in ('mean','low','high')],
                                rtol=1.e-6,atol=1.e-8),'Independent writer replay')
    return dict(site=site,held=False,mean=mean.tolist(),draws=np.array(draws).tolist(),
                release=False,authors=len(values))


def transfer(data):
    require(set(data)==set(SITES) and all(v['site']==k and not v['release'] for k,v in data.items()),
            'Missing or substituted site')
    if any(r['held'] for r in data.values()):
        return dict(hold='incomplete five-site support',release=False)
    rng=np.random.default_rng(171703)
    points=np.array([data[k]['mean'] for k in SITES])
    draws=np.stack([np.asarray(data[k]['draws'])[rng.permutation(2000)] for k in SITES])
    require(draws.shape==(5,2000,3) and np.isfinite(draws).all(),'Complete sites')
    rows=[]
    for j in range(5):
        training=np.arange(5)!=j
        # Predict the signed contrast of a new site, giving each training site one vote.
        prediction=points[training].mean(0)
        loss=points[j]**2-(points[j]-prediction)**2
        b=draws[j]**2-(draws[j]-draws[training].mean(0))**2
        rows.append(dict(held=SITES[j],forecast=prediction.tolist(),gain=loss.tolist(),
                         interval=np.percentile(b,[2.5,97.5],axis=0).tolist()))
    return dict(crossings=rows,draws=2000,release=False)
