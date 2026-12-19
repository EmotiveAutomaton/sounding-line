"""Held-player panel with final-play adaptation and pre-outcome clocks.

DESIGN CHECK (2026-12-18)
Lessons read: LESSONS sections 2 to 5, CONTROLS section 1.
Gates, null/alternative/direction: under the null, intact earlier rating
trajectories exchanged among matched people should not add predictive
information. Under the alternative, own earlier ratings can improve the
next choice. Current ratings, outcomes and reaction times leak that choice
upward. The failure direction is a false positive gain from future knowledge.
Corrupt each to test the cutoff. Use a separate conditional timing
density under each possible decision and never feed time into choice.
Verdict bands per arm, exhaustive: malformed chronology voids the input.
More than 20 of 200 false calls voids the affected increment. Unsupported
cells stay open. Remaining results of either sign are exposed descriptions.
"""
import numpy as np
from pathlib import Path
from scipy.special import expit
from scipy.stats import t as student
from sklearn.linear_model import LogisticRegression
from . import week13_heads as h,week13_stats as st
from .week13 import rng, require, report, digest
from runners.stage14.common import atomic

def inputs(u):
    return {**h.inputs('GAME-clock'),Path(h.__file__):None,Path(st.__file__):None}

def before(z):
    return np.column_stack([np.zeros(len(z)),z[:,:-1]])

def arrays(x,p):
    n=int(p[-1])+1
    last=np.flatnonzero(np.r_[p[:-1]!=p[1:],True])
    prior=np.ones(len(p),bool);prior[last]=False
    play=x[last]
    count=np.bincount(p)
    require(len(last)==n and (count>=2).all(),'Incomplete play assignment')
    def earlier(q):
        return (np.bincount(p[prior],weights=q[prior].sum(1),minlength=n)+.5)/(30*(count-1)+1.)
    pref=h.prefix(play)
    safe,high,low,bal,prev,rating,age,posted=pref.transpose(2,0,1)
    ev=(high+low)/2-safe
    y=play[:,:,6]
    val=play[:,:,7]
    raw=play[:,:,9]
    old_risk=earlier(x[:,:,6])
    adv=x[:,:,3]/2+x[:,:,4]/2-x[:,:,2]
    sensitivity=earlier((x[:,:,6]-.5)*np.sign(adv))*2
    rating0=(raw[:,0]-50)/50
    past=before(np.cumsum(y,1))
    r=np.arange(30)[None,:]
    rec=np.zeros_like(y)
    for i in range(1,30):rec[:,i]=.72*rec[:,i-1]+val[:,i-1]
    smoothed=(old_risk[:,None]*12+past)/(12+r)
    sens=(sensitivity[:,None]*12+before(np.cumsum((y-.5)*np.sign(ev)*2,1)))/(12+r)
    def col(v):return np.broadcast_to(v,ev.shape)
    offer=[ev/10,safe/10,low/10,high/10,abs(ev)/10,low>=0,high<=0]
    base=offer+[bal/100,np.maximum(bal,0)/100,prev,col(r/30),col((r/30)**2),rec/30,
                col(np.log(count)[:,None]),age/5,posted,age==1,smoothed,sens*ev/10,
                col(old_risk[:,None]),smoothed*ev/10,prev*ev/10]
    q=(rating-50)/50
    focal=[q,posted*q,q*ev/10,posted*q*ev/10]
    return (np.stack(base,2),np.stack(focal,2),y,play[:,:,8],count,play)

def fixture(u):
    z=np.zeros((4,30,11))
    z[:,:,0]=np.arange(1,31)
    z[:,:,9]=50
    z[:,1::2,9]=np.nan
    a=arrays(z,np.array([0,0,1,1]))
    z[1,14,6:10]=[1,30,100,90]
    b=arrays(z,np.array([0,0,1,1]))
    require(all(np.array_equal(a[j][:,:15],b[j][:,:15]) for j in range(2)),'Same trial leak')
    require(not np.array_equal(a[0][:,15:],b[0][:,15:]),'Past ignored')
    return dict(**st.validate(),prior=True,mutation=True)

def predictions(x,y,fold):
    out=np.zeros(len(y));coef=np.zeros_like(x)
    for f in range(5):
        keep=fold!=f
        center=x[keep].mean(axis=0);scale=x[keep].std(axis=0)
        scale[scale<1.e-8]=1.
        model=LogisticRegression(max_iter=300,solver='newton-cholesky',tol=1e-6)
        model.fit((x[keep]-center)/scale,y[keep])
        require(model.n_iter_[0]<300,'Logit convergence')
        out[~keep]=model.decision_function((x[~keep]-center)/scale)
        coef[~keep]=model.coef_[0]/scale
    return out,coef

def bern(z,y):return np.logaddexp(0,z)-y*z

def timing(X,y,rt,fold):
    # Fit conditional densities separately for each possible action, then
    # select its likelihood inside the joint proper score.
    cand=np.zeros((len(y),2,3))
    calib=np.zeros((len(y),2,3))
    for f in range(5):
        pred=fold==f
        for value in range(2):
            fit=(~pred)&(y==value)
            a=np.column_stack([np.ones(len(y)),X])
            Q=a[fit]
            b=np.log(rt[fit])
            beta=np.linalg.solve(Q.T@Q+np.eye(Q.shape[1])*.05,Q.T@b)
            mu=a[pred]@beta
            e=b-Q@beta
            sd=np.sqrt(np.mean(e**2))
            z=(np.log(rt[pred])-mu)/sd
            cand[pred,value,0]=.5*z**2+np.log(sd*np.sqrt(2*np.pi))
            scale=np.quantile(abs(e),.5)/.741
            cand[pred,value,1]=-student.logpdf((np.log(rt[pred])-mu)/scale,5)+np.log(scale)
            shift=min(.0001,rt[fit].min()/2)
            # Shifted inverse Gaussian on time with a log-time Jacobian.
            b=np.log(rt[fit]-shift)
            beta=np.linalg.solve(Q.T@Q+np.eye(Q.shape[1])*.05,Q.T@b)
            resid=b-Q@beta
            m=np.exp(a[pred]@beta+.5*resid.var())
            lam=1./max(np.mean(1./(rt[fit]-shift)-np.exp(-Q@beta-.5*resid.var())),1.e-5)
            t=rt[pred]-shift
            if (t<=0).any():raise ValueError('Unsupported nondecision offset')
            cand[pred,value,2]=.5*np.log(2*np.pi*t**3/lam)+lam*(t-m)**2/(2*m*m*t)-np.log(rt[pred])
            calib[pred,value]=z[:,None]<np.array([-1.28155,0,1.28155])
    i=np.arange(len(y));return cand[i,y.astype(int)],calib[i,y.astype(int)]

def event(play,count):
    # Event size is fixed before reading the next act. A surprise is the
    # signed difference from the gamble's stated mean, including a zero mask for safe acts.
    y=play[:,:,6]
    size=(play[:,:,7]-(play[:,:,3]+play[:,:,4])/2)*y
    ev=(play[:,:,3]+play[:,:,4])/2-play[:,:,2]
    rows=[];ivs={};sizes={}
    for group,mask in [('all',count>=2),('four or more',count>=4)]:
        for lag in (1,2,4,8):
            for kind in ('lag','lead','placebo'):
                ix=np.arange(lag,30) if kind!='lead' else np.arange(30-lag)
                other=ix-lag if kind!='lead' else ix+lag
                other_y=y[:,other]
                z=size[:,other]
                if kind=='placebo':
                    order=rng('pseudo',lag,group).permutation(len(y))
                    z=z[order]
                    other_y=other_y[order]
                keep=mask[:,None]&(other_y==1)&(z!=0)
                # Exact current offer and trial number strata, both signs required.
                key=np.stack([play[:,ix,k] for k in (2,3,4)]+[np.broadcast_to(ix,z.shape)],2)
                _,g=np.unique(key[keep],axis=0,return_inverse=True)
                v=y[:,ix][keep]
                flag=(z[keep]>0).astype(float)
                person=np.broadcast_to(np.arange(len(y))[:,None],z.shape)[keep]
                den=np.bincount(g)
                centered=flag-(np.bincount(g,weights=flag)/den)[g]
                resid=v-(np.bincount(g,weights=v)/den)[g]
                denom=np.bincount(person,weights=centered**2,minlength=len(y))
                num=np.bincount(person,weights=resid*centered,minlength=len(y))
                require(denom.sum()>0,'No matched offers')
                effect=num.sum()/denom.sum()
                key=f'{group} {kind} {lag}'
                boot=rng('event',key)
                est=[]
                ids=np.flatnonzero(denom)
                for _ in range(40):
                    b=boot.choice(ids,size=(50,len(ids)))
                    est.extend(num[b].sum(1)/denom[b].sum(1))
                ivs[key]=np.quantile(est,[.025,.975]).tolist()
                sizes[key]=len(ids)
                rows.append([key,float(effect),'gamble probability difference'])
    return report('Does surprising prior feedback predict a later gamble?',
        'Returning panel, final play only. Separate four-play subset. Safe trials do not define feedback events.',
        'Signed residual from the offered gamble mean at lags 1, 2, 4 and 8. Within exact next-offer and trial strata compare wins with losses. Repeat in the reverse direction and reassign whole event paths as a placebo. Resample players 2,000 times.',
        rows,'Selection into gambling can create lead effects. This is a signed association, without causal or psychological attribution.',
        sizes=sizes,intervals=ivs)

def run(u,d):
    x,p,a=h.game_data()
    base,focal,y,rt,count,play=arrays(x,p)
    if u=='GAME-event':return event(play,count)
    n=len(y)
    people=np.repeat(np.arange(n),30)
    task=np.unique(play[:,:,2:5].reshape(-1,3),axis=0,return_inverse=True)[1].reshape(-1)
    fold=st.folds(people,'GAME')
    flat=lambda z:z.reshape(n*30,-1)
    y=y.ravel()
    rt=rt.ravel()
    B=flat(base);F=flat(focal)
    require(np.isfinite(B).all() and np.isfinite(F).all(),'Nonfinite features')
    direct,_=predictions(B,y,fold)
    full,weights=predictions(np.c_[B,F],y,fold)
    ref=bern(direct,y);proposed=bern(full,y)
    delta=ref-proposed
    rows=[];ivs={};sizes={}
    st.estimate(delta,people,task,'choice gain',rows,ivs,sizes)
    rows.extend([['direct choice loss',float(ref.mean()),'nats'],['own rating loss',float(proposed.mean()),'nats']])
    extra={}
    if u=='GAME-fit':
        g=rng(u,'donors')
        groups=[np.flatnonzero(count==v) for v in np.unique(count)]
        def shuffled():
            donor=np.arange(n)
            for ids in groups:
                if len(ids)>1:
                    order=g.permutation(ids)
                    donor[order]=np.roll(order,1)
            return donor
        readout=F*weights[:,-4:]
        z0=full-readout.sum(1)
        ctrl=[]
        for b in range(200):
            donor=shuffled()
            alt=z0+(flat(focal[donor])*weights[:,-4:]).sum(1)
            ctrl.append((ref-bern(alt,y)).reshape(n,30).mean(1))
            if (b+1)%20==0:atomic(d/'SHUFFLE.json',dict(completed=b+1))
        passes=st.guard(ctrl,'prior rating',rows,ivs)
        extra.update(reading='Void' if passes>=21 else 'Description')
        rows.append(['matched donor loss',float(ref.mean()-np.mean(ctrl)),'nats'])
        for name,arr in [('offer',B[:,:7]),('balance and inertia',B[:,:12]),('post only',np.c_[B,F[:,[1,3]]]),
                         ('last rating only',np.c_[B,F[:,0]]),('scalar confidence',np.c_[B,abs(B[:,17]-.5)]),
                         ('fixed projection',np.c_[B,np.tanh(B@rng('projection').normal(size=(B.shape[1],4)))])]:
            z,_=predictions(arr,y,fold)
            rows.append([name+' loss',float(bern(z,y).mean()),'nats'])
        for label,ix in [('gain',B[:,5]>0),('loss',B[:,6]>0),('mixed',(B[:,5]+B[:,6])==0)]:
            rows.extend([[label+' support',int(ix.sum()),'decisions'],[label+' gain',float(st.means(delta[ix],people[ix]).mean()),'nats']])
        # Additional disjoint offer split. Only the diagonal intersections are scored.
        tf=st.folds(task,'GAME-task')
        gains=[]
        for j in range(5):
            tr=(fold!=j)&(tf!=j)
            te=(fold==j)&(tf==j)
            if not te.any():continue
            pred=[]
            for panel in (B,np.c_[B,F]):
                model=LogisticRegression(max_iter=400,solver='newton-cholesky').fit(panel[tr],y[tr])
                pred.append(bern(model.decision_function(panel[te]),y[te]))
            gains.extend((pred[0]-pred[1]).tolist())
        if gains:rows.append(['unseen player and offer',float(np.mean(gains)),'nats per decision'])
        q='Does a previous rating improve the next choice forecast?'
        method='Compare direct history with the same model plus the earlier rating and its offer interactions. Exchange only complete rating paths within play-count strata 200 times, preserving trial order and offers. Singleton strata stay fixed.'
        head='choice gain'
    else:
        keep=np.isfinite(rt)&(rt>0)
        rows.append(['nonpositive or missing excluded',int((~keep).sum()),'trials'])
        loss,cal=timing(B[keep],y[keep],rt[keep],fold[keep])
        alt,cal1=timing(np.c_[B,F][keep],y[keep],rt[keep],fold[keep])
        for i,name in enumerate(['lognormal','Student','shifted inverse Gaussian']):
            rows.append([name+' direct',float(loss[:,i].mean()),'log-time loss'])
            rows.append([name+' rating',float(alt[:,i].mean()),'log-time loss'])
            change=loss[:,i]-alt[:,i]
            st.estimate(change,people[keep],task[keep],name+' timing gain',rows,ivs,sizes)
            st.estimate(change+delta[keep],people[keep],task[keep],name+' joint gain',rows,ivs,sizes)
            rows.append(['lognormal coverage '+str([10,50,90][i]),float(cal1[:,i].mean()),'observed fraction'])
        head='lognormal joint gain'
        q='Is a forecast gain carried by choice or by timing conditional on choice?'
        method='Fit conditional log-time densities under both choices in each training fold. Use the actual choice only to evaluate its joint likelihood. Compare lognormal, heavy-tailed and shifted inverse Gaussian timing. Retain all positive times.'
    return report(q,f'Rutledge game. {n:,} players, 30 final decisions each. No separate first-play panel.',
                  'Five disjoint player folds. Re-estimate shrunk choice and reward sensitivity from earlier plays and current visible history only. Include offer, balance, practice, time since rating and prior outcomes. '+method+' Bootstrap player means 2,000 times and check exact offer groups.',
                  rows,'Exposed sample. A timing association cannot identify attention or a latent process. The full simulation gate is required before any new reading.',intervals=ivs,sizes=sizes,
                  headline=head,rival='direct history without earlier rating',sample_hash=digest(count.tolist()),**extra)
