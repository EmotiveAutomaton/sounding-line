"""Reconstruct held-person search scores from the release with an independent fit.

DESIGN CHECK (2026-12-18)
Lessons read: LESSONS sections 2 to 5, CONTROLS section 1.
Gates, null/alternative/direction: under the null, changing only the focal
value path should confer no advantage. Under the alternative, aligning
the correct value can help. Reading prizes before payment inflates gain.
Verdict bands per arm, exhaustive: flag any estimate diverging at three
decimals. At least 21 false calls in 200 void that arm. Everything else
is a description on exposed data. No new population test.
"""
from .week13 import require,report,rng,result,digest
from . import week13_heads as h,week13_stats as st
import numpy as np
from pathlib import Path
from scipy.optimize import minimize
from scipy.special import softmax,logsumexp
from statistics import NormalDist
from runners.stage14.common import atomic

def inputs(u):
    return {**h.inputs('LOOK-bind'),Path(h.__file__):None,Path(st.__file__):None}

def expected(w,s):
    # Enumerate the new best option's level directly, with clipped tails.
    law=NormalDist(5,1.75)
    masses=np.diff([0.]+[law.cdf(i+.5) for i in range(10)]+[1.])
    outside=np.stack([np.delete(s,i).max() for i in range(5)])
    val=s[None,:,None]+w.reshape(5,5)[:,:,None]*np.arange(-5,6)[None,None,:]
    return (np.maximum(val,outside[None,:,None])@masses-s.max()).ravel()

def reconstruct(t,ordinal,past):
    wi=t['weights'];cost=t['price'];score=np.zeros(5)
    cell=np.arange(25);row,col=np.divmod(cell,5)
    rem=cost.copy();last=None;steps=0;seen=[]
    for action in t['click']+[-1]:
        require(-1<=action<25,'out of bounds')
        if action>=0 and not rem[action]:continue
        if action<0 and not (0<t['ms']<np.inf):break
        legal=rem!=0
        ordered=np.sort(score)
        flag=(rem==min(rem[legal])) if legal.any() else legal
        best=(flag&(wi==max(wi[flag]))) if flag.any() else flag
        a,b=(-10,-10) if last is None else divmod(last,5)
        motor=np.hypot(row-a,col-b) if last is not None else np.zeros(25)
        vec=[1,rem,wi,row,col,best,cost-rem,motor,row==a,cell==last,
             np.log1p(steps),np.log1p(ordered[-1]-ordered[-2]),ordinal/30,
             (sum(past)+1)/(len(past)+2),past[-1] if past else .5,expected(wi,score)-rem]
        panel=np.stack([np.broadcast_to(v,25) for v in vec],1).astype(float)
        yield np.vstack([panel,np.zeros(16)]),np.r_[legal,True],action%26,steps
        if action<0:break
        rem[action]-=1
        if rem[action]==0:
            seen.append(action)
            score[action%5]+=wi[action]*(t['prizes'][action]-5)
        last=action;steps+=1
    require(seen==t['seen'],'ordered reveals')

def fixture(u):
    t=dict(weights=np.repeat([1,2,4,2,1],5),price=np.ones(25,int),click=[2,2,1],
           seen=[2,1],ms=500,prizes=np.zeros(25))
    t['price'][2]=3;t['click']=[2,2,1,2];t['seen']=[1,2]
    a=list(reconstruct(t,0,[]));b=list(reconstruct(dict(t,prizes=np.full(25,9)),0,[]))
    require(len(a)==5 and all(np.array_equal(a[i][0],b[i][0]) for i in range(3)),'unpaid reveal')
    require(np.max(abs(a[0][0][:-1,-1]-h.worth(t['weights'],0,t['price'])))<1e-10,'exact law')
    return dict(**st.validate(),payment=True)

def predict(X,y,ok,people):
    fold=st.folds(people,'LOOK');loss=[];v=None
    beta=np.zeros(len(y))
    for k in (15,16):
        v=np.zeros(ok.shape)
        for f in range(5):
            tr=fold!=f;te=~tr
            B=X[tr,:,:k];allowed=ok[tr];labels=y[tr];ix=np.arange(len(B))
            actual=B[ix,labels].sum(0)
            scale=np.sqrt(np.mean(B**2,axis=(0,1))).clip(.25)
            B=B/scale
            def criterion(q):
                z=np.where(allowed,B@q,-np.inf)
                prob=softmax(z,axis=1)
                obj=logsumexp(z,1).sum()-q@(actual/scale)+.25*np.dot(q/scale,q/scale)
                grad=np.tensordot(prob,B,axes=2)-actual/scale+.5*q/(scale*scale)
                return obj,grad
            m=minimize(criterion,np.zeros(k),method='L-BFGS-B',jac=True,
                       options={'ftol':1e-12,'maxiter':2000,'maxcor':45,'maxls':50})
            require(m.success,'independent fit')
            v[te]=X[te,:,:k]@(m.x/scale)
            beta[te]=m.x[-1]/scale[-1]
        loss.append(score(v,ok,y))
    return loss,beta,v

def score(v,ok,y):
    z=np.where(ok,v,-np.inf)
    norm=logsumexp(z,1)
    stop=np.exp(-norm)
    return np.array([norm-z[np.arange(len(y)),y],-np.log(np.clip(np.where(y==25,stop,1-stop),1e-15,1))])

def run(u,d):
    data=sorted(h.trials(),key=lambda t:(t['pid'],t['index']))
    history={};records=[];idx=[]
    for t in data:
        prior=history.setdefault(t['pid'],[])
        if t['layout']=='random':
            for x,ok,y,k in reconstruct(t,len(prior),prior):
                records.append((x,ok,y,k));idx.append(t['pid'])
        prior.append(bool(t['click']))
    X,ok,y,tick=map(np.asarray,zip(*records))
    _,pid=np.unique(idx,return_inverse=True)
    require((tick==0).sum()==2500 and len(np.unique(pid))==250,'review sample')
    rows=[];ivs={};sizes={};flags=[]
    for initial in (True,False):
        take=(tick==0) if initial else np.ones(len(tick),bool)
        x=X[take];legal=ok[take];labels=y[take];p=pid[take]
        (ref,new),beta,v=predict(x,labels,legal,p)
        z=v-beta[:,None]*x[:,:,-1]
        # Whole ordered gross-value trajectories move only between the same
        # participant's trials of the same observed length. Retain the host
        # remaining price, action masks, position, elapsed effort and all history.
        starts=np.flatnonzero(tick[take]==0)
        lengths=np.diff(np.r_[starts,len(p)])
        buckets={}
        for a,L in zip(starts,lengths):buckets.setdefault((p[a],L),[]).append(a)
        groups=[np.array(ids)[:,None]+np.arange(L) for (_,L),ids in buckets.items() if len(ids)>1]
        require(groups,'no matched paths')
        g=rng(u,initial,'trajectory')
        per=[];gross=x[:,:,-1]+x[:,:,1]
        for b in range(200):
            donor=np.arange(len(p))
            for group in groups:
                a=g.permutation(group)
                donor[a.ravel()]=np.roll(a,1,axis=0).ravel()
            alt=z+beta[:,None]*(gross[donor]-x[:,:,1])
            gains=ref-score(alt,legal,labels)
            per.append([st.means(gains[k],p) for k in range(2)])
            if (b+1)%25==0:atomic(d/'CHECKPOINT.json',dict(initial=initial,draws=b+1))
        name='first' if initial else 'sequence'
        rows.extend([[name+' exchanged opportunities',sum(int(m.size) for m in groups),'of '+str(len(p))+' decisions'],
                     [name+' held support',len(p),'decisions']])
        for k,unit in ([(0,'LOOK-start')] if initial else [(0,'LOOK-next'),(1,'LOOK-stop')]):
            prior=result(unit)
            original=next(v for a,v,b in prior['rows'] if a==prior['headline'])
            n=next(v for a,v,b in prior['rows'] if a=='random paid opportunities')
            gain=st.means(ref[k]-new[k],p)
            key=unit+' independent gain';estimate=float(np.mean(gain))
            ivs[key]=st.interval(gain,u+unit);sizes[key]=len(gain)
            rows.extend([[key,estimate,'nats per decision'],[unit+' original gain',original,'nats per decision'],
                         [unit+' difference',estimate-original,'nats per decision']])
            fails=st.guard(np.asarray(per)[:,k],unit,rows,ivs)
            flags.append(len(p)==n and round(original,3)==round(estimate,3) and fails<21)
            rows.append([unit+' audit clear',int(flags[-1]),'one for yes'])
    return report('Can the principal purchase and stop estimates be rebuilt without the original fitted operator?',
        'Random-price Experiment 5 trials only. Include no click and censor unobserved endings. The same frozen input, order and participant folds enter both fits.',
        'Rebuild payment states and enumerate bounded prizes with a separate probability calculation. Refit a rescaled conditional logit. Check paired held-person mean gain to three decimals with 2,000 resamples. For 200 controls, exchange only gross-value trajectories within person and observed length, retaining recipient prices, legal cells and unchanged rival. Void at 21 positive controls.',
        rows,'Matching on duration makes the exchange an implementation check only. Unmatched paths stay in place. The exposed sample cannot establish a mechanism.',reading='Description' if all(flags) else 'Void',
        intervals=ivs,sizes=sizes,headline='LOOK-next independent gain',sample_hash=digest([int(x) for x in tick]))
