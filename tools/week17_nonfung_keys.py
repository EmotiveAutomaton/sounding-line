"""Structural eligibility for Week 17 transitions. Do not score an outcome here.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.

"""
from collections import Counter
from pathlib import Path
import time
import pandas as pd
import pyreadstat

from runners.drive.cards import week17 as w,week17_bind as b,week17_gate as gate
from runners.drive.cards.week15 import require,digest
from runners.stage14.common import filehash,freeze,now,read

LOG=w.STATE/'nonfung-key-proof.json'
SOURCES=dict(zip(('prompt','day','couple','need'),b.F['NONFUNG'].split()))
FILES=dict(prompt='*_ts.tsv',day='*_ts.tsv',couple='ESM*.sav',need='data study 2.dat')
COLUMNS={'prompt':'id day created_esm','day':'id day date','couple':'couple id trial','need':'id day'}


def inventory():
    bound=gate.authenticated('NONFUNG-bind')[0]
    admission=read(bound/'RESERVATION.json')['review']
    original=read(w.STATE/'reviews'/admission['review'])['pins']
    pins={}
    for key,name in SOURCES.items():
        source=b.folder(name)/'SOURCE.json'
        require(original[str(source.resolve())]==filehash(source),'Term or inventory change')
        path=b.one(name,FILES[key])
        item=[obj for obj in read(source)['local_files'] if (b.BASE/obj['path']).resolve()==path.resolve()]
        require(len(item)==1 and item[0]['bytes']==path.stat().st_size and
                item[0]['sha256']==filehash(path),'Unpinned diary')
        pins[key]=path
    return pins


def load(key,path):
    cols=COLUMNS[key].split()
    if key=='couple':
        df,m=pyreadstat.read_sav(str(path),usecols=cols)
        require(list(df.columns)==['id','couple','trial'],'Unexpected columns')
        require(df.groupby('id').couple.nunique().max()==1,'Reused person code')
        df['id']=df.id.astype(str)
    else:
        df=pd.read_table(path,usecols=cols,dtype={'id':str})
    require(not df.isna().any().any(),'Missing structural key')
    df['group']=df.couple.astype(str) if key=='couple' else df.id
    if key=='prompt':
        df['t']=pd.to_datetime(df.created_esm,utc=True,errors='raise')
    else:
        df['t']=df.trial if key=='couple' else df.day
        require((df.t==df.t.astype(int)).all(),'Noninteger occasion number')
    if key=='day':
        df['at']=pd.to_datetime(df.date,utc=True,errors='raise')
    return df


def pairs(key,df):
    # Return original row positions after constructing every legal link in clock order.
    ordered=df.sort_values(['id','t'],kind='stable')
    same=ordered.id.eq(ordered.id.shift())
    if key=='prompt':
        tied=ordered.duplicated(['id','t'],keep=False)
        valid=same&ordered.day.eq(ordered.day.shift())&~tied&~tied.shift(fill_value=False)
        valid &= ordered.t.gt(ordered.t.shift())
    else:
        require(not ordered.duplicated(['id','t']).any(),'Duplicate daily or trial key')
        valid=same&ordered.t.diff().eq(1)
        if key=='day':
            require(ordered['at'].diff()[valid].gt(pd.Timedelta(0)).all(),'Nonmonotone dates')
    require((ordered.group.eq(ordered.group.shift())|~valid).all(),'Cluster change')
    return list(zip(ordered.index[valid.shift(-1,fill_value=False)],ordered.index[valid]))


def walk(key,df):
    # Independent row walk. A tie invalidates both adjacent links and never bridges the gap.
    events=sorted(zip(df.id,df.t,df.index))
    counts=Counter((i,t) for i,t,_ in events)
    answer=[]
    for (i,a,k),(j,c,l) in zip(events,events[1:]):
        if i!=j:
            continue
        if key=='prompt':
            if counts[i,a]==counts[i,c]==1 and df.at[k,'day']==df.at[l,'day'] and a<c:
                answer.append((k,l))
        elif c==a+1:
            if key=='day':
                require(df.at[k,'at']<df.at[l,'at'],'Reversed study date')
            answer.append((k,l))
    return answer


def fixture():
    df=pd.DataFrame(dict(id=['a']*6+['b']*2,t=[1,2,2,3,4,5,1,2],day=[1]*5+[2,1,1]))
    df['group']=df.id
    for f in (pairs,walk):
        require(f('prompt',df)==[(3,4),(6,7)],'Tie, day or person crossing')
        require(f('need',df.drop(index=[2,4]))==[(0,1),(1,3),(6,7)],'Missed gap')
    try:
        pairs('couple',df)
    except ValueError:
        pass
    else:
        raise ValueError('Duplicate trial accepted')


def run():
    fixture()
    files=inventory()
    states={}
    for key,path in files.items():
        frame=load(key,path)
        links=pairs(key,frame)
        require(links==walk(key,frame),'Different eligible clocks')
        start=frame.loc[[l for l,r in links]]
        states[key]=dict(rows=len(frame),links=len(links),people=int(start.id.nunique()),
            clusters=int(start.group.nunique()),signature=digest(links),pin=filehash(path))
        if key=='day':
            verified=read(w.STATE/'verified-clock-keys.json')['adjacency']
            require(len(links)==verified['pairs'] and verified['pair_people']==states[key]['people'],'Day support changed')
    rec=dict(sources=states,operator=filehash(Path(__file__)),human_contrasts=0,
             scope='Clocks and identities only. Cannot identify the source of a hassle or a second independent slider.')
    if not LOG.exists():
        freeze(LOG,rec)
    require(read(LOG)==rec,'Review any support change')
    print([(k,r['links'],r['clusters']) for k,r in states.items()])


if __name__=='__main__':
    try:
        run()
    finally:
        freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),dict(at=now(),
               kind='opposite-domain clock validation',cpu_seconds=time.process_time()))
