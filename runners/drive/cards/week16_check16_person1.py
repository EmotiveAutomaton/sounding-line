"""Independent survey replay with CSV parsing, named equations, augmented QR and indexed draws.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise retain audited structure only.
"""
import csv
import hashlib
import math
import numpy as np
from scipy.linalg import lstsq
from runners.stage14.common import read
from . import week16_audit as audit, week16 as reg
from .week15 import require


def paths():
    return [audit.source('sun-kaufman-smillie-bfas','*'+suffix+'.csv')
            for suffix in ['Sample1','Sample2','CombinedPOMP']]+[
            audit.source('private/hcp-ya-open-behavioral','*.csv')]


def inputs(u):
    return audit.registered('PERSON-bind',paths())


def table(path,names):
    with path.open(encoding='utf-8-sig',errors='replace',newline='') as f:
        records=csv.DictReader(f)
        require(set(names)<=set(records.fieldnames),'Unexpected survey layout')
        def numeric(s):
            return np.nan if s in ('','NA','N/A','NaN','nan') else float(s)
        return np.array([[numeric(row[v]) for v in names] for row in records])


def columns(array,names):
    return dict(zip(names,array.T))


def primary(v,alt=False):
    out=[v['openint'],(v['assert']+v['enthus'])*.5,
         (v['polite']+v['compass']-v['assert'])/3.,v['consc'],v['neurot']]
    for item in ['GRO','AUT','P','A' if alt else 'MAS','R' if alt else 'REL','N','PUR','M']:
        p=np.clip(.01*v[item+'_POMP'],1e-5,.99999)
        out.append(np.log(p)-np.log1p(-p))
    return np.array(out)


def home(v):
    size=len(v['Subject'])
    return np.array([v['NEOFAC_'+k] for k in 'OEACN']+[np.zeros(size),
        -.5*(v['PercReject_Unadj']+v['PercHostil_Unadj']),np.zeros(size),v['SelfEff_Unadj'],
        (v['EmotSupp_Unadj']+v['Friendship_Unadj']-v['Loneliness_Unadj'])/3,
        v['PercStress_Unadj'],v['MeanPurp_Unadj']])


def groups(label,ids):
    parts=[]
    for i in ids:
        data='|'.join(('W16',label,str(int(i)))).encode()
        parts.append(int.from_bytes(hashlib.sha256(data).digest(),'big')%5)
    return np.array(parts)


def profile(v,train):
    uv=v[[1,2]][:,train]
    y=v[[6,9]][:,train]
    def residual(degree):
        phi=math.radians(degree)
        c,s=math.cos(phi),math.sin(phi)
        design=np.array([[c,-s],[s,c]])@uv
        total=0
        for col,target in zip(design,y):
            diff=target-col*(col@target)/(col@col)
            total+=math.log(max(1.e-12,diff@diff/len(diff)))
        return total
    return min(range(-90,90,5),key=residual)


def score(data,fold,mode='both',degree=None,bic=False):
    local=len(data)==12
    values=np.zeros(data.shape[1])
    criterion=0
    for j in ([None] if bic else sorted(set(fold))):
        tr=np.arange(len(values)) if bic else np.where(fold!=j)[0]
        te=tr if bic else np.where(fold==j)[0]
        q=data[:,tr]
        x=(data-q.mean(1,keepdims=True))/np.maximum(q.std(1,keepdims=True),1e-6)
        phi=np.deg2rad(profile(x,tr) if degree is None else degree)
        x[1:3]=np.array([[np.cos(phi),-np.sin(phi)],[np.sin(phi),np.cos(phi)]])@x[1:3]
        one=np.ones(len(values))
        direct=[0,2,4,3]
        effects=[[] if local else [x[0]*x[5]],[x[1]*x[6]],
                 [x[4]*(-x[8]-x[9])*np.sqrt(.5)],
                 [(x[9]-x[6])*x[2]*np.sqrt(.5), x[3]*x[8]*(2+x[10]-x[7])/2]]
        for order,y in enumerate(data[8:]):
            step=min(order,3)
            cols=[one]
            if mode=='minimal':
                cols.append(x[direct[step]])
            elif mode!='interaction':
                cols.extend(x[:5])
            for p in range(5,8+step):
                if (local and p in (5,7)) or (mode in ('minimal','exclude') and p==10):
                    continue
                cols.append(x[p])
            if mode in ('both','interaction','exclude'):
                cols.extend(effects[step])
            design=np.stack(cols,axis=1)
            matrix=design[tr]
            labels=y[tr]
            if not bic:
                matrix=np.vstack((matrix,np.eye(len(cols))[1:]))
                labels=np.r_[labels,np.zeros(len(cols)-1)]
            coef=lstsq(matrix,labels,lapack_driver='gelsy')[0]
            err=y-design@coef
            var=np.mean(err[tr]**2)
            if bic:
                criterion+=len(tr)*np.log(var)+math.log(len(tr))*(1+len(cols))
            else:
                var=max(var,1e-6)
                values[te]-=.5*(np.log(2*math.pi*var)+err[te]**2/var)
    return float(criterion) if bic else values


def bounds(diff,name):
    h=hashlib.sha256(('W16|0|PERSON1|'+name+'|0').encode()).digest()
    gen=np.random.default_rng(int.from_bytes(h[:16],'little'))
    estimates=np.array([gen.choice(diff,size=len(diff),replace=True).mean() for _ in range(2000)])
    interval=np.percentile(estimates,[2.5,97.5])
    return float(diff.mean()),float(interval[0]),float(interval[1]),int(sum(estimates<=0))


def summarize(bfas,hcp,split):
    z=primary(bfas)
    fold=(np.arange(z.shape[1])>=split).astype(int)
    base=score(z,fold,'levels')
    hybrid=score(z,fold)
    simple=score(z,fold,'minimal',0)
    d=hybrid-base
    def gain(a,f,t=None):
        return score(a,f,degree=t)-score(a,f,'levels',t)
    hd=gain(home(hcp),groups('HCP',hcp['Subject']))
    point,lo,hi,tail=bounds(d,'transfer')
    h,l,r,_=bounds(hd,'replication')
    details=dict(point=point,lo=lo,hi=hi,hcp_gain=h,hcp_lo=l,hcp_hi=r,
        to_sample1=d[:split].mean(),to_sample2=d[split:].mean(),
        pure_B_minus_A=(score(z,fold,'interaction')-base).mean(),simple_minus_A=(simple-base).mean(),
        profile_minus_plain=(score(z,fold,'minimal')-simple).mean(),
        fixed45_minus_plain=(score(z,fold,'minimal',45)-simple).mean(),
        joint_fixed45=gain(z,fold,45).mean(),joint_zero=gain(z,fold,0).mean(),
        stress_direct=(hybrid-score(z,fold,'exclude')).mean(),
        BIC_B_minus_A=score(z,fold,'interaction',bic=True)-score(z,fold,'levels',bic=True),
        five_fold=gain(z,groups('BFAS',range(len(d)))).mean(),alternate=gain(primary(bfas,True),fold).mean())
    counts=dict(BFAS=len(d),first=split,second=len(d)-split,HCP=len(hd))
    return audit.record(len(d),counts,'Only common structural terms are replicated at home.',
                        {k:float(val) for k,val in details.items()},tail)


def study():
    require(read(reg.completed('PERSON-1-cal')/'RESULT.json')['qualified'],'Detector held')
    names=('extrav enthus assert agree compass polite consc indust order neurot withdraw volatil openint open intel '
           'PUR_POMP MAS_POMP REL_POMP GRO_POMP AUT_POMP M_POMP A_POMP R_POMP N_POMP P_POMP').split()
    hc=('Subject NEOFAC_A NEOFAC_C NEOFAC_E NEOFAC_N NEOFAC_O MeanPurp_Unadj SelfEff_Unadj '
        'Friendship_Unadj EmotSupp_Unadj Loneliness_Unadj PercReject_Unadj PercHostil_Unadj PercStress_Unadj').split()
    a,b,c,h=paths()
    before=table(a,names)
    after=table(b,names)
    joint=table(c,names)
    require(len(before)==205 and len(after)==501 and np.isfinite(joint).all() and
            np.max(abs(np.vstack([before,after])-joint))<=1e-5,'Transfer assignment')
    native=table(h,hc)
    require(len(set(native[:,0]))==len(native) and np.isfinite(native[:,0]).all(),'Unique contributors')
    homeonly=native[np.isfinite(native).all(1)]
    require(len(homeonly)==1197,'Home count')
    return summarize(columns(joint,names),columns(homeonly,hc),len(before))


def fixture(u):
    x=np.random.default_rng(901).normal(size=(13,80))
    train=np.arange(40)
    original=profile(x,train)
    x[:,40:]*=100
    require(original==profile(x,train),'Held fold leak')
    return dict(angles=36,transfer=2)


def assemble(u,d,token,replay=False):
    return audit.persist(d,token,replay,study)
