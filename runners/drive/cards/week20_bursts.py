"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
import numpy as np
from math import gcd
from scipy.linalg import solve_toeplitz
from scipy.signal import resample_poly
from scipy.special import logsumexp

def require(flag,why):
    if not flag:raise ValueError(why)
def unit(x):
    m=np.linalg.norm(x,axis=1,keepdims=True)
    require(np.all(m>1.e-10),'Zero-length ray')
    return x/m
def erase(x,z,y,t):
    # Conditional regression specified by the registration, with all
    # coefficients and damped whitening fitted on the training rows.
    mx=x.mean(0);mz=z.mean(0)
    a=x-mx;b=z-mz
    beta=np.linalg.pinv(b.T@b,rcond=1.e-10)@(b.T@a)
    u=a-b@beta;v=y-mx-(t-mz)@beta
    w,l=np.linalg.eigh(u.T@u/len(x))
    alpha=.05*max(w.mean(),1.e-9)
    keep=w>max(1.e-10,w.max()*1.e-9)
    require(keep.sum()>=3,'Nuisance erased all dimensions')
    whitener=(l[:,keep]/np.sqrt(w[keep]+alpha))@l[:,keep].T
    return u@whitener,v@whitener
def depletion(x,ref,a,b,band=.12):
    # Spherical Gaussian at the geodesic midpoint. Log-sum-exp avoids
    # zero-bin artifacts. Restrict both predictions to a common bandwidth.
    require(len(x)>0 and len(ref)>0 and band>0,'No common support')
    mid=unit(np.atleast_2d(a+b))
    def logmass(x):
        dot=unit(x)@mid.T
        return logsumexp((dot-1)/band**2,axis=0)-np.log(len(x))
    return (logmass(ref)-logmass(x))/np.log(2.)
def splits(who,script,k):
    unq,p=np.unique(who,return_inverse=True);s,b=np.unique(script,return_inverse=True)
    a={'c3':11,'c3b':5,'crema':5,'ravdess':6}[k]
    c={'c3':1,'c3b':5,'crema':2,'ravdess':2}[k]
    for j in range(a):
        for l in range(c):
            te=(p%a==j)&(b%c==l)
            tr=(p%a!=j)&((b%c!=l)if c>1 else True)
            require(te.any() and tr.any() and not set(who[te])&set(who[tr]),'Speaker overlap')
            if c>1:require(not set(script[te])&set(script[tr]),'Script overlap')
            yield tr,te
def landmarks(a):
    # LPC on a Hamming-tapered, pre-emphasized 250 ms signal. Bound
    # frequency and resonance bandwidth. Never fill an absent formant.
    v=np.diff(a,prepend=0.)+.03*np.r_[0.,a[:-1]]
    v*=np.hamming(len(v))
    s=np.abs(np.fft.rfft(v,8192))**2
    c=np.fft.irfft(s)[:19]
    c[0]*=1.00001
    if c[0]<=1.e-12:return None
    h=np.roots(np.r_[1,solve_toeplitz(c[:18],-c[1:])])
    f=np.angle(h)*8000/np.pi
    bw=-np.log(np.maximum(1.e-8,np.abs(h)))*16000/np.pi
    f=np.sort(f[(f>100)&(f<5000)&(bw>0)&(bw<800)])
    if len(f)<3:return None
    return np.r_[f[:3],f[1]-f[0]]
def windows(rate,y):
    if np.issubdtype(y.dtype,np.integer):
        z=y.astype(float)
        if y.dtype.kind=='u':z-=2**(8*y.itemsize-1)
        z/=2**(8*y.itemsize-1)
    else:z=y.astype(float)
    if z.ndim==2:z=z.mean(1)
    if rate!=16000:
        g=gcd(rate,16000);z=resample_poly(z,16000//g,rate//g)
    if len(z)<4000:return []
    # 25 ms RMS and autocorrelation, 12.5 ms hop. Require a 250 ms
    # nonquiet island containing at least 70% periodic analysis frames.
    u=np.lib.stride_tricks.sliding_window_view(z,400)[::200]
    u=u-u.mean(1,keepdims=True)
    s=abs(np.fft.rfft(u,n=1024))**2
    ac=np.fft.irfft(s)
    rms=np.sqrt(np.maximum(0,ac[:,0])/400)
    ok=rms>max(1.e-5,rms.max()*.0316228)
    lag=ac[:,20:246].argmax(1)+20
    harm=ac[np.arange(len(u)),lag]/np.maximum(1.e-12,ac[:,0])
    hz=16000/lag
    voiced=ok&(harm>=.32)
    f=np.fft.rfftfreq(1024,1/16000)
    props=[]
    for start in range(0,len(u)-18,10):
        sl=slice(start,start+19)
        use=voiced[sl]
        if not ok[sl].all() or use.sum()<14:continue
        freq=hz[sl][use];energy=rms[sl]
        c=s[sl].mean(0);c/=max(c.sum(),1.e-12)
        form=landmarks(z[start*200:start*200+4000])
        if form is None:continue
        feature=np.r_[np.log(freq.mean()),np.std(np.log(freq)),
            np.log(freq[-1]/freq[0]),np.std(np.diff(np.log(freq))),
            harm[sl].mean(),harm[sl].std(),np.log(energy.mean()),
            energy.std()/energy.mean(),np.diff(energy).std()/energy.mean(),
            np.log(energy[-1]/energy[0]),np.dot(c,f)/8000,
            np.sqrt(np.dot(c,(f-c@f)**2))/8000,
            [np.log(max(c[(f>=a)&(f<b)].sum(),1.e-12))for a,b in [(60,500),(500,1500),(1500,3500),(3500,7800)]]]
        require(len(feature)==16 and np.isfinite(feature).all(),'Burst features')
        props.append((start*200,feature,form))
    return props
def fixture():
    r=np.random.default_rng(12349)
    x=r.normal(size=(600,16));z=r.normal(size=(600,3))
    z=np.c_[z,z[:,1]-z[:,0]]
    y=x+z@r.normal(size=(4,16))
    u,v=erase(y[:500],z[:500],y[500:],z[500:])
    require(np.max(abs(u.T@z[:500]))<1.e-7,'Training residual')
    require(np.array_equal(u,erase(y[:500],z[:500],y[500:]+10,z[500:])[0]),'Leakage')
    a,b=np.eye(3)[:2]
    t=np.vstack((a,b));ref=np.vstack((t,a+b))
    require(abs(depletion(t,t,a,b)[0])<1.e-12 and depletion(t,ref,a,b)[0]>0,'Depletion sign')
    try:depletion(t,ref,a,-a)
    except ValueError:pass
    else:return False
    who=np.repeat(np.arange(20),10);script=np.tile(np.arange(10),20)
    require(np.all(np.sum([v for _,v in splits(who,script,'c3b')],axis=0)==1),'Crossed support')
    t=np.arange(16000)/16000
    a=sum(np.sin(2*np.pi*200*k*t)/k for k in range(1,16))+.01*r.normal(size=len(t))
    return bool(windows(16000,a) and not windows(16000,np.zeros(10000)))
