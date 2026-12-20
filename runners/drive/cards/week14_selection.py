"""Common-support comparisons and sensitivity to missing records.
DESIGN CHECK (2026-12-19)
Lessons read: LESSONS sections 2–5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null a one-direction shift does
not imply jointly opposed intervals. Under the alternative a pair can cross
with one lower bound above zero and the other upper bound below zero.
Failure direction: matching a consequence can inflate apparent separation.
Few discordant contexts can mask a useful association.
Verdict bands per arm, exhaustive: under 20 people report support only.
A crossing is a description only. Over ten adverse rank flags in 200
holds the reading. Passing leaves the need for independent verification.
"""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.special import ndtri
from . import week14 as w, week14_worlds as sim, week14_geometry as g, week14_transport as t
from runners.stage14.common import read, freeze, atomic
import time

OUTPUT = ['int_angry','int_sad','int_proud','int_relaxed']


def inputs(u):
    src = g.inputs(u) if 'crossover' in u else sim.inputs(u)
    return {**src, Path(sim.__file__):None, w.DESIGN/'SELECTION.md':None,
            w.REPO/'tools/week14_selection.py':None}


def match(f,left,right,condition):
    a,b = f[left].max(axis=1),f[right].max(axis=1)
    use = (a>3)^(b>3)
    z = f.loc[use,['id',*OUTPUT]].copy()
    z['side'] = (a[use]>3).astype(int)
    z['level'] = np.maximum(a[use],b[use])
    z['bin'] = np.minimum(9,f.loc[use,'int_pleasure']//10) if condition else 0
    keys = ['id','level','bin']
    cells = z.groupby([*keys,'side'])
    n = cells.size().unstack('side').reindex(columns=[0,1],fill_value=0).fillna(0)
    shared = n.min(axis=1)
    common = shared[shared>0]
    if common.empty:
        return np.empty((0,4)),0,len(f)
    avg = cells[OUTPUT].mean().unstack('side').loc[common.index]
    diff = avg.xs(1,axis=1,level='side')-avg.xs(0,axis=1,level='side')
    values = diff.mul(common,axis=0).groupby(level='id').sum()
    values = values.div(common.groupby(level='id').sum(),axis=0)
    w.require(np.isfinite(values.to_numpy()).all(),'Nonfinite match')
    mass = int(common.sum())
    return values[OUTPUT].to_numpy(),mass,len(f)-2*mass


def simultaneous(v,key):
    gen=w.rng('joint',key)
    center=v.mean(0)
    deviations=[]
    for _ in range(20):
        boot=v[gen.integers(0,len(v),(100,len(v)))].mean(1)
        deviations.extend(np.abs(boot-center).max(1))
    radius=float(np.quantile(deviations,.95))
    return [(float(x),[float(x-radius),float(x+radius)]) for x in center]


def crossover(u):
    key=u[-4:]
    cols=[*t.INPUTS,*OUTPUT,'int_pleasure']
    pairs=[('Adverse',['status_criticised','status_upstaged'],['status_ignored','status_sidelined'])]
    if key=='0057':
        cols.append('comfort')
        pairs.append(('Positive',['status_respected'],['comfort']))
    f=t.di.interactions(key,cols)
    rows=[['All interactions',len(f),'reports']]
    iv,sizes={},{}
    for name,a,b in pairs:
        source=f.dropna(subset=[*a,*b,*OUTPUT,'int_pleasure'])
        rows.append([name+' complete',len(source),'reports'])
        for condition in (False,True):
            tag = name+(' pleasure matched' if condition else ' exposure matched')
            values,mass,lost = match(source,a,b,condition)
            rows.extend([[tag+' contributors',len(values),'people'],
                         [tag+' weight per side',mass,'reports'],
                         [tag+' unmatched mass',lost,'reports']])
            if len(values)<20:
                continue
            for col,(x,ci) in zip(OUTPUT,simultaneous(values,(u,tag))):
                label=tag+' '+col[4:]
                rows.append([label,x,'rating steps'])
                iv[label]=ci
                sizes[label]=len(values)
    return w.report(f'Do reported feelings differ between equally intense contexts within the same person in {key}?',
        t.di.SOURCE+f'. Diary {key}. Complete interactions for each comparison and contributors with both kinds of report.',
        'Subtract ignored or sidelined from criticised or upstaged. In 0057 also subtract comfort from respect. Match the high side by maximum rating within person, first alone and then within pleasure bins. Weight a cell by the smaller count. Average people equally. Joint intervals use the maximum deviation across four outcomes in 2,000 person resamples.',
        rows,'Pleasure is simultaneous and may follow the encounter. Matching it can induce a crossing. Sadness differs from loneliness. There is no independent sample or test of the full nonlinear rivals here.',intervals=iv,sizes=sizes)


def adverse(x,y,p,key):
    high=(x[:,1]>=3)|(x[:,3]>=3)
    keep=w.rng('thin',key).random(len(x))>np.where(high,.35,.05)
    keep &= np.bincount(p,weights=keep.astype(float))[p]>=6
    # Hold the original thresholds before introducing the heavier response floor.
    mass=((y[:,:,None]<=np.arange(5)).sum(0)+.5)/(len(y)+1)
    edges=ndtri(.35+.65*mass)
    w.require(np.isfinite(edges).all() and np.all(edges>ndtri(mass)), 'Instrument direction')
    return (x[keep]>=3).astype(int)@(1<<np.arange(5)),np.unique(p[keep],return_inverse=True)[1],edges


def fixture(u):
    q=pd.DataFrame([[1,5,2,3,2,5,1,51],[1,3,4,1,5,1,5,59],
                    [2,1,1,1,1,5,1,50],[2,5,5,5,5,1,4,50]],
                   columns=['id',*OUTPUT,'a','b','int_pleasure'])
    a,n,lost=match(q,['a'],['b'],True)
    w.require(a.tolist()==[[2.,-2.,2.,-3.]] and n==1 and lost==2,'Support or sign')
    q.loc[1,'int_pleasure']=60
    w.require(not len(match(q,['a'],['b'],True)[0]), 'Bin crossing')
    w.require(len(match(q,['a'],['b'],False)[0])==1,'Unconditioned support')
    if 'crossover' not in u:
        _,p,_=adverse(np.zeros((400,5)),np.zeros((400,12)),np.repeat(np.arange(20),20),'known')
        w.require(len(p)<400 and np.bincount(p).min()>=6,'Mask')
        sim.fixture(u)
    return dict(signs=True,bin=True,exclusive=True)


def run(u,d):
    t.mapping()
    if 'crossover' in u:
        return crossover(u)
    _,name,model,key=u.split('-')
    mode={'stress1':'rank1','stress2':'rank2'}[name]
    x,y,people,_=t.panel(key)
    c,p,edges=adverse(x,y,people,key)
    w.require(len(np.unique(p))>=20,'Too few people')
    r=read(d/'RESERVATION.json')
    rev=read(w.STATE/'reviews'/r['review']['review'])
    pin=w.digest([u,rev['pins']])
    start=time.process_time()
    out=[]
    for j in range(sim.N):
        path=f'world-{j:03}.json'
        source=d.with_name(u)/path
        if d.name!=u and source.is_file():
            rec=read(source)
        else:
            v=sim.panel(c,p,edges,key,mode,model,j)
            rec=dict(values=v,pin=pin,id=j,digest=w.digest(v))
        out.append(sim.checked(rec,pin,j))
        freeze(d/path,rec)
        sec=time.process_time()-start
        atomic(d/'world-progress.json',dict(done=j+1,total=sim.N,cpu=sec,at=time.time()))
        if j==9:
            freeze(d/'WORLD_PILOT.json',dict(done=10,cpu=sec,initial_budget=r['cap']))
    rows,sizes,iv=sim.summary(out)
    return w.report(f'How often does {model} flag an extra direction under adverse observation in {key} and {mode}?',
        t.di.SOURCE+f'. Simulated ordinal reports on {len(c)} of {len(x)} eligible schedules from {int(p.max()+1)} people in {key}.',
        'Thin reports by cue and increase bottom-category mass. Fit every supported size in 200 generated sets. Cross people with withheld situations. Flag a larger size for gain above .005 nats with positive lower bound and median match at least .85 on at least 90 of 100 splits. Use 2,000 resamples within and between worlds.',
        rows,'The stress changes both the opportunity mix and the response floor. Neither is an observed cause. These screens cannot establish a number of feelings.',intervals=iv,sizes=sizes)
