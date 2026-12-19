"""Independent generative stress grid at the existing signed event detector.

DESIGN CHECK (2026-12-18)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null a permanent signed
jump and uneven reporting can be mistaken for an impulse. Under the
alternative a sign-aligned transient survives detrending. An identical
observation law cannot identify a cause in either direction.
Verdict bands per arm, exhaustive: any nuisance count above 20, failure
to reach 160 of 200 useful plants, or a reversal holds a layout. At
least 180 is strict. Describe timing only. Causal readings stay closed.
"""
from itertools import product
from pathlib import Path
import numpy as np
from scipy.stats import binomtest
from runners.stage14.common import atomic,read
from . import week13_learn as L
from .week13 import rng,report,require,digest

def inputs(u):return {Path(L.__file__):None}
def plans(u):
    if u=='LEARN-width':
        return [(300,30,w,m,t,1.) for w,m,t in product((.5,1.,1.5,2.,3.,4.,6.,8.),(1.,.75,.5),(0,1,2,4))]
    return [(n,d,3.,.75,t,a) for d,n,a,t in product((14,56,365),(300,1678),(.5,.75,1.),(0,1,4))]

NULLS=('stable','abrupt','patch','gradual','endogenous','sham')
PLANTS=(.025,.05,.10)
def make(plan,arm,stream,k):
    n,days,w,frac,delay,precision=plan
    g=rng('stress-test',list(plan),arm,stream)
    # One randomized eligible signed event per person. Only the aligned
    # 13-day excerpt is used. The rest of the diary sets the baseline precision.
    lag=L.LAGS
    count=g.binomial(n,frac,(k,len(lag))).clip(1)
    change=g.binomial(count,precision)/count
    signs=(2*g.binomial(count,.5)-count)/count
    start=lag-delay
    shape=np.exp(-np.maximum(start,0)/w)*(start>=0)
    e=.16*g.standard_normal(count.shape)/np.sqrt(count)
    # Estimate background trend from non-event days; uncertainty grows
    # near the minimum calendar length. A level offset alone cancels.
    e+=.16*g.normal(size=(k,1))/np.sqrt(n*frac*(days-12))
    e+=.035*g.normal(size=(k,1))*np.sin((lag+4)*np.pi/6)/np.sqrt(n*frac*(days-12))
    if arm=='abrupt':e+=.1*change*(start>=0)
    elif arm=='patch':e+=.16*signs*((start>=0)&(start<=3))
    elif arm=='gradual':e+=.015*signs*lag
    elif arm=='endogenous':e+=.05*change*np.exp(-np.maximum(start,0)/1.5)*(start>=0)
    elif arm=='sham':e+=.1*signs*shape
    elif arm=='stable':pass
    else:e+=arm*shape*change
    return e

def fixture(u):
    p=plans(u)[0]
    require(len(plans('LEARN-width'))==96 and len(plans('LEARN-lengths'))==54,'incomplete design')
    require(np.max(abs(L.residuals()@(L.LAGS>=0)))<1e-9,'jump')
    x=make(p,.05,'fixture',40)
    require(np.array_equal(L.detect(x)[0],L.detect(x.copy())[0]),'alias')
    require(L.detect(make(p,.1,'fixture',40))[0].mean()>L.detect(make(p,'stable','fixture',40))[0].mean(),'plant')
    return dict(n_layouts=len(plans(u)),no_human_input=True,jump_removed=True,alias=True)

def audit(p):
    import time
    t=time.perf_counter()
    for k in NULLS+PLANTS:L.detect(make(p,k,'pilot',20))
    elapsed=time.perf_counter()-t
    bound=max(float(np.quantile(L.detect(make(p,k,'cal',200))[0],.96)) for k in NULLS if k!='endogenous')
    def rate(k,s='audit'):
        return int(np.sum(L.detect(make(p,k,s,200))[0]>bound))
    h={str(k):rate(k) for k in NULLS+PLANTS}
    h['observational twin']=h['0.05']
    power=np.array([h[str(k)] for k in PLANTS])
    se=np.sqrt(power*(1-power/200))
    suspect=bool((np.diff(power)<-2*np.hypot(se[:-1],se[1:])).any())
    fresh=[rate(k,'reversal') for k in PLANTS] if suspect else []
    clean=not suspect and max(h[k] for k in NULLS)<=20
    return dict(shape=list(p),counts=h,bound=bound,reversal=suspect,fresh=fresh,
                useful=bool(clean and power[1]>=160),strict=bool(clean and power[1]>=180),pilot=elapsed)

def run(u,d):
    from .week13 import RAW
    cells=[]
    for i,p in enumerate(plans(u)):
        name='layout-%03d.json'%i
        src=RAW/u/name
        if src.exists() and d!=RAW/u:
            require(read(RAW/u/'RESERVATION.json')['review']['unit']==u,'wrong prefix')
            item=read(src)
            require(item['shape']==list(p) and item['operator']==inputs_hash(),'stale prefix')
        else:item=dict(audit(p),operator=inputs_hash())
        atomic(d/name,item);cells.append(item)
    rows=[['layouts',len(cells),'generated conditions'],
          ['change clears all distinct rivals',sum(t['useful'] for t in cells),'layouts'],
          ['strict change',sum(t['strict'] for t in cells),'layouts'],
          ['causes identified',0,'identical rivals preclude identification']]
    ivs={};bands={v:[200*j for j in binomtest(v,200).proportion_ci()] for v in range(201)}
    for item in cells:
        tag='/'.join(map(str,item['shape']))
        for k,v in item['counts'].items():
            key=tag+' '+k
            rows.append([key,v,'of 200 fresh sets']);ivs[key]=bands[v]
        for k,v in zip(PLANTS,item['fresh']):rows.append([tag+' recheck '+str(k),v,'of 200 new sets'])
    return report('Which event widths and recording conditions allow change detection despite competing generators?',
        'Generated windows only. Labels give people, days, decay in days, observed fraction, delay in days and marker precision. The larger panel size matches the 1,678-person AQ10 adjacent-pair inventory. Spacing is generic.',
        'Random signed events. Apply the unchanged nine-template detector to Gaussian group means. Pilot 20 sets per arm and calibrate separately on 200. Count detections on 200 fresh sets per arm with exact binomial bounds. Require 160 useful hits, 180 strict, no distinct rival above 20 and no material reversal. An identical twin reuses the same observations.',
        rows,'An alert can detect a transient without identifying its cause. A clean result on distinct generators cannot distinguish identical causes. Reporting is simulated and the full calendar only sets background precision.',
        intervals=ivs,cells=cells,headline='change clears all distinct rivals')

def inputs_hash():
    from runners.stage14.common import filehash
    return digest([filehash(Path(__file__)),filehash(Path(L.__file__))])
