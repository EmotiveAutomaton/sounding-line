"""W17 DERIVE-2. Clock-matched meeting controls for the cross-modal term.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, the second view adds
noise given the current state, so large gains should be rare. Under the
alternative the shared planted field raises temporal dependence, but a
duplicate noisy view need not help. Counting repeated origins as new
rooms can bias precision upward. A lost meeting always invalidates the
paired check in either direction.
Verdict bands per arm, exhaustive: retain earlier exclusions, withhold
a clock and horizon for >10 of 200 false gains under either null, and
stop for malformed coverage. No additional family comparison.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import REPO,now,read,freeze,atomic,filehash
from .week15 import require,digest
from . import week17_group_series as sim,week17_room_forecast as room
from . import week17_modal_control as m

w,bank,auth=sim.w,sim.bank,sim.auth
PARENTS=sim.PARENTS
MEMORY,FORECAST=5,1800
GRID={u.replace('-mics-','-jointroom-'):v for u,v in sim.GRID.items()}
UNITS=list(GRID)
DOC=w.DESIGN/'ROOM_MODAL.md'
TEST=REPO/'tests/test_week17_room_modal.py'
SUP=REPO/'tools/week17_room_modal_slots.py'
MASKS=('original','strict')


def inputs(u):
    require(u in GRID,'Assignment')
    return room.inputs(room.UNITS[0])+[Path(x.__file__) for x in
            (room,sim.gate,m,m.c,bank.b)]+[DOC,TEST,SUP,w.DESIGN/'DYAD_MODAL.md',
            w.DESIGN/'ROOM_CONTROLS.md']


def clock(barred,warning):
    require(barred.dtype==warning.dtype==bool and barred.ndim==1 and
            barred.shape==warning.shape,'Clock shape')
    idx=np.arange(len(barred)//21*21).reshape(-1,21)
    clear=~barred[idx].any(1)
    return np.flatnonzero(clear),~warning[idx[clear]].any(1)


def expand(spec):
    groups,actors,origins,keep=[],[],[],[]
    mic=slot=0
    for i,(width,flags) in enumerate(spec):
        n=len(flags)
        require(4<=width<=9 and n>0,'Participant or clock count')
        groups.append(np.full(n*width,i,int))
        actors.append(np.tile(np.arange(width)+mic,n))
        origins.append(np.repeat(np.arange(n)+slot,width))
        keep.append(np.repeat(flags,width))
        mic+=width
        slot+=n
    g,a,t,b=map(np.concatenate,(groups,actors,origins,keep))
    require(b.dtype==bool and len(np.unique(g[b]))>=11,'Insufficient supported rooms')
    return g[:,None],a,t,b


def layout():
    spec=[]
    check=[]
    for u in room.g.UNITS:
        d=auth.engineering(u)
        cell=read(d/'cell-acoustic-grid.json')
        require(cell['unit']==u and cell['sha']==digest(cell['data']),'Grid changed')
        for j,z in enumerate(cell['data']['rooms']):
            if 'hold' in z:
                require(z['channels']<4,'Unexpected hold')
                continue
            p=d/f'room-{j:02d}.npz'
            require(filehash(p)==z['sha'],'Mask source changed')
            with np.load(p,allow_pickle=False) as a:
                require(a['barred'].shape==(z['seconds'],),'Clock coverage')
                idx,strict=clock(a['barred'],a['warning'])
            check.append([z['channels'],idx.tolist(),strict.tolist()])
            if len(idx):
                spec.append((z['channels'],strict))
    require(len(check)==53 and sum(v[0] for v in check)==330,'Assigned microphones')
    return expand(spec),digest(check)


def ready():
    sim.ready()
    prior=read(sim.gate.authenticated('DERIVE-2-cal')[0]/'RESULT.json')['decision']['methods']
    require(prior['room5-M15']['status']=='CALIBRATED_NULL','Prior exclusion')
    require(len(GRID)==20 and len(set(GRID.values()))==20,'Incomplete grid')
    return layout()


def generate(shape,h,label,dose,i):
    # For M15 and both rivals, only the last state and one target enter.
    # Sample the stationary VAR at seconds 16, 17 and 21 exactly.
    g,actor,slot,keep=shape
    n=len(g)
    tag=label.split('-')[1]
    seed=18250000+i+1000*['smooth','axes','k4','k8','k10','k14'].index(tag)
    r=np.random.default_rng(seed)
    k=2 if tag=='axes' else 14 if tag=='smooth' else int(tag[1:])
    angle=np.arange(14)*2*np.pi/14
    basis=np.stack([np.sin(angle),np.cos(angle)]) if k==2 else np.eye(k)[:,np.arange(14)%k]
    radial=np.sqrt(r.chisquare(4,size=(int(actor.max()+1),1))/4)[actor]
    base=r.normal(size=(n,k))
    lead=.73*base+np.sqrt(1-.73**2)*r.normal(size=(n,k))
    tail=.73**4*lead+np.sqrt(1-.73**8)*r.normal(size=(n,k))
    def measured(z):
        return (z@basis+.25*bank.errors((n,14),r))/np.sqrt(1+.25**2)/radial
    x=measured(base)
    y=measured(lead if h==1 else tail)
    if dose:
        pulse=(r.normal(size=(n,k))@basis)/radial
        field=(r.normal(size=(slot.max()+1,k))@basis)[slot]/radial
        exposure=r.uniform(.25,1.6,(actor.max()+1,1))[actor]
        def blend(a,b,z):
            return (a+z*b)/np.sqrt(1+z*z)
        x=blend(x,field,exposure)
        y=blend(blend(y,pulse,dose*np.exp(-.8*(h-1))),field,dose*(1-.83**h))
    x=np.maximum(x-.940964577235181,0.)
    return dict(history=x[:,None,:],modality=x+.5*r.normal(size=x.shape),
                future=np.maximum(y-.940964577235181,0.))


def estimate(data,g):
    by=[]
    for fold in range(4):
        record=m.forecast(data,g,fold,lambda _:None)
        require('hold' not in record,'Degenerate variance')
        by.extend(record['rooms'])
    by.sort(key=lambda row:row['group'])
    uniq,counts=np.unique(g[:,0],return_counts=True)
    require([r['group'] for r in by]==uniq.tolist() and [r['n'] for r in by]==counts.tolist(),
            'Meeting coverage')
    gains=np.array([r['gain'] for r in by])
    return [float(gains[:,1].mean()),float((gains[:,1]-gains[:,0]).mean())]


def panel(shape,h,label,dose,i):
    g,_,_,take=shape
    a=generate(shape,h,label,dose,i)
    full=estimate(a,g)
    strict=full if take.all() else estimate({k:v[take] for k,v in a.items()},g[take])
    return dict(i=i,gain=[full,strict],floor=float((a['history']==0).mean()),
                prefix=digest([m.digest_bytes(a[k]) for k in ('history','modality')]))


def fixture(u):
    require(u in GRID,'Scope')
    g=[(4,np.array([True,False])) for _ in range(16)]
    shape=expand(g)
    x=generate(shape,1,'room5-k4-low',.35,7)
    y=generate(shape,5,'room5-k4-high',.85,7)
    require(all(np.array_equal(x[k],y[k]) for k in ('history','modality')) and
            not np.array_equal(x['future'],y['future']),'Unpaired controls')
    require(shape[3].sum()==64 and np.array_equal(shape[1][:4],shape[1][4:8]),'Actor drift')
    return dict(method=15,h=GRID[u][0],panels=200,clocks=list(MASKS))


def assemble(u,d,token,replay=False):
    h,label,dose=GRID[u]
    shape,key=layout()
    rows=[]
    for i in range(0,200,5):
        p=d/f'cell-jointroom-{i:03d}.json'
        if not replay:
            batch=[]
            for j in range(i,i+5):
                atomic(d/'WORK.json',dict(at=now(),panels=j,total=200,horizon=h))
                batch.append(panel(shape,h,label,dose,j))
            freeze(p,dict(unit=u,review=token,layout=key,batch=batch,sha=digest(batch)))
        rec=read(p)
        data=rec['batch']
        require(rec['unit']==u and rec['review']==token and rec['layout']==key and
                digest(data)==rec['sha'] and [r['i'] for r in data]==list(range(i,i+5)),'Checkpoint')
        rows.extend(data)
    a=np.array([r['gain'] for r in rows])
    floor=np.mean([r['floor'] for r in rows])
    sig=[r['prefix'] for r in rows]
    require(a.shape==(200,2,2) and np.isfinite(a).all() and .76<floor<.84
            and len(set(sig))==200,'Invalid controls')
    return dict(unit=u,sample=200,rows=[dict(h=h,world=label,layout=key,history=digest(sig),
        masks=list(MASKS),calls=(a[:,:,0]>=.005).sum(0).tolist(),means=a.mean(0).tolist())],
        limit='Synthetic meeting clock controls only. No new vote or release.')
