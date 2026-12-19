"""Visible-state search forecasts. Net values enumerate the rounded and clipped law.

DESIGN CHECK (2026-12-18)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null of no incremental value, assigning the
exact column to a different trial at fixed price and position should not
improve log score. More than 20 of 200 gains above .005 with a positive
lower bound indicate a spurious advantage. Under the alternative a predictive plant should clear
that comparison on aligned trials. Conditioning on purchase can reverse
the direction, so score silence and verify the constructed inversion.
Verdict bands per arm, exhaustive: invalid logs or failed controls void
the affected score. Missing support leaves no estimate. All remaining
scores are exposed descriptions regardless of sign or interval. A failed
audit, missing exchange or untested plant cannot support a human claim.
"""
import numpy as np
from scipy.special import logsumexp,ndtr,expit
from scipy.optimize import minimize
from pathlib import Path
from . import week13_heads as h,week13_stats as st
from .week13 import require,rng,report,digest,seed
from runners.stage14.common import atomic,read

def inputs(u):
    return {**h.inputs('LOOK-bind'),Path(h.__file__):None,Path(st.__file__):None}

def gaussian(w,g,c):
    sig=1.75*w
    z=np.abs(g)/sig
    return sig*np.exp(-z*z/2)/np.sqrt(2*np.pi)-np.abs(g)*ndtr(-z)-c

def values(w,lead,c):
    gap=np.repeat(lead[None,:],5,axis=0).ravel()
    return h.worth(w,gap,c),gaussian(w,gap,c)

def states(t,scale='paid'):
    prices=t['price']
    rem=prices.copy()
    seq=t[scale]
    w=t['weights']
    scores=np.zeros(5)
    last=-1
    for k,i in enumerate([*seq,-1]):
        valid=rem>0
        if i<0 and (not np.isfinite(t['ms']) or t['ms']<=0):break
        alt=np.repeat(scores[None,:],5,axis=0)
        np.fill_diagonal(alt,-np.inf)
        lead=scores-alt.max(1)
        yield k,i,rem.copy(),scores.copy(),lead,last
        if i<0:break
        require(valid[i],'Already paid action')
        if scale=='seen':rem[i]=0
        else:rem[i]-=1
        if not rem[i]:
            scores[i%5]+=w[i]*(t['prizes'][i]-5)
        last=i

def fixture(u):
    base=dict(price=np.array([3]+[1]*24),weights=np.repeat([4,3,2,1,1],5),
              paid=[0,0,0,3],seen=[0,3],prizes=np.full(25,9),ms=1300)
    a=list(states(base))
    b=list(states(dict(base,prizes=np.full(25,1))))
    require(all(np.array_equal(a[k][3],b[k][3]) for k in range(3)) and a[3][3][0]!=b[3][3][0],'Future prize leak')
    require(len(a)==5 and len(list(states(dict(base,ms=0))))==4,'Censoring')
    require(np.isclose(h.worth(2,0,1),sum(max(2*(k-5),0)*p for k,p in enumerate(h.task_mass()))-1),'Enumeration')
    return dict(**st.validate(),early_reveal=False,clock=True,unconditional=h.logcheck())

def fit(x,y,legal,train,valid,extra=False):
    """Conditional logit. Stop is the zero reference. Only the last column is focal."""
    k=x.shape[-1]
    a=x[train]
    b=y[train]
    mask=legal[train]
    row=np.arange(len(a))
    def objective(beta):
        v=a@beta
        v[~mask]=-np.inf
        z=logsumexp(v,axis=1)
        error=np.exp(v-z[:,None])
        error[row,b]-=1
        return (z-v[row,b]).sum()+.25*beta@beta,np.einsum('ij,ijk->k',error,a)+.5*beta
    res=minimize(objective,np.zeros(k),jac=True,method='L-BFGS-B',options={'maxiter':160,'ftol':1e-10})
    if not res.success:
        # Continue the same penalized likelihood. Changing the stopping budget
        # does not change the observations, predictors, splits or objective.
        res=minimize(objective,res.x,jac=True,method='L-BFGS-B',
                     options={'maxiter':1500,'maxls':70,'maxcor':32,'ftol':1e-10})
    require(res.success and np.isfinite(res.fun),'Conditional logit failed to converge '+str(res.message))
    return x[valid]@res.x,res.x

def loss(v,y,legal):
    x=np.where(legal,v,-np.inf)
    return logsumexp(x,axis=1)-x[np.arange(len(y)),y]

def build(data,scale,initial):
    rows=[]
    records=[]
    pids=[]
    tasks=[]
    chosen=[]
    eligible=[]
    index=np.arange(25)
    r=index//5
    col=index%5
    for j,t in enumerate(data):
        w=t['weights'];c=t['price']
        for k,i,rem,scores,lead,last in states(t,scale):
            if initial and k:break
            value,gauss=values(w,lead,rem)
            legal=rem>0
            best=np.max(np.where(legal,-100*rem+w,-1e6))
            first=(-100*rem+w==best).astype(float)
            dist=np.zeros(25) if last<0 else np.hypot(r-last//5,col-last%5)
            margin=np.sort(scores)[-1]-np.sort(scores)[-2]
            # Cost, attempt number and recently resolved states are all pre-action.
            common=[np.ones(25),rem,w,r,col,first,(c-rem),dist,r==last//5,
                    index==last,np.full(25,np.log1p(k)),np.full(25,np.log1p(margin)),
                    np.full(25,t['order']/30),np.full(25,t['history']),np.full(25,t['recent'])]
            arr=np.column_stack(common+[gauss,value]).astype(float)
            rows.append(np.vstack([arr,np.zeros(arr.shape[1])]))
            eligible.append(np.r_[legal,True]);chosen.append(i if i>=0 else 25)
            pids.append(t['pid']);tasks.append(t['task'])
            records.append([j,k,last,int(np.any((c>rem)&legal)),t['order']])
    return tuple(map(np.asarray,(rows,chosen,eligible,pids,tasks,records)))

def setup():
    data=sorted(h.trials(),key=lambda z:(z['pid'],z['index']))
    past={}
    for t in data:
        seq=past.setdefault(t['pid'],[])
        t.update(order=len(seq),history=(sum(seq)+1)/(len(seq)+2),recent=seq[-1] if seq else .5)
        seq.append(bool(t['click']))
    return data

def baseline(x,y,legal,p,task,key,cols):
    fold=st.folds(p,'LOOK')
    pred=np.empty_like(legal,float)
    betas=np.empty(len(y))
    for f in range(5):
        test=fold==f
        v,b=fit(x[:,:,cols],y,legal,~test,test)
        pred[test]=v
        betas[test]=b[-1]
    return pred,betas

def hurdle(x,y,legal,p):
    from sklearn.linear_model import LogisticRegression
    f=st.folds(p,'LOOK')
    q=np.zeros(len(y))
    use=[1,2,3,4,5,12,13,14]
    features=np.column_stack([x[:,:25,use].mean(1),x[:,:25,5].sum(1),x[:,:25,2].max(1)])
    v=np.zeros((len(x),25))
    for j in range(5):
        test=f==j
        q[test]=LogisticRegression(max_iter=300).fit(features[~test],y[~test]<25).predict_proba(features[test])[:,1]
        v[test],_=fit(x[:,:25,use],y,legal[:,:25],(~test)&(y!=25),test)
    return np.c_[v-logsumexp(v,axis=1)[:,None]+np.log(q)[:,None],np.log1p(-q)]

def exchange(x,y,legal,people,v,beta,rival,key):
    # Preserve the destination trial, original price and all baseline columns.
    # Exchange the incremental value among layouts at the same price and screen coordinate.
    signal=x[:,:25,-1]
    cost=x[:,:25,1]
    base=v.copy()
    base[:,:25]-=beta[:,None]*signal
    g=rng('LOOK',key,'exchange')
    groups=[(j,np.flatnonzero(cost[:,j]==c)) for j in range(25) for c in (1,3)]
    out=[]
    for _ in range(200):
        z=base.copy()
        for j,ix in groups:z[ix,j]+=beta[ix]*signal[g.permutation(ix),j]
        out.append(st.means(rival-loss(z,y,legal),people))
    return out

def two_step(w,c,scores):
    # At most two completed reveals. Expect over the first latent value, then
    # choose the best available second look or stop. Work in column-major option values.
    best=np.max(scores)
    pm=h.task_mass()
    x=np.arange(11)-5
    cols=np.arange(25)%5
    future=scores[None,None,:]+np.eye(5)[cols,None,:]*w[:,None,None]*x[None,:,None]
    against=future[:,:,None,:]-np.eye(5)[None,None,:,:]*1e9
    diff=future-against.max(axis=3)
    d=diff[:,:,cols]
    inner=np.maximum(0,d[:,:,:,None]+w[None,None,:,None]*x)@pm-np.maximum(0,d)-c
    inner[:, :, :]=np.where(c[None,None,:]>0,inner,-np.inf)
    inner[np.arange(25),:,np.arange(25)]=-np.inf
    return (future.max(axis=2)+np.maximum(0,inner.max(axis=2)))@pm-best-c

def diagnostics(data):
    rows=[]
    for arm in h.COUNTS:
        nn=post=0
        disagreement=0
        observed=[]
        means=[]
        horizon=[]
        for t in data:
            if t['layout']!=arm:continue
            for k,i,c,scores,lead,last in states(t):
                v,g=values(t['weights'],lead,c)
                v[c==0]=-np.inf
                g[c==0]=-np.inf
                nn+=1
                if k:post+=1
                ev=np.isclose(np.r_[v,0.],max(0,v.max()))
                ga=np.isclose(np.r_[g,0.],max(0,g.max()))
                obs=i if i>=0 else 25
                if not (ev&ga).any():
                    disagreement+=1
                    observed.append([ev[obs]/ev.sum(),ga[obs]/ga.sum()])
                means.append([max(0,v.max()),max(0,g.max()),ev[obs]/ev.sum()])
                if not k and len(horizon)<250:
                    h2=two_step(t['weights'],c,scores)
                    horizon.append([max(0,h2.max()),max(0,v.max()),float(h2.argmax()!=v.argmax())])
        rows.extend([[arm+' states',nn,'decision opportunities'],[arm+' later states',post,'opportunities'],
                     [arm+' disjoint optima',disagreement,'states']])
        for name,z in zip(['exact net','Gaussian net','exact observed agreement'],np.mean(means,axis=0)):
            rows.append([arm+' '+name,float(z),'tie credit' if 'agreement' in name else 'expected points'])
        for name,z in zip(['two-look net','matched one-look net','different best cell'],np.mean(horizon,axis=0)):
            rows.append([arm+' '+name,float(z),'first 250 initial states'])
        if observed:
            for name,z in zip(['exact','Gaussian'],np.mean(observed,axis=0)):
                rows.append([arm+' disagreement / '+name,float(z),str(disagreement)+' disjoint states'])
    return report('When do the exact prize calculation and the Gaussian approximation disagree?',
                  'Experiment 5. Each paid prefix and final decision, stratified by price assignment.',
                  'Enumerate integers zero to ten, charge remaining price, compare with stopping and the continuous approximation. A two-reveal rollout allows a second best look or immediate termination on a fixed prefix of 250 trials per arm.',
                  rows,'Modelled points exclude motor time. Targeted price can itself signal value. Agreement on disagreement trials is conditional.')

def run(u,d):
    data=setup()
    if u=='LOOK-worth':return diagnostics(data)
    rows=[];ivs={};sizes={}
    initial=u=='LOOK-start'
    stop=u=='LOOK-stop'
    controls=[]
    for layout,scale in [(k,s) for k in h.COUNTS for s in ('paid','seen')]:
        key=layout+' '+scale
        shard=d/(key.replace(' ','-')+'.json')
        subset=[t for t in data if t['layout']==layout]
        x,y,legal,p,task,meta=build(subset,scale,initial)
        _,person=np.unique(p,return_inverse=True)
        simple=[0,1,2,3,4,5,12]
        direct=list(range(15))
        scores={}
        for label,cols in [('price first',simple),('history',direct),('Gaussian',direct+[15]),('exact',direct+[16])]:
            v,beta=baseline(x,y,legal,p,task,key,cols)
            scores[label]=v
        if initial:scores['hurdle']=hurdle(x,y,legal,p)
        def outcome(z):
            if stop:
                pstop=np.exp(-logsumexp(np.where(legal,z,-np.inf),axis=1))
                return -np.log(np.clip(np.where(y==25,pstop,1-pstop),1e-15,1))
            return loss(z,y,legal)
        losses={k:outcome(v) for k,v in scores.items()}
        trial=meta[:,0]
        for label,vec in losses.items():
            rows.append([key+' '+label,float(st.means(vec,person).mean()),'nats per decision'])
            if not initial:
                sums=np.bincount(trial,weights=vec,minlength=len(subset))
                rows.append([key+' sequence '+label,float(st.means(sums,[a['pid'] for a in subset]).mean()),'nats per trial'])
        contrast=key+' gain over history'
        delta=losses['history']-losses['exact']
        st.estimate(delta,person,task,contrast,rows,ivs,sizes)
        if initial:
            st.estimate(losses['hurdle']-losses['exact'],person,task,key+' gain over hurdle',rows,ivs,sizes)
        pstop=np.exp(-logsumexp(np.where(legal,scores['exact'],-np.inf),axis=1))
        rows.extend([[key+' opportunities',len(y),'decisions'],
                     [key+' observed stop',float(np.mean(y==25)),'fraction'],
                     [key+' predicted stop',float(pstop.mean()),'fraction'],
                     [key+' person calibration gap',float(np.abs(st.means(pstop-(y==25),person)).mean()),'mean absolute difference']])
        if not initial:
            mask=meta[:,1]>0
            part=(meta[:,3]>0)&mask
            rows.append([key+' post-entry gain',float(st.means(delta[mask],person[mask]).mean()),'nats per decision'])
            if part.any():
                rows.extend([[key+' partially paid',int(part.sum()),'opportunities'],
                             [key+' continue same',int((part&(y==meta[:,2])).sum()),'decisions'],
                             [key+' switch',int((part&(y!=25)&(y!=meta[:,2])).sum()),'decisions']])
        if layout=='random' and scale=='paid':
            if initial:
                panels=exchange(x,y,legal,person,scores['exact'],beta,losses['history'],key)
                controls.append(st.guard(panels,key,rows,ivs))
            # Whole tasks are an independent holdout axis, with no training participant overlap.
            f=st.folds(p,'LOOK')
            groups=st.folds(task,'LOOK-task')
            z=np.zeros(len(y));n=0
            for j in range(5):
                test=(f==j)&(groups==j)
                if not test.any():continue
                train=(f!=j)&(groups!=j)
                v0,_=fit(x[:,:,direct],y,legal,train,test)
                v1,_=fit(x[:,:,direct+[16]],y,legal,train,test)
                z[test]=loss(v0,y[test],legal[test])-loss(v1,y[test],legal[test])
                n+=int(test.sum())
            if n and not stop:
                rows.extend([['unseen together gain',float(st.means(z[f==groups],person[f==groups]).mean()),'nats per decision'],
                             ['unseen together support',n,'decisions']])
        atomic(shard,dict(checksum=digest(rows),cells=len(rows),complete=True))
    return report({'LOOK-start':'Does adding exact decision value improve the forecast including no purchase?',
                   'LOOK-next':'Does exact decision value improve prediction of the next paid action?',
                   'LOOK-stop':'Does exact decision value improve the hazard of terminating search?'}[u],
                  'Experiment 5. Five disjoint participant folds, 250 people and 7,500 trials. Random prices lead, directed prices remain separate.',
                  'Compare price and direct history conditional logits with Gaussian and exact value extensions. Stop is the reference. Mask revealed cells, carry partial payments, and fit all coefficients outside the held people. Repeat at completed reveals. Bootstrap held-person means 2,000 times and check tasks separately. '+(
                  'The hurdle model fits entry separately. Shuffle only focal value across trials at fixed price and coordinate, leaving the fitted rival unchanged.' if initial else
                  'Sequence losses sum decisions within trial. Elapsed time does not time individual moves.'),
                  rows,'Exposed data. Value is computed from the same visible inputs, so a gain identifies a representation advantage only. The first-action shuffle is an implementation check. No fresh human verdict or claim about unobserved thought.',
                  reading='Void' if controls and max(controls)>=21 else 'Description',intervals=ivs,sizes=sizes,
                  headline='random paid gain over history',direction='higher',rival='direct history including price, weight and position')
