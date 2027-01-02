"""R2 signal summaries for fixed turns and separate unassigned channel diagnostics.
DESIGN CHECK (2026-12-27)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null flat signals carry no
resonances. Under the alternative a known three-pole-pair filter must
recover its resonances. Bridged gaps bias slow modulation in either direction.
Verdict bands per arm, exhaustive: reject bad clocks or nonfinite samples.
Count absent support explicitly. No imputation and no speaker inference.
"""
from collections import Counter

import numpy as np
from scipy.linalg import toeplitz
from .week15 import require

FS, FRAME, STEP, ORDER = 8000, 320, 80, 10
BINS = np.fft.rfftfreq(FRAME, 1/FS)
BAND = (BINS >= 200) & (BINS <= 3500)
LOG = np.log2(BINS[BAND])
WEIGHT = (LOG-LOG.mean()) / np.sum((LOG-LOG.mean())**2)
WINDOW = np.hamming(FRAME)


def levinson(r):
    """A(z) = 1 + a1 z^-1 + ... . Enforce positive innovation variance."""
    n, p = len(r), r.shape[1]-1
    a = np.zeros((n,p+1))
    a[:,0] = 1
    err = r[:,0].copy()
    require(np.all(err>0), 'Zero order variance')
    for j in range(1,p+1):
        k = -np.sum(a[:,:j]*r[:,j:0:-1],axis=1)/err
        require(np.all(abs(k)<1), 'Unstable LPC')
        a[:,1:j] += k[:,None]*a[:,j-1:0:-1]
        a[:,j] = k
        err *= 1-k*k
    return a


def poles(a):
    p = a.shape[1]-1
    companion = np.zeros((len(a),p,p))
    companion[:,0,:] = -a[:,1:]
    companion[:,1:,:-1] = np.eye(p-1)
    eigen = np.linalg.eigvals(companion)
    hz = np.angle(eigen)*(FS/(2*np.pi))
    ok = (hz>=90)&(hz<=3700)&(np.abs(eigen)>np.exp(-700*np.pi/FS))&(np.abs(eigen)<1)
    return np.sort(np.where(ok,hz,np.inf),axis=1)[:,:3]


def spectrum(y):
    a = (y-y.mean(axis=1,keepdims=True))*WINDOW
    p = np.abs(np.fft.rfft(a))**2
    floor = np.maximum(p.max(axis=1,keepdims=True)*1e-10,1e-30)
    warmth = -(10*np.log10(np.maximum(p[:,BAND],floor))) @ WEIGHT
    pre = np.column_stack((y[:,0], y[:,1:]-.97*y[:,:-1]))*WINDOW
    spec = np.fft.rfft(pre,n=2*FRAME)
    r = np.fft.irfft(np.abs(spec)**2,n=2*FRAME)[:,:ORDER+1]
    r[:,0] *= 1.000001
    return warmth, poles(levinson(r))


def haar(x):
    """Four orthonormal detail levels. Never borrow across a gap."""
    out = []
    for _ in range(4):
        if len(x)<2:
            break
        m = len(x)//2*2
        a,b = x[:m:2], x[1:m:2]
        out.append((a-b)/np.sqrt(2))
        x = (a+b)/np.sqrt(2)
    return out


def measure(x, spans, omit=(), clipped=()):
    """All inputs on the 8 kHz clock. Keep only accumulated engineering quantities."""
    require(x.ndim==1 and np.isfinite(x).all(),'Invalid input')
    count = Counter(signals=1, spans=len(spans))
    if len(x)<FRAME:
        return count
    frames = np.lib.stride_tricks.sliding_window_view(x,FRAME)[::STEP]
    blocked = np.zeros(len(frames),bool)
    for lo,hi in omit:
        # Ten samples on each edge are reserved for resampling.
        blocked[max(0,(lo-10-FRAME)//STEP+1):max(0,(hi+10+STEP-1)//STEP)] = True
    if len(clipped):
        q = np.asarray(clipped)
        diff = np.zeros(len(frames)+1,dtype=np.int64)
        np.add.at(diff,np.clip((q-10-FRAME)//STEP+1,0,len(frames)),1)
        np.add.at(diff,np.clip((q+11+STEP-1)//STEP,0,len(frames)),-1)
        blocked |= diff.cumsum()[:-1]>0
    owner = np.full(len(frames),-1,dtype=np.int32)
    for j,(lo,hi) in enumerate(spans):
        require(0<=lo<hi<=len(x),'Bad turn boundary')
        start = (lo+10+STEP-1)//STEP
        stop = (hi-10-FRAME)//STEP+1
        if stop>start:
            region = owner[start:stop]
            region[:] = np.where(region==-1,j,-2)
    idx = np.flatnonzero((owner>=0)&~blocked)
    count['candidate'] = int(len(idx))
    if not len(idx):
        return count
    var = np.empty(len(idx))
    for i in range(0,len(idx),2048):
        var[i:i+2048] = frames[idx[i:i+2048]].var(axis=1)
    active = var>max(1e-12,1e-5*float(var.max()))
    idx = idx[active]
    if not len(idx):
        return count
    power = 10*np.log10(var[active])
    count['active'] = int(len(idx))
    count['active_spans'] = int(np.unique(owner[idx]).size)
    cuts = np.flatnonzero((np.diff(idx)!=1)|(np.diff(owner[idx])!=0))+1
    for run in np.split(power,cuts):
        for j,z in enumerate(haar(run),1):
            count[f'detail{j}_n'] += int(z.size)
            count[f'detail{j}_ss'] += float(z @ z)
    for i in range(0,len(idx),1024):
        tilt, f = spectrum(frames[idx[i:i+1024]])
        require(np.isfinite(tilt).all(),'Invalid spectral slope')
        count['warmth_sum'] += float(tilt.sum())
        good = np.isfinite(f).all(axis=1)
        count['triples'] += int(good.sum())
        for j,total in enumerate(f[good].sum(axis=0),1):
            count[f'f{j}_sum'] += float(total)
    return count


def fixture():
    from scipy.signal import lfilter
    plant = np.array([500.,1500.,2500.])
    roots = .975*np.exp(2j*np.pi*plant/FS)
    coeff = np.poly(np.r_[roots,roots.conjugate()]).real
    y = lfilter([1],coeff,np.random.default_rng(317).normal(size=32000))
    r = np.array([y[j:]@y[:len(y)-j] for j in range(7)])
    a = levinson(r[None,:])
    require(np.allclose(a[0,1:],np.linalg.solve(toeplitz(r[:-1]),-r[1:]),atol=1e-9)
            and abs(poles(a)[0]-plant).max()<20,'Resonance fixture')
    z = np.arange(16,dtype=float)
    parts = haar(z)
    require([len(k) for k in parts]==[8,4,2,1] and
            abs(sum(k@k for k in parts)-np.sum((z-z.mean())**2))<1e-8,'Wavelet energy')
    silence = measure(np.zeros(800),[(0,800)])
    split = measure(y[:1600],[(0,800),(800,1600)])
    masked = measure(y[:1600],[(0,1600)],[(0,1600)])
    require(silence['active']==masked['active']==split['detail4_n']==0
            and split['triples']>0 and split['active_spans']==2,'Frame checks')
    tilt, _ = spectrum(np.vstack([np.cos(2*np.pi*k*np.arange(FRAME)/FS) for k in [350,3000]]))
    require(tilt[0]>tilt[1], 'Spectral direction')
    return dict(poles=True, tilt=True, four_levels=True, boundary=True, release=False)
