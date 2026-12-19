"""Independent held-person reconstruction with rating-only derangements.

DESIGN CHECK (2026-12-18)
Lessons read: LESSONS sections 2 to 5, CONTROLS section 1.
Gates, null/alternative/direction: under the null, swapping the rating
alone removes any incremental forecast. Under the alternative an aligned
rating is useful. Moving an offer interaction can bias either direction.
Hold the host's offer, prompt schedule and rival fixed throughout.
Verdict bands per arm, exhaustive: any count or deterministic disagreement
at .001 holds the affected comparison. At least 21 false calls in 200 void
the arm. Remaining exposed estimates are descriptive whatever their sign.
"""
from pathlib import Path
import numpy as np
from scipy.special import expit
from . import week13_heads as h,week13_stats as st
from .week13 import rng,require,digest,result,report
from runners.stage14.common import atomic

def inputs(u):
    return {**h.inputs('GAME-clock'),Path(h.__file__):None,Path(st.__file__):None}

def rebind(q,posted,ev):
    return np.stack((q,q*posted,q*ev,posted*q*ev),-1)

def reconstruct(z,ix):
    count=np.bincount(ix)
    n=len(count);end=np.cumsum(count)-1
    require(np.array_equal(np.repeat(np.arange(n),count),ix) and (count>=2).all(),'bad panel')
    v=z[end]
    require((v[:,:,0]==np.arange(1,31)).all(),'trial order')
    keep=np.ones(len(ix),bool);keep[end]=False
    margin=(z[:,:,3]+z[:,:,4]-2*z[:,:,2])/20
    def pre(values,offset):
        out=np.zeros(n)
        np.add.at(out,ix[keep],values[keep].sum(axis=1))
        return (out+offset)/(1+30*(count-1))
    risk=pre(z[:,:,6],.5)
    tilt=pre((2*z[:,:,6]-1)*np.sign(margin),1.)
    obs=v[:,:,6];times=v[:,:,8]
    latest=v[:,0,9].copy();clock=np.zeros(n)
    cols=[];prior=[];posted=[]
    wealth=np.zeros(n);rec=np.zeros(n);last=np.zeros(n)
    slope=12*tilt;bias=12*risk
    for i in range(30):
        ev=margin[end,i];s,hi,lo=v[:,i,2:5].T
        f=bias/(12+i)
        inputs=[ev,s/10,lo/10,hi/10,abs(ev),lo>=0,hi<=0,wealth/100,
                np.clip(wealth,0,None)/100,last,np.full(n,i/30),np.full(n,(i/30)**2),
                rec/30,np.log(count),(i-clock)/5,clock>0,i-clock==1,f,slope*ev/(12+i),
                risk,f*ev,last*ev]
        cols.append(np.stack(inputs,axis=1))
        prior.append((latest-50)/50);posted.append(clock>0)
        bias=bias+obs[:,i];slope=slope+(2*obs[:,i]-1)*np.sign(ev)
        last=obs[:,i];wealth=wealth+v[:,i,7];rec=.72*rec+v[:,i,7]
        if i:
            ok=np.isfinite(v[:,i,9])
            latest[ok]=v[ok,i,9];clock[ok]=i+1
    return np.stack(cols,1),np.stack(prior,1),np.stack(posted,1),obs,times,count

def fixture(u):
    z=np.zeros((4,30,11))
    z[:,:,0]=np.arange(1,31)
    z[:,:,9]=50
    a=np.array([0,0,1,1]);first=reconstruct(z,a)
    z[1,10,6:10]=1,4,4,27
    second=reconstruct(z,a)
    require(all(np.array_equal(first[j][:,:11],second[j][:,:11]) for j in range(3)),'future leak')
    q=np.array([1.,2.]);ev=np.array([3.,5.]);post=np.array([1,0])
    require(np.allclose(rebind(q[::-1],post,ev),[[2,2,6,6],[1,0,5,0]]),'offer moved')
    return dict(**st.validate(),cutoff=True,interaction=True)

def scores(x,y,rt,fold):
    valid=(rt>0)&np.isfinite(rt)
    logit=np.zeros(len(x));tm=np.zeros(len(x));sd=np.zeros(len(x))
    wc=np.zeros((len(x),4));wt=wc.copy()
    for i in range(5):
        train=fold!=i;test=~train
        a=x[train];mu=a.mean(0);scale=a.std(0);scale[scale<1e-8]=1.
        a=(a-mu)/scale
        a=np.column_stack([np.ones(len(a)),a])
        b=np.zeros(a.shape[1]);pen=np.eye(len(b));pen[0,0]=0.
        for _ in range(35):
            p=expit(a@b)
            shift=np.linalg.solve((a.T*(p*(1-p)))@a+pen,a.T@(p-y[train])+pen@b)
            b-=shift
            if abs(shift).max()<1.e-8:break
        require(abs(shift).max()<1.e-7,'independent choice fit failed')
        logit[test]=(x[test]-mu)@(b[1:]/scale)+b[0]
        wc[test]=b[-4:]/scale[-4:]
        for outcome in (0,1):
            tr=train&(y==outcome)&valid
            te=test&(y==outcome)&valid
            design=np.c_[np.ones(tr.sum()),x[tr]]
            rhs=np.log(rt[tr])
            theta=np.linalg.lstsq(design.T@design+.05*np.eye(design.shape[1]),design.T@rhs,rcond=None)[0]
            tm[te]=theta[0]+x[te]@theta[1:]
            sd[te]=np.sqrt(np.mean((rhs-design@theta)**2))
            wt[te]=theta[-4:]
    return logit,tm,sd,wc,wt

def run(u,d):
    x,ix,_=h.game_data()
    B,q,posted,y,rt,count=reconstruct(x,ix)
    n=len(q);require(n==15463 and len(ix)==59291 and x.shape[1]==30,'roster changed')
    people=np.repeat(np.arange(n),30);fold=st.folds(people,'GAME')
    require(all(result(unit)['sample_hash']==digest(count.tolist()) for unit in ('GAME-fit','GAME-joint')),'different panel')
    y=y.ravel();rt=rt.ravel()
    ok=(rt>0)&np.isfinite(rt);logrt=np.log(np.where(ok,rt,1.))
    F=rebind(q,posted,B[:,:,0]).reshape(-1,4)
    A=B.reshape(len(y),-1)
    c,t,s,_,_=scores(A,y,rt,fold)
    p,m,sd,wc,wt=scores(np.c_[A,F],y,rt,fold)
    def choice(v):return np.logaddexp(0,(1-2*y)*v)
    def timing(v,spread):
        a=np.zeros(len(y));a[ok]=.5*((logrt[ok]-v[ok])/spread[ok])**2+np.log(spread[ok])
        return a
    c0=choice(c);t0=timing(t,s)
    cp=p-np.sum(F*wc,axis=1);mp=m-np.sum(F*wt,axis=1)
    def gains(v,mean):
        dc=c0-choice(v);dt=t0-timing(mean,sd)
        den=ok.reshape(n,30).sum(axis=1)
        return np.stack([dc.reshape(n,30).mean(1),dt.reshape(n,30).sum(1)/den,
                         ((dc+dt)*ok).reshape(n,30).sum(1)/den])
    real=gains(p,m)
    g=rng(u,'fixed recipient');ctrl=[]
    groups=[np.flatnonzero(count==k) for k in np.unique(count)]
    rows=[['held players',n,'players'],['decisions',len(y),'choices'],['valid times',int(ok.sum()),'decisions'],
          ['singleton strata',sum(len(ids)==1 for ids in groups),'people left in place']]
    for i in range(200):
        donor=np.arange(n)
        for ids in groups:
            a=g.permutation(ids);donor[a]=np.roll(a,1)
        swap=rebind(q[donor],posted,B[:,:,0]).reshape(-1,4)
        ctrl.append(gains(cp+np.sum(swap*wc,axis=1),mp+np.sum(swap*wt,axis=1)))
        if (i+1)%20==0:atomic(d/'SHUFFLE.json',dict(completed=i+1))
    ivs={};sizes={};aligned=True;void=False
    for j,key in enumerate(['choice gain','lognormal timing gain','lognormal joint gain']):
        ref=next(v for k,v,unit in result('GAME-fit' if not j else 'GAME-joint')['rows'] if k==key)
        new=float(real[j].mean())
        rows.extend([[key,new,'nats per decision'],[key+' initial',ref,'nats per decision'],
                     [key+' difference',new-ref,'nats per decision']])
        ivs[key]=st.interval(real[j],u+key);sizes[key]=n
        aligned &= abs(new-ref)<.0005 and round(ref,3)==round(new,3)
        void |= st.guard(np.asarray(ctrl)[:,j],key,rows,ivs)>=21
    rows.append(['all estimates agree',int(aligned),'one for yes'])
    return report('Do earlier-rating increments survive an independent reconstruction with the recipient offer fixed?',
        'Returning game panel. Final plays only. Identical play-count digest and source, 15,463 players in five folds.',
        'Rebuild the prefix in trial order and use an independent Newton solver. Check choice and normal log-time gains to three decimals. Resample people 2,000 times. In 200 exchanges move only prior ratings within play count, recomputing all interactions at the recipient offer and prompt schedule. Keep both direct scores fixed.',
        rows,'Use these control counts in place of the original diagnostic interaction swap. No assignment of attention. Unmatched strata stay fixed. A discrepancy holds the affected estimate.',
        reading='Void' if void or not aligned else 'Description',intervals=ivs,sizes=sizes,headline='choice gain',
        rival='fixed direct history model',sample_hash=digest(count.tolist()))
