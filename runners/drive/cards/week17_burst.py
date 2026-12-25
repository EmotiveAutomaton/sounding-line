"""Open audio anchor for DERIVE-2. Release nothing at the partition level.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null, shared actors bias gains upward.
Under the alternative an invalid horizon can remove signal. Audit exact clocks,
silence and fit boundaries. Retain the common held-training Student scale.
Verdict bands per arm, exhaustive: hold on failed control, contamination, drift
or incomplete folds. Otherwise return only a local descriptive contrast.
"""
import io
import numpy as np
from scipy.io import wavfile
from zipfile import ZipFile
from itertools import islice
from runners.stage14.common import now,atomic
from pathlib import Path
from runners.stage14.common import REPO, read, filehash, freeze
from .week15 import require, digest
from . import week17 as w, week17_gate as gate

from . import week17_bind as bind, week17_cal_derive_2 as bank
from . import week17_dynamics as dyn, week17_ridge as ridge

PARENTS = [w.HOLM, 'DERIVE-2-cal','DERIVE-bind']
UNITS = ['W17-DERIVE-2-burst-'+str(i+1) for i in range(4)]
MEMORY, FORECAST = 4, 480
SLUG = 'ravdess-audio-validation'
KINDS = {'Speech':1440,'Song':1012}


def ready():
    require(len(read(gate.authenticated(w.HOLM)[0]/'RESULT.json')['rows'])==6,'Correction')
    gate.barrier()
    bank.bind()
    models=read(w.completed('DERIVE-2-cal')/'RESULT.json')['decision']['methods']
    require(all(models['burst1-M%02d'%i]['status']=='CALIBRATED_NULL'
                for i in range(1,8)), 'Burst control')


def archives():
    parent = gate.authenticated('DERIVE-bind')[0]
    file = w.STATE/'reviews'/read(parent/'RESERVATION.json')['review']['review']
    pinned = read(file)['pins']
    root=bind.folder(SLUG)
    for meta in ('SOURCE.json','REPORTING_R48.md'):
        p=root/meta
        require(pinned[str(p.resolve())]==filehash(p),'Source manifest changed')
    data=read(root/'SOURCE.json')
    require(data['class']=='open-tests-only','Wrong custody')
    out={}
    for kind in KINDS:
        path=bind.one(SLUG,'Audio_'+kind+'*.zip')
        item,=[i for i in data['local_files'] if (bind.BASE/i['path']).resolve()==path.resolve()]
        require(path.stat().st_size==item['bytes'] and path.resolve().is_relative_to(root.resolve()),
                'Invalid waveform inventory')
        out[kind]=(path,item['sha256'])
    return out


def inputs(u):
    require(u in UNITS,'Unknown acoustic unit')
    return [Path(x.__file__) for x in (gate,bind,bank,dyn,ridge)]+[
        w.DESIGN/'BURST.md',REPO/'tools/week17_companion_slots.py',
        REPO/'tests/test_week17_burst.py',bind.folder(SLUG)/'SOURCE.json',
        bind.folder(SLUG)/'REPORTING_R48.md']


def read_clip(buf):
    sr,x=wavfile.read(io.BytesIO(buf))
    require(sr==48000 and x.dtype in (np.dtype('int16'),np.dtype('float32')), 'Encoding')
    if x.ndim==2:
        require(x.shape[1]==2 and np.array_equal(x[:,0],x[:,1]), 'Different stereo channels')
        x=x[:,0]
    require(x.ndim==1 and len(x)>=2*sr,'Short anchor')
    y=x[:2*sr].astype('float64')/(32768. if x.dtype.kind=='i' else 1.)
    require(np.isfinite(y).all() and abs(y).max()<=1., 'Invalid PCM')
    return bands(y)


def bands(y):
    # Native times. No resampling and no convolution across the forecast boundary.
    end=np.r_[48000-np.arange(15,-1,-1)*480,96000]
    frames=y[end[:,None]+np.arange(-1920,0)]
    spec=np.abs(np.fft.rfft((frames-frames.mean(1,keepdims=True))*np.hanning(1920),axis=1))**2
    edges=np.array([2,4,6,9,13,18,25,35,49,68,94,130,180,249,341])
    power=np.column_stack([spec[:,i:j].mean(1) for i,j in zip(edges,edges[1:])])
    # Fixed amplitude reference and smooth compression shared by all recordings.
    return np.log1p(power/(1920**2*1e-8))


def design(raw,target,train,test):
    x=ridge.scale(raw[:,-1],train)
    residual=target-target[train].mean(0)
    y=residual[test]
    ref=ridge.ridgepath(x,residual,train,test)
    dual=ridge.ridgepath(dyn.coordinates(x,train,2),residual,train,test)
    pinv=np.linalg.pinv(x[train],rcond=1e-9)
    extra=[]
    for j,z in islice(dyn.features({'history':raw},train),7):
        require(j==len(extra)+1,'Method order')
        z=ridge.scale(z,train)
        z-=x@(pinv@z[train])
        z[:,z[train].std(0)<1e-8]=0.
        extra.append(ridge.ridgepath(ridge.scale(z,train),residual,train,test))
    return y,ref,dual,extra


def fold(values,actors,group):
    outer=actors%4!=group
    people=np.unique(actors[outer])
    require(len(people)==18 and len(set(actors[~outer]))==6,'Actor split')
    raw=values[:,:16]
    target=values[:,16]
    val=np.zeros((7,6,6))
    base=np.zeros((6,14))
    axes=np.zeros(6)
    for i in range(3):
        check=np.isin(actors,people[i::3])
        training=outer & ~check
        require(check.sum() and not (check & ~outer).any(), 'Leaked actor')
        y,p,a,more=design(raw,target,training,check)
        base+=np.square(y-p).sum(1)
        axes+=np.square(y-a).sum((1,2))
        for j,z in enumerate(more):
            for q in range(6):
                val[j,q]+=np.square(y-p[q]-z).sum((1,2))
    b=base.sum(1).argmin()
    variance=base[b]/outer.sum()
    require(np.isfinite(variance).all() and variance.min()>1e-12,'Training scale')
    y,p,a,more=design(raw,target,outer,~outer)
    def cost(pred):
        return (2.5*np.log1p(np.square(y-pred)/(2*variance))).mean(1)
    smooth=cost(p[b])
    results=[smooth-cost(a[axes.argmin()])]
    for g,z in zip(val,more):
        v,r=divmod(int(g.T.argmin()),6)
        results.append(smooth-cost(p[r]+z[v]))
    gain=np.column_stack(results)
    require(gain.shape==((~outer).sum(),8) and np.isfinite(gain).all(),'Score shape')
    return gain


def fixture(u):
    require(u in UNITS,'Fold')
    tone=np.sin(np.arange(96000)*np.pi/24)
    a=bands(tone)
    tone[48000:]=0
    b=bands(tone)
    require(np.array_equal(a[:16],b[:16]) and a[-1].max()>0 and b[-1].max()==0,'Horizon')
    return dict(horizon=48000,features=14,methods=7)


def measure(u,d):
    part=UNITS.index(u)
    ready()
    rows=[]
    for kind,(path,expected) in archives().items():
        require(filehash(path)==expected,'WAV ZIP mismatch')
        with ZipFile(path) as z:
            files=sorted(n for n in z.namelist() if n.lower().endswith('.wav')
                         and not n.startswith('__MACOSX') and not Path(n).name.startswith('._'))
            require(len(files)==len(set(files))==KINDS[kind],'Cohort changed')
            actors=np.array([int(Path(n).stem.split('-')[-1])-1 for n in files])
            require(actors.min()>=0 and actors.max()<24,'Actor mapping')
            if kind=='Speech':
                require(np.array_equal(np.bincount(actors),np.full(24,60)),'Unbalanced anchor')
            x=[]
            for i,name in enumerate(files):
                if i%120==0:
                    atomic(d/'WORK.json',dict(at=now(),kind=kind,processed=i,planned=len(files)))
                x.append(read_clip(z.read(name)))
        x=np.stack(x)
        if kind=='Speech':
            speech=x
            ids=actors
        else:
            # A controlled out-of-domain test. Train only on the speech edition.
            test=actors%4==part
            require(test.any() and not set(actors[test])&set(ids[ids%4!=part]),'Song split')
            values=np.concatenate([speech,x[test]])
            who=np.concatenate([ids,actors[test]])
    gain=fold(values,who,part)
    people=who[who%4==part]
    domain=np.arange(len(people))>=int((ids%4==part).sum())
    for kind in KINDS:
        active=domain==(kind=='Song')
        sums=[gain[active & (people==i)].sum(0).tolist() for i in range(part,24,4)]
        counts=[int(np.sum(active & (people==i))) for i in range(part,24,4)]
        rows.append(dict(edition=kind,count=int(active.sum()),totals=sums,weights=counts))
    atomic(d/'WORK.json',dict(at=now(),kind='verified',processed=len(values),fold=part))
    return rows


def assemble(u,d,token,replay=False):
    path=d/'cell-burst.json'
    if not replay:
        data=measure(u,d)
        freeze(path,dict(unit=u,token=token,rows=data,sha=digest(data)))
    v=read(path)
    require(v['unit']==u and v['token']==token and v['sha']==digest(v['rows']),'Replay')
    for row in v['rows']:
        a=np.array(row['totals'])
        require(a.shape==(6,8) and np.isfinite(a).all() and sum(row['weights'])==row['count'],
                'Damaged contribution')
    require(v['rows'][0]['weights']==[60]*6,'Coverage')
    return dict(unit=u,sample=sum(t['count'] for t in v['rows']),rows=[dict(checked=True)],
                limit='Held actor partition. No public cell, vote or final companion.')
