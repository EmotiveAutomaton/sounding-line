"""Timestamp qualification and discussion response in the bound ConvoKit editions.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: skipping missing replies or crossing roots
can create spurious acceleration. Censor unclocked reply trees, and apply
the same model without forum votes, outcomes or links as features.
Verdict bands per arm, exhaustive: reject an edition or schema mismatch.
Hold clocks, tiny groups and degenerate terms. All others are descriptions.
"""
from pathlib import Path
from collections import Counter
from contextlib import closing
from itertools import groupby
from tempfile import TemporaryDirectory
import json,sqlite3,zipfile
import numpy as np

from runners.stage14.common import read,filehash,now,freeze,atomic,REPO
from .week15 import require,digest
from . import week17_forums as forum,week17 as w

PARENTS=forum.PARENTS
MEMORY,FORECAST=4,1000
PINS={
    'change-my-view':('ea9a4b14c3a7ab5216091433883c2476484d7cc251f63cefa926998be93d091e',
                      'winning-args-corpus/utterances.jsonl',351828683,1647874235,293297,3051,289850),
    'switchboard-corpus':('c903ef6542a9838d23fe5cf00c4cfc4727ca54cadb55c61916f090498141c817',
                          'switchboard-corpus/utterances.jsonl',37999613,4254901383,122646,1155,0)}
GRID={'W17-SOCIAL-3-CMV':'change-my-view','W17-SOCIAL-3-phone':'switchboard-corpus'}
UNITS=list(GRID)
EXCLUDE={'','[deleted]','[removed]','deleted','deltabot','automoderator'}


def ready():
    forum.ready()


def inputs(u):
    slug=GRID[u]
    folder=forum.bind.folder(slug)
    path=forum.bind.one(slug,'*.zip')
    require(path.resolve().is_relative_to(folder.resolve()) and filehash(path)==PINS[slug][0],'ZIP source')
    loc=forum.gate.authenticated('SOCIAL-bind')[0]
    item=read(loc/'RESERVATION.json')['review']
    pins=read(w.STATE/'reviews'/item['review'])['pins']
    docs=[folder/k for k in ('SOURCE.json','REPORTING_R48.md')]
    require(all(pins[str(p.resolve())]==filehash(p) for p in docs),'Source terms')
    return docs+[path,Path(forum.__file__),Path(forum.bind.__file__),Path(forum.coef.__file__),
        Path(forum.gate.__file__),REPO/'tools/week17_sequence_slots.py',w.DESIGN/'FORUMS.md',
        w.DESIGN/'CONVERSATION_CLOCKS.md',REPO/'tests/test_week17_dialogue_sources.py']


def clock(x):
    if x is None:
        return None
    try:
        v=float(x)
    except (ValueError,TypeError):
        return None
    if not 946684800<=v<=1798156800:
        return None
    return round(1000*v)


def original(name,text,known):
    actor=str(name or '').strip().casefold()
    if actor in EXCLUDE or not isinstance(text,str) or text.strip().casefold() in EXCLUDE:
        return -1
    return known.setdefault(actor,len(known)+1)


def commands(path,slug):
    _,member,size,crc,*_=PINS[slug]
    with zipfile.ZipFile(path) as z:
        versions=[m for m in z.infolist() if m.filename==member]
        require(len(versions)==1 and (versions[0].file_size,versions[0].CRC)==(size,crc),'Member changed')
        with z.open(versions[0]) as stream:
            for line in stream:
                if line.strip():
                    yield json.loads(line)


def scan(path,slug,tick,db):
    db.execute('CREATE TABLE msg(g INTEGER,t INTEGER,ord INTEGER,u INTEGER,words BLOB,l INTEGER,h INTEGER,p INTEGER)')
    folds=np.zeros((5,forum.BUCKETS),np.int64)
    who={}
    roots={}
    seen=set()
    bad=set()
    first=Counter()
    stamped=n=0
    for j,raw in enumerate(commands(path,slug)):
        if j%25000==0:
            tick('clock coverage',j)
        key=raw.get('root') if slug=='change-my-view' else raw.get('conversation_id')
        require(key is not None and raw['id'] is not None,'Missing identity')
        group=roots.setdefault(key,len(roots))
        n+=1
        stamped+=int(raw.get('timestamp') is not None)
        if slug=='switchboard-corpus':
            continue
        id_pair=(group,raw['id'])
        if id_pair in seen:
            bad.add(group)
        seen.add(id_pair)
        if raw.get('reply-to') is None:
            first[group]+=1
            continue
        ts=clock(raw.get('timestamp'))
        if ts is None:
            bad.add(group)
            continue
        text=raw.get('text')
        user=original(raw.get('user'),text,who)
        if user<=0:
            text=''
        tokens=np.asarray(forum.words(text),dtype='<u4')
        db.execute('INSERT INTO msg VALUES(?,?,?,?,?,?,?,?)',
                   (group,ts,j,user,tokens.tobytes(),*forum.profile(text)))
    require((n,len(roots),stamped)==PINS[slug][-3:],'Roster mismatch')
    if not stamped:
        return dict(hold='No recorded reply times in this transcript edition.',inventory=n)
    bad.update(g for g in roots.values() if first[g]!=1)
    db.commit()
    db.execute('CREATE INDEX seq ON msg(g,t,ord)')
    # Keep entire threads out of reference estimation. Never append a vote.
    for room,blob in db.execute('SELECT g,words FROM msg'):
        if room not in bad:
            np.add.at(folds[room%5],np.frombuffer(blob,dtype='<u4'),1)
    prior=folds.sum(0)-folds+.5
    prior/=prior.sum(1,keepdims=True)
    cursor=db.execute('SELECT g,t,u,words,l,h,p FROM msg ORDER BY g,t,ord')
    groups=[]
    users=set()
    for i,(room,source) in enumerate(groupby(cursor,key=lambda x:x[0])):
        if i%250==0:
            tick('root folds',i)
        if room in bad:
            continue
        turns=[forum.Turn(t,u,tuple(np.frombuffer(data,dtype='<u4').tolist()),l,h,p)
               for _,t,u,data,l,h,p in source]
        v=forum.discussion(turns,prior[room%5])
        if len(v)>=2:
            users.update(t.user for t in turns if t.user>0)
            groups.append(np.asarray(v,float))
    require(len(users)>=11 and len(groups)>=11,'Roster review')
    tick('root resampling',len(groups))
    a=forum.score(np.concatenate(groups),np.repeat(np.arange(len(groups)),list(map(len,groups))))
    return dict(a,inventory=n,excluded=len(bad),roots=len(roots))


def fixture(u):
    require(u in GRID and clock(1600000001)-clock('1600000000')==1000 and clock(None) is None
            and clock('bad') is None and clock(33) is None,'Clock')
    known={}
    require(original('[deleted]','question?',known)<0 and original('DeltaBot','ok',known)<0
            and original('aa','ok',known)==original('Aa','yes',known)>0,'Speaker')
    return dict(clock='epoch seconds',window=4,partition='thread',prefix=True)


def assemble(u,d,token,replay=False):
    slug=GRID[u]
    path=d/'cell-room.json'
    if not replay:
        ready()
        def tick(stage,n):
            atomic(d/'WORK.json',dict(at=now(),stage=stage,n=n))
        with TemporaryDirectory(dir=d,prefix='comments-') as temp:
            with closing(sqlite3.connect(Path(temp)/'index.db')) as db:
                data=scan(forum.bind.one(slug,'*.zip'),slug,tick,db)
        freeze(path,dict(unit=u,review=token,data=data,sha=digest(data)))
    row=read(path)
    data=row['data']
    require(row['unit']==u and row['review']==token and digest(data)==row['sha']
            and data['inventory']==PINS[slug][-3],'Changed room data')
    if 'hold' in data:
        require(slug=='switchboard-corpus','Missing time')
    else:
        require(data['threads']>=11 and len(data['terms'])==12 and all(
            t.get('withheld') or (t['low']<t['high'] and np.isfinite(t['estimate']))
            for t in data['terms']),'Interval')
    return dict(unit=u,sample=data['inventory'],rows=[dict(verified=True)],
                limit='Timing and exploratory language only. No estimate of private intent or visual contact.')
