"""Local one-second paired measurements for DERIVE-2. No time-axis interpolation.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: future-dependent thresholds or partner
bleed can mimic a temporal effect. Keep causal supports and the original roster.
Verdict bands per arm, exhaustive: withhold on a failed null, changed
support, source, coverage or replay. Remaining estimates are descriptive.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import REPO,read,filehash,freeze,now,atomic
from .week15 import require,digest
from . import week17_dyad_control as c,week17_joint_records as auth
from . import week17_seamless_source as ss

w=c.w
PARENTS=c.PARENTS
MEMORY,FORECAST=5,2400
UNITS=[f'W17-DERIVE-2-call-clock-{i}' for i in range(5)]
DOC=w.DESIGN/'DYAD_MEASURE.md'
TEST=REPO/'tests/test_week17_dyad_clock.py'
HAND=REPO/'tools/week17_dyad_successor.py'
HZ=ss.turns.HZ


def sources():
    return c.inputs(c.UNITS[0])+[DOC,TEST,HAND]+[Path(m.__file__) for m in
          (c,auth,ss,ss.turns,ss.view,ss.view.h,ss.view.sup,ss.turns.grid,ss.turns.grid.ptr)]


def outputs(names):
    return [w.RAW/k/f for k in names for f in
            ('CHECKS.json','RESULT.json','COST.json','COMPLETE.json','RESERVATION.json')]


def inputs(u):
    require(u in UNITS,'Wrong measurement')
    return sources()+outputs(c.UNITS)


def eligible(prior,rows):
    require(set(rows)==set(c.GRID),'Control coverage')
    masks={}
    for u,(h,world,dose) in c.GRID.items():
        v=rows[u]
        require(v['h']==h and v['world']==world and v['panels']==200 and
                v['methods']==list(c.METHODS) and len(v['calls'])==len(c.METHODS)
                and all(type(n) is int and 0<=n<=200 for n in v['calls']),'Wrong bank')
        key=world.split('-')[1]
        require(masks.setdefault(key,v['floor'])==v['floor'],'Unmatched history')
    keep={}
    for h in (1,5):
        nulls=[rows[u] for u,(k,_,dose) in c.GRID.items() if k==h and dose==0]
        require({r['world'] for r in nulls}=={'dialog1-axes','dialog1-smooth'},'Null coverage')
        keep[str(h)]=[j for i,j in enumerate(c.METHODS)
             if prior[f'dialog1-M{j:02d}']['status']=='CALIBRATED_NULL'
             and all(n['calls'][i]<=10 for n in nulls)]
    return keep


def ready():
    c.ready()
    prior=read(c.gate.authenticated('DERIVE-2-cal')[0]/'RESULT.json')['decision']['methods']
    rows={}
    for u in c.UNITS:
        d=auth.engineering(u)
        y=read(d/'RESULT.json')
        require(c.assemble(u,d,read(d/'COMPLETE.json')['review'],True)==y,'Control replay')
        rows[u],=y['rows']
    keep=eligible(prior,rows)
    require(any(keep.values()),'No qualifying paired methods')
    return keep


def offsets(i):
    require(0<=i<5,'Batch')
    return list(range(i,1065,5))


def samples(own,other):
    t=(np.arange(21)[:,None]*HZ+np.arange(1,96)*480).ravel()
    lo,hi=t-60,t+1920+60
    valid=np.zeros(len(t),bool)
    for a,b in own:
        valid|=(ss.turns.ticks(a)[1]<=lo)&(hi<=ss.turns.ticks(b)[0])
    for a,b in other:
        valid&=(hi<=ss.turns.ticks(a)[0])|(lo>=ss.turns.ticks(b)[1])
    require((lo//HZ==(hi-1)//HZ).all(),'Filter support')
    return t[valid]


def clock(x,own,other):
    require(len(x)>=21*8000 and np.isfinite(x[:21*8000]).all(),'Incomplete audio')
    m=np.zeros((21,14))
    t=samples(own,other)
    if not len(t):
        return m
    frames=np.lib.stride_tricks.sliding_window_view(x,320)[t//6]
    i=t//HZ
    np.add.at(m[:,0],i,1.)
    clean=np.max(np.abs(frames),axis=1)<1.
    i,frames=i[clean],frames[clean]
    if not len(i):
        return m/95
    np.add.at(m[:,1],i,1.)
    var=frames.var(axis=1)
    for j,v in enumerate((1e-8,1e-6,1e-4)):
        np.add.at(m[:,j+2],i,(var>v).astype(float))
    levels=np.log1p(1e6*var)
    np.add.at(m[:,5],i,levels)
    np.add.at(m[:,6],i,levels**2)
    np.add.at(m[:,7],i,np.diff(np.signbit(frames),axis=1).mean(1))
    sound=var>1e-8
    if sound.any():
        lags=ss.turns.grid.lags(frames[sound])
        ok=lags>0
        bands=np.searchsorted([100,140,200,280],8000./lags[ok],'right')
        tick=i[sound][ok]
        np.add.at(m[:,8],tick,1.)
        np.add.at(m,(tick,9+bands),1.)
    return m/95


def check(x,n):
    require(x.shape==(n,2,21,14) and x.dtype==np.float64 and np.isfinite(x).all()
            and (x>=0).all() and np.max(x[...,0])<=1 and (np.diff(x[...,:5],axis=-1)<=0).all()
            and (x[...,8]<=x[...,2]).all() and (x[...,7]<=x[...,1]).all()
            and np.allclose(x[...,9:].sum(-1),x[...,8],atol=1e-12,rtol=0),'Clock values')


def fixture(u):
    require(u in UNITS and HZ==48000,'Scope')
    z=np.zeros(21*8000)
    m=clock(z,[(0,21)],[(1,2)])
    require(np.array_equal(m[:,0],np.arange(21)!=1) and np.array_equal(m[:,0],m[:,1])
            and not m[:,2:].any(),'Overlap and silence')
    return dict(batch=UNITS.index(u),calls=len(offsets(UNITS.index(u))),hz=HZ,seconds=21)


def measure(i,d):
    keep=ready()
    _,vad,audio=c.voice.raw.sources()
    def pinned():
        files=c.voice.raw.sources()+c.source_code()+[c.DOC,c.TEST,c.SUP,Path(c.__file__)]
        require([filehash(p) for p in files]==read(c.SHAPE)['inputs'],'Control pins')
    pinned()
    table,pairs,parts=c.link()
    require(parts==read(c.SHAPE)['parts'],'Component schedule')
    pinned()
    batch=offsets(i)
    result=np.zeros((len(batch),2,21,14))
    missing=[]
    for k,j in enumerate(batch):
        atomic(d/'WORK.json',dict(at=now(),calls=k,total=len(batch)))
        audio_pair=[]
        spans=[]
        for key in pairs[j]:
            n,x=ss.waveform(audio.parent.resolve(),table['audio'][key])
            rows=ss.view.lines(ss.view.payload(vad.parent.resolve(),table['vad'][key]))
            spans.append(ss.turns.union(rows,n) if rows else [])
            audio_pair.append((n,x))
        if not all(spans) or min(n for n,x in audio_pair)<21*HZ:
            missing.append(j)
            continue
        for side in (0,1):
            result[k,side]=clock(audio_pair[side][1],spans[side],spans[1-side])
    atomic(d/'WORK.json',dict(at=now(),calls=len(batch),total=len(batch)))
    return result,missing,keep


def load(d,sha,n):
    path=d/'paired.npy'
    require(filehash(path)==sha,'Changed acoustic clock')
    with path.open('rb') as f:
        x=np.load(f,allow_pickle=False)
        require(not f.read(1),'Trailing payload')
    check(x,n)
    return x


def assemble(u,d,token,replay=False):
    i=UNITS.index(u)
    batch=offsets(i)
    record=d/'cell-paired.json'
    if not replay:
        x,missing,keep=measure(i,d)
        check(x,len(batch))
        with (d/'paired.npy').open('xb') as f:
            np.save(f,x,allow_pickle=False)
        freeze(record,dict(unit=u,review=token,calls=batch,missing=missing,methods=keep,
                           layout=filehash(c.SHAPE),sha=filehash(d/'paired.npy')))
    r=read(record)
    require(r['unit']==u and r['review']==token and r['calls']==batch and
            r['layout']==filehash(c.SHAPE) and sorted(set(r['missing']))==r['missing']
            and set(r['missing'])<=set(batch) and read(d/'WORK.json')['calls']==len(batch),'Assignment')
    x=load(d,r['sha'],len(batch))
    require(all(not x[batch.index(k)].any() for k in r['missing']),'Invalid missing marker')
    return dict(unit=u,sample=len(batch),rows=[dict(clock=r['sha'],index=digest(batch),
               methods=r['methods'],unsupported=len(r['missing']))],
               limit='Local support only. No absence is scored as silence.')
