"""Transfer preparation using verified stimulus-relative viewer episodes.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: using device zero as stimulus onset or
mixing scan aliases can change the sign. A fractional device phase can lead
to needless exclusions. Check irregular samples and off-grid event fixtures.
Verdict bands per arm, exhaustive: hold absent or ambiguous joins, unaligned
epochs or unavailable sensors. Retain all qualified intervals locally only.
"""
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd
import io
import json
from runners.stage14.common import now,read,filehash,atomic,freeze,REPO
from . import week17 as w,week17_film as film,week17_joint_records as auth
from .week15 import require,digest

UNITS=['W17-DERIVE-2-stimulus-'+str(i+1) for i in range(10)]
PARENTS=film.PARENTS
MEMORY,FORECAST=4,2600


def ready():
    film.ready()
    for k in film.UNITS:
        auth.engineering(k)


def inputs(u):
    require(u in UNITS,'Partition')
    files=[]
    for k in film.UNITS:
        d=auth.engineering(k)
        files.extend([d/'COMPLETE.json',d/'CHECKS.json',d/'cell-index.json'])
    return [*files,*film.inputs(film.UNITS[1]),Path(film.__file__),Path(auth.__file__),
            REPO/'tools/week17_companion_slots.py',REPO/'tests/test_week17_episode.py',
            w.DESIGN/'STIMULUS.md']


def timing(events,seconds):
    if len(events)!=3 or list(events.trial_type)!=['rest','film','rest']:
        return None,'event layout'
    starts=events.onset.to_numpy(dtype=float)
    duration=events.duration.to_numpy(dtype=float)
    if (not np.all(np.isfinite([starts,duration])) or not np.all(np.diff(starts)>0)
            or np.min(duration)<=0 or np.any(starts[:-1]+duration[:-1]>starts[1:]+.01)):
        return None,'event order'
    if abs(duration[1]-seconds)>1:
        return None,'duration'
    return float(starts[1]),'verified'


def bins(data,start,seconds):
    """Use original physical times, never interpolating or replacing a dropped sample."""
    t=data[:,0]
    if len(t)<1000 or not np.isfinite(t).all() or not np.all(np.diff(t)>0):
        return None,'time'
    if abs(float(np.median(np.diff(t)))-.001)>.00001:
        return None,'sampling'
    edges=np.searchsorted(t,start+np.arange(seconds+1))
    rows=[]
    for i,(a,b) in enumerate(zip(edges,edges[1:])):
        if not 999<=b-a<=1001:
            continue
        u=t[a:b]
        if u[0]-start-i>.00101 or start+i+1-u[-1]>.00101:
            continue
        if np.max(abs(np.diff(u)-.001))>.00001:
            continue
        x=data[a:b,1:]
        if not np.isfinite(x).all() or (np.ptp(x,axis=0)<=0).any():
            continue
        rows.append([i,float(np.std(x[:,0])),float(np.mean(x[:,1])),float(np.std(x[:,1]))])
    return (rows,'aligned') if rows else (None,'no intact epochs')


def sample(pins,key,start,seconds):
    meta=json.loads(film.load(pins,key.replace('.tsv.gz','.json')))
    cols=meta['Columns']
    if (meta['SamplingFrequency']!=1000 or len(cols)<4 or cols[0]!='time'
            or not cols[1].startswith('PPG') or cols[3]!='RESP'):
        return None,'sensors'
    v=pd.read_csv(io.BytesIO(film.load(pins,key)),compression='gzip',sep='\t',header=None,
                  usecols=[0,1,3],dtype=float,na_values=['n/a','NaN'],engine='c')
    return bins(v.to_numpy(),start,seconds)


def event_index(paths):
    events={}
    for path in paths:
        if '/func/' in path and path.endswith('_events.tsv') and '_acq-' in path:
            key=path.split('_task-')[0],path.split('_acq-')[1].removesuffix('_events.tsv')
            events.setdefault(key,[]).append(path)
    return events


def extract(u,d,token):
    ready()
    j=UNITS.index(u)
    pins=film.inventory(1)
    who=film.roster(pins)
    require(len(who)==30,'Viewer panel')
    clocks=event_index(pins)
    tasks=[r for part in range(1,6) for r in film.select(pins,who,part)[0] if r[0]%10==j]
    require(0<len(tasks)<=42,'Assignment')
    size=[]
    for m in range(14):
        d0=w.RAW/film.UNITS[0]
        cell=read(d0/('cell-film-%02d.json'%m))
        seconds,={len(a[1]) for _,a in cell['records']}
        size.append(seconds)
    records=[]
    codes=Counter()
    for h,(person,movie,signal) in enumerate(tasks):
        stamp=signal.split('_task-')[0],film.FILMS[movie]
        atomic(d/'WORK.json',dict(at=now(),processed=h,total=len(tasks)))
        if len(clocks.get(stamp,[]))!=1:
            codes['unmatched']+=1
            continue
        event=clocks[stamp][0]
        df=pd.read_csv(io.BytesIO(film.load(pins,event)),sep='\t')
        start,state=timing(df,size[movie])
        if start is None:
            codes[state]+=1
            continue
        seconds=min(size[movie],int(np.floor(float(df.duration.iloc[1]))))
        series,state=sample(pins,signal,start,seconds)
        codes[state]+=1
        if series:
            records.append([person,movie,series])
    return dict(records=records,coverage=dict(codes),expected=len(tasks))


def fixture(u):
    require(u in UNITS,'Assignment')
    t=np.arange(-2000,5001)/1000+.00049
    data=np.c_[t,np.sin(t),np.cos(t)]
    a,s=bins(data,.34341,4)
    require(s=='aligned' and len(a)==4 and len(bins(np.delete(data,3122,axis=0),.34341,4)[0])==3,'Gap')
    return dict(raw=True,edges=4)


def assemble(u,d,token,replay=False):
    f=d/'cell-stimulus.json'
    if not replay:
        data=extract(u,d,token)
        freeze(f,dict(unit=u,token=token,data=data,sha=digest(data)))
    r=read(f)
    data=r['data']
    require(r['unit']==u and r['token']==token and r['sha']==digest(data),'Replay')
    require(len(data['records'])==data['coverage'].get('aligned',0) and
            sum(data['coverage'].values())==data['expected'],'Count')
    for viewer,movie,sequence in data['records']:
        require(viewer%10==UNITS.index(u) and 0<=movie<14 and np.isfinite(sequence).all() and
                (np.diff(np.array(sequence)[:,0])>0).all(),'Signal')
    return dict(unit=u,sample=data['expected'],rows=[dict(verified=True)],
                limit='Event-clock verification, no viewer comparison, interpretation or individual release.')
