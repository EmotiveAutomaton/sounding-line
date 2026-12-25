"""Held-film by held-viewer transfer of stimulus annotation dynamics.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: pairing raters with viewers by key or
learning from their test films inflates transfer. Unclocked signals can erase
it. Require independent releases and crossing coverage before any score.
Verdict bands per arm, exhaustive: refuse incomplete clocks, overlap, failed
null or broken replay. Hold an unsupported endpoint and retain local totals.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import REPO,now,read,filehash,atomic,freeze
from .week15 import require,digest
from . import week17 as w,week17_episode as episode,week17_dialog_temporal as cross
from . import week17_joint_records as auth

film=cross.film
PARENTS=film.PARENTS
MEMORY,FORECAST=5,5400
UNITS=['W17-DERIVE-2-transfer-%02d-%d'%(k+1,t) for t in range(5) for k in range(9)]


def ready():
    film.ready()
    auth.engineering(film.UNITS[0])
    for u in episode.UNITS:
        auth.engineering(u)


def sources():
    for k in [film.UNITS[0],*episode.UNITS]:
        yield auth.engineering(k)


def inputs(u):
    require(u in UNITS,'Unknown partition')
    files=[]
    for d in sources():
        files.extend([d/'COMPLETE.json',d/'CHECKS.json',d/'RESULT.json'])
    return files+[Path(m.__file__) for m in (
        film,episode,cross,auth,film.gate,film.bank,film.dyn,film.ridge)]+[
        REPO/'tools/week17_companion_slots.py',REPO/'tests/test_week17_transfer.py',
        w.DESIGN/'TRANSFER.md']


def consensus(d):
    byfilm=[]
    for j in range(14):
        row=read(d/('cell-film-%02d.json'%j))
        require(digest(row['records'])==row['sha'] and row['film']==j,'Annotation check')
        data={k:[] for k in cross.KEYS}
        for i,(name,values) in row['records']:
            if name in data:
                data[name].append((i,np.array(values,float)))
        require(all(len(a)>=3 for a in data.values()),'Missing reference')
        byfilm.append(np.stack([cross.panel(a,np.ones(44,bool)) for a in data.values()],axis=1))
    return byfilm


def examples(history,values,phase):
    # A complete outcome bin starts five seconds after the final annotation bin.
    rows=np.asarray(values,dtype=float)
    end=rows[:,0].astype(int)-5
    require(np.array_equal(rows[:,0],end+5) and np.all(np.diff(end)>0),'Episode ordering')
    take=(end>=15)&(end<len(history))&(end%5==phase)
    x=history[end[take,None]+np.arange(-15,1)]
    good=np.isfinite(x).all((1,2))
    return x[good],rows[take][good,1:]


def build(phase):
    root,*parts=list(sources())
    trace=consensus(root)
    seen=set()
    x=[]
    y=[]
    groups=[]
    expected=0
    for part in parts:
        row=read(part/'cell-stimulus.json')
        a=row['data']
        require(digest(a)==row['sha'],'Signal verification')
        expected+=a['expected']
        for person,movie,series in a['records']:
            require((movie,person) not in seen,'Ambiguous same-viewer movie')
            seen.add((movie,person))
            h,target=examples(trace[movie],series,phase)
            if len(h):
                x.append(h)
                y.append(target)
                groups.extend([[movie,person]]*len(h))
    require(expected==418 and groups,'Event inventory')
    key=np.array(groups)
    require(len(set(key[:,1]))>=11 and len(set(key[:,0]))>=11,'Insufficient transfer')
    raw=np.concatenate(x)
    last=raw[:,-1]
    return dict(history=raw,appraisal=last[:,:4],action=np.c_[last[:,4:6].mean(1),last[:,6:9]],
                future=np.concatenate(y)),key


def fixture(u):
    require(u in UNITS,'Unknown crossing')
    v=np.arange(60,dtype=float)
    history=np.repeat(v[:,None],14,axis=1)
    obs=np.column_stack([v,v,v,v])
    full=0
    for t in range(5):
        x,y=examples(history,obs,t)
        require(np.all(x[:,-1,0]==y[:,0]-5) and np.all(x[:,0,0]==y[:,0]-20),'Horizon')
        full+=len(x)
    require(full==40,'Time coverage')
    return dict(phases=5,horizon=5,films=14,units='whole viewer')


def assemble(u,d,token,replay=False):
    p=d/'cell-transfer.json'
    phase,part=divmod(UNITS.index(u),9)
    if not replay:
        ready()
        def progress(k):
            atomic(d/'WORK.json',dict(at=now(),fit=k,steps=7,phase=phase))
        progress(-1)
        data,units=build(phase)
        prediction=cross.predict(data,units,part,progress)
        payload=dict(phase=phase,fold=part,rows=prediction)
        freeze(p,dict(unit=u,token=token,data=payload,sha=digest(payload)))
    row=read(p)
    a=row['data']
    require(row['unit']==u and row['token']==token and digest(a)==row['sha']
            and (a['phase'],a['fold'])==(phase,part),'Replay')
    for r in a['rows']:
        require(len(r['totals'])==11 and np.isfinite(r['totals']).all() and r['n']>0,'Score shape')
    return dict(unit=u,sample=sum(r['n'] for r in a['rows']),rows=[dict(verified=True)],
                limit='Local stimulus-to-physiology forecast. No individual claim or released fold estimate.')
