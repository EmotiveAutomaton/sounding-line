"""DERIVE-2 paired whole-meeting controls on verified participant counts.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: independent fabricated partner histories
hide within-meeting dependence. Overlapping peer averages may pick up
self-history or apparent coupling. Use the actual retained room sizes,
a leave-self-out peer trajectory and two paired observation horizons.
Verdict bands per arm, exhaustive: stop for a changed partition, lost
coverage or incomplete records. Keep original exclusions and exclude a
method with more than 10/200 calls under either null at that horizon.
Power, localisation and all effects remain descriptive.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import REPO,read,freeze,now,atomic
from .week15 import digest,require
from . import week17 as w,week17_cal_derive_2 as bank,week17_gate as gate
from . import week17_discussion as room,week17_joint_records as auth

PARENTS=[w.HOLM,'DERIVE-2-cal','DERIVE-bind','SOCIAL-bind']
MEMORY,FORECAST=3,1500
WORLDS=[(a,d) for a,d in bank.WORLDS if a.startswith('room5-')]
GRID={f'W17-DERIVE-2-mics-{h}-{name[6:]}':(h,name,dose)
      for name,dose in WORLDS for h in (1,5)}
UNITS=list(GRID)
METHODS=(1,2,3,4,5,6,7,8,10,12,13,14)


def layout():
    sizes=[]
    for u in room.UNITS:
        x=read(auth.engineering(u)/'cell-discussion.json')['data']
        sizes.extend(z['tracks'] for z in x['rows'])
    require(len(sizes)==54 and sum(sizes)==333,'Participant clock roster')
    sizes=[int(a) for a in sizes if a>=4]
    require(len(sizes)==53 and sum(sizes)==330 and all(4<=k<=9 for k in sizes),'Room counts')
    return np.repeat(np.arange(len(sizes)),sizes).reshape(-1,1)


def ready():
    gate.authenticated(w.HOLM)
    bank.bind()
    a=read(gate.authenticated('DERIVE-2-cal')[0]/'RESULT.json')['decision']['methods']
    require(len(GRID)==20 and all(a[f'room5-M{j:02d}']['status'] in
            ('CALIBRATED_NULL','DISQUALIFIED_ON_NULL') for j in METHODS),'Original bank')
    require(any(a[f'room5-M{j:02d}']['status']=='CALIBRATED_NULL' for j in (12,13,14)),'Coupled gate')
    layout()


def inputs(u):
    require(u in GRID,'Scope')
    return [Path(x.__file__) for x in (bank,bank.b,bank.m,bank.dyn,auth,room,gate)]+[
            w.DESIGN/'ROOM_CONTROLS.md',REPO/'tests/test_week17_group_series.py',
            REPO/'tools/week17_sequence_slots.py']+[
            w.RAW/k/name for k in room.UNITS for name in ('COMPLETE.json','CHECKS.json','cell-discussion.json')]


def peers(x,groups):
    ids=groups[:,0]
    size=np.bincount(ids)
    require(len(x)==len(ids) and size.min()>=4,'Missing peer')
    total=np.zeros((len(size),)+x.shape[1:])
    np.add.at(total,ids,x)
    return (total[ids]-x)/(size[ids]-1).reshape((-1,)+(1,)*(x.ndim-1))


def generate(groups,label,dose,i):
    # Start with the original censored t4 histories and planted individual
    # fast bursts. Inject a common room plateau before censoring the future.
    n=len(groups)
    tag=label.split('-')[1]
    r=np.random.default_rng(17947200+i+2000*['smooth','axes','k4','k8','k10','k14'].index(tag))
    k=2 if tag=='axes' else 14 if tag=='smooth' else int(tag[1:])
    angle=np.arange(14)*2*np.pi/14
    L=np.stack([np.sin(angle),np.cos(angle)]) if k==2 else np.eye(k)[:,np.arange(14)%k]
    g=groups[:,0]
    chi=np.sqrt(r.chisquare(4,size=(n,1,1))/4)
    z=r.normal(size=(n,21,k))
    for j in range(1,21):
        z[:,j]=.73*z[:,j-1]+np.sqrt(1-.73**2)*z[:,j]
    x=(z@L+.25*bank.errors((n,21,14),r))/np.sqrt(1+.25**2)/chi
    if dose:
        def inject(a,b,t):
            return (a+t*b)/np.sqrt(1+t*t)
        pulse=(r.normal(size=(n,k))@L)/chi[:,0]
        field=(r.normal(size=(int(g.max())+1,k))@L)[g]/chi[:,0]
        # Room-specific direction and actor-specific radial scale keep
        # each channel's t4 marginal, with different exposure by role.
        x[:,13:15]=inject(x[:,13:15],pulse[:,None],1.8)
        exposure=r.uniform(.25,1.6,(n,1,1))
        x[:,8:16]=inject(x[:,8:16],field[:,None],exposure)
        for h in (1,5):
            y=inject(x[:,15+h],pulse,dose*np.exp(-.8*(h-1)))
            x[:,15+h]=inject(y,field,dose*(1-.83**h))
    observed=np.maximum(x-.940964577235181,0.)
    raw=observed[:,:16]
    other=peers(raw,groups)
    # Maintain the reference generator interface. The three unused methods
    # receive generic history fields, never outcomes or real annotations.
    return dict(history=raw,other=other,room=other[:,-8:].mean(1),
        role=np.where(raw[:,-1].sum(1)>other[:,-1].sum(1),1.,-1.),
        appraisal=raw[:,-3,:5],action=raw[:,-2,:5],ratings=raw[:,-1],
        modality=raw[:,-1]),observed[:,16],observed[:,20]


def panel(groups,h,label,dose,i):
    obj,y1,y5=generate(groups,label,dose,i)
    obj['future']=y1 if h==1 else y5
    delta,choices=bank.forecast(obj,groups)
    require(delta.shape==(len(groups),16) and len(choices)==60,'Shape')
    # Equal room mass, counting all participants once at that origin.
    mass=1./np.bincount(groups[:,0])[groups[:,0]]
    mean=np.average(delta[:,[0,*METHODS]],axis=0,weights=mass)
    return dict(index=i,gain=mean.tolist(),floor=float((obj['history']==0).mean()))


def fixture(u):
    require(u in GRID,'Assignment')
    g=np.repeat(np.arange(16),5).reshape(-1,1)
    x,a,b=generate(g,'room5-smooth',0.,3)
    other=x['other']
    require(np.allclose(other[0],x['history'][1:5].mean(0)) and
            not np.array_equal(a,b) and .74<(x['history']==0).mean()<.86,'Planted clock')
    q=x['history'].copy()
    q[0]+=500
    require(np.allclose(peers(q,g)[0],other[0]) and np.allclose(peers(q,g)[5:],other[5:]),'Self spill')
    for t,v in bank.folds(g,np.ones(len(g),bool),True):
        require(not set(g[t,0]) & set(g[v,0]),'Meeting holdout')
    return dict(h=GRID[u][0],methods=list(METHODS),paired=True,panels=200)


def assemble(u,d,token,replay=False):
    h,label,dose=GRID[u]
    groups=layout()
    if not replay:
        ready()
    rows=[]
    for k in range(0,200,5):
        path=d/f'cell-room-{k:03d}.json'
        if not replay:
            atomic(d/'WORK.json',dict(at=now(),panels=k,total=200,h=h))
            data=[panel(groups,h,label,dose,i) for i in range(k,k+5)]
            freeze(path,dict(unit=u,review=token,batch=data,sha=digest(data)))
        entry=read(path)
        a=entry['batch']
        require(entry['unit']==u and entry['review']==token and digest(a)==entry['sha']
                and [r['index'] for r in a]==list(range(k,k+5)),'Checkpoint')
        rows.extend(a)
    gains=np.array([r['gain'] for r in rows])
    floor=float(np.mean([r['floor'] for r in rows]))
    require(gains.shape==(200,1+len(METHODS)) and np.isfinite(gains).all()
            and .76<floor<.84,'Panel validity')
    return dict(unit=u,sample=200,rows=[dict(h=h,world=label,panels=200,
        calls=(gains[:,1:]>=.005).sum(0).tolist(),means=gains.mean(0).tolist(),
        floor=floor,methods=list(METHODS),rooms=int(groups.max()+1),channels=len(groups))],
        limit='Synthetic room controls under original eligibility. No participant data or vote.')
