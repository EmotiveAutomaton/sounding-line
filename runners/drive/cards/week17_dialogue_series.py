"""Clock-matched summaries for DERIVE-2 ICSI group forecasts.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: full-track normalization leaks future
amplitude. Microphone bleed can emulate coupling. Keep absolute gates,
word ownership, distinct historical rooms and exact one-second boundaries.
Verdict bands per arm, exhaustive: fail on any input or replay mismatch,
tag timing concerns and withhold any incomplete window. Only validated
bins support the later local comparisons. No individual release.
"""
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from scipy.signal import resample_poly

from runners.stage14.common import REPO,now,read,filehash,freeze,atomic
from .week15 import digest,require
from . import week17 as w,week17_group_series as sim,week17_joint_records as auth
from . import week17_discussion as rooms,week17_pitch_source as pitch

PARENTS=sim.PARENTS
UNITS=[f'W17-DERIVE-2-clockroom-{i}' for i in range(5)]
MEMORY,FORECAST=5,2400
a,chain=rooms.a,rooms.chain
grid=chain.grid
HZ=grid.HZ


def ready():
    sim.ready()
    rooms.ready()
    decision={}
    prior=read(sim.gate.authenticated('DERIVE-2-cal')[0]/'RESULT.json')['decision']['methods']
    by={}
    for u,(h,name,dose) in sim.GRID.items():
        d=auth.engineering(u)
        end=read(d/'COMPLETE.json')
        result=read(d/'RESULT.json')
        require(sim.assemble(u,d,end['review'],True)==result,'Control changed')
        row,=result['rows']
        require(row['h']==h and row['world']==name and row['panels']==200,'Bank identity')
        by[h,name]=row
    for name,_ in sim.WORLDS:
        require(by[1,name]['floor']==by[5,name]['floor'],'Unpaired controls')
    for h in (1,5):
        decision[h]=[j for i,j in enumerate(sim.METHODS)
            if prior[f'room5-M{j:02d}']['status']=='CALIBRATED_NULL'
            and all(by[h,'room5-'+null]['calls'][i]<=10 for null in ('smooth','axes'))]
    require(any(decision.values()),'No supported methods')
    return decision


def inputs(u):
    ix=UNITS.index(u)
    return rooms.inputs(rooms.UNITS[ix])+sim.inputs(sim.UNITS[0])+[
        Path(pitch.__file__),Path(sim.__file__),Path(rooms.__file__),
        w.DESIGN/'ROOM_CLOCKS.md',REPO/'tests/test_week17_dialogue_series.py']+[
        w.RAW/k/f for k in sim.UNITS for f in ('COMPLETE.json','CHECKS.json','RESULT.json')]


def intersect(starts,ends,intervals):
    # Half-open boundaries, accounting for all overlapping interruptions.
    if not intervals:
        return np.zeros(len(starts),bool)
    bounds=np.asarray(intervals,dtype=np.int64)
    require(bounds.ndim==2 and bounds.shape[1]==2 and
            np.all(bounds[:,1]>=bounds[:,0]),'Malformed interval')
    bounds=bounds[bounds[:,1]>bounds[:,0]]
    return np.searchsorted(np.sort(bounds[:,0]),ends,'left')>np.searchsorted(
                np.sort(bounds[:,1]),starts,'right')


def quantify(pcm,n,owned,other,masks):
    require(pcm.dtype==np.dtype('<i2') and len(pcm)>=n*HZ,'PCM')
    # A 40 ms window and its filter support must fit wholly inside the
    # second, owned lexical interval, and the usable clock.
    ticks=[]
    for left,right in owned:
        i=(max(0,left)+20+grid.HOP-1)//grid.HOP
        j=(min(n*HZ,right)-20-grid.FRAME)//grid.HOP
        if i<=j:
            ticks.append(np.arange(i,j+1,dtype=np.int64)*grid.HOP)
    x=np.zeros((n,14))
    if not ticks:
        return x
    pos=np.unique(np.concatenate(ticks))
    lo=pos-20
    hi=pos+grid.FRAME+20
    valid=(lo//HZ==(hi-1)//HZ)&~intersect(lo,hi,other)&~intersect(lo,hi,masks)
    pos=pos[valid]
    if not len(pos):
        return x
    filtered=resample_poly(pcm[:n*HZ].astype(float)/32768.,1,2)
    view=np.lib.stride_tricks.sliding_window_view(filtered,320)
    raw=np.lib.stride_tricks.sliding_window_view(pcm,grid.FRAME+40)
    for k in range(0,len(pos),1024):
        t=pos[k:k+1024]
        ii=t//HZ
        source=raw[t-20]
        good=~np.any((source==32767)|(source==-32768),axis=1)
        np.add.at(x[:,0],ii,1.)
        if not good.any():
            continue
        ii=ii[good]
        frames=view[t[good]//2]
        var=np.var(frames,axis=1)
        np.add.at(x[:,1],ii,1.)
        for j,threshold in enumerate((1.e-8,1.e-6,1.e-4)):
            np.add.at(x[:,j+2],ii,(var>threshold).astype(float))
        level=np.log1p(1.e6*var)
        np.add.at(x[:,5],ii,level)
        np.add.at(x[:,6],ii,level**2)
        np.add.at(x[:,7],ii,(np.diff(np.signbit(frames),axis=1)).mean(1))
        sound=(var>1.e-8)
        if sound.any():
            periods=grid.lags(frames[sound])
            voiced=periods>0
            sec=ii[sound][voiced]
            f0=8000./periods[voiced]
            np.add.at(x[:,8],sec,1.)
            band=np.searchsorted([100,140,200,280],f0,'right')
            np.add.at(x,(sec,9+band),1.)
    require((x[:,0]<=95).all() and np.all(x[:,9:].sum(1)==x[:,8]),'Pitch mass')
    return x/95.


def fixture(u):
    require(u in UNITS and HZ==16000,'Clock')
    t=np.arange(2*HZ)/HZ
    x=np.round(4000*np.sin(2*np.pi*200*t)).astype('<i2')
    ref=quantify(x,2,[(0,2*HZ)],[],[])
    require(ref.shape==(2,14) and np.all(ref[:,8]>.8) and np.allclose(ref[:,0],1.),'Tone')
    x[HZ:]=0
    y=quantify(x,2,[(0,2*HZ)],[],[])
    require(np.allclose(ref[0],y[0],rtol=0,atol=1.e-12) and y[1,8]==0,'Future bleed')
    require(not quantify(x,2,[(0,HZ)],[(0,HZ)],[]).any(),'Overlap')
    return dict(steps=95,history=16,observed_seconds=21,channels=14)


def measure(u,d):
    selected=ready()
    ix=UNITS.index(u)
    layout,parts=a.layout()
    original=read(auth.engineering(rooms.UNITS[ix])/'cell-discussion.json')['data']
    require(digest(parts)==original['partition'] and digest(parts[ix])==original['shard'],'Meeting group')
    with ZipFile(a.ch.transcript_archive()) as archive:
        masks=grid.redactions(archive.read('doc/all.blp'))
    count=0
    records=[]
    with ZipFile(a.ch.CORE) as source:
        actors=a.ch.sources.speakers(source,False)
        for j,key in enumerate(parts[ix]):
            tracks=layout[key]
            if len(tracks)<4:
                records.append(dict(channels=len(tracks),hold='Fewer than four channels'))
                continue
            length=min(clock[0] for _,_,_,clock in tracks)
            n=length//HZ
            require(n>=21,'Short room')
            bounds=masks.get(key,[])
            breaks=list(bounds)
            people={}
            for track,path,item,clock in tracks:
                ident=actors[tuple(Path(track).name.split('.')[:2])]
                require(ident and ident not in people and clock[1]==HZ,'Actor or rate')
                events,words,uncertain,_=chain.source(source,track,ident,length)
                breaks.extend(uncertain)
                people[ident]=([h for _,_,_,h in events if h],words,path,item,clock)
            start=np.arange(n)*HZ
            barred=intersect(start,start+HZ,breaks)
            warning=intersect(start,start+HZ,chain.faults(key,length))
            features=[]
            for actor,(owned,_,path,item,clock) in people.items():
                other=[v for k,fields in people.items() if k!=actor for v in fields[1]]
                pcm,rate=a.cc.native.decode_sphere(path,item,a.cc.DECODER)
                require((len(pcm),rate)==clock,'Wrong signal')
                state=quantify(pcm,n,owned,other,bounds)
                del pcm
                state[barred]=0.
                features.append(state)
                count+=1
                atomic(d/'WORK.json',dict(at=now(),tracks=count,rooms=len(records)))
            # Only derived frame aggregates in the ignored local attempt.
            # No path, speaker key, text, waveform or timestamp is written.
            p=d/f'room-{j:02d}.npz'
            with p.open('xb') as stream:
                np.savez_compressed(stream,bins=np.stack(features),barred=barred,warning=warning)
            records.append(dict(channels=len(tracks),seconds=n,sha=filehash(p)))
    require(sum(t['channels'] for t in records)==original['tracks'],'Lost track')
    return dict(rooms=records,decoded=count,partition=digest(parts),decision=digest(selected))


def assemble(u,d,token,replay=False):
    p=d/'cell-acoustic-grid.json'
    if not replay:
        data=measure(u,d)
        freeze(p,dict(review=token,unit=u,data=data,sha=digest(data)))
    cell=read(p)
    data=cell['data']
    require(cell['unit']==u and cell['review']==token and cell['sha']==digest(data),'Checkpoint')
    n=0
    for j,row in enumerate(data['rooms']):
        if 'hold' in row:
            require(row['channels']<4,'Unexpected hold')
            continue
        path=d/f'room-{j:02d}.npz'
        require(filehash(path)==row['sha'],'Feature file changed')
        with np.load(path,allow_pickle=False) as raw:
            x=raw['bins']
            stop=raw['barred']
            require(x.shape==(row['channels'],row['seconds'],14) and np.isfinite(x).all()
                and x.min()>=0 and stop.shape==raw['warning'].shape==(row['seconds'],)
                and np.all(x[:,stop]==0) and np.allclose(x[:,:,9:].sum(-1),x[:,:,8]),'Feature grid')
        n+=row['channels']
    require(n==data['decoded'] and n>0,'Coverage')
    return dict(unit=u,sample=n,rows=[dict(verified=True)],
                limit='Local acoustic grid. No named emotion, social effect or waveform release.')
