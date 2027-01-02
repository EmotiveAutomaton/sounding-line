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
from . import week22_stats as st,week22_bank as b
from .week22_bank import need,rng,sha
HUMAN=False
PEAK=1
FILES=['week22_stats.py']

def review(args):
    need(args==['0046'],'CARE scope')
    return dict(mask=sha(b.prior(21,'bind-streams','0046.npy')),n=21521,persons=526,
                halo=.6,clock=False,estimand='prior-free own distress conditional on perceived distress',
                condition='independent stable trait variation required')

def leave(g,x):
    n=np.bincount(g)[g]
    need(min(n)>=2,'Singleton')
    return (np.bincount(g,weights=x)[g]-x)/(n-1.)

def evaluate(g,f,distress,warm,aff,cog,own_pos,y):
    # The care proxy never contains the focal occasion.
    trait=leave(g,aff)
    read=leave(g,cog)
    short=distress-leave(g,distress)
    hinge=np.maximum(0.,short-.5)
    warmth=warm-leave(g,warm)
    own=own_pos-leave(g,own_pos)
    halo=.5*((aff-trait)+(cog-read))
    base=np.column_stack([np.ones(len(g)),warmth,halo,trait,read])
    short_model=np.column_stack([base,own,short,hinge,read*short,trait*short])
    all_models=[np.column_stack([base,own]),np.column_stack([base,own+short]),
                short_model,np.column_stack([short_model,trait*hinge])]
    pred=st.cv_gaussian(all_models,y,f)
    gain=st.mean(g,pred[:,:,-1:]-pred[:,:,:-1])
    return st.ztest(gain).all(1)&(st.ols(all_models[-1],y)[-1]>0)

def panel(i,g,f):
    r=rng('OW','care',i)
    G=g.max()+1
    trait=r.normal(size=G)[g]
    h=r.normal(size=len(g))
    a,c,v,w,u,e=r.normal(size=(6,len(g)))
    aff=trait+.6*h+a*.5
    cog=r.normal(size=G)[g]+.6*h+.5*c
    distress=v+.6*h
    warm=w+.6*h
    own=u+.6*h
    y=.55*own+.35*warm+.6*h+e
    eq=.50*(own+distress)+.35*warm+.6*h+e
    plant=eq+.35*trait*np.maximum(0.,v-.50)
    return evaluate(g,f,distress,warm,aff,cog,own,np.column_stack([y,eq,plant]))

def fixture():
    x=np.tile([1.,3.,7.],11)
    g=np.repeat(np.arange(11),3)
    need(np.allclose(leave(g,x),np.tile([5.,4.,2.],11)),'Self-inclusion')
    return st.fixture() and b.fixture()

def execute(d,rec):
    g=np.load(b.prior(21,'bind-streams','0046.npy'),allow_pickle=False)
    need(g.ndim==1 and len(g)==21521 and len(np.unique(g))==526,'CARE membership')
    _,g=np.unique(g,return_inverse=True)
    ok=np.bincount(g)[g]>1
    _,g=np.unique(g[ok],return_inverse=True)
    f=st.folds(g,'CARE')
    return b.bank(d,'CARE',['self_halo','equal','trait_hinge'],lambda i:panel(i,g,f),
                  2,dict(**rec['parameters'],singletons=int((~ok).sum()),eligible=len(g)))
