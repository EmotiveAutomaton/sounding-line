"""Paired native-clock forecasts within whole-culture outer folds.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: leaked cultures inflate apparent transfer.
Truncation can erase a real signal. Read both registers or drop the pair.
Verdict bands per arm, exhaustive: fail closed on changed bytes, fold overlap,
calibration or training variance failure. Otherwise retain local descriptions.
"""
from collections import Counter
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from scipy.io import wavfile

from runners.stage14.common import atomic, filehash, freeze, now, read, REPO
from . import week17 as w, week17_bind as bind, week17_gate as gate
from . import week16_hilton as hm, week17_burst as burst
from .week15 import digest, require

UNITS=['W17-DERIVE-2-vocal-pairs']
PARENTS=burst.PARENTS
MEMORY,FORECAST=4,900


def source():
    z=bind.one(hm.KEY,'IDS-corpus-raw.zip')
    base=bind.folder(hm.KEY)
    parent=gate.authenticated('DERIVE-bind')[0]
    item=read(parent/'RESERVATION.json')['review']
    pins=read(w.STATE/'reviews'/item['review'])['pins']
    require(z.resolve().is_relative_to(base.resolve()),'Custody')
    for name in ('SOURCE.json','REPORTING_R48.md'):
        p=base/name
        require(pins[str(p.resolve())]==filehash(p),'Custody changed')
    return z


def inputs(u):
    require(u in UNITS,'Partition')
    return [Path(m.__file__) for m in (hm,hm.support,burst,burst.bank,burst.ridge,burst.dyn,bind,gate)]+[
        w.DESIGN/'VOCAL.md',REPO/'tools/week17_companion_slots.py',REPO/'tests/test_week17_vocal.py',
        bind.folder(hm.KEY)/'SOURCE.json',bind.folder(hm.KEY)/'REPORTING_R48.md']


def ready():
    burst.ready()
    source()


def bands(y):
    # Native times. No resampling and no convolution across the forecast boundary.
    end=np.r_[44100-np.arange(15,-1,-1)*441,88200]
    frames=y[end[:,None]+np.arange(-1764,0)]
    spec=np.abs(np.fft.rfft((frames-frames.mean(1,keepdims=True))*np.hanning(1764),axis=1))**2
    edges=np.array([2,4,6,9,13,18,25,35,49,68,94,130,180,249,341])
    power=np.column_stack([spec[:,i:j].mean(1) for i,j in zip(edges,edges[1:])])
    # Fixed amplitude reference and smooth compression shared by all recordings.
    return np.log1p(power/(1764**2*1e-8))


def fold(values,actors,group):
    outer=actors%5!=group
    people=np.unique(actors[outer])
    require(len(people) in (16,17) and len(set(actors[~outer]))+len(people)==21,'Culture split')
    raw=values[:,:16]
    target=values[:,16]
    val=np.zeros((7,6,6))
    base=np.zeros((6,14))
    axes=np.zeros(6)
    for i in range(3):
        check=np.isin(actors,people[i::3])
        training=outer & ~check
        require(check.sum() and not (check & ~outer).any(), 'Leaked culture')
        y,p,a,more=burst.design(raw,target,training,check)
        base+=np.square(y-p).sum(1)
        axes+=np.square(y-a).sum((1,2))
        for j,z in enumerate(more):
            for q in range(6):
                val[j,q]+=np.square(y-p[q]-z).sum((1,2))
    b=base.sum(1).argmin()
    variance=base[b]/outer.sum()
    require(np.isfinite(variance).all() and variance.min()>1e-12,'Training scale')
    y,p,a,more=burst.design(raw,target,outer,~outer)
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


def decode(payload):
    fmt=hm.metadata(BytesIO(payload),len(payload))
    require(fmt in hm.FORMATS,'Edition')
    hz,wave=wavfile.read(BytesIO(payload))
    require(hz==44100 and wave.ndim==2 and wave.shape[1]==2 and
            wave.dtype==(np.int16 if fmt[0]==1 else np.float32),'Decode')
    y=wave.astype('float64')/(32768. if fmt[0]==1 else 1.)
    require(np.isfinite(y).all() and np.max(np.abs(y))<=(1. if fmt[0]==1 else 17/16),'Level')
    if len(y)<88200:
        return fmt,None
    return fmt,bands(y[:88200].mean(axis=1))


def read_pairs(d):
    path=source()
    require(filehash(path)==hm.SHA,'Unknown ZIP edition')
    formats=Counter()
    spectra={}
    with ZipFile(path) as z:
        entries=hm.directory(z)
        pairs=hm.pairs(entries)
        require(len(pairs)==404 and len(set(p[:3] for p in pairs))==21,'Source counts')
        for name in sorted((n for pair in pairs.values() for n in pair),key=lambda n:entries[n].header_offset):
            a=entries[name]
            hm.validate_member(z,a)
            payload=z.read(a)
            require(len(payload)==a.file_size,'Recording size')
            fmt,spectra[name]=decode(payload)
            formats[fmt]+=1
            if len(spectra)%40==0:
                atomic(d/'WORK.json',dict(at=now(),read=len(spectra),expected=808))
    require(formats==hm.FORMATS,'Formats')
    ok=[k for k,p in pairs.items() if all(spectra[j] is not None for j in p)]
    sites=sorted(set(k[:3] for k in ok))
    require(len(sites)==21,'Site coverage')
    ids=np.array([sites.index(k[:3]) for k in ok])
    return np.stack([[spectra[j] for j in pairs[k]] for k in ok]),ids


def calculate(values,ids,d):
    n=len(ids)
    require(values.shape==(n,2,17,14) and np.isfinite(values).all(),'Pairs')
    # Fold both roles together. Only the waveform enters the training objective.
    x=values.reshape(-1,17,14)
    groups=np.repeat(ids,2)
    out=np.full((len(x),8),np.nan)
    for q in range(5):
        atomic(d/'WORK.json',dict(at=now(),read=808,fitting=q+1))
        out[groups%5==q]=fold(x,groups,q)
    require(np.isfinite(out).all(),'Incomplete prediction')
    gains=out.reshape(n,2,8)
    diff=np.concatenate((gains[:,:,1:],gains[:,:,1:]-gains[:,:,:1]),axis=2)
    # Each culture contributes one mean, from the same speakers in both registers.
    cells=np.stack([diff[ids==k].mean(0) for k in range(21)])
    by=np.stack([cells[:,0],cells[:,1],cells[:,1]-cells[:,0]],axis=1)
    rng=np.random.default_rng(171602)
    draws=rng.multinomial(21,[1/21]*21,size=2000)@by.reshape(21,-1)/21.
    return dict(people=n,excluded=404-n,sites=21,draws=len(draws),
                mean=by.mean(0).tolist(),interval=np.quantile(draws,[.025,.975],axis=0).reshape(2,3,14).tolist())


def fixture(u):
    require(u in UNITS,'Unit')
    x=np.sin(2*np.pi*np.arange(88200)/44.1)
    a=bands(x)
    x[44100:]=0
    b=bands(x)
    require(np.array_equal(a[:16],b[:16]) and a[-1].max()>0 and b[-1].max()==0,'Mixed horizon')
    return dict(shape=list(a.shape),horizon=44100,rate=44100)


def assemble(u,d,token,replay=False):
    p=d/'cell-vocal.json'
    if not replay:
        ready()
        data=calculate(*read_pairs(d),d)
        freeze(p,dict(unit=u,token=token,source=hm.SHA,data=data,sha=digest(data)))
    r=read(p)
    a=r['data']
    require(r['unit']==u and r['token']==token and r['source']==hm.SHA and digest(a)==r['sha'],'Replay')
    require(21<=a['people']<=404 and a['excluded']+a['people']==404 and a['sites']==21 and a['draws']==2000,'Support')
    v=np.array(a['interval'])
    x=np.array(a['mean'])
    require(v.shape==(2,3,14) and np.isfinite(v).all() and np.all(v[1]>=v[0]) and
            x.shape==(3,14) and np.allclose(x[1]-x[0],x[2]),'Transfer')
    return dict(unit=u,sample=a['people'],rows=[dict(verified=True)],
                limit='One acoustic archive, no local culture or individual released.')
