"""Hold out both trait cohorts and entire diary respondents. Synthetic gate.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.

"""
from pathlib import Path
import numpy as np
from scipy.special import expit
from .week15 import require
from . import week17_bank as b,week17_ridge as m,week17_tobit as tobit,week17_coef as c
WORLDS=[('domains',0),('halo',0),('small',.12),('medium',.22),('large',.35)]
LIMIT='Constructed noisy aspect and diary panels. The two instruments must qualify separately. A simulated effect cannot establish a human trait mechanism.'


def inputs(u):
    return b.bound_inputs(m.__file__,[tobit.__file__,c.__file__])


def traits(r,n,facets):
    domain=r.normal(size=(n,5))
    halo=r.normal(size=(n,1))
    truth=.55*np.tile(domain,(1,facets))+np.sqrt(1-.55**2)*r.normal(size=(n,facets*5))
    observed=np.sqrt(.72)*truth+np.sqrt(.28)*r.normal(size=truth.shape)+.35*halo
    return truth,observed,halo


def rotate(x):
    q=x.copy()
    q[:,3]=(x[:,3]+x[:,4])/np.sqrt(2)
    q[:,4]=(x[:,4]-x[:,3])/np.sqrt(2)
    return q


def blocks(x,cues,train,halo):
    z=m.scale(x,train)
    h=np.linalg.eigh(z[train].T@z[train])[1][:,-1]
    if halo:
        z-=np.outer(z@h,h)
    weight=rotate(z[:,:5])
    arrow=rotate(z[:,5:].reshape(len(z),-1,5).mean(1))
    base=z.reshape(len(z),-1,5).mean(1)
    # Identical unpenalized nuisance cues. Fit every scale on training observations.
    u=np.c_[np.ones(len(z)),m.scale(cues,train),z@h if not halo else np.zeros(len(z))]
    if halo:
        u=np.c_[u[:,:-1],m.scale(x,train)@h]
    else:
        u=u[:,:-1]
    return u,m.scale(base,train),m.scale(weight,train),m.scale(arrow*cues,train)


def candidate(U,X,Z,train,Y):
    # Project out shared intercept and nuisance cues before penalizing either block.
    A=np.c_[Y,X,Z]
    P=np.linalg.lstsq(U[train],A[train],rcond=1.e-9)[0]
    residual=A-U@P
    y=residual[:,:Y.shape[1]]
    x=residual[:,Y.shape[1]:]
    gram=x[train].T@x[train]
    rhs=x[train].T@y[train]
    models=[]
    for p in m.PENALTIES:
        for q in (m.PENALTIES if Z.shape[1] else [np.inf]):
            alpha=np.r_[[p]*X.shape[1],[q]*Z.shape[1]]
            mask=np.isfinite(alpha)
            coef=np.zeros_like(rhs)
            if mask.any():
                coef[mask]=np.linalg.solve(gram[np.ix_(mask,mask)]+np.diag(alpha[mask]),rhs[mask])
            models.append(coef)
    return U@P[:,:Y.shape[1]],x,np.stack(models)


def foldscores(x,cues,y,tr,te,inner,halo=True,diary=False):
    result=[]
    cache=[]
    for f in np.unique(inner[tr]):
        a=tr&(inner!=f)
        h=tr&(inner==f)
        cache.append((a,h,blocks(x,cues,a,halo)))
    for model in ('A','C'):
        totals=0.
        saved=[]
        for a,h,(u,base,weight,extra) in cache:
            X,Z=(base,base[:,:0]) if model=='A' else (weight,extra)
            mean,adjusted,coef=candidate(u,X,Z,a,y)
            observed=y[h]-mean[h]
            matrix=adjusted[h]
            # Held inner SSE for the entire Cartesian product, without a prediction cube.
            loss=(np.sum(observed**2,axis=0)[None,:]
                -2*np.einsum('ip,kpi->ki',observed.T@matrix,coef)
                +np.einsum('kpi,kpi->ki',coef,(matrix.T@matrix)@coef))
            totals=totals+loss
            saved.append((h,mean[h],matrix,coef))
        best=int(np.argmin(totals.sum(1)))
        oof=np.zeros_like(y)
        for h,mu,z,coef in saved:
            oof[h]=mu+z@coef[best]
        result.append((best,oof))
    u,base,weight,extra=blocks(x,cues,tr,halo)
    if not diary:
        scores=[]
        scale=((y[tr]-result[0][1][tr])**2).mean(0)
        require(scale.min()>1.e-12,'Shared scale')
        for idx,(X,Z) in enumerate([(base,base[:,:0]),(weight,extra)]):
            mu,z,coef=candidate(u,X,Z,tr,y)
            pred=mu[te]+z[te]@coef[result[idx][0]]
            scores.append((-.5*(y[te]-pred)**2/scale).mean(1))
        return scores[1]-scores[0]
    return u,base,weight,extra,result


def bfas(x,cues,y,split,folds,halo=True):
    fold_gain=np.empty(len(y))
    transfer_gain=np.empty(len(y))
    for groups,output in ((split,transfer_gain),(folds,fold_gain)):
        for i in np.unique(groups):
            hold=groups==i
            inner=np.arange(len(x))%3
            output[hold]=foldscores(x,cues,y,~hold,hold,inner,halo=halo)
    return .5*(fold_gain+transfer_gain),transfer_gain


def diary_score(x,cues,y,g,folds):
    # Inner cross-validated linear predictors tune block shrinkage on observed
    # scores. A marginal Tobit then estimates scale from out-of-fold base scores.
    z=np.zeros(len(np.unique(g)))
    scales=[]
    for f in np.unique(folds):
        te=folds==f
        tr=~te
        u,base,weight,extra,cv=foldscores(x,cues,y[:,None],tr,te,g%3,diary=True)
        calibrate=np.c_[np.ones(tr.sum()),cv[0][1][tr,0]]
        _,_,sigma=tobit.fit(y[tr],calibrate,g[tr],np.zeros(2))
        scores=[]
        for j,(features,pens) in enumerate([
                (base,[m.PENALTIES[cv[0][0]]]*5),
                (np.c_[weight,extra],[m.PENALTIES[cv[1][0]//6]]*5+[m.PENALTIES[cv[1][0]%6]]*5)]):
            coef=np.r_[np.zeros(u.shape[1]),pens]
            use=np.isfinite(coef)
            X=np.c_[u,features][:,use]
            beta,tau,_=tobit.fit(y[tr],X[tr],g[tr],coef[use],fixed=sigma)
            people,index=np.unique(g[te],return_inverse=True)
            scores.append(tobit.likelihood(y[te],X[te]@beta,index,sigma,tau)/np.bincount(index))
            scales.append(tau)
        z[people]=scores[1]-scores[0]
    return z,np.mean(scales)


def fixture(u):
    np.testing.assert_allclose(m.pomp([0,100]),[-np.log(49),np.log(49)])
    r=np.random.default_rng(5)
    x=r.normal(size=(120,10))
    cue=r.normal(size=(120,5))
    y=r.normal(size=(120,3))
    fold=np.arange(len(x))%10
    hold=fold==1
    test=foldscores(x,cue,y,~hold,hold,np.arange(len(x))%3)
    require(np.isfinite(test).all(),'Nested control')
    g=np.repeat(np.arange(50),5)
    value=np.maximum(0,r.normal(size=len(g))-.6)
    gain,t=diary_score(r.normal(size=(50,15))[g],r.normal(size=(250,5)),value,g,g%5)
    require(np.isfinite(gain).all() and t>0,'Censored fixture')
    return dict(tobit.fixture(),pomp=True,nested=True)

def generate(r,n,rows,facets,label,dose):
    truth,observed,halo=traits(r,n,facets)
    g=np.repeat(np.arange(n),rows//n)
    g=np.sort(np.r_[g,np.arange(rows-len(g))])
    cues=r.normal(size=(rows,5))
    W=rotate(truth[:,:5])
    A=rotate(truth[:,5:].reshape(n,-1,5).mean(1))
    D=truth.reshape(n,-1,5).mean(1)
    baseline=.30*D[g] if label=='domains' else 0.
    effect=(W[g]+A[g]*cues)/np.sqrt(2.)
    noise=r.normal(size=(rows,5))
    y=baseline+.35*halo[g]+.4*cues+dose*effect+noise
    if facets==2:
        return observed,cues,m.pomp(np.round(100*expit(1.8*y))),g
    out=y.sum(1)/np.sqrt(5)+.4*r.normal(size=n)[g]
    return observed[g],cues,np.maximum(0,out-np.quantile(out,.8)),g


def panel(label,dose,i,r):
    x,cues,y,g=generate(r,706,706,2,label,dose)
    split=(g>=205).astype(int)
    folds=np.r_[r.permutation(205)%10,r.permutation(501)%10]
    primary,transfer=bfas(x,cues,y,split,folds)
    sensitivity,_=bfas(x,cues,y,split,folds,False)
    x2,cues2,y2,g2=generate(r,1645,61957,3,label,dose)
    diary,tau=diary_score(x2,cues2,y2,g2,(r.permutation(1645)%5)[g2])
    sample=r.integers(706,size=(2000,706))
    ta=transfer[sample].mean(1)
    pb=primary[sample].mean(1)
    pd=b.resample(r,diary,np.arange(len(diary)))
    def call(v,q):
        return int(v.mean()>=.005 and np.quantile(q,.025)>0)
    a=call(transfer,ta)
    h=call(diary,pd)
    joint=int(.5*(primary.mean()+diary.mean())>=.005 and np.quantile(pb+pd,.025)>0)
    return dict(call=bool(joint),transfer_call=a,diary_call=h,transfer=float(transfer.mean()),
                diary=float(diary.mean()),person=float(primary.mean()),without_halo=float(sensitivity.mean()),
                intercept_sd=float(tau))


def conclude(rows):
    def assess(k):
        adjusted=[dict(r,calls=round(r['diagnostics'][k]['mean']*200)) if k else r for r in rows]
        return b.gate(adjusted,pool=20,cap=[12,10],thresholds={3:165})
    checks=dict(joint=assess(None),transfer=assess('transfer_call'),diary=assess('diary_call'))
    return dict(passed=all(p['passed'] for p in checks.values()),checks=checks)


def assemble(u,d,token,replay=False):
    return b.run(u,d,token,replay,WORLDS,panel,conclude,LIMIT)
