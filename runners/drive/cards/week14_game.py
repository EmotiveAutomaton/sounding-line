"""First exposed player comparison. Independent play boundaries, clustered test uncertainty."""
import os
import numpy as np
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from pathlib import Path
from .week14 import report,require,rng
from .week14_common import interval,means
from . import week13_heads as h
from . import week13 as predecessor
from runners.stage14.common import atomic
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[key]='1'

def inputs(u):
    return {**h.inputs('GAME-clock'),Path(h.__file__):None,Path(predecessor.__file__):None}

def offers(a):
    safe,hi,lo=a[...,2:5].transpose(2,0,1)
    gain=(lo>=0).astype(float)
    loss=(hi<=0).astype(float)
    edge=(hi+lo)/2-safe
    span=hi-lo
    return np.stack([safe,span,edge,gain,loss,edge*span,edge*gain,edge*loss,safe*span],axis=-1)

def innovation(a):
    # Only a previous chosen gamble supplies a signed surprise.
    return np.where(a[...,6]==1,a[...,7]-(a[...,3]+a[...,4])/2,0.)

def fit(X,y,train,test):
    mu=X[train].mean(0)
    sd=X[train].std(0)
    Z=(X-mu)/np.where(sd>1e-8,sd,1)
    model=LogisticRegression(C=.2,max_iter=400,tol=1e-7).fit(Z[train],y[train])
    require(model.n_iter_[0]<400,'Fit unresolved')
    return model.decision_function(Z[test])

def fixture(u):
    a=np.zeros((3,30,10))
    a[:,:,3]=2
    a[:,4,6:8]=[1,2]
    before=innovation(a)[:,:5].copy()
    a[:,5:,6:]=42
    require(np.array_equal(before,innovation(a)[:,:5]) and before[0,4]==1,'Suffix')
    a[:,4,6]=0
    require(innovation(a)[0,4]==0,'Safe branch')
    return dict(prefix=True,safe=True)

def data():
    x,p,_=h.game_data()
    count=np.bincount(p)
    require(len(p)==59291 and len(count)==15463 and np.all(np.diff(p)>=0),'Panel changed')
    starts=np.cumsum(count)-count
    use=count>=4
    return x,starts[use],count[use],count

def analysis(x,start,count,seed=0):
    n=len(start)
    hist=x[start[:,None]+np.arange(3)]
    a=hist.reshape(n,90,-1)
    pid=np.repeat(np.arange(n),count-3)
    offset=np.arange(len(pid))-np.repeat(np.cumsum(count-3)-(count-3),count-3)
    late=x[start[pid]+3+offset]
    v=offers(a)
    z=offers(late)
    y=a[:,:,6]
    require(np.isin(y,[0,1]).all() and np.isin(late[:,:,6],[0,1]).all(),'Nonbinary choices')
    base=np.empty(z.shape[:2])
    e=np.empty_like(base)
    r=np.empty_like(base)
    donor=np.empty(n,int)
    fold=rng('game',seed).permutation(n)%5
    for k in range(5):
        train=fold!=k
        test=~train
        rows=test[pid]
        source=v[train].reshape(-1,v.shape[-1])
        mu=source.mean(0)
        sd=np.maximum(source.std(0),.00001)
        m=LogisticRegression(C=1,tol=1e-7,max_iter=400).fit((source-mu)/sd,y[train].ravel())
        require(m.n_iter_[0]<400,'Policy fit unresolved')
        b=m.coef_[0]/sd
        alpha=m.intercept_[0]-mu@b
        prob=expit(v@b+alpha)
        base[rows]=z[rows]@b+alpha
        # Random intercept with training-only moment estimate of excess variance.
        shifts=[]
        for sl in (slice(0,30),slice(30,90)):
            pr=prob[:,sl]
            info=np.sum(pr*(1-pr),axis=1)
            score=(y[:,sl]-pr).sum(1)
            var=max(.0001,np.mean(((score**2-info)/info**2)[train]))
            shifts.append(score/(info+1/var))
        e[rows]=expit(base[rows]+shifts[0][pid[rows],None])
        r[rows]=expit(base[rows]+shifts[1][pid[rows],None])
        ids=np.flatnonzero(test)
        from scipy.spatial import cKDTree
        match=np.column_stack([shifts[1],y[:,30:].mean(1),v[:,:30,2].mean(1),prob[:,:30].var(1),info])
        xx=(match[ids]-match[train].mean(0))/np.maximum(.0001,match[train].std(0))
        nb=cKDTree(xx).query(xx,k=2)[1]
        donor[ids]=ids[np.where(nb[:,0]==np.arange(len(ids)),nb[:,1],nb[:,0])]
    require(np.all(donor!=np.arange(n)),'Self donor')
    # Recompute donor early probabilities at the recipient offer from frozen play-one shifts.
    from scipy.special import logit
    first=np.cumsum(count-3)-(count-3)
    shift=logit(e[first,0])-base[first,0]
    donorD=expit(base+shift[donor[pid],None])-r
    delta=e-r
    pre=late[:,:-1]
    y=late[:,1:,6].ravel()
    person=np.repeat(pid,29)
    f=fold[person]
    d=delta[:,1:].ravel()
    recent=r[:,1:].ravel()
    other=donorD[:,1:].ravel()
    shock=-innovation(pre).ravel()
    prior=pre[:,:,6].ravel()
    eligible=(prior==1)&(shock!=0)
    adverse=shock>0
    common=expit(base[:,1:].ravel())-recent
    opposition=(d*common<0)&(d*(.5-recent)<0)&(d*other<0)
    x0=np.column_stack([z[:,1:].reshape(len(y),-1),z[:,:-1].reshape(len(y),-1),recent,d,shock,prior,
        pre[:,:,7].ravel(),np.cumsum(pre[:,:,7],1).ravel(),np.tile(np.arange(29),len(pid)),np.repeat(offset,29),
        prior*pre[:,:,7].ravel(),shock*recent,shock*z[:,1:,2].ravel(),np.abs(shock),prior*d])
    losses=[]
    for term in (None,d,other):
        ll=np.empty(len(y))
        for k in range(5):
            train=f!=k
            test=~train
            scale=shock[train&eligible].std()
            X=x0 if term is None else np.column_stack([x0,term*shock/scale])
            vhat=fit(X,y,train,test)
            ll[test]=np.logaddexp(0,vhat)-y[test]*vhat
        losses.append(means(ll,person))
    effects={'Direct loss':losses[0],'Own interaction loss':losses[1],'Matched donor loss':losses[2],
             'Own gain':losses[0]-losses[1],'Own advantage over donor':losses[2]-losses[1]}
    rows=[['Returning players evaluated',int(n),'players'],['Plays from fourth onward',len(pid),'plays'],
          ['Within-play lag-one evaluations',len(y),'choices'],['Prior informative gamble',int(eligible.sum()),'choices'],
          ['Opposed to population, random and donor',int(opposition.sum()),'choices'],
          ['Opposed after informative gamble',int((eligible&opposition).sum()),'choices'],
          ['Players in opposed gamble subset',int(len(np.unique(person[eligible&opposition]))),'players']]
    for name,mask in [('All',eligible),('Opposed',eligible&opposition)]:
        for label,val in [('own',d),('donor',other)]:
            zz=(y-recent)*val
            if all((mask&(adverse==i)).sum() for i in (0,1)):
                rows.append([name+' '+label+' adverse minus favorable raw product',float(zz[mask&adverse].mean()-zz[mask&~adverse].mean()),'probability squared'])
    return rows,effects

def run(u,d):
    x,start,count,allcounts=data()
    atomic(d/'panel.json',dict(players=len(count),plays=int(sum(count-3))))
    rows,effects=analysis(x,start,count)
    rows+=[['Players before four-play filter',len(allcounts),'players'],['Excluded two or three plays',int(sum(allcounts<4)),'players']]
    iv={}
    for k,v in effects.items():
        rows.append([k,float(v.mean()),'nats per choice'])
        iv[k]=interval(v,k)
    return report('After a setback, does the next gamble track this player’s earlier choices?', 'Rutledge returning-player projection. All plays from the fourth, excluding each opening choice. Each player weighs equally in losses.',
        'Five held-player folds. Training-only logistic offer surface with moment-shrunk player intercepts for the first and next two plays. Add displacement times prior adverse surprise to a direct logistic history model. Match a different player on earlier exposure and policy. Show raw products separately. Intervals resample fitted player means 2,000 times.',
        rows,'Previously inspected players. This is an initial predictive comparison. Return selection, serial dependence, stationary refits, alternate shock clocks and richer dynamic rivals remain open. No causal claim or evidence for inhibition.',intervals=iv,sizes={k:len(count) for k in effects},headline='Own gain')
