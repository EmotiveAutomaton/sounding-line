"""DERIVE-2. Reconstruct the selected partner graph and qualify both horizons.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: a repeated voice or the actor's own
signal in a partner term can inflate apparent recovery. Preserve complete
components in inner and outer splits. Keep both speakers for each origin.
Verdict bands per arm, exhaustive: stop on broken coverage or replay,
exclude failed nulls and keep all supported comparisons descriptive.
"""
from collections import Counter
from pathlib import Path
import time
import numpy as np

from runners.stage14.common import REPO,read,filehash,now,freeze,atomic
from .week15 import require,digest
from . import week17 as w,week17_derive_1 as voice,week17_gate as gate
from . import week17_cal_derive_2 as bank,week17_room_forecast as learner

PARENTS=[w.HOLM,'DERIVE-2-cal','DERIVE-bind','DERIVE-1']
MEMORY,FORECAST=4,3500
DOC=w.DESIGN/'DYAD_CLOCKS.md'
SUP=REPO/'tools/week17_dyad_slots.py'
TEST=REPO/'tests/test_week17_dyad_control.py'
SHAPE=w.STATE/'inspections'/'seamless-clock-geometry.json'
WORLDS=[(name,dose) for name,dose in bank.WORLDS if name.startswith('dialog1-')]
GRID={f'W17-DERIVE-2-paired-{h}-{label[8:]}':(h,label,dose)
      for label,dose in WORLDS for h in (1,5)}
UNITS=list(GRID)
METHODS=(1,2,3,4,5,6,7,8,10,12,13)
PAIRS='0bc523a50eb4a3c76852e2fbf7e08903b81895740ae99dd49898adba060352f2'


def source_code():
    return [Path(x.__file__) for x in (voice,voice.graph,voice.raw,voice.raw.bind,bank,
            bank.b,bank.dyn,bank.m,gate,learner)]


def link():
    pairs={}
    for name,n in [('1P-IS',483),('3P-IS',1652)]:
        table,layout=voice.roster(name)
        require(len(layout)==n,'Source coverage')
        for a,_,group,_,b in layout:
            pair=tuple(sorted((a,b)))
            require(pairs.setdefault(pair,group)==group and a!=b,'Repeated call')
    keys=sorted(pairs)
    require(len(keys)==1065 and digest(keys)==PAIRS,'Conversation set')
    counts=Counter(pairs[k] for k in keys)
    order={g:i for i,(g,_) in enumerate(counts.most_common())}
    assignments=[order[pairs[k]] for k in keys]
    persons={}
    for (a,b),i in zip(keys,assignments,strict=True):
        require(voice.graph.parse(a)[2]!=voice.graph.parse(b)[2],'Invalid pair')
        for key in (a,b):
            speaker=voice.graph.parse(key)[2]
            require(persons.setdefault(speaker,i)==i and all(
                table[t][key]['bytes']>0 and len(table[t][key]['sha256'])==64
                for t in ('audio','vad')),'Disconnected speaker or missing side')
    require(len(persons)==276,'Roster drift')
    return table,keys,assignments


def prime():
    for code in PARENTS:
        gate.authenticated(code)
    def sources():
        return [filehash(f) for f in voice.raw.sources()+source_code()+[DOC,TEST,SUP,Path(__file__)]]
    before=sources()
    _,keys,assignments=link()
    doc=dict(parts=assignments,keys=digest(keys),inputs=before,release=False)
    require(before==sources(),'Manifest changed during review')
    if not SHAPE.exists():
        freeze(SHAPE,doc)
    require(read(SHAPE)==doc,'Geometry already registered differently')
    return layout()


def layout():
    m=read(SHAPE)
    require(m['keys']==PAIRS and not m['release'],'Geometry')
    ids=np.asarray(m['parts'],int)
    count=np.bincount(ids)
    require(ids.shape==(1065,) and len(count)==32 and count[:3].tolist()==[592,192,144]
            and np.all(count[1:]<=count[:-1]) and count[-1]>0,'Incomplete components')
    return np.repeat(ids,2)[:,None]


def ready():
    gate.authenticated(w.HOLM)
    bank.bind()
    state=read(gate.authenticated('DERIVE-2-cal')[0]/'RESULT.json')['decision']['methods']
    require(len(GRID)==20 and all(state[f'dialog1-M{j:02d}']['status'] in
            ('CALIBRATED_NULL','DISQUALIFIED_ON_NULL') for j in METHODS),'Calibration')
    g=layout()
    for tr,te in bank.folds(g,np.ones(len(g),bool),True):
        require(not set(g[tr,0]) & set(g[te,0]),'Outer split')
        for t,v in bank.folds(g,tr,False):
            require(not (te & (t|v)).any() and not set(g[t,0]) & set(g[v,0]),'Inner split')


def inputs(u):
    require(u in GRID,'Unknown part')
    return source_code()+[SHAPE,DOC,SUP,TEST]


def pack(raw,y):
    n=len(raw)
    require(raw.shape==(n,16,14) and n%2==0 and y.shape==(n,14),'Paired signal shape')
    peer=raw[np.arange(n)^1]
    return dict(history=raw,other=peer,future=y,
        role=np.sign(raw[:,-1].sum(1)-peer[:,-1].sum(1)),
        # The shared iterator reaches M14. No room score is retained.
        room=peer[:,-8:].mean(1),ratings=raw[:,-1],appraisal=raw[:,-3,:5],action=raw[:,-2,:5])


def generate(g,label,dose,i):
    n=len(g)
    require(n%2==0 and np.array_equal(g[::2],g[1::2]),'Broken pair')
    tag=label.split('-')[1]
    r=np.random.default_rng(18011200+i+1000*['smooth','axes','k4','k8','k10','k14'].index(tag))
    k=2 if tag=='axes' else 14 if tag=='smooth' else int(tag[1:])
    angle=np.arange(14)*2*np.pi/14
    load=np.stack([np.sin(angle),np.cos(angle)]) if k==2 else np.eye(k)[:,np.arange(14)%k]
    radial=np.sqrt(r.chisquare(4,size=(int(g.max())+1,1,1))/4)[g[:,0]]
    z=r.normal(size=(n,21,k))
    for t in range(1,21):
        z[:,t]=.73*z[:,t-1]+np.sqrt(1-.73**2)*z[:,t]
    x=(z@load+.25*bank.errors((n,21,14),r))/np.sqrt(1+.25**2)
    if dose:
        pulse=r.normal(size=(n,k))@load
        wash=r.normal(size=(n,k))@load
        def inject(x,b,w):
            return (x+w*b)/np.sqrt(1+w*w)
        x[:,13:15]=inject(x[:,13:15],pulse[:,None],1.8)
        x[:,8:16]=inject(x[:,8:16],wash[:,None],1.6)
        for h in (1,5):
            y=inject(x[:,15+h],pulse,dose*np.exp(-.8*(h-1)))
            x[:,15+h]=inject(y,wash[np.arange(n)^1],dose*(1-.83**h))
    return np.maximum(x/radial-.940964577235181,0.)


def panel(g,h,label,dose,i):
    x=generate(g,label,dose,i)
    data=pack(x[:,:16],x[:,15+h])
    rows=[]
    for fold in range(4):
        out=learner.estimate(data,g,fold,METHODS,lambda _:None)
        require('hold' not in out,'Invalid common variance')
        rows.extend(out['rooms'])
    rows.sort(key=lambda r:r['group'])
    counts=np.bincount(g[:,0])
    require([r['group'] for r in rows]==list(range(len(counts)))
        and [r['n'] for r in rows]==counts.tolist(),'Coverage')
    gains=np.array([r['gain'] for r in rows])
    return dict(index=i,mean=np.average(gains,axis=0,weights=counts).tolist(),
        equal=gains.mean(0).tolist(),floor=float((x[:,:16]==0).mean()))


def fixture(u):
    require(u in GRID,'Unknown grid')
    g=np.repeat(np.arange(16),4)[:,None]
    x=generate(g,'dialog1-k8-low',.35,3)
    y=generate(g,'dialog1-k8-high',.85,3)
    require(np.array_equal(x[:,:16],y[:,:16]) and not np.array_equal(x[:,20],y[:,20]),
            'Unpaired histories')
    m=pack(x[:,:16],x[:,16])
    require(np.array_equal(m['other'][::2],x[1::2,:16]) and
            np.array_equal(m['other'][1::2],x[::2,:16]),'Joint history')
    return dict(h=GRID[u][0],methods=list(METHODS),panels=200,paired=True)


def assemble(u,d,token,replay=False):
    h,label,dose=GRID[u]
    g=layout()
    rows=[]
    for k in range(0,200,5):
        f=d/f'cell-pair-{k:03d}.json'
        if not replay:
            atomic(d/'WORK.json',dict(at=now(),panels=k,total=200))
            chunk=[panel(g,h,label,dose,i) for i in range(k,k+5)]
            freeze(f,dict(unit=u,review=token,data=chunk,sha=digest(chunk)))
        v=read(f)
        require(v['unit']==u and v['review']==token and v['sha']==digest(v['data']) and
            [r['index'] for r in v['data']]==list(range(k,k+5)),'Checkpoint')
        rows.extend(v['data'])
    means,equal=[np.array([z[k] for z in rows]) for k in ('mean','equal')]
    floor=float(np.mean([z['floor'] for z in rows]))
    require(means.shape==equal.shape==(200,len(METHODS)+1) and np.isfinite(means).all()
        and np.isfinite(equal).all() and .74<floor<.86,'Panel completeness')
    return dict(unit=u,sample=200,rows=[dict(h=h,world=label,panels=200,methods=list(METHODS),
        calls=(means[:,1:]>=.005).sum(0).tolist(),mean=means.mean(0).tolist(),
        equal=equal.mean(0).tolist(),floor=floor,layout=filehash(SHAPE))],
        limit='Synthetic whole-component speech qualification. No human contrast or public vote.')


if __name__=='__main__':
    try:
        print('Paired rows',len(prime()))
    finally:
        freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
               dict(at=now(),kind='Dyad assignment verification',cpu_seconds=time.process_time()))
