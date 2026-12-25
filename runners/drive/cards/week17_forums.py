"""Clocked, out-of-thread language analysis for SOCIAL-3.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: bursty clocks or author repeats can create a
positive slope under the null. Late truncation can erase a real effect. Exclude
the complete target thread from the model and check the four-turn boundary.
Verdict bands per arm, exhaustive: refuse broken archives, failed controls or
nonidentical checkpoint results. Withhold unidentified slopes. Otherwise retain
descriptions for the multi-source report, never a lead decision.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from itertools import groupby
import math
import re
import shutil
import sqlite3
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zlib import crc32
import numpy as np
from runners.stage14.common import now,atomic
from pathlib import Path
from runners.stage14.common import REPO, read, filehash, freeze
from .week15 import require, digest
from . import week17 as w, week17_gate as gate

from . import week17_bind as bind, week17_coef as coef

SITES = ('english','worldbuilding','academia','philosophy','writers')
PARENTS=[w.HOLM,'SOCIAL-3-cal','SOCIAL-bind']
UNITS=['W17-SOCIAL-3-forum-'+s for s in SITES]
MEMORY,FORECAST=5,2400
ROOT=bind.LOCAL/'week5'
INDEX=ROOT/'stackexchange_metadata.json'
PINS={
    'academia':'5113eb82928523f259cde2ace39c43ce34655b9eb2d765dddaae8477007ec06a',
    'english':'b9ac7b48e5d8fa9e83acdf08ebcdf24dc3906d36a80c15137a2abe2904282e3d',
    'philosophy':'31a5a6d1ed4945f0ee97852f34c1b97e54b1c56348f75263a8b3a6c1c1c8961a',
    'worldbuilding':'e033aab9349845aeb6fa2d3b03ffc879172b0ebf6ea4e56cfd9fe5885abec618',
    'writers':'07630d6f16ad00b2878dad1138d91fb1b0c56c212007a87c48acf6b2d6a16892'}
BUCKETS=131071
TOKEN=re.compile(r"[^\W_]+(?:['’][^\W_]+)?",re.UNICODE)
BRIDGE=re.compile(r'\b(?:because|which means|both .{1,120} and .{1,120} follow from)\b',re.I)
PROBE=re.compile(r'\?|\b(?:what if|how about|does that|would this|could we|test|hypothesis|suppose|experiment|predict|try)\b',re.I)
HYPE=re.compile(r'!|\b(?:amazing|wonderful|fantastic|awesome|excited|great|wow|excellent|brilliant)\b',re.I)


def ready():
    require(gate.audit('SOCIAL-3')['passed'],'Calibration refused')
    gate.authenticated(w.HOLM)
    p=gate.authenticated('SOCIAL-bind')[0]
    rev=read(w.STATE/'reviews'/read(p/'RESERVATION.json')['review']['review'])
    require(rev['pins'][str(INDEX.resolve())]==filehash(INDEX),'Changed site inventory')


def inputs(u):
    require(u in UNITS,'Forum assignment')
    return [INDEX, Path(bind.__file__),Path(coef.__file__),Path(gate.__file__),
            REPO/'tools/week17_companion_slots.py', w.DESIGN/'FORUMS.md',
            REPO/'tests/test_week17_forums.py',Path(__file__)]


@dataclass(frozen=True)
class Turn:
    clock: int
    user: int
    words: tuple
    link: int
    hype: int
    probe: int


def words(text):
    return tuple(crc32(k.encode('utf8'))%BUCKETS for k in TOKEN.findall(text.casefold()))


def profile(text):
    return (int(bool(BRIDGE.search(text))),len(HYPE.findall(text)),int(bool(PROBE.search(text))))


def language(prior,history,turn):
    # H(prefix) - H(prefix | turn), in nats per prefix token. Posterior uses
    # only turn counts and the fixed external Dirichlet reference.
    n=len(turn)
    m=sum(history.values())
    require(n>0 and m>0,'Empty context')
    mass=50.
    change=-math.log1p(n/mass)
    surprise=0.
    for token,count in Counter(turn).items():
        available=history.get(token,0)
        base=mass*prior[token]
        change+=available*math.log1p(count/base)/m
        surprise+=count*math.log((mass+m)/(available+base))
    return change/math.log1p(n),surprise/n


def discussion(turns,prior):
    history=Counter()
    rate=0.
    participants=set()
    out=[]
    for i,t in enumerate(turns):
        if i:
            delay=t.clock-turns[i-1].clock
            require(delay>=0,'Unordered turn')
            rate=.6*rate+.4*float(delay<=300000)
        if i and i+4<len(turns) and t.user>0 and t.words and history:
            after=turns[i+1:i+5]
            valid=all(z.user>0 and z.words for z in after)
            distinct={z.user for z in after if z.user!=t.user}
            if valid and distinct and all(a.clock<b.clock for a,b in zip(
                    turns[i-1:i+4],turns[i:i+5])):
                change,novelty=language(prior,history,t.words)
                subsequent=[x for x in after if x.user!=t.user]
                first=(subsequent[0].clock-t.clock)/1000
                seekers={x.user for x in subsequent if x.probe}
                entry=len(distinct-(participants|{t.user}))
                angle=2*math.pi*((t.clock//1000)%86400)/86400
                out.append((change,novelty,rate,t.hype,math.log1p(len(t.words)),
                            t.link,math.sin(angle),math.cos(angle),math.log1p(delay/1000),
                            math.log1p(i),-math.log1p(first),len(seekers),entry,len(distinct)))
        history.update(t.words)
        participants.add(t.user)
    return out


def score(x,clusters):
    unique,g,n=np.unique(clusters,return_inverse=True,return_counts=True)
    use=n[g]>=2
    require(use.sum()>=22,'No within-thread contrasts')
    y=coef.z(x[use])
    ctrls=[y[:,j] for j in (2,3,4,6,7,8,9)]
    predictors=[y[:,i] for i in (0,1,5)]
    effects=[]
    for endpoint in range(10,14):
        for j,v in enumerate(predictors):
            effects.append(coef.partial(v,y[:,endpoint],ctrls+predictors[:j]+predictors[j+1:],
                                        g[use],(g[use],)))
    a=np.stack([e[0] for e in effects],axis=1)
    b=np.stack([e[1] for e in effects],axis=1)
    valid=(np.sum(b>1.e-12,axis=0)>=11) & (b.sum(0)>1.e-9)
    require(len(a)>=11 and np.isfinite(a).all() and np.isfinite(b).all(),'Unidentified roster')
    rng=np.random.default_rng(24122303)
    reps=[]
    for _ in range(2000):
        weight=np.bincount(rng.integers(len(a),size=len(a)),minlength=len(a))
        num=weight@a
        den=weight@b
        valid&=den>1e-12
        reps.append(num/np.maximum(den,1.e-12))
    bounds=np.quantile(reps,[.025,.975],axis=0)
    est=a.sum(0)/np.maximum(b.sum(0),1.e-12)
    values=[]
    for j,ok in enumerate(valid):
        common=dict(endpoint=('entry_speed','exploration','new_authors','others')[j//3],
                    term=('compression','novelty','link')[j%3])
        if ok and bounds[0,j]<bounds[1,j]:
            common.update(estimate=float(est[j]),low=float(bounds[0,j]),high=float(bounds[1,j]))
        else:
            common.update(withheld=True)
        values.append(common)
    return dict(threads=len(a),opportunities=int(use.sum()),terms=values)


def extraction(site,dest):
    import py7zr
    from hashlib import sha1
    archive=ROOT/(site+'.stackexchange.com.7z')
    require(archive.parent.resolve()==ROOT.resolve() and not archive.is_symlink(),'Wrong edition')
    record,=[v for v in read(INDEX)['files'] if v['name']==archive.name]
    require(int(record['size'])==archive.stat().st_size,'Source size')
    check=sha1()
    with archive.open('rb') as f:
        for part in iter(lambda:f.read(2**20),b''):
            check.update(part)
    require(check.hexdigest()==record['sha1'] and filehash(archive)==PINS[site],'Bad archive')
    names=['Comments.xml','Posts.xml']
    with py7zr.SevenZipFile(archive,'r') as stream:
        files=stream.list()
        specs={}
        for n in names:
            item,=[m for m in files if m.filename==n]
            require(item.uncompressed>0 and item.crc32 is not None and not item.is_directory,'Metadata')
            specs[n]=(item.uncompressed,item.crc32)
        size=sum(v[0] for v in specs.values())
        require(shutil.disk_usage(dest).free>20*2**30+size*3,'Insufficient working space')
        stream.extract(path=dest,targets=names)
    require(set(x.name for x in dest.iterdir())==set(names),'Unexpected member')
    for n,(size,expected) in specs.items():
        f=dest/n
        require(f.resolve().parent==dest.resolve() and not f.is_symlink() and f.stat().st_size==size,
                'Wrong member')
        crc=0
        with f.open('rb') as fh:
            for chunk in iter(lambda:fh.read(1048576),b''):
                crc=crc32(chunk,crc)
        require(crc==expected,'Bad member CRC')


def rows(path):
    with path.open('rb') as f:
        for raw in f:
            if raw.lstrip().startswith(b'<row '):
                x=ET.fromstring(raw)
                require(x.tag=='row','Expected record')
                yield x.attrib


def process(site,temp,tick):
    import contextlib
    extraction(site,temp)
    tick('extracted',0)
    lookup={}
    for i,item in enumerate(rows(temp/'Posts.xml')):
        if i%50000==0:
            tick('post links',i)
        typ=item['PostTypeId']
        if typ in ('1','2'):
            key=int(item['Id'])
            require(key not in lookup,'Duplicate post')
            lookup[key]=key if typ=='1' else int(item['ParentId'])
    require(lookup,'Missing questions')
    totals=np.zeros((5,BUCKETS),np.int64)
    with contextlib.closing(sqlite3.connect(temp/'events.db')) as db:
        db.execute('CREATE TABLE t(q INTEGER,ts INTEGER,id INTEGER PRIMARY KEY,u INTEGER,tok BLOB,l INTEGER,h INTEGER,p INTEGER)')
        epoch=datetime(1970,1,1)
        for i,item in enumerate(rows(temp/'Comments.xml')):
            if i%25000==0:
                tick('comment scan',i)
            key=lookup.get(int(item['PostId']))
            if key is None or lookup.get(key)!=key:
                continue
            ts=(datetime.fromisoformat(item['CreationDate'])-epoch)
            t=ts.days*86400000+ts.seconds*1000+ts.microseconds//1000
            text=item.get('Text','')
            tokens=np.asarray(words(text),dtype='<u4')
            np.add.at(totals[key%5],tokens,1)
            db.execute('INSERT INTO t VALUES(?,?,?,?,?,?,?,?)',
                       (key,t,int(item['Id']),int(item.get('UserId') or -1),tokens.tobytes(),*profile(text)))
        db.commit()
        del lookup
        db.execute('CREATE INDEX ordered ON t(q,ts,id)')
        counts=totals.sum(0)-totals+.5
        prior=counts/counts.sum(1,keepdims=True)
        chunks=[]
        cur=db.execute('SELECT q,ts,u,tok,l,h,p FROM t ORDER BY q,ts,id')
        authors=set()
        for j,(room,stream) in enumerate(groupby(cur,key=lambda x:x[0])):
            if j%5000==0:
                tick('prefix model',j)
            group=[Turn(t,u,tuple(np.frombuffer(data,dtype='<u4').tolist()),a,h,p)
                   for _,t,u,data,a,h,p in stream]
            if len(group)<7:
                continue
            found=discussion(group,prior[room%5])
            if len(found)>=2:
                chunks.append((j,np.array(found,dtype=np.float64)))
                authors.update(x.user for x in group if x.user>0)
        require(len(authors)>=11 and len(chunks)>=11,'Local support')
        tick('thread draws',len(chunks))
        mat=np.concatenate([x for _,x in chunks])
        g=np.repeat(np.arange(len(chunks)),[len(x) for _,x in chunks])
        del chunks
        return score(mat,g)

def fixture(u):
    require(u in UNITS,'Unknown source')
    history=Counter([0,0,1])
    p=np.ones(5)/5
    v,_=language(p,history,[0,0])
    control,_=language(p,history,[2,2])
    require(v>0>control,'Repetition fixture')
    sample=[Turn(i*1000,k,(i%5,),1,1,int(i%2==0))
            for i,k in enumerate((1,2,2,3,3,4))]
    a=discussion(sample,p)
    require(len(a)==1 and a[0][-1]==2 and a[0][-2]==2,'Owner exclusion')
    return dict(four_turns=True,isolated_prefix=True,unknown_censored=True)


def assemble(u,d,token,replay=False):
    site=SITES[UNITS.index(u)]
    path=d/'cell-forum.json'
    if not replay:
        ready()
        def tick(phase,n):
            atomic(d/'WORK.json',dict(at=now(),site=site,stage=phase,count=n))
        tick('verify',0)
        with TemporaryDirectory(prefix='threads-',dir=d) as tmp:
            data=process(site,Path(tmp),tick)
        tick('checked',data['threads'])
        freeze(path,dict(unit=u,review=token,source=PINS[site],release=False,
                         data=data,sha=digest(data)))
    row=read(path)
    data=row['data']
    require(row['unit']==u and row['review']==token and row['source']==PINS[site]
            and row['sha']==digest(data) and row['release'] is False,'Forum replay')
    require(data['opportunities']>=2*data['threads']>=22 and
            len(set((x['endpoint'],x['term']) for x in data['terms']))==12,'Shape')
    for r in data['terms']:
        if not r.get('withheld'):
            require(math.isfinite(r['estimate']) and math.isfinite(r['low']) and
                    math.isfinite(r['high']) and r['low']<r['high'],'Invalid interval')
    return dict(unit=u,sample=data['threads'],rows=[dict(verified=True)],
                limit='One site. No causal, facial-contact, audio or between-site conclusion.')
