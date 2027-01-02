"""Stage 15 Week 22, OS–OX. Blinded controls only.
DESIGN CHECK (2027-01-01)
Lessons read: LESSONS §§2–5, CONTROLS §6.
Gates, null/alternative/direction:
Under the null leakage inflates apparent detection in either direction.
Under the alternative missing support attenuates true effects towards zero.
Demand low false calls and high recovery separately before using a test.
Verdict bands per arm, exhaustive:
Withhold incomplete coverage, more than 10 calls per null or 18 combined,
or fewer than 185 mid-dose detections. Controls never grant release.
"""
import numpy as np
from . import week22_bank as b,week22_stats as st
from .week22_bank import need,rng

HUMAN=False
PEAK=1
FILES=['week22_stats.py']

def review(args):
    need(args==['floor'],'Scope')
    return dict(rows=6392,people=52,mask='Ideal complete channel template sized to 0037. No real disgust imputed.',
                target='Held boredom, opposing occasion reference',reliability='simulated parallel indicators only',
                thresholds=[.20,.85])

def baseline(g,side,seek,quiet):
    ix=g*2+side
    n=np.bincount(ix,weights=quiet,minlength=2*(max(g)+1))
    s=np.bincount(ix,weights=quiet*seek,minlength=len(n))
    other=ix^1
    return s[other]/np.maximum(n[other],1),n[other]>0

def evaluate(g,f,side,seek,play,stress,quiet,y,replicate):
    rest,ok=baseline(g,side,seek,quiet)
    # A person without a quiet reference on one side cannot contribute
    # that comparison. No fallback to the focal occasion or population mean.
    ok &= np.bincount(g,weights=ok)[g]==np.bincount(g)[g]
    need(len(np.unique(g[ok]))>=11 and len(np.unique(f[ok]))==5,'Missing quiet support')
    g=np.unique(g[ok],return_inverse=True)[1]
    rest,f,seek,play,stress,y,replicate=(x[ok] for x in (rest,f,seek,play,stress,y,replicate))
    hinge=np.maximum(0,rest-seek)
    X=np.column_stack([np.ones(len(g)),stress])
    main=np.column_stack([X,hinge])
    rival=np.column_stack([X,play])
    out=np.zeros_like(y)
    difference=np.zeros_like(y)
    for fold in range(5):
        te=f==fold
        for j,x in enumerate((rival,main)):
            beta=st.ols(x[~te],y[~te])
            pred=np.clip(x[te]@beta,0.,1.)
            difference[te]+=(1-2*j)*(pred-y[te])**2
            if j:out[te]=pred
    # Independent simulated repeat measures are available in this control only.
    y0=y-st.mean(g,y)[g]
    z0=replicate-st.mean(g,replicate)[g]
    pred0=out-st.mean(g,out)[g]
    systematic=(y0*z0).mean(0)
    explained=(y0*y0).mean(0)-((y0-pred0)**2).mean(0)
    high=y>=np.quantile(y,.8,axis=0)
    gap=st.mean(g,high*(rest-seek)[:,None])
    return (st.ztest(st.mean(g,rest)-.20)&st.ztest(st.mean(g,difference))&st.ztest(gap)
            &(systematic>0)&(explained>=.85*systematic))

def simulate(i):
    r=rng('OU',i)
    g=np.arange(6392)%52
    side=(np.arange(len(g))//52)%2
    f=st.folds(g,'OU')
    calm=r.uniform(size=len(g))
    q=np.array([np.quantile(calm[g==k],.75) for k in range(52)])
    negatives=np.maximum(0,r.uniform(-.8,.2,(len(g),4)))
    quiet=(calm>=q[g])&(negatives.max(1)==0)
    stress=np.where(quiet,0.,r.uniform(size=len(g)))
    play=r.uniform(size=len(g))
    floor=r.uniform(.28,.40,52)[g]
    seek=np.where(quiet,floor,r.uniform(-.2,.60,len(g)))
    seek=np.clip(seek+r.normal(0,.016,len(g)),0,1)
    drought=np.maximum(0,floor-seek)
    y=.06+.29*stress+1.45*drought
    noise=r.normal(0,.035,(2,len(g),3))
    channel=r.uniform(-.31,.31,len(g))
    z=np.column_stack([.05+.33*stress+.30*(1-play),y+channel,y])
    a,c=np.clip(z+noise,0,1)
    flag=evaluate(g,f,side,seek,play,stress,quiet,a,c)
    # Pure scale-use null with no tonic rest level. Stress response style
    # changes the measured zero, independently of boredom.
    bias=r.uniform(0,.16,52)[g]
    low=np.where(quiet,bias,seek)
    flag[0]=evaluate(g,f,side,low,play,stress,quiet,a[:,:1],c[:,:1])[0]
    return flag

def fixture():
    g=np.repeat(np.arange(15),4)
    side=np.tile([0,1,0,1],15)
    v=np.tile([.4,.2,0.,0.],15)
    a,use=baseline(g,side,v,v>0.)
    need(use.all() and np.allclose(a,np.where(side==0,.2,.4)),'Baseline contamination')
    # A single quiet occasion cannot score itself.
    _,keep=baseline(g,side,v,(v>0.)&(side==1))
    need(np.array_equal(keep,side==0),'Empty baseline was imputed')
    return b.fixture() and st.fixture()

def execute(d,rec):
    return b.bank(d,'OU',['scale','extra_channel','hinge'],simulate,2,rec['parameters'])
