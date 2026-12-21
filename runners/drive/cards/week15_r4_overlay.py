"""R4 independent reconstruction from a pinned source.
DESIGN CHECK (2026-12-21)
Lessons read: LESSONS sections 2, 3, 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null, misordered records
can mimic a difference. Under the alternative, fixed masks, support,
sign and three decimals survive an independent implementation.
The failure direction of reusing predictions is false agreement.
Verdict bands per arm, exhaustive: quarantine a discrepancy, stop on
missing inputs, otherwise verify the technical comparison only.
"""

from pathlib import Path
from scipy.spatial import cKDTree
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
import numpy as np
import json,time
from .week15_r4_common import check,gen,interval,sources,compare,FOLDER,ROOT,read
T=np.arange(12,29)
CLOCK={'lead':[-1],'immediate':[1],'short':[2,3],'middle':list(range(4,9)),'recovery':list(range(9,13))}
SHA='6b64993bf3335eaa819bf9ecd896b0a405267ae4691b38795a0e0077653cd221'

def path():
    manifest,=(ROOT/'.agent-state/drive-20261219/week14/reviews').glob('OVERLAY-game-*.json')
    origin,=[Path(k) for k,h in read(manifest)['pins'].items() if h==SHA]
    return origin

def edits(u):
    return u.endswith(('stack-edits','writing-spaced'))

def inputs(u):
    if edits(u):
        from . import week15_r4_writing as writer
        return {**writer.inputs(u),Path(__file__):None}
    return {**sources(u,__file__),ROOT/'tools/week15_follow.py':None,path():SHA,FOLDER/'REPLAY_FEEDBACK.md':None}

def take():
    with np.load(path(),allow_pickle=False) as data:
        p,idx,m=data['person'],data['counter'],data['repeat_eligible']
        order=np.lexsort([idx,p])
        starts,n=np.unique(p[order],return_index=True,return_counts=True)[1:]
        keep=(n>=2)&np.logical_and.reduceat(m[order],starts)
        I=order[np.repeat(keep,n)]
        check(((p[I][1:]!=p[I][:-1])|(np.diff(idx[I])>0)).all(),'Duplicate play')
        x=data['plays'][I]
    n=n[keep]
    check((len(n),len(x),(n>=4).sum())==(15463,59291,4240),'Play support')
    return x,np.cumsum(n)-n,n

def offer(a):
    safe,top,bottom=[a[:,:,j] for j in [2,3,4]]
    better=(top+bottom)/2-safe
    size=top-bottom
    up=(bottom>=0).astype(float)
    down=(top<=0).astype(float)
    return np.stack([safe,size,better,up,down,better*size,better*up,better*down,safe*size],axis=-1)

def events(x,kind,negative):
    hi,lo,y,w=(x[:,:,j] for j in [3,4,6,7])
    bet=y==1
    truth=np.sign((hi+lo)/2-w)
    if negative:truth=gen('w14-sham-v1').choice([-1.,1.],size=y.shape)
    v=np.where(bet&(hi>lo),truth,0)
    cols=T[:,None]-CLOCK[kind]
    check(cols.min()>=0 and cols.max()<30,'Play boundary')
    return v[:,cols].mean(-1).ravel(),bet[:,cols].mean(-1).ravel()

def means(v,p):
    i=np.unique(p,return_inverse=True)[1]
    return np.bincount(i,weights=v)/np.bincount(i)

def forecast(x,y,tr,te,c,limit=800,clip=False,prop=False):
    train=x[tr]
    sd=train.std(0);mu=train.mean(0)
    sd=np.where(sd>1e-8,sd,1) if limit==400 else np.maximum(sd,1e-7)
    model=LogisticRegression(C=c,tol=1e-7,max_iter=limit).fit((train-mu)/sd,y[tr])
    check(model.n_iter_.max()<limit,'Forecast convergence')
    eta=model.decision_function((x[te]-mu)/sd)
    if prop:return expit(eta)
    if clip:eta=eta.clip(-np.log(99.),np.log(99.))
    return np.logaddexp(0,eta)-y[te]*eta

def policies(hist,z,play,train,simple=False):
    f=offer(hist)
    y=hist[:,:,6]
    x=f[train].reshape(-1,9)
    mu=x.mean(0);scale=x.std(0).clip(1.e-5)
    m=LogisticRegression(C=1,tol=1.e-7,max_iter=400).fit((x-mu)/scale,y[train].ravel())
    check(m.n_iter_.max()<400,'Policy convergence')
    b=m.coef_[0]/scale
    level=m.intercept_[0]-mu@b
    ps=expit(f@b+level)
    def shift(sl):
        p=ps[:,sl]
        information=(p*(1-p)).sum(1)
        score=(y[:,sl]-p).sum(1)
        tau=np.mean(((score**2-information)/information**2)[train])
        return score/(information+1/max(.0001,tau)),information
    a,first=shift(slice(0,30))
    r,last=shift(slice(30,None))
    features=[r,y[:,30:].mean(1),f[:,:30,2].mean(1)]
    var=ps[:,:30].var(1)
    if simple:features.extend([var,last])
    else:features.extend([f[:,:30,1].mean(1),first,var])
    v=np.column_stack(features)
    scale=np.maximum(v[train].std(0),.0001 if simple else .00001)
    v=(v-v[train].mean(0))/scale
    pool=np.flatnonzero(~train if simple else train)
    neighbors=pool[cKDTree(v[pool]).query(v,k=2)[1]]
    donor=np.where(neighbors[:,0]!=np.arange(len(v)),neighbors[:,0],neighbors[:,1])
    check((donor!=np.arange(len(v))).all(),'Self donation')
    base=z[:,1:] if simple else z[:,T]
    lin=base@b+level
    recent=expit(lin+r[play,None])
    own=expit(lin+a[play,None])
    other=expit(lin+a[donor[play],None])
    return np.stack([recent,own-recent,other-recent,expit(lin)-recent],axis=0).reshape(4,-1)

def prefix(x,z):
    y=x[:,:,6];m=x[:,:,7]
    flag=4*(z[:,:,3]>0)+2*(z[:,:,4]>0)+(z[:,:,2]>0)
    near=y[:,T[:,None]-np.arange(1,13)]
    power=[np.average(near,axis=2,weights=c**np.arange(12)) for c in (.5,.9)]
    same=(flag[:,T,None]==flag[:,None,:])&(np.arange(30)<T[:,None])
    rate=(1+(same*y[:,None,:]).sum(-1))/(2+same.sum(-1))
    a=np.stack([y.cumsum(1)[:,T-1]/T,*power,rate,m.cumsum(1)[:,T-1],near[:,:,0]==near[:,:,1],
                 near[:,:,0]*(m[:,T-1]<0)],axis=-1)
    return np.dstack([a,near]).reshape(-1,19)

def result(est,key,v,seed):
    est[key]=(v.mean(),interval(v,seed),len(v))

def first(u,hist,x,z,play,offset,fold):
    p=play.repeat(29)
    q=fold[p]
    held=np.empty((4,len(p)))
    for j in range(5):
        ix=q==j
        held[:,ix]=policies(hist,z,play,fold!=j,True)[:,ix]
    r,d,other,common=held
    prior=x[:,:-1,6].ravel();paid=x[:,:-1,7].ravel()
    signal=np.where(prior==1,x[:,:-1,3:5].mean(axis=2).ravel()-paid,0)
    good=(prior==1)&(signal!=0)
    opposed=(d*common<0)&(d*(.5-r)<0)&(d*other<0)
    y=x[:,1:,6].ravel()
    features=np.column_stack([z[:,1:].reshape(-1,9),z[:,:-1].reshape(-1,9),r,d,signal,prior,paid,
              x[:,:-1,7].cumsum(1).ravel(),np.tile(np.arange(29),len(x)),offset.repeat(29),prior*paid,
              signal*r,signal*z[:,1:,2].ravel(),abs(signal),prior*d])
    loss=np.zeros((3,len(p)))
    for j in range(5):
        tr=q!=j
        for i,term in enumerate([None,d,other]):
            design=features if term is None else np.c_[features,term*signal/signal[tr&good].std()]
            loss[i,~tr]=forecast(design,y,tr,~tr,.2,400)
    base,owner,foreign=[means(v,p) for v in loss]
    estimates={}
    for label,v in zip(['Direct loss','Own interaction loss','Matched donor loss','Own gain','Own advantage over donor'],
            [base,owner,foreign,base-owner,foreign-owner]):result(estimates,label,v,label)
    counts={'Returning players evaluated':len(hist),'Plays from fourth onward':len(x),
            'Within-play lag-one evaluations':len(p),'Prior informative gamble':good.sum(),
            'Opposed to population, random and donor':opposed.sum(),'Opposed after informative gamble':(good&opposed).sum()}
    return estimates,counts

def displacement(u,hist,z,play,fold,p,fixed,y,shock,bet):
    out=np.empty((len(y),10))
    for i in range(5):
        tr=fold!=i
        r,a,b,_=policies(hist,z,play,tr)
        s=policies(hist[:,:60],z,play,tr)[0]
        t=policies(np.concatenate([hist[:,:30],hist[:,60:]],axis=1),z,play,tr)[0]
        raw=np.column_stack([(y-r)*a,(y-s)*(r+a-t),(y-t)*(r+a-s),(y-r)*(a-b),(y-(s+t)/2)*(a-b)])
        f=np.column_stack([fixed,r,a,b])
        ix=tr[p]
        f=(f-f[ix].mean(0))/f[ix].std(0).clip(1e-6)
        mu=raw[ix].mean(0)
        gram=f[ix].T@f[ix]
        beta=np.linalg.solve(gram+np.eye(len(gram)),f[ix].T@(raw[ix]-mu))
        out[~ix,:5]=raw[~ix];out[~ix,5:]=raw[~ix]-mu-f[~ix]@beta
    estimates={};counts={'People':len(hist),'Decisions':len(y),'Adverse':(shock>0).sum(),
        'Zero':(shock==0).sum(),'Favourable':(shock<0).sum(),'Zero without a gamble':((shock==0)&(bet==0)).sum()}
    for name,neg in [('Zero',shock==0),('Favourable',shock<0)]:
        pos=shock>0
        group=np.intersect1d(p[pos],p[neg])
        valid=np.isin(p,group)
        ix=pos&valid;iy=neg&valid
        counts[name+' comparison']=len(group)
        counts[name+' adverse decision count']=ix.sum()
        counts[name+' reference decision count']=iy.sum()
        for j,v in enumerate(out.T):
            label=name+(' raw ' if j<5 else ' adjusted ')+['shared','split','swapped','own minus donor','split own minus donor'][j%5]
            result(estimates,label,means(v[ix],p[ix])-means(v[iy],p[iy]),u[3:]+label)
    return estimates,counts

def history(u,d,hist,x,z,play,offset,p,y,signal,bet,fold,averages):
    past=prefix(x,z)
    cur,prev=[z[:,i,:].reshape(-1,9) for i in (T,T-1)]
    last=x[:,T-1,6].ravel()
    money=x[:,T-1,7].ravel()
    fixed=np.column_stack([cur,prev,last,money,past[:,4],offset.repeat(17),np.tile(T,len(play)),signal,abs(signal),
           bet,signal*last,signal*cur[:,2],last*money,past[:,7:12].mean(1)])
    extra=np.column_stack([averages.repeat(17,axis=0),past[:,:4],past[:,5:],signal*cur[:,0],signal*cur[:,1]])
    def rules(training):
        r,a,b,c=policies(hist,z,play,training)
        slim=np.column_stack([fixed,r,a,b,signal*r])
        rich=np.column_stack([slim,extra,signal*c,abs(signal)*(.5-r),signal*past[:,3]])
        oppose=(a*c<0)&(a*b<0)&(a*(.5-r)<0)&(signal!=0)
        return (slim,rich),a,b,oppose
    data=[];opposed=[]
    counts={'Players':len(hist),'Decisions':len(p),'Opposed nonzero shocks':0,'Full history selected':0}
    for j in range(5):
        out=fold==j
        val=fold==(j+1)%5
        tr=~(out|val)
        designs=rules(tr)[0]
        _,pick,c=min((means(forecast(col,y,tr[p],val[p],pen),p[val[p]]).mean(),cidx,pen)
                     for cidx,col in enumerate(designs) for pen in (.003,.3))
        del designs
        designs,a,b,opp=rules(~out)
        counts['Full history selected']+=pick
        test=out[p]
        counts['Opposed nonzero shocks']+=int(opp[test].sum())
        values=[];sparse=[]
        for xtra in (None,a,b):
            mat=designs[pick] if xtra is None else np.c_[designs[pick],signal*xtra]
            error=forecast(mat,y,~test,test,c)
            values.append(means(error,p[test]))
            sparse.append(means(error[opp[test]],p[test&opp]) if (test&opp).any() else [])
            del mat
        del designs
        data.append(np.array(values))
        opposed.append(np.array(sparse))
        (d/'FOLDS.json').write_text(json.dumps(dict(at=time.time(),done=j+1,total=5)))
    estimates={}
    for key,v in [('All',data),('Opposed',opposed)]:
        base,owner,foreign=np.concatenate(v,axis=1)
        counts[key+' contributors']=len(base)
        if len(base)<20:continue
        for label,diff in [(' personal gain',base-owner),(' advantage over donor',foreign-owner)]:
            result(estimates,key+label,diff,u[3:]+label+key)
    return estimates,counts

def retention(u,d,x0,starts,tot,hist,x,z,play,fold,p,y,q,bet):
    eligible=tot>=3
    returns=tot[eligible]>=4
    panel=x0[starts[eligible,None]+np.arange(3)].reshape(returns.size,90,-1)
    offered=offer(panel)
    choice=panel[:,:,6]
    score=panel[:,:,7]
    feats=np.stack([choice,score,*[offered[:,:,j] for j in range(3)],choice*(score<0),choice*offered[:,:,2]],axis=-1)
    feats=feats.reshape(len(panel),3,30,7).mean(2).reshape(len(panel),-1)
    splits=np.zeros(len(panel),int)
    splits[returns]=fold
    splits[~returns]=gen('three-only',0).permutation((~returns).sum())%5
    past=prefix(x,z)
    cur=z[:,T].reshape(-1,9)
    last=x[:,T-1,6].ravel()
    base=np.column_stack([cur,z[:,T-1].reshape(-1,9),np.tile(T,len(x)),q,abs(q),bet,last,x[:,T-1,7].ravel(),
           past,q*last,q*cur[:,0],q*cur[:,1],q*cur[:,2],feats[returns][p]])
    def matrix(training):
        r,a,b,c=policies(hist,z,play,training)
        return np.column_stack([base,r,a,b,q*r,q*c,abs(q)*(.5-r),q*past[:,3]]),q*a,q*b
    predictions=[];scores=[]
    for j in range(5):
        out=fold==j
        inner=fold==(j+1)%5
        learn=~(out|inner)
        predictions.append(forecast(feats,returns,splits!=j,(splits==j)&returns,.1,500,prop=True))
        cols=matrix(learn)[0]
        grid=[10.**i for i in range(-4,4)]
        errs=[forecast(cols,y,learn[p],inner[p],1/e,clip=True).mean() for e in grid]
        pen=grid[np.argmin(errs)]
        wide,a,b=matrix(~out)
        test=out[p]
        scores.append(np.stack([means(forecast(M,y,~test,test,1/pen,clip=True),p[test])
                       for M in [wide,np.c_[wide,a],np.c_[wide,b]]]))
        (d/'FOLDS.json').write_text(json.dumps(dict(at=time.time(),done=j+1,total=5)))
    weight=1/np.maximum(np.concatenate(predictions),.1)
    base,personal,other=np.concatenate(scores,axis=1)
    estimates={}
    for label,diff in [('Personal gain',base-personal),('Advantage over donor',other-personal)]:
        result(estimates,label+' observed',diff,u[3:]+label+' observed')
        key=label+' weighted'
        rng=gen(u[3:]+key,'weights')
        b=[]
        for _ in range(20):
            ix=rng.integers(len(diff),size=(100,len(diff)))
            b.extend(np.average(diff[ix],weights=weight[ix],axis=1))
        estimates[key]=(np.average(diff,weights=weight),np.quantile(b,[.025,.975]),len(diff))
    return estimates,{'Three plays available':len(returns),'Returned':len(play),'Fourth play decisions':len(p),
                      'Adverse windows':(q>0).sum(),'Nonzero signals':(q!=0).sum()}

def fixture(u):
    if edits(u):
        from . import week15_r4_writing as writer
        return writer.fixture(u)
    x=np.zeros((2,30,8));x[:,:,3]=2
    x[0,13,6]=1
    a,b=events(x,'lead',False)
    check(a[0]==1 and a.sum()==b.sum()==1 and (events(x,'immediate',False)[0][2]==1),'Event alignment')
    check(prefix(x,offer(x))[0,:3].sum()==0,'No future action in prefix')
    k=means(np.array([1.,3.,6.]),np.array([0,0,1]))
    check(k.tolist()==[2.,6.],'Player weighting')
    return dict(prefix=True,shock=True,weights=True)

def run(u,d):
    if edits(u):
        from . import week15_r4_writing as writer
        return writer.run(u,d)
    full,starts,n=take()
    members=starts[n>=4]
    hist=full[members[:,None]+np.arange(3)].reshape(len(members),90,-1)
    fold=gen('game',0).permutation(len(members))%5
    fourth='retention' in u
    repeats=np.ones(len(members),int) if fourth else n[n>=4]-3
    play=np.arange(len(members)).repeat(repeats)
    offset=np.arange(len(play))-(np.cumsum(repeats)-repeats)[play]
    late=members[play]+3+offset
    x=full[late]
    z=offer(x)
    if u=='R4-OVERLAY-game':
        est,counts=first(u,hist,x,z,play,offset,fold)
        method='Reconstruct the early and replacement intercepts separately within each split. Compare the shared, personal and matched interaction across all but the opening choice of each later play.'
    else:
        p=play.repeat(17)
        y=x[:,T,6].ravel()
        kind=u.split('-')[-1]
        q,bet=events(x,kind,'placebo' in u)
        check(len(p)==(72080 if fourth else 359227),'Decision panel')
        if fourth:
            est,counts=retention(u,d,full,starts,n,hist,x,z,play,fold,p,y,q,bet)
            method='Choose a penalty on training players, predict fourth-play return from the first three plays, and bootstrap both the observed and inverse-probability weighted contrasts.'
        elif 'displacement' in u:
            fixed=np.column_stack([z[:,T].reshape(-1,9),z[:,T-1].reshape(-1,9),offset.repeat(17),np.tile(T,len(x))])
            est,counts=displacement(u,hist,z,play,fold,p,fixed,y,q,bet)
            method='Estimate recent policies from both plays and from each in turn. Compute five products before and after training-only adjustment. Contrast signs within player at the '+kind+' window.'
        else:
            total=np.vstack([np.zeros(2),full[:,:,6:8].sum(1).cumsum(0)])
            averages=(total[late]-total[members[play]])/((offset+3)*30)[:,None]
            est,counts=history(u,d,hist,x,z,play,offset,p,y,q,bet,fold,averages)
            method='Select short or long history and regularization in nested player folds. Refit the donor pool and compare all and opposed decisions on the '+kind+' window.'
            if 'placebo' in u:method+=' Use independent seeded signs on eligible gambles.'
    return compare(u,'Returning players with at least four plays in the archived game projection.',method+' Recompute 2,000 player resamples.',est,counts,
        'Return is selective and donor fits share players. A lead uses information unavailable at choice time.')
