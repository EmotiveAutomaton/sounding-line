"""Observable entry outside the last speaking pair in four-person or larger rooms.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
The failure direction under the null is a false positive from arbitrary
ordering of time ties. Under the alternative a dropped intervening speaker
can turn a real entry into a false negative. Guard both directions.
Gates, null/alternative/direction: both cases require a bound source,
unique onsets and two different speakers before the response.
Verdict bands per arm, exhaustive: reject drift, withhold unsupported cells
or give room descriptions only. No private belief or prediction claim.
"""
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path
import re
import time
import xml.etree.ElementTree as ET
from zipfile import ZipFile

import numpy as np

from . import (week16 as w, week16_audit as audit, week16_bank as bank,
               week16_bind_room as bound)
from .week15 import digest, require
from runners.stage14.common import now, atomic, freeze, read

PLAN=w.DESIGN/'ROOM_MEETINGS.md'
ID='{http://nite.sourceforge.net/}id'
SOURCES=('AMI','ICSI','GAP')
METRICS=('entry after focal mark','entry after comparator','paired entry difference',
         'midpoint diversity','three-quarter diversity','diversity change')
OUTCOMES=('Group_Sat','AGS')


def inputs(u):
    _,gap,ami,icsi,_=bound.files()
    cal=w.completed('ROOM-1-cal')
    return [PLAN,Path(bound.__file__),Path(bound.cc.__file__),Path(bank.__file__),
            *audit.registered('ROOM-bind',[gap,ami,icsi]),
            *bound.s.pinned(bound.KEYS[1:],[]),cal/'COMPLETE.json',cal/'RESULT.json']


def files(z):
    entries=[f for f in z.namelist() if bound.safe(f) and f.endswith('.xml')]
    require(len(entries)==len(set(entries)),'Duplicate XML entry')
    return entries


def ami(path):
    with ZipFile(path) as z:
        names=files(z)
        def doc(name):
            f,=[f for f in names if Path(f).name==name]
            return ET.fromstring(z.read(f))
        meta=doc('meetings.xml')
        people={(m.get('observation'),a.get('nxt_agent')):a.get('global_name')
                for m in meta if m.get('type')=='scenario' for a in m}
        ontology={t.get(ID):t.get('name') for category in doc('da-types.xml') for t in category}
        require(len(meta)==171 and {'el.inf','el.sug','el.ass','el.und','inf','sug'}<=set(ontology.values()),
                'Changed AMI vocabulary')
        streams=defaultdict(list)
        for name in names:
            if not name.endswith('.dialog-act.xml'):
                continue
            room,actor=Path(name).name.split('.')[:2]
            if (room,actor) not in people:
                continue
            person=people[room,actor]
            require(person and person.strip(),'Ambiguous AMI speaker')
            filename=room+'.'+actor+'.words.xml'
            words=doc(filename)
            lookup={x.get(ID):i for i,x in enumerate(words)}
            require(len(lookup)==len(words),'Ambiguous word clock')
            for act in ET.fromstring(z.read(name)):
                role=''
                child,=[x.get('href') for x in act if x.tag.endswith('child')]
                require(child.split('#')[0]==filename,'AMI clock points to another channel')
                ids=re.findall(r'id\(([^)]+)\)',child)
                start,end=lookup[ids[0]],lookup[ids[-1]]
                require(len(ids) in (1,2) and start<=end,'Invalid act span')
                onset=next((float(a.get('starttime')) for a in words[start:end+1]
                            if a.get('starttime') is not None),None)
                for p in act:
                    if p.tag.endswith('pointer'):
                        link,=re.findall(r'id\(([^)]+)\)',p.get('href'))
                        role=ontology[link]
                code=1 if role in ('el.inf','el.sug','el.ass','el.und') else -1 if role in ('inf','sug') else 0
                streams[room].append((onset,person,code))
        return streams,{}


def icsi(path):
    streams=defaultdict(list)
    with ZipFile(path) as z:
        for name in files(z):
            if not name.endswith('.dialogue-acts.xml'):
                continue
            room=Path(name).name.split('.')[0]
            for act in ET.fromstring(z.read(name)):
                label=act.get('type','')
                tag=re.split(r'[^a-z]',label,1)[0]
                ask=tag in ('qy','qw','qo','qr','qrr') and '^rt' not in label
                who=act.get('participant')
                require(who and who.strip(),'Unknown ICSI role')
                streams[room].append((float(act.get('starttime')),who,1 if ask else -1 if tag=='s' else 0))
    require(len(streams)==75,'Changed ICSI scope')
    return streams,{}


def gap(path):
    g=bound.cc.archive(path)
    meta=next(g)
    rooms={k:v for k,v in meta.items() if v['Meeting Size']>=4}
    streams=defaultdict(list)
    for row in g:
        room=row['conversation_id']
        if room not in rooms:
            continue
        minutes,seconds=str(row['timestamp']).split(':')
        onset=60*int(minutes)+float(seconds)
        require(0<=float(seconds)<60 and row['speaker'],'Invalid group record')
        d=row['meta']['Decision']
        code=1 if d=='Proposal' else -1 if d is None or str(d).lower()=='nan' else 0
        streams[room].append((onset,row['speaker'],code))
    require(len(meta)==28 and len(rooms)==len(streams)==6 and
            all(len({s for t,s,c in streams[k]})==rooms[k]['Meeting Size'] for k in rooms),'GAP roster')
    outcomes={k:[float(v[j]) for j in OUTCOMES] for k,v in rooms.items()}
    require(np.isfinite(list(outcomes.values())).all(),'Incomplete GAP outcomes')
    return streams,outcomes


def measure(events):
    people={p for _,p,_ in events}
    valid=sorted((t,p,k) for t,p,k in events if t is not None and np.isfinite(t))
    require(len(people)>=4 and {p for _,p,_ in valid}==people,'Lost active speaker')
    times=Counter(t for t,p,k in valid)
    def diversity(part):
        last=valid[int(np.ceil(len(valid)*part))-1][0]
        counts=np.array(list(Counter(p for t,p,k in valid if t<=last).values()),float)
        return (1-np.square(counts/counts.sum()).sum())/(1-1/len(people))
    rates={1:[],-1:[]}
    for (a,x,_),(b,y,k),(c,z,_) in zip(valid,valid[1:],valid[2:]):
        if k and x!=y and times[a]==times[b]==times[c]==1:
            rates[k].append(int(z!=x and z!=y))
    sizes=[len(rates[k]) for k in (1,-1)]
    half,later=diversity(.5),diversity(.75)
    values=None
    if min(sizes):
        qa,qb=[np.mean(rates[k]) for k in (1,-1)]
        values=[qa,qb,qa-qb,half,later,later-half]
    return people,values,sizes,len(events)-len(valid),half


def membership(groups):
    parent=list(range(len(groups)))
    assigned={}
    def find(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    for i,group in enumerate(groups):
        for person in group:
            k=assigned.setdefault(person,i)
            parent[find(k)]=find(i)
    return np.unique([find(i) for i in range(len(groups))],return_inverse=True)[1]


def intervals(values,idx,rng):
    n=int(idx.max()+1)
    draws=rng.integers(n,size=(2000,n))
    weights=np.bincount(idx)
    sums=np.zeros((n,values.shape[1]))
    np.add.at(sums,idx,values)
    x=sums[draws].sum(axis=1)/weights[draws].sum(axis=1,keepdims=True)
    return triples(values.mean(0),x)


def triples(estimate,draws):
    require(draws.shape==(2000,len(estimate)) and np.isfinite(draws).all(),'Invalid cluster draws')
    return np.vstack([estimate,np.quantile(draws,[.025,.975],axis=0)]).T.tolist()


def scores(x,y):
    require(y.shape==(6,2) and x.shape==(6,),'Survival task unit')
    rng=bank.stream('ROOM-meetings','task',0)
    draws=rng.integers(6,size=(2000,6))
    result=dict(means=triples(y.mean(0),y[draws].mean(axis=1)))
    x=x-x.mean()
    if x@x<1.e-12:
        return result
    weight=x/(x@x)
    slope=weight@y
    residual=y-y.mean(0)-np.outer(x,slope)
    sim=slope+np.einsum('i,bij->bj',weight,residual[draws])
    perm=np.array([weight@y[list(p)] for p in permutations(range(6))])
    return dict(**result,slopes=triples(.1*slope,.1*sim),
                exact=(np.abs(perm)>=np.abs(slope)-1.e-12).mean(0).tolist())


def describe(name,path):
    rooms,outcomes={'GAP':gap,'ICSI':icsi,'AMI':ami}[name](path)
    records={r:measure(v) for r,v in sorted(rooms.items()) if len({p for _,p,_ in v})>=4}
    chosen=[r for r,v in records.items() if v[1] is not None]
    require(chosen and (not outcomes or set(records)==set(outcomes)),'No support')
    actors=[records[r][0] for r in chosen]
    count=len(set.union(*actors))
    require(count>=11,'Speaker floor')
    mat=np.array([records[r][1] for r in chosen])
    labels=membership(actors)
    groups=int(labels.max()+1)
    support=np.sum([records[r][2] for r in chosen],axis=0).tolist()
    out=dict(source=name,rooms=len(chosen),people=count,components=groups,windows=support,
             missed=sum(records[r][3] for r in chosen),
             measures=intervals(mat,np.arange(len(chosen)),bank.stream('ROOM-meetings',name,0)))
    if 1<groups<len(chosen):
        out['components_ci']=intervals(mat,labels,bank.stream('ROOM-meetings',name,1))
    if outcomes:
        people=len(set.union(*(v[0] for v in records.values())))
        require(people>=11 and people==24 and (count==people or people-count>=11),'GAP coverage')
        out['task']=scores(np.array([v[4] for v in records.values()]),
                           np.array([outcomes[k] for k in records]))
    return out


def fixture(u):
    a,b,c,missing,_=measure([(0,'p',0),(1,'q',1),(2,'r',0),(3,'s',-1),(4,'r',0)])
    require(c==[1,1] and b[:3]==[1.,0.,1.] and len(a)==4 and not missing,'Planted entry')
    require(measure([(0,'p',0),(1,'q',1),(1,'r',0),(2,'s',-1),(3,'q',0)])[1] is None,'Tied event')
    require(membership([{'a'},{'b'},{'a','b'},{'d'}]).tolist()==[0,0,0,1],'Unlinked roles')
    x=np.arange(6)/10.
    check=scores(x,np.column_stack([x,-2*x]))
    require(np.allclose(np.array(check['slopes'])[:,0],[.1,-.2]) and
            np.allclose(check['exact'],[2/720,2/720]),'Task direction or exact tail')
    return dict(oracle=True,groups=3,draws=2000,private=False)


def assemble(u,d,token,replay=False):
    require(read(w.completed('ROOM-1-cal')/'RESULT.json')['qualified'],'ROOM screen changed')
    _,g,a,i,_=bound.files()
    rows=[]
    for pos,(key,path) in enumerate(zip(SOURCES,(a,i,g),strict=True)):
        f=d/('cell-'+key+'.json')
        if not replay:
            atomic(d/'STAGE.json',dict(at=now(),stage=key,completed=pos,cpu=time.process_time()))
            value=describe(key,path)
            freeze(f,dict(value=value,token=token,sha=digest(value)))
        v=read(f)
        require(v['token']==token and v['sha']==digest(v['value']) and v['value']['source']==key,
                'Mismatched room checkpoint')
        rows.append(v['value'])
    return dict(sample=sum(r['rooms'] for r in rows),rows=rows,retain=False,
                limit='Repeated speakers link meetings. The next act cannot identify a private starting belief.')
