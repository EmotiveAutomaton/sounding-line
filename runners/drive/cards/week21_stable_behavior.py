"""W21 two-step behavioral transfer check, no human scoring.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null a noisy nuisance can inflate discovery. Under the alternative
a timing mismatch can erase recovery. The failure direction is false support
from future information or dropped planning terms. Assess both rival arms.
Verdict bands per arm, exhaustive:
Hold if either null exceeds ten, sum exceeds eighteen, recovery falls
across the doses or middle recovery falls below 185. No automatic admission.
"""
import numpy as np
from scipy.special import expit
from . import week21_twostep_run as base,week21_wash as wash,week21_bank as bank
from .week21_run import need,LOCAL,DESIGN,sha
FILES=base.FILES+['week21_twostep_run.py','week21_twostep_keys.py',
    '../../../docs/design/stage-15/week21/TWOSTEP_BEHAVIOR.md']
HUMAN=False
PEAK=2
FILES=FILES+['../../../docs/design/stage-15/week21/TWOSTEP_BASIS.md', 'week21_twostep_behavior.py']
def canonical(temp,drift,full):
    # The column for shock times planning is an exact redundant product.
    need(temp.shape[1]==16 and drift.shape[1]==15 and full.shape[1]==18,'Column order')
    for x in (temp,full):
        need(np.array_equal(x[:,14],x[:,4]+x[:,10]-x[:,6]),'Interaction identity')
    return np.delete(temp,14,axis=1),drift,np.delete(full,14,axis=1)

def stable(x,y,te):
    need(len(wash.cl.identified(x))==x.shape[1],'Unexpected rank loss')
    return wash.ridge(x,y,te)

def review(args):
    need(args==['twostep'],'Cohort')
    bank.accept('nv-twostep-repair1')
    proof=bank.receipt('twostep-keys')
    need(proof['minimum_atom']==189 and proof['mask_agreement'] and not proof['human_fold'],'Key receipt')
    return dict(start=0,stop=200,prior=sha(LOCAL/'nv-twostep-repair1/BLOCK_DONE.json'),
                keys=sha(LOCAL/'twostep-keys/BLOCK_DONE.json'))
def design(runs):
    block,j,age,prior,ix,valid=base.frame(runs)
    n=len(block);v=2.*j/(np.bincount(block)[block]-1.)-1.
    w=np.exp(-.24*np.arange(6));w/=np.linalg.norm(w)
    long=w[1:]*np.arange(2,7);long/=np.linalg.norm(long)
    return block,j,age,prior,ix,valid,v,w,long
def parameters(logtime,indices,train):
    short=logtime[indices[:,0]]
    slow=logtime[indices[:,1:]].mean(axis=1)
    def norm(x):
        return (x-x[train].mean())/x[train].std().clip(.000001)
    return norm(short),norm(slow)
def estimate(frame,choice,rare,pay,logtime):
    block,j,age,prior,ix,valid,v,w,long=frame
    p=ix-1
    h=choice[prior[ix]];s=rare[p]+(1.-pay[p])
    mb=(1.-2.*rare[p])*(2.*pay[p]-1.)*h[:,0]
    memory=h@w;older=h[:,1:]@long;u=v[ix]
    loss=np.zeros((int(block.max()//3+1),2))
    counts=np.zeros(len(loss),dtype=int)
    coef=[]
    y=(choice[ix]+1.)/2.
    rows=block[ix];people=rows//3
    need(np.isfinite(logtime[prior[ix]]).all() and np.isin(h,[-1,1]).all()
         and np.isin(choice[ix],[-1,1]).all(),'Predecessors')
    for fold in range(3):
        te=rows%3==fold;tr=~te
        need(len(np.unique(people[te]))==len(loss) and np.any(tr),'Complete folds')
        short,z=parameters(logtime,prior[ix],tr)
        common=np.column_stack((np.ones(len(ix)),u,u*u,u**3,mb,memory,h[:,0],s,short,
                (1.-pay[p])*h[:,0],s*h[:,0],z,z*mb,z*memory))
        temp=np.column_stack((common,s*mb,s*memory))
        drift=np.column_stack((common,z*older))
        full=np.column_stack((temp,z*older,-s*older))
        fold_losses=[]
        for x in canonical(temp,drift,full):
            pred,c=stable(x[tr],y[tr],x[te])
            fold_losses.append(np.logaddexp(0.,pred)-y[te]*pred)
        coef.append(c)
        np.add.at(loss,people[te],np.column_stack((fold_losses[0]-fold_losses[2],fold_losses[1]-fold_losses[2])))
        np.add.at(counts,people[te],1)
    need((counts>0).all() and np.isfinite(loss).all(),'No finite observations')
    return loss/counts[:,None],np.mean(coef),counts
def call(frame,y,rare,pay,rt,null):
    out,c,_=estimate(frame,y,rare,pay,rt)
    need((out.std(0)>1.e-12).all(),'Zero variance')
    return bool(np.min(out.mean(0)*np.sqrt(len(out))/out.std(0,ddof=1))>
                wash.student.ppf(.975,len(out)-1) and (null or c>0))
def synthetic(runs):
    frame=design(runs)
    block,j,age,prior,ix,valid,u,w,long=frame
    n=len(block)
    bins=[np.flatnonzero((j==t)&(age>=0))for t in range(max(j)+1)]
    def world(index,group):
        r=bank.rng('NV','twostep','observed-latency',index,group)
        rare=(r.random(n)<.30).astype(float)
        pay=(r.random(n)<.6).astype(float)
        surprise=rare+(1.-pay)
        pressure=.4*u+.25*u*u-.24*u**3
        slow=r.normal(size=n)
        for t in bins[1:]:
            slow[t]=.9*slow[t-1]*(age[t]>0)+.43*slow[t]
        logtime=.35*slow+.4*r.normal(size=n)
        draw=r.random(n)
        def response(dose):
            y=np.zeros(n)
            for t in bins:
                h=y[prior[t]]*valid[t];p=t-1
                mb=(1-2*rare[p])*(2*pay[p]-1.)*h[:,0]
                sh=surprise[p]*(age[t]>0)
                gain=.24*(sh if group==0 else slow[t])
                logit=(.6*mb+.38*(h@w))*(1.+gain)+pressure[t]+.15*slow[t]
                logit+=.1*logtime[p]*(age[t]>0)-.22*(1-pay[p])*h[:,0]-dose*sh*(h[:,1:]@long)
                y[t]=2*(draw[t]<expit(logit))-1
            return call(frame,y,rare,pay,logtime,dose==0.)
        return response
    def panel(i):
        plant=world(i,2)
        return [world(i,0)(0.),world(i,1)(0.),*[plant(t)for t in wash.DOSES]]
    return panel
def fixture():
    h=np.arange(24,dtype=float);indices=np.arange(6,24)[:,None]-np.arange(1,7)
    train=np.arange(18)<11
    a,b=parameters(h,indices,train);h[17:]*=-3
    x,y=parameters(h,indices,train)
    need(np.array_equal(a[train],x[train]) and np.array_equal(b[train],y[train]),'Lookahead')
    ex=np.ones(56,dtype=bool);ex[15]=False
    f=design([ex]*36)
    need(not np.isin(f[1][f[4]],range(15,22)).any(),'Omission')
    if len(synthetic([ex]*36)(0))!=5:return False
    rng=bank.rng('W21','fixture')
    toy=rng.normal(size=(18,180,4));toy[:,:,0]=np.sign(toy[:,:,0]);toy[:,:,1:3]=toy[:,:,1:3]>0
    raw=design([np.ones(60,bool)]*54)
    a,c,_=estimate(raw,*toy.reshape(-1,4).T)
    b,d,_=estimate(raw,*toy[::-1].reshape(-1,4).T)
    return bool(max(np.max(np.abs(a-b[::-1])),abs(c-d))<1.e-8)
def execute(d,rec):
    return bank.run(d,rec,synthetic(base.layout()),185,wash.DOSES)
