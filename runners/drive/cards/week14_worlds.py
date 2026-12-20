"""Week 14 simulation of the entire common-field search.

DESIGN CHECK (2026-12-19)
Lessons read: LESSONS sections 2–5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null a smooth single index has no
distinct extra vertex. Under the alternative separated mass supports another
direction and the held score can improve by more than .005 nats per response.
Failure direction: selecting and scoring on the same curve can inflate
apparent stability. Different item base rates can mask a useful association.
Verdict bands per arm, exhaustive: a broken panel voids the bank. More than
10 flags per 200 holds the reading. Otherwise only this diagnostic passes.
Duplicating a vertex cannot establish a new direction.
"""
from pathlib import Path
import time
import numpy as np
from scipy.special import ndtri
from runners.stage14.common import read, freeze, atomic, filehash
from . import week14 as w, week14_geometry as g, week14_transport as t
from .week14_common import means, interval

MODES = ('rank1','rank2','separated','overlap','curved')
N = 200


def inputs(u):
    _, mode, model, key = u.split('-')
    parent = w.RAW/'reserve'/('PARAGON-'+model+'-'+key)
    term = read(parent/'COMPLETE.json')
    w.require(term['verified'] and term['result_sha256']==filehash(parent/'RESULT.json'),
              'Missing geometric parent')
    return {**g.inputs(u),Path(g.__file__):None,w.DESIGN/'WORLDS.md':None,
            w.REPO/'tools/week14_worlds.py':None,parent/'COMPLETE.json':None,
            parent/'RESULT.json':term['result_sha256']}


def latent(bits,mode):
    s = bits@np.array([1.,-.9,-.6,-.4,.7])
    t2 = bits@np.array([.3,.9,-.7,-.8,-.2])
    phi = np.linspace(0.,2*np.pi,12,endpoint=False)
    if mode=='rank1':
        return np.tanh(s[:,None]*np.cos(phi)+.3*np.sin(phi)*s[:,None]**2)
    if mode=='rank2':
        return np.tanh(s[:,None]*np.cos(phi)+t2[:,None]*np.sin(phi))
    if mode=='curved':
        return np.sin(s[:,None]*2.3+phi)
    w.require(mode in ('overlap','separated'),'Unrecognized layout')
    region = np.argmax(np.column_stack([s,t2,np.zeros(len(s))]),axis=1)
    return (1.8 if mode=='separated' else .55)*np.cos(region[:,None]*2*np.pi/3+phi)


def generate(c,p,edges,key,mode,j):
    gen = w.rng('world',key,mode,j)
    signal = latent(g.BITS,mode)[c]
    observed = (signal + gen.normal(0,.42,(p.max()+1,1))[p]
                + gen.normal(0,.32,(len(p),1))
                + gen.normal(size=signal.shape)*np.linspace(.6,1.1,12))
    return (observed[:,:,None]>edges).sum(-1)


def fixture(u):
    profile = np.array([[.1,.3,.6],[.6,.2,.2]])
    mass = np.array([.6,.4])
    split = np.array([.3,.3,.4])@profile[[0,0,1]]
    w.require(np.allclose(split,mass@profile),'Duplicate vertex changes prediction')
    cols = np.array([[0.,1.,0.,0.,0.],[0.,0.,1.,0.,0.]])
    w.require(not np.allclose(*latent(cols,'rank2')),'Lost second signal')
    a = latent(g.BITS,'separated')
    w.require(len(np.unique(a,axis=0))==3 and np.allclose(a*.55/1.8,latent(g.BITS,'overlap')),
              'Wrong mixture geometry')
    c = np.arange(32)
    y = generate(c,c,np.broadcast_to(np.arange(-2,3),(12,5)),'fixture','rank1',1)
    w.require(y.min()>=0 and y.max()<=5 and y.shape==(32,12),'Scale')
    return dict(distinct=3,duplicate='unidentified',supports=32)


def panel(c,p,edges,key,mode,model,j):
    y = generate(c,p,edges,key,mode,j)
    z = (y[:,:,None]<=np.arange(5)).reshape(len(c),-1).astype(float)
    scores, empty = g.crossed(c,y,z,p,key,model)
    pairs = [g.halves(c,y,z,p,key,model,i) for i in range(100)]
    dimension = {k:k-int(model in ('simplex','centers','mixture')) for k in g.GRID}
    gains = {k:means(scores['Size '+str(k)],p) for k in g.GRID
             if 'Size '+str(k) in scores and np.isfinite(scores['Size '+str(k)]).all()}
    dim = 2 if mode=='rank2' else 1
    reference = max((k for k in gains if dimension[k]<=dim),key=lambda k:gains[k].mean())
    out = {}
    for k,v in gains.items():
        matches = [r[str(k)][0] for r in pairs if str(k) in r]
        stable = len(matches)>=90 and np.median(matches)>=.85
        gain = v-gains[reference]
        lo,hi = interval(gain,('world',key,mode,j,k)) if k!=reference else (0.,0.)
        flag = bool(dimension[k]>dim and stable and gain.mean()>.005 and lo>0)
        out[str(k)] = [float(v.mean()),float(gain.mean()),lo,hi,len(matches),
                       float(np.median(matches)) if matches else None,flag]
    return dict(reference=reference,curve=out,empty=empty,flag=any(r[-1] for r in out.values()),
                controls={k:float(means(v,p).mean()) for k,v in scores.items() if not k.startswith('Size ')})


def checked(r,pin,j):
    v=r['values']
    w.require(r['pin']==pin and r['id']==j and r['digest']==w.digest(v)
              and str(v['reference']) in v['curve'] and all(int(k) in g.GRID for k in v['curve'])
              and v['flag']==any(x[-1] for x in v['curve'].values()),'World mismatch')
    return v


def summary(bank):
    w.require(len(bank)==N, 'Incomplete world inventory')
    rows=[['Flagged searches',sum(v['flag'] for v in bank),'worlds'],['Complete searches',N,'worlds']]
    sizes,iv={},{}
    for k in g.GRID:
        curves=[v['curve'][str(k)] for v in bank if str(k) in v['curve']]
        tag=f'Size {k}'
        rows.append([tag+' supported',len(curves),'worlds'])
        if curves:
            a=np.array([r[1] for r in curves])
            rows.extend([[tag+' flagged',sum(r[-1] for r in curves),'worlds'],
                         [tag+' increment',float(a.mean()),'nats per item']])
            sizes[tag+' increment']=len(a)
            if len(a)>1:
                iv[tag+' increment']=interval(a,('world-sample',k))
    return rows,sizes,iv


def run(u,d):
    t.mapping()
    _,mode,model,key = u.split('-')
    x,y,p,total=t.panel(key)
    c=(x>=3).astype(int)@(1<<np.arange(5))
    edges=ndtri(((y[:,:,None]<=np.arange(5)).sum(0)+.5)/(len(y)+1))
    r=read(d/'RESERVATION.json')
    review=read(w.STATE/'reviews'/r['review']['review'])
    pin=w.digest([u,review['pins']])
    bank=[]
    started=time.process_time()
    for j in range(N):
        name=f'world-{j:03}.json'
        src=d.with_name(u)/name
        if d.name!=u and src.is_file():
            rec=read(src)
        else:
            v=panel(c,p,edges,key,mode,model,j)
            rec=dict(values=v,pin=pin,id=j,digest=w.digest(v))
        bank.append(checked(rec,pin,j))
        freeze(d/name,rec)
        sec=time.process_time()-started
        atomic(d/'world-progress.json',dict(done=j+1,total=N,cpu=sec,at=time.time()))
        if j==9:
            freeze(d/'WORLD_PILOT.json',dict(done=10,cpu=sec,initial_budget=r['cap']))
    rows,sizes,iv=summary(bank)
    return w.report(f'Does {model} select an additional direction under {mode} on the {key} schedule?',
        t.di.SOURCE+f'. Generated items on {len(c)} eligible forms from {int(p.max()+1)} contributors to {key}.',
        'Fit every supported size anew in 200 worlds. Hold out both people and situations and compare half-sample profiles on 100 splits. Flag any extra dimension with median match at least .85 on at least 90 splits, paired gain above .005 nats and positive lower bound. Resample contributors inside worlds and worlds across searches 2,000 times.',
        rows,'Simulated item responses on exposed schedules. The generators share opportunity counts and ordinal thresholds with the source. They cannot establish the real number of feelings. A duplicate vertex leaves predictions unchanged.',
        sizes=sizes,intervals=iv)
