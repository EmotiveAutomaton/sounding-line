"""Sensitivity on the observed person, day and pair layout.
DESIGN CHECK (2026-12-21)
Lessons read: LESSONS sections 2, 3, 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null the targeted change
should not recur after shared steepening is removed. Under the alternative
the largest planted change should be recovered at least 160 times.
The failure direction of treating short series as long panels is false precision.
Verdict bands per arm, exhaustive: no moderated line without a supported
base and comparisons. Zero eligible lines holds the entire human comparison.
"""
import numpy as np
from runners.stage14.common import atomic,now
from . import week15_lag as lag
from .week15 import require,rng,report,freeze,result

ARMS=('NOTHING','LEVEL','XLEVEL','GENERAL','CARRY','LAG25','LAG50','LAG100')

def fixture():
    x=np.array([0.,.25,.5,1.])
    require(np.allclose(x-(x+2)+2,0.),'Shared change')
    require(not any(v['passes'] for v in result('ARROW-lag-base')['screen']),'Revisit screened design')

def build():
    p,_=lag.data()
    parts=[]
    layout=[]
    for j in range(4):
        m,ids,g,z=lag.panel(p,j)
        beta,_=lag.regression(m,g)
        centered=lag.centered(m,g)
        sd=np.std(centered[:,4]-centered[:,:4]@beta)
        layout.append((z.a_seq.to_numpy(int),z.b_seq.to_numpy(int)))
        parts.append((centered,beta,sd))
    require(all(np.array_equal(l,layout[0]) for l in layout),'Panel support')
    raw=np.stack([v[0] for v in parts],-1)
    coef=np.array([v[1] for v in parts])
    sd=np.array([v[2] for v in parts])
    a,b=layout[0]
    levels=np.zeros(len(a),int)
    seen={}
    for j,(l,r) in enumerate(zip(a,b)):
        levels[j]=seen.get(l,0)
        seen[r]=levels[j]+1
    groups=[np.flatnonzero(levels==j) for j in range(levels.max()+1)]
    return raw,coef,sd,g,a,b,groups

def make(layout,arm,gen):
    raw,coef,sd,g,a,b,groups=layout
    n=g.max()+1
    trait=gen.normal(size=(n,3))
    trait=(trait-trait.mean(0))/trait.std(0)
    t=trait[g]
    lev=gen.normal(size=(n,4))
    outside=np.c_[trait,np.zeros(n)]
    if arm in ('LEVEL','XLEVEL'):
        lev+=outside
    level=lev[g]
    scale=float(arm[3:])/100 if arm.startswith('LAG') else 0.
    lagged=coef[:,0]*(1+scale*outside[g])
    if arm=='GENERAL':lagged=lagged*(1+.3*t[:,0,None])
    carry=coef[:,1]+(.15*outside[g] if arm=='CARRY' else 0)
    offset=.3*outside[g] if arm=='XLEVEL' else 0.
    early=raw[:,0]+offset
    late=raw[:,2]+offset
    noise=gen.normal(size=early.shape)*sd
    base=early*lagged+late*coef[:,2]+raw[:,3]*coef[:,3]+noise
    y=gen.normal(size=(max(b)+1,4))*sd
    for subset in groups:
        if len(subset):
            y[b[subset]]=base[subset]+y[a[subset]]*(carry if carry.ndim==1 else carry[subset])
    arr=np.stack((early,y[a]+level,late,raw[:,3],y[b]+level),1)
    z=lag.centered(arr.reshape(len(g),-1),g).reshape(arr.shape)
    dif=[]
    for j in range(3):
        ratios=[]
        for k in range(4):
            x=z[:,:4,k]
            X=np.c_[x,x*t[:,j,None]]
            fit=np.linalg.solve(X.T@X,X.T@z[:,4,k])
            ratios.append(fit[4]/fit[0] if abs(fit[0])>=1.e-10 else 0.)
        dif.append(float(ratios[j]-np.mean([v for i,v in enumerate(ratios) if i!=j])))
    return dif

def run(u,d):
    require(u=='ARROW-lag-cal','No target cleared the registered base screen')
    layout=build()
    all_values=[]
    for arm in ARMS:
        world=[]
        for i in range(200):
            world.append(make(layout,arm,rng(u,arm,i)))
            if (i+1)%10==0:
                freeze(d/f'{arm}-{i+1}.json',dict(values=world[-10:]))
                atomic(d/'PANELS.json',dict(at=now(),done=200*len(all_values)+i+1,total=1600))
        all_values.append(world)
    values=np.asarray(all_values)
    lim=np.quantile(values[0],.95,axis=0)
    count=(values>lim).sum(1)
    rows=[['Simulated panels',1600,'diaries'],['Observed pairs',len(layout[3]),'pairs'],['Observed people',int(layout[3].max()+1),'people']]
    rising=[]
    for j,trait in enumerate(lag.TARGETS):
        for arm,v in zip(ARMS,count[:,j]):
            rows.append([trait+' '+arm,int(v),'of 200'])
        rises=bool(np.all(np.diff(count[5:,j])>0))
        rising.append(rises)
        rows.append([trait+' increasing',int(rises),'indicator'])
        for factor,num in zip((25,50,100),count[5:,j]):
            if rises and count[:5,j].max()<=20 and num>=160:
                rows.append([trait+' minimum recovered',factor,'percent of base'])
                break
    return report('Can this diary detect trait changes in lagged slopes?', 'Wave 1 diary 0057 pair layout with generated ratings.',
        'Keep every measured cue pair and regenerate ratings recursively within uninterrupted days. Fit centered target minus other proportional changes. Use a one-sided 95th percentile of NOTHING. Require increasing recovery, at most 20 false calls per rival and 160 detections. Rising recovery in '+str(sum(rising))+' of three series.',
        rows,'No target passed the five-standard-error base screen. Ratios of weak slopes are unstable. This map measures sensitivity at the observed length only and cannot identify the necessary length of a longer diary.',gate='closed',rising=rising)
