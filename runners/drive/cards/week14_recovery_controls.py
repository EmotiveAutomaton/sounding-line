"""Week 14 paired sensitivity and lapse calibration.
DESIGN CHECK (2026-12-19)
Lessons read: LESSONS sections 2–5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null a lapse has no specific
old direction. Under the alternative the planted rule retrieves that direction.
Failure direction: shared noise inflates false passes above the allowed count.
Attenuation can push recovery below useful levels.
Verdict bands per arm, exhaustive: at least 21 lapse passes voids specificity,
otherwise describe the measured rate. A partial bank remains unresolved.
"""
from pathlib import Path
import numpy as np
from scipy.special import expit
from . import week14_stationary as simulator
from .week14 import rng,require,report,DESIGN,RAW,STATE,REPO,digest,read,freeze
from .week14_common import interval
from runners.stage14.common import atomic,now

def inputs(u):
    return {**simulator.inputs(u),Path(simulator.__file__):None,
            DESIGN/'RECOVERY_CONTROLS.md':None,REPO/'tools/week14_next.py':None}

def probabilities(logits,early,visit,bad,planted):
    base=expit(logits)
    old=expit(logits+early)
    cue=(visit>=3)&bad
    return np.where(visit==0,old,np.where(cue,.2*base+.8*(old if planted else .5),base))

def generate(z,policy,counts,gen,planted):
    direction=np.repeat(gen.choice([-1.5,1.5],len(counts)),counts)
    visit=np.arange(len(z))-np.repeat(counts.cumsum()-counts,counts)
    adverse=np.zeros(len(z),bool)
    for j in range(z.shape[1]):
        trial=z[:,j]
        p=probabilities(policy[:,j],direction,visit,adverse,planted)
        gamble=gen.random(len(z))<p
        high=gen.random(len(z))<.5
        trial[:,6]=gamble
        trial[:,7]=np.where(gamble,np.where(high,trial[:,3],trial[:,4]),trial[:,2])
        adverse=gamble&~high&(trial[:,3]>trial[:,4])

def fixture(u):
    d=np.array([-1.5,1.5])
    base=np.zeros(2)
    yes=np.ones(2,bool)
    require(np.allclose(probabilities(base,d,3,yes,False),.5),'Wrong lapse')
    p=probabilities(base,d,3,yes,True)
    require(p[0]<.3 and p[1]>.7,'No planted direction')
    require(np.allclose(probabilities(base,d,2,yes,True),.5),'Premature return')
    a=np.zeros((400,6,10))
    a[:,:,3]=2
    b=a.copy()
    for z,plant in [(a,False),(b,True)]:
        generate(z,np.zeros((400,6)),np.full(100,4),rng('paired-fixture'),plant)
        require(np.all(z[:,:,7][z[:,:,6]==0]==0),'Imaginary payoff')
    require(np.array_equal(a[:,0],b[:,0]) and np.array_equal(a.reshape(100,4,6,10)[:,:3],b.reshape(100,4,6,10)[:,:3]),'Split before cue')
    require(np.any(a[:,:,6]!=b[:,:,6]),'No divergent choices')
    return dict(paired=True,held=True,first=True)

def run(u,d):
    g=simulator.g
    x,start,count,_=g.data()
    x=x[np.concatenate([np.arange(i,i+n) for i,n in zip(start,count)])]
    s=count.cumsum()-count
    policy=simulator.policy(x,s,count)
    planted=u=='OVERLAY-planted'
    pin=digest(read(STATE/'reviews'/read(d/'RESERVATION.json')['review']['review'])['pins'])
    stats=[]
    for j in range(200):
        name=f'panel-{j:03}.json'
        old=RAW/u/name
        if old.exists():
            rec=read(old)
            require(rec['id']==j and rec['pin']==pin and rec['digest']==digest(rec['values']),'Stale panel')
        else:
            z=x.copy()
            generate(z,policy,count,rng('paired-return',j),planted)
            _,e=g.analysis(z,s,count)
            gain=e['Own gain']
            lo,hi=interval(gain,('paired-return',j))
            v=[float(gain.mean()),lo,hi,float(e['Own advantage over donor'].mean())]
            rec=dict(id=j,pin=pin,values=v,digest=digest(v))
        freeze(d/name,rec)
        stats.append(rec['values'])
        atomic(d/'progress-panels.json',dict(at=now(),finished=j+1,total=200))
    values=np.asarray(stats)
    ok=(values[:,0]>.005)&(values[:,1]>0)
    rows=[['Positive screens',int(ok.sum()),'panels'],['Also beats donor',int(sum(ok&(values[:,3]>0))),'panels'],
          ['Complete refits',len(stats),'panels'],['Generated players per panel',len(count),'players']]
    return report('Can the lag-one screen detect a planted return?' if planted else 'Can a fair-coin lapse mimic personal return?',
        'Generated choices using the returning Rutledge player schedules. All later plays included.',
        'Generate early offsets of plus or minus 1.5 log odds. A low gamble from play four allows an 80 percent mixture with '+('the early policy.' if planted else 'a fair coin.')+' Refit the full lag-one comparison on 200 paired schedules. Count gains above .005 nats with positive fitted-player lower bounds.',
        rows,'Generated sensitivity only. At least 21 lapse passes invalidates a private-direction reading. No inference about inhibition or optimality.',sizes={'Positive screens':200})
