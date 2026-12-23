"""Conditional diary likelihood. Integrate held participants and rotate only the added terms.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 3 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null and under the alternative
require complete records and intact clusters. Failure in either direction
can create a false positive by leakage or a false negative by mispairing.
Verdict bands per arm, exhaustive: withhold unsupported or ambiguous fields,
quarantine failed checks, otherwise retain audited structure only.
"""
from pathlib import Path
import time
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import log_softmax

from . import week16 as w, week16_audit as audit, week16_bank as bank
from . import week16_diary as data, week16_tobit as calibrated, week16_diary_integral as tobit
from .week15 import require
from runners.stage14.common import read,freeze,atomic,now


def files():
    return [audit.source('openesm-0057',suffix) for suffix in ['*static.tsv','*ts.tsv']]


def inputs(u):
    return [Path(k.__file__) for k in [data,bank,tobit,calibrated]]+[
        w.DESIGN/'PERSON_2_CAL.md',w.DESIGN/'PERSON_2_CLOCK.md',
        w.DESIGN.parent/'week10/TRD1_BINDING.md',w.DESIGN.parent/'week7/ANSWERED_PROMPTS.md',
        files()[1].parent.parent/'DOCUMENTED_METADATA.json',
        *audit.registered('PERSON-bind',files())]


def load():
    a,b=files()
    base=pd.read_csv(a,sep='\t',usecols=['id']+data.BASE,dtype={'id':str})
    diary=pd.read_csv(b,sep='\t',usecols=data.COLUMNS+data.CLOCK,dtype={'id':str})
    meta=read(b.parent.parent/'DOCUMENTED_METADATA.json')
    require('no beep information available' in meta['additional_comments'] and
            diary.beep.isna().all(),'Unregistered timing source')
    ordered=data.answered_clock(diary)
    require((int(ordered._valid.sum()),int(ordered._adjacent.sum()))==(62519,42736),
            'Answered clock audit changed')
    require(diary.interaction.value_counts().to_dict()=={1:39873,2:24937},'Unexpected room allocation')
    return data.extract(base,diary)


def entry_gain(z,training,entries):
    """Count-category representation keeps repeated people intact in room prediction."""
    gain=np.zeros(len(training))
    for _,people,code in entries:
        count=np.zeros((len(training),int(code.max())+1))
        np.add.at(count,(people,code),1.)
        observed=count[training].sum(0)
        require((observed>0).all(),'Category without support in training')
        scores=[]
        for x in [np.ones((len(z),1)),np.column_stack([np.ones(len(z)),z])]:
            def objective(p):
                b=p.reshape(x.shape[1],-1)
                logits=log_softmax(x[training]@b,axis=1)
                n=count[training]
                grad=x[training].T@(n.sum(1,keepdims=True)*np.exp(logits)-n)
                grad[1:]+=b[1:]
                return float(.5*(b[1:]**2).sum()-(logits*n).sum()),grad.ravel()
            opt=minimize(objective,np.zeros(x.shape[1]*count.shape[1]),method='L-BFGS-B',jac=True,
                         options=dict(ftol=1e-14,maxiter=600))
            require(opt.success and np.isfinite(opt.fun),'Room entry convergence')
            scores.append((count*log_softmax(x@opt.x.reshape(x.shape[1],-1),axis=1)).sum(1))
        gain+=scores[1]-scores[0]
    return gain[~training]


def rotation(i):
    x=bank.stream('PERSON2','rotations',i).normal(size=(5,5))
    q,r=np.linalg.qr(x)
    return q*np.sign(np.diag(r))


def profile(z,train,eqs):
    results=[]
    for j in [2,4]:
        _,_,person,_,x=eqs[j]
        n=np.bincount(person,minlength=len(z))
        use=train&(n>0)
        cue=np.bincount(person,weights=x[:,0],minlength=len(z))[use]/n[use]
        target=cue-cue.mean()
        results.append((z[use,1:3],target))
    def criterion(theta):
        r=social(theta)
        loss=0
        for ix,(v,c) in enumerate(results):
            f=v@r[1:3,1+ix]
            f-=f.mean()
            resid=c-f*(f@c)/(f@f)
            loss+=len(f)*np.log(max(1.e-12,np.mean(resid**2)))
        return loss
    return min(range(-90,90,5),key=criterion)


def social(degrees):
    s,c=np.sin(np.radians(degrees)),np.cos(np.radians(degrees))
    a=np.eye(5)
    a[1:3,1:3]=[[c,s],[-s,c]]
    return a


def distributions(eq,size):
    _,_,owner,y,x=eq
    require(np.all(np.isfinite(x)) and np.all((0<=y)&(y<=5)),'Invalid Tobit support')
    bounds=np.r_[0,np.cumsum(np.bincount(owner,minlength=size))]
    return bounds,x[:,0].copy(),(y==0).astype(float),(y>0).astype(float),y.copy(),y*y


def stationary(objective,seed):
    """Keep the original fit or independently check a deterministic refinement."""
    config=dict(method='L-BFGS-B',bounds=[(None,None)]*(len(seed)-1)+[(-4.,1.)],
                options=dict(ftol=1e-10,gtol=2e-6,maxiter=150,maxls=35))
    first=minimize(objective,seed,jac=True,**config)
    require(np.isfinite(first.fun) and np.isfinite(first.x).all() and np.isfinite(first.jac).all(),
            'Nonfinite initial diary fit')
    if first.success and np.max(abs(first.jac))<.001:
        return first.x
    reason=('residual gradient' if first.success else 'line search' if 'ABNORMAL' in str(first.message).upper()
            else 'iteration limit' if first.status==1 and first.nit>=150 else None)
    require(reason is not None,'Unexpected optimization exit: '+str(first.message))
    repeat=minimize(objective,seed,jac=True,**config)
    require(repeat.status==first.status and repeat.message==first.message and repeat.fun==first.fun
            and np.array_equal(repeat.x,first.x) and np.array_equal(repeat.jac,first.jac),
            'Nonrepeatable diary optimizer')
    print('Diary training refinement:',reason,flush=True)
    config['options']=dict(ftol=1e-14,gtol=1e-7,maxiter=600,maxls=60)
    refined=minimize(lambda p:objective(p)[0],first.x,jac='3-point',**config)
    loss,grad=objective(refined.x)
    require(refined.success and np.isfinite(refined.x).all() and np.isfinite(loss)
            and loss<=first.fun and np.max(abs(refined.jac))<.001 and np.max(abs(grad))<.001,
            'Unresolved diary training fit: '+reason+' / '+str(refined.message))
    return refined.x


def local_fit(x,summary,train,start=None):
    # Empty profiles have unit likelihood. Exclude from optimization and restore zeros.
    ids=np.diff(summary[0])>0
    require(ids[train].sum()>=11 and ids[~train].sum()>0,'Insufficient equation coverage')
    pack=(np.r_[0,np.cumsum(np.diff(summary[0])[ids])],*summary[1:])
    if start is None:
        start=np.r_[1.,np.zeros(x.shape[1]-1),np.log(.65)]
    out=np.zeros((~train).sum())
    x=np.ascontiguousarray(x)
    keep=train[ids]
    rows=np.repeat(keep,np.diff(pack[0]))
    def objective(p):
        values,scores,scale=tobit.integrate(p,x,pack,7)
        return -values[keep].mean(),-np.r_[x.T@(scores*rows),scale[keep].sum()]/keep.sum()
    coef=stationary(objective,start)
    out[ids[~train]]=tobit.integrate(coef,x,pack,7)[0][~keep]
    require(np.isfinite(out).all(),'Nonfinite diary predictions')
    return out,coef


def baseline(z,fold,entry,eqs):
    training=[]
    gains=np.zeros((len(z),6))
    for k in range(5):
        tr=fold!=k
        traits=(z-z[tr].mean(0))/z[tr].std(0)
        require(np.isfinite(traits).all(),'Constant trait in training')
        theta=profile(traits,tr,eqs)
        directions=traits@social(theta)
        gains[~tr,0]=entry_gain(traits,tr,entry)
        group=[]
        for eq in eqs:
            dim,_,who,_,x=eq
            stats=distributions(eq,len(z))
            zero=np.column_stack([np.ones(len(who)),x])
            add=np.column_stack([zero,traits[who]])
            base,seed=local_fit(zero,stats,tr)
            a,start=local_fit(add,stats,tr,np.r_[seed[:-1],np.zeros(5),seed[-1]])
            signal=x[:,0]*directions[who,dim]
            b,_=local_fit(np.column_stack([zero,signal]),stats,tr,np.insert(seed,-1,0.))
            gains[~tr,1]+=a-base
            gains[~tr,2]+=b-a
            warm=np.insert(start,-1,0.)
            for column,vec in enumerate([directions,traits,traits@social(45)],3):
                if column>3 and dim not in [1,2]:
                    gains[~tr,column]+=primary
                    continue
                score,_=local_fit(np.column_stack([add,x[:,0]*vec[who,dim]]),stats,tr,warm)
                if column==3:
                    primary=score-a
                gains[~tr,column]+=score-a
            group.append((dim,who,stats,add,a,warm))
        training.append((tr,traits,group))
    return gains,training


def null_gain(fits,i):
    q=rotation(i)
    total=0
    n=0
    for tr,z,block in fits:
        n+=int((~tr).sum())
        rot=z@q
        for dim,who,stats,base,ref,warm in block:
            x=np.column_stack([base,stats[1]*rot[who,dim]])
            ll,_=local_fit(x,stats,tr,warm)
            total+=float((ll-ref).sum())
    return total/n


def study(d,token):
    require(read(w.completed('PERSON-2-cal')/'RESULT.json')['qualified'],'Detector must qualify')
    z,f,entry,eqs=load()
    gains,fits=baseline(z,f,entry,eqs)
    null=[]
    for i in range(200):
        start=time.process_time()
        value=null_gain(fits,i)
        null.append(value)
        require(np.isfinite(value),'Nonfinite rotation')
        freeze(d/f'cell-rotation-{i:03d}.json',dict(token=token,i=i,gain=value,cpu=time.process_time()-start))
        atomic(d/'ROTATIONS.json',dict(at=now(),finished=len(null),required=200))
    est=bank.paired(gains[:,3],np.arange(len(z)),bank.stream('PERSON2','whole',0))
    tail=round(est.pop('tail')*2001)-1
    stats=dict(**est,expo_gain=float(gains[:,0].mean()),A_gain=float(gains[:,1].mean()),
               B_minus_A=float(gains[:,2].mean()),unrotated=float(gains[:,4].mean()),
               fixed45=float(gains[:,5].mean()),rotation95=float(np.quantile(null,.95)),
               rotations_below=int(sum(value<est['point'] for value in null)))
    counts=dict(people=len(z),prompts=len(entry[0][1]),scheduled_keys=0,answered_pairs=42736)
    for axis,name,p,_,_ in eqs:
        counts[name+'_prompts']=len(p)
        counts[name+'_people']=len(np.unique(p))
    return audit.record(len(z),counts,
        'Consecutive answers cannot establish scheduled adjacency, causation or Meaning.',stats,tail)


def fixture(u):
    data.fixture()
    q=rotation(1)
    require(np.allclose(q.T@q,np.eye(5)) and not np.allclose(q,rotation(0)),'Invalid rotations')
    return dict(draws=2000,rotations=200,adjacency=True)


def assemble(u,d,token,replay=False):
    if not read(w.completed('PERSON-2-cal')/'RESULT.json')['qualified']:
        def held():
            baseline=read(w.completed('PERSON-bind')/'RESULT.json')
            n=next(x['groups'] for x in baseline['rows'] if x['field']=='0057.social_complete')
            return audit.record(n,{'social_inventory':n},'Failed sensitivity blocks diary outcome fitting.',
                                screen_held=True)
        return audit.persist(d,token,replay,held)
    result=audit.persist(d,token,replay,lambda:study(d,token))
    checked=[]
    for i in range(200):
        rec=read(d/f'cell-rotation-{i:03d}.json')
        require(rec['i']==i and rec['token']==token,'Wrong rotation')
        checked.append(rec['gain'])
    require(np.quantile(checked,.95)==result['statistics']['rotation95'],'Changed rotation band')
    return result
