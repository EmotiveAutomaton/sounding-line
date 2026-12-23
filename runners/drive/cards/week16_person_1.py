"""Two-direction transfer of the five moderation terms and a local replication.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise retain audited structure only.
"""
from pathlib import Path
import hashlib
import numpy as np
import pandas as pd
from runners.stage14.common import read
from . import week16 as w, week16_bank as b, week16_audit as audit
from . import week16_bind_person as bind, week16_person_1_cal as cal, week16_support as support
from .week15 import require


def paths():
    return [audit.source(bind.KEYS[0],'*'+n+'.csv') for n in ['Sample1','Sample2','CombinedPOMP']]+[
        audit.source(bind.KEYS[1],'*.csv')]


def inputs(u):
    return [Path(k.__file__) for k in [bind,b,cal,support]]+audit.registered('PERSON-bind',paths())


def standardize(x,train):
    return (x-x[train].mean(0))/np.maximum(1e-6,x[train].std(0))


def angle(a,train):
    e,g=a[train,1:3].T
    target=a[train][:,[6,9]]
    def fit(theta):
        x,y=turn(e,g,theta)
        reg=np.column_stack([x,y])
        errors=target-reg*(reg*target).sum(axis=0)/(reg**2).sum(axis=0)
        return np.log(np.maximum((errors**2).mean(0),1e-12)).sum()
    return min(range(-90,90,5),key=fit)


def turn(e,g,theta):
    s,c=np.sin(np.radians(theta)),np.cos(np.radians(theta))
    return c*e-s*g,s*e+c*g


def matrices(z,train,degrees,mode,replica=False):
    a=standardize(z,train)
    theta=angle(a,train) if degrees is None else degrees
    a[:,1],a[:,2]=turn(a[:,1],a[:,2],theta)
    o,e,g,c,n,growth,agency,positive,mastery,social,stress=a[:,:11].T
    for idx,main,extra in [(8,[0],[o*growth] if not replica else []),
                           (9,[2],[e*agency]),(10,[4],[-n*(mastery+social)/np.sqrt(2)]),
                           (11,[3],[g*(social-agency)/np.sqrt(2),c*mastery*(1-.5*positive+.5*stress)])]:
        base=list(range(5,idx))
        if replica:
            base=[k for k in base if k not in (5,7)]
        if idx==11 and mode in ('simple','no_stress'):
            base.remove(10)
        levels=[] if mode=='B' else main if mode=='simple' else list(range(5))
        add=extra if mode in ('joint','B','no_stress') else []
        features=np.column_stack([np.ones(len(z)),a[:,levels+base],*add])
        yield features,z[:,idx:idx+1] if idx<11 else z[:,11:]


def evaluate(z,groups,replica=False):
    def cv(mode,degrees=None):
        result=np.zeros(len(z))
        for hold in np.unique(groups):
            test=groups==hold
            for x,y in matrices(z,~test,degrees,mode,replica):
                result[test]-=cal.loss(~test,test,x,y)
        return result
    base=cv('A')
    gain=cv('joint')-base
    if replica:
        return gain,{}
    def bic(mode):
        train=np.ones(len(z),bool)
        val=0.
        for x,y in matrices(z,train,None,mode):
            mse=((y-x@np.linalg.lstsq(x,y,rcond=None)[0])**2).mean(0)
            val+=len(z)*np.log(mse).sum()+np.log(len(z))*y.shape[1]*(x.shape[1]+1)
        return val
    plain=cv('simple',0)
    add=dict(pure_B_minus_A=cv('B')-base,simple_minus_A=plain-base,
             profile_minus_plain=cv('simple')-plain,fixed45_minus_plain=cv('simple',45)-plain,
             joint_fixed45=cv('joint',45)-cv('A',45),joint_zero=cv('joint',0)-cv('A',0),
             stress_direct=cv('joint')-cv('no_stress'))
    return gain,dict(**{k:float(v.mean()) for k,v in add.items()},BIC_B_minus_A=float(bic('B')-bic('A')))


def directions(f):
    return np.column_stack([f.openint,(f.enthus+f['assert'])/2,(f.compass+f.polite-f['assert'])/3,
                            f.consc,f.neurot])


def assemble_matrix(f,secondary):
    names=['GRO_POMP','AUT_POMP','P_POMP','A_POMP' if secondary else 'MAS_POMP',
           'R_POMP' if secondary else 'REL_POMP','N_POMP','PUR_POMP','M_POMP']
    x=f[names].to_numpy(float)
    require(np.isfinite(x).all() and x.min()>=0 and x.max()<=100,'BFAS endpoint')
    return np.column_stack([directions(f),cal.inv(x)])


def five(key,ids):
    return np.array([int(hashlib.sha256(f'W16|{key}|{i}'.encode()).hexdigest(),16)%5 for i in ids])


def replay_replication(h):
    require(h.Subject.is_unique and not h.isna().any().any() and len(h)>=11,'Home replication coverage')
    z=np.column_stack([h['NEOFAC_'+t] for t in 'OEACN']+[np.zeros(len(h)),
        -(h.PercReject_Unadj+h.PercHostil_Unadj)/2,np.zeros(len(h)),h.SelfEff_Unadj,
        (h.Friendship_Unadj+h.EmotSupp_Unadj-h.Loneliness_Unadj)/3,h.PercStress_Unadj,h.MeanPurp_Unadj])
    return evaluate(z,five('HCP',h.Subject),True)[0]


def intervals(v,k):
    a=b.paired(v,np.arange(len(v)),b.stream('PERSON1',k,0))
    return dict(point=a['point'],lo=a['lo'],hi=a['hi']),int(round(2001*a['tail']))-1


def summarize(f,samples,h):
    z=assemble_matrix(f,False)
    gain,stats=evaluate(z,samples)
    stats.update(to_sample1=float(gain[samples==1].mean()),to_sample2=float(gain[samples==2].mean()),
                 five_fold=float(evaluate(z,five('BFAS',range(len(f))),False)[0].mean()),
                 alternate=float(evaluate(assemble_matrix(f,True),samples)[0].mean()))
    check=cal.transfer(z,samples-1)
    require(abs(check.mean()-stats['joint_zero'])<1.e-9,'Difference from calibrated scoring rule')
    ci,tail=intervals(gain,'transfer')
    hci,_=intervals(replay_replication(h),'replication')
    stats.update(**ci,hcp_gain=hci['point'],hcp_lo=hci['lo'],hcp_hi=hci['hi'])
    counts=dict(BFAS=len(f),first=int(sum(samples==1)),second=int(sum(samples==2)),HCP=len(h))
    return audit.record(len(f),counts,
       'Cross-sample prediction cannot identify a person’s changes over time and HCP covers only overlapping terms.',
       stats,tail)


def study():
    require(read(w.completed('PERSON-1-cal')/'RESULT.json')['qualified'],'No qualified detector')
    p,q,r,h=paths()
    a,c,f=[pd.read_csv(x,encoding_errors='replace',usecols=bind.BFAS) for x in [p,q,r]]
    membership=bind.membership(a,c,f)
    require((len(a),len(c))==(205,501) and not f.isna().any().any(),'BFAS coverage')
    home=pd.read_csv(h,usecols=['Subject']+bind.HCP)
    require(home.Subject.is_unique and home.Subject.notna().all(),'Replication identifiers')
    home=home.dropna()
    require(len(home)==1197,'Changed replication support')
    return summarize(f,membership,home)


def fixture(u):
    x=np.random.default_rng(26).normal(size=(90,13))
    held=np.arange(90)>=45
    theta=angle(standardize(x,~held),~held)
    x[held]=1e4
    require(angle(standardize(x,~held),~held)==theta,'Profile leakage')
    return dict(train_only=True,components=5,replication_terms=4)


def assemble(u,d,token,replay=False):
    return audit.persist(d,token,replay,study)
