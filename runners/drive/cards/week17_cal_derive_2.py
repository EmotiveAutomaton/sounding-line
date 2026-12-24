"""Temporal synthetic controls on unwhitened histories and prescribed folds.DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under both the null and the alternative,
require valid clocks, keys, sources and independent groups. Leakage biases gain in the positive
direction, while broken links can cause a false negative. Refuse both before interpretation.
Verdict bands per arm, exhaustive: refuse an invalid execution, hold an
unqualified or unsafe contrast, otherwise release only the declared scope.

"""
import numpy as np
from . import week17_dynamics as dyn, week17_bank as b, week17_ridge as m
from .week15 import require


SCALES=('burst1','film5','viewer5','dialog1','room5','episode')
RANK=(4,8,10,14)
WORLDS=[(s+'-'+v,0.) for s in SCALES for v in ('smooth','axes')]
WORLDS+=[(f'{s}-k{k}-{tag}',dose) for s in SCALES for k in RANK for tag,dose in [('low',.35),('high',.85)]]
LIMIT=('Artificial histories with one prediction origin per sampled unit. The null decision is '
       'specific to a method and horizon. Static targets cannot establish temporal localization.')


def inputs(u):
    return b.bound_inputs(dyn.__file__,[m.__file__])


def layout(s):
    if s in ('film5','viewer5'):
        n=44 if s=='film5' else 30
        return np.stack(np.indices((14,n)),axis=2).reshape(-1,2)
    if s=='burst1':
        return np.repeat(np.arange(24),60)[:,None]
    groups={'room5':(624,75),'dialog1':(133,133),'episode':(2272,2272)}
    count,n=groups[s]
    return (np.arange(count)%n)[:,None]


def bind():
    for source,key,n in (('RAVDESS Speech','records',1440),('RAVDESS Speech','clusters',24),
           ('AnnoMI','clusters',133),('ICSI-core','rooms',75),('openesm-0057','clusters',2272),
           ('emo-film-annotations','clusters',44),('emo-film-fmri-nonimages','clusters',30)):
        require(b.row('DERIVE',source)[key]==n,'Temporal roster drift')


def folds(units,mask,outer):
    # On each dimension rank the units *retained* in the training set, so
    # a group does not disappear from an inner validation fold.
    part=np.full_like(units,-1)
    sizes=[]
    for j in range(units.shape[1]):
        keys,inv=np.unique(units[mask,j],return_inverse=True)
        n=(4 if units.shape[1]==1 else 3) if outer else 3
        require(len(keys)>=n,'Sparse blocks')
        part[mask,j]=inv%n
        sizes.append(n)
    hits=np.zeros(len(mask),int)
    for indices in np.ndindex(*sizes):
        split=(part==indices)
        t=mask&~split.any(1)
        h=mask&split.all(1)
        require(h.any() and t.sum()>15,'Missing crossed cell')
        hits+=h
        yield t,h
    require(np.array_equal(hits,mask.astype(int)),'Coverage mismatch')


def paths(data,train,test):
    y=data['future']
    raw=data['history'][:,-1]
    x=m.scale(raw,train)
    mu=y[train].mean(0)
    residual=y-mu
    base=m.ridgepath(x,residual,train,test)
    dual=m.ridgepath(dyn.coordinates(x,train,2),residual,train,test)
    # Orthogonalize every added predictor on the training portion. A zero
    # predictor is omitted, never promoted by dividing by roundoff noise.
    project=np.linalg.pinv(x[train],rcond=1e-9)
    def additions():
        for j,z in dyn.features(data,train):
            z=m.scale(z,train)
            z-=x@(project@z[train])
            z[:,z[train].std(0)<1.e-8]=0.
            yield j,m.ridgepath(m.scale(z,train),residual,train,test)
    return residual[test],base,dual,additions()


def forecast(data,units):
    n=len(units)
    q=data['future'].shape[1]
    gain=np.empty((n,16))
    picked=[]
    for tr,te in folds(units,np.ones(n,bool),True):
        loss=np.zeros((15,6,6))
        baseline=np.zeros((6,q))
        axes=np.zeros(6)
        count=0
        for train,valid in folds(units,tr,False):
            count+=valid.sum()
            y,x,a,adds=paths(data,train,valid)
            e=y-x
            baseline+=(e*e).sum(1)
            axes+=np.square(y-a).sum((1,2))
            # Gram expansion evaluates exactly the 36 two-penalty losses.
            sq=np.square(e).sum((1,2))
            for j,z in adds:
                loss[j-1]+=sq[:,None]+np.square(z).sum((1,2))-2*e.reshape(6,-1)@z.reshape(6,-1).T
        require(count==tr.sum() and np.isfinite(loss).all(),'Invalid inner prediction')
        a=baseline.sum(1).argmin()
        variance=baseline[a]/count
        require(np.all(variance>1.e-12),'Degenerate predictive scale')
        y,x,two,adds=paths(data,tr,te)
        def cost(pred):
            return (2.5*np.log1p(np.square(y-pred)/(2*variance))).mean(1)
        reference=cost(x[a])
        gain[te,0]=reference-cost(two[axes.argmin()])
        for j,z in adds:
            b0,a0=divmod(int(loss[j-1].T.argmin()),6)
            gain[te,j]=reference-cost(x[a0]+z[b0])
            picked.append((a0,b0))
    require(np.isfinite(gain).all(),'Temporal forecast failed')
    return gain,picked


def errors(shape,r):
    # Pair adjacent items. A 14-way equicorrelation of -.10 is indefinite.
    noise=r.normal(size=shape)
    noise[...,1::2]=np.sqrt(.99)*noise[...,1::2]-.1*noise[...,::2]
    return noise


def generate(n,s,world,dose,r):
    # Covariance-stationary Student motion. A shared chi scale within each
    # independent trajectory gives t4 innovations and known marginal floors.
    k=2 if world=='axes' else 14 if world=='smooth' else int(world[1:])
    delta=5 if s.endswith('5') else 1
    T=21
    idx=np.arange(14)
    direction=2*np.pi*idx/14
    load=np.stack([np.sin(direction),np.cos(direction)]) if k==2 else np.eye(k)[:,idx%k]
    chi=np.sqrt(r.chisquare(4,size=(n,1,1))/4)
    def stream(chi):
        z=r.normal(size=(n,T,k))
        for i in range(1,T):
            z[:,i]=.73*z[:,i-1]+np.sqrt(1-.73**2)*z[:,i]
        return ((z@load+.25*errors((n,T,14),r))/np.sqrt(1+.25**2))/chi
    a=stream(chi)
    other=stream(np.sqrt(r.chisquare(4,size=(n,1,1))/4))[:,:16]
    # t4 quantile, fixed and independent of the generated test responses.
    cut=.940964577235181
    burst=(r.normal(size=(n,k))@load)/chi[:,0]
    plateau=(r.normal(size=(n,k))@load)/chi[:,0]
    def inject(x,vector,amplitude):
        return (x+amplitude*vector)/np.sqrt(1+amplitude**2)
    if dose:
        # The same origin offers both a short actor burst and a longer
        # partner plateau. Both cues precede the measurement.
        a[:,13:15]=inject(a[:,13:15],burst[:,None],1.8)
        other[:,-8:]=inject(other[:,-8:],plateau[:,None],1.6)
        for step in (1,5):
            v=inject(a[:,15+step],burst,dose*np.exp(-.8*(step-1)))
            a[:,15+step]=inject(v,plateau,dose*(1-.83**step))
    hist=np.maximum(a[:,:16]-cut,0)
    peer=np.maximum(other-cut,0)
    now=hist[:,-1]
    app=hist[:,-3,:5]+r.normal(0,.1,(n,5))
    return dict(history=hist,other=peer,appraisal=app,action=hist[:,-2,:5],
                future=np.maximum(a[:,15+delta]-cut,0),paired=np.maximum(a[:,21-delta]-cut,0),modality=now+.5*r.normal(size=now.shape),
                ratings=r.poisson(.05+now),room=peer[:,-8:].mean(1),
                role=r.choice([-1.,1.],n))

def panel(label,dose,i,r):
    s,world,*_=label.split('-')
    rows=layout(s)
    g=generate(len(rows),s,world,dose,r)
    gain,chosen=forecast(g,rows)
    delta=gain.mean(0)
    sign=-1 if s.endswith('5') else 1
    if dose==.85:
        paired=forecast(dict(g,future=g['paired']),rows)[0].mean(0)
    result=dict(call=bool(np.any(delta[1:]>=.005)),floor=float((g['history']==0).mean()),
                origins=len(rows),two_axis=float(delta[0]),omit=float(np.mean([b0==0 for _,b0 in chosen])))
    for j in range(1,16):
        if dose==.85:
            result['M%02d_fast_minus_late'%j]=float(sign*(delta[j]-paired[j]))
        result['M%02d_gain'%j]=float(delta[j])
        result['M%02d_call'%j]=int(delta[j]>=.005)
        result['M%02d_over_axes'%j]=float(delta[j]-delta[0])
    return result


def conclude(rows):
    table={v['world']:v['diagnostics'] for v in rows}
    detail={}
    for j in range(1,16):
        tag=f'M{j:02d}'
        for s in SCALES:
            def estimate(suffix,metric='gain',scale=s):
                return table[scale+'-'+suffix][tag+'_'+metric]['mean']
            false=[round(200*estimate(name,'call')) for name in ('smooth','axes')]
            gradient=[estimate('k%d-high'%k)-estimate('k%d-low'%k) for k in RANK]
            high=[estimate('k%d-high'%k) for k in RANK]
            state='DISQUALIFIED_ON_NULL' if max(false)>10 else 'CALIBRATED_NULL'
            detail[s+'-'+tag]=dict(status=state,null_calls=false,
                 monotone=bool(min(gradient)>=0),high_dose_gain=high,dose_difference=gradient)
            detail[s+'-'+tag]['fast_minus_sustained']=[estimate('k%d-high'%k,'fast_minus_late') for k in RANK]
    return dict(passed=any(v['status']=='CALIBRATED_NULL' for v in detail.values()),methods=detail)


def fixture(u):
    r=np.random.default_rng(9817)
    n=144
    units=np.indices((12,12)).reshape(2,-1).T
    cv=list(folds(units,np.ones(n,bool),True))
    for train,test in cv:
        for j in range(2):
            require(not set(units[test,j])&set(units[train,j]),'Crossed leak')
    data=generate(n,'dialog1','smooth',0,r)
    t,h=cv[0]
    def predictions():
        _,x,a,v=paths(data,t,h)
        return [x,a]+[z for _,z in v]
    scores=predictions()
    data['future'][h]+=500
    require(len(scores)==17 and all(np.array_equal(a,b0) for a,b0 in zip(scores,predictions())),'Future leak')
    data['future']=.01*data['future']+12*data['room']
    data['future'][h]-=5
    gain,_=forecast(data,units)
    require(gain.shape==(144,16) and gain[:,14].mean()>.005,'Known group factor missed')
    err=errors((20000,14),r)
    require(abs(np.corrcoef(err[:,0],err[:,1])[0,1]+.10)<.03,'Paired noise')
    flat=np.full((6,5),0.)
    require(np.allclose(dyn.simplex(flat).sum(1),1),'Simplex mass')
    for name in SCALES:
        count=len(layout(name))
        for train,test in folds(layout(name),np.ones(count,bool),True):
            if name=='burst1':
                require(len(np.unique(layout(name)[test]))==6,'Actor imbalance')
    return dict(future_isolation=True,crossed=True,methods=15,penalty_pairs=36,known_group=True)


def assemble(u,d,token,replay=False):
    if not replay:
        bind()
    return b.run(u,d,token,replay,WORLDS,panel,conclude,LIMIT)
