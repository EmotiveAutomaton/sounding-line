"""Open tag-norm companion of PERSON-3. Never link site IDs across dumps.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: a writer in their own norm, or a pooled
user ID across sites, can create a false difference. Pooling everything can
erase moderation. Verify complete deletion and common-author contrasts.
Verdict bands per arm, exhaustive: refuse changed epochs or missing controls.
Withhold unsupported, constant or under-floor contrasts. Otherwise describe.
"""
from collections import defaultdict
from pathlib import Path
import re
from tempfile import TemporaryDirectory

import numpy as np
from runners.stage14.common import REPO, read, filehash, now, atomic, freeze
from .week15 import digest, require
from . import week17 as w, week17_forums as src, week17_gate as gate

PARENTS=[w.HOLM,'PERSON-3-cal','PERSON-bind','SOCIAL-bind']
UNITS=['W17-PERSON-3-language-'+s for s in src.SITES]
MEMORY, FORECAST=5,1200
HEDGE=re.compile(r'\b(?:probably|perhaps|might|possibly|maybe|arguably|seems?|i think|i guess|i suspect)\b',re.I)
DEFER=re.compile(r'\b(?:please|thanks?|thank you|agreed|appreciate|you.re right|good point|apologies|sorry)\b',re.I)
TOKENS=(src.PROBE,HEDGE,DEFER)
NAMES=['probe','hedge','defer']


def ready():
    require(gate.audit('PERSON-3')['passed'],'Calibration')
    gate.authenticated(w.HOLM)
    p=gate.authenticated('SOCIAL-bind')[0]
    rev=read(w.STATE/'reviews'/read(p/'RESERVATION.json')['review']['review'])
    require(rev['pins'][str(src.INDEX.resolve())]==filehash(src.INDEX),'Archive list')


def inputs(u):
    require(u in UNITS,'Edition')
    return [src.INDEX,Path(src.__file__),Path(src.bind.__file__),Path(gate.__file__),
            REPO/'tools/week17_companion_slots.py',w.DESIGN/'LANGUAGE.md',
            REPO/'tests/test_week17_language.py']


def first(text):
    parts=[x for x in re.split(r'[<>|]',text) if x.strip()]
    return parts[0] if parts else None


def stats(v):
    """Rows are author means in one room. Remove the entire row before each norm."""
    size=len(v)-1
    require(size>=11 and v.ndim==2 and v.shape[1]==3,'Too few other authors')
    p=(v.sum(0)-v)/size
    var=np.maximum(0,((v*v).sum(0)-v*v)/size-p*p)
    p=np.clip(p,1e-10,1-1e-10)
    entropy=-p*np.log(p)-(1-p)*np.log1p(-p)
    return (entropy/np.log(2)+2*np.sqrt(var)).mean(1)/2


def boot(a,rng):
    out=[]
    n=len(a)
    for k in range(0,2000,20):
        out.append(a[rng.integers(0,n,(20,n))].mean(1))
    draws=np.concatenate(out)
    require(draws.shape==(2000,3) and np.isfinite(draws).all(),'Resampling')
    return [dict(term=term,mean=float(x),low=float(lo),high=float(hi))
            if hi>lo else dict(term=term,withheld=True)
            for term,x,(lo,hi) in zip(NAMES,a.mean(0),np.quantile(draws,[.025,.975],0).T)]


def contrasts(grouped,tick):
    # Within-tag variability, adjusted for the observation length and opportunity count.
    by=defaultdict(list)
    rooms=0
    for j,(tag,members) in enumerate(grouped.items()):
        if j%100==0:
            tick('tag deletion',j)
        data=[(k,v) for k,v in members.items() if v[0]>=3]
        if len(data)<12:
            continue
        rooms+=1
        ids,raw=zip(*sorted(data))
        z=np.array(raw,dtype=float)
        counts=z[:,0,None]
        rate=z[:,1:4]/counts
        norm=stats(rate)
        # Unbiased comment variance of frequency per square-root word.
        disp=np.maximum(0,(z[:,7:10]-z[:,4:7]**2/counts)/(counts-1))
        for author,ambiguity,variance in zip(ids,norm,disp):
            by[author].append((ambiguity,variance))
    contrasts=[]
    for rows in by.values():
        if len(rows)<2:
            continue
        rows.sort(key=lambda a:a[0])
        if rows[-1][0]-rows[0][0]<1e-9:
            continue
        n=len(rows)//2
        if rows[-n][0]-rows[n-1][0]<1e-9:
            continue
        contrasts.append(np.mean([x[1] for x in rows[-n:]],0)-np.mean([x[1] for x in rows[:n]],0))
    tick('whole writers',len(contrasts))
    if len(contrasts)<11:
        return dict(rooms=rooms,authors=len(contrasts),status='under floor',terms=[])
    return dict(rooms=rooms,authors=len(contrasts),status='local',
                terms=boot(np.stack(contrasts),np.random.default_rng(171603)))


def measure(site,root,tick):
    src.extraction(site,root)
    posts={}
    tags={}
    for j,r in enumerate(src.rows(root/'Posts.xml')):
        if j%50000==0:
            tick('question tags',j)
        if r['PostTypeId'] not in ('1','2'):
            continue
        key=int(r['Id'])
        require(key not in posts,'Duplicated post')
        if r['PostTypeId']=='1':
            posts[key]=key
            tags[key]=first(r.get('Tags',''))
        else:
            posts[key]=int(r['ParentId'])
    require(sum(bool(x) for x in tags.values())>=.9*len(tags)>0,'Tag coverage')
    data=defaultdict(dict)
    total=0
    for j,c in enumerate(src.rows(root/'Comments.xml')):
        if j%25000==0:
            tick('writer means',j)
        user=int(c.get('UserId') or -1)
        room=tags.get(posts.get(int(c['PostId'])))
        if not room or user<=0:
            continue
        text=c.get('Text','')
        n=len(src.TOKEN.findall(text))
        if n<1:
            continue
        record=data[room].setdefault(user,[0.]*10)
        total+=1
        record[0]+=1
        for k,pat in enumerate(TOKENS):
            hits=len(pat.findall(text))
            record[1+k]+=int(hits>0)
            record[4+k]+=hits/n**.5
            record[7+k]+=hits**2/n
    del posts,tags
    require(total>0,'Empty source')
    return dict(comments=total,**contrasts(data,tick))


def fixture(u):
    require(u in UNITS and first('<one><two>')==first('|one|two|')=='one','Tag parser')
    v=np.random.default_rng(901).random((13,3))
    val=stats(v)
    for i in range(len(v)):
        alt=v.copy()
        alt[i]=[1,1,1]
        require(abs(stats(alt)[i]-val[i])<1e-10,'Endogenous writer')
    return dict(author_deletion=13,draws=2000)


def assemble(u,d,token,replay=False):
    site=src.SITES[UNITS.index(u)]
    f=d/'cell-language.json'
    if not replay:
        ready()
        def tick(which,count):
            atomic(d/'WORK.json',dict(at=now(),stage=which,records=count))
        tick('source identity',0)
        with TemporaryDirectory(prefix='tag-norm-',dir=d) as tmp:
            data=measure(site,Path(tmp),tick)
        freeze(f,dict(unit=u,token=token,site=site,source=src.PINS[site],data=data,sha=digest(data)))
    cell=read(f)
    row=cell['data']
    require(cell['unit']==u and cell['token']==token and cell['site']==site and
            cell['source']==src.PINS[site] and digest(row)==cell['sha'],'Replay')
    if row['authors']>=11:
        require(row['status']=='local' and [z['term'] for z in row['terms']]==NAMES and row['rooms']>1,'Fields')
    else:
        require(row['status']=='under floor' and not row['terms'],'Disclosure')
    return dict(unit=u,sample=row['comments'],rows=[dict(verified=True)],
                limit='Within-site descriptions only. No traits, cross-site ID links or sealed evidence.')
