"""R1 synthetic measurement-error laws for the nine passing Week 17 banks.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: measurement noise can attenuate planted
effects. Noisy nuisance controls can increase false calls under a null.
Keep paired innovations fixed across reliabilities, and never refit a human
contrast. Preserve grouping and separate the two excluded calibration banks.
Verdict bands per arm, exhaustive: reject invalid support, nonfinite draws
or missing laws. Complete simulations are descriptive sensitivity only.
"""
import numpy as np
from . import week17_coef as c,week17_paired as paired,week17_bank as b
from . import week17_cal_derive_2 as temporal,week17_ridge as m
from .week17_cal_person_3 import ambiguity
from .week15 import require

LEVELS=(60,70,80,90)


def variance(level):
    require(type(level) is int and level in LEVELS,'Unknown reliability')
    return (100-level)/level


def measure(x,noise,level):
    """Add independent noise with the target variance ratio per continuous feature."""
    if level is None:
        return x
    return x+noise.normal(size=x.shape)*np.std(x,axis=0)*np.sqrt(variance(level))


def joint(r,*effects,count=5000):
    """Same index array for every contrast from one source."""
    require(count in (2000,5000),'Draw count')
    a=np.array(effects,dtype=float)
    require(a.ndim==3 and a.shape[1]==2 and a.shape[-1]>=11,'Cluster alignment')
    estimate=a[:,0].sum(1)/a[:,1].sum(1)
    reps=[]
    for start in range(0,count,100):
        idx=r.integers(a.shape[-1],size=(100,a.shape[-1]))
        v=a[:,:,idx].sum(-1)
        reps.append(v[:,0]/v[:,1])
    draws=np.column_stack(reps)
    require(np.isfinite(draws).all() and np.all(draws.std(1)>1.e-12),'Invalid contrast draws')
    return [(float(x),s) for x,s in zip(estimate,draws)]


def voice(label,dose,i,r,noise,level,count=5000,shape=None):
    sp,cluster,fold,old=shape
    n=len(sp)
    timbre=r.normal(size=(sp.max()+1,1))[sp]
    x=r.normal(size=(n,21))
    noises=r.standard_t(5,size=(n,10))*np.sqrt(.6)
    v=.8*noises[:,:8]+.4*noises[:,8,None]+.2*noises[:,9,None]+.15*x[:,:8]
    if label=='timbre':
        v+=timbre
    target=.35*x[:,:4]+.2*x[:,2,None]+r.normal(size=(n,4))
    if label=='timbre':
        target+=.4*timbre
    if dose:
        z=m.center(v,sp)
        signal=(z@np.array([[1,1,-1,1],[-1,1,1,1],[1,-1,1,1],[1,1,1,-1]]*2)+
                .4*z[:,[0,1,0,1]]*x[:,2,None])
        target+=dose*signal/signal.std(0)
    v=measure(v,noise,level)
    gains,_,_,shared,tune=m.speech(x,v,target,sp,cluster,fold)
    lo=np.quantile(b.resample(r,gains,cluster,draws=count),.025)
    legacy=m.speech(x,v,target,sp,cluster,old)[0]
    return dict(call=bool(gains.mean()>=.005 and (not dose or lo>0)),gain=float(gains.mean()),lower=float(lo),
                threshold_only=int(gains.mean()>=.005),legacy_gain=float(legacy.mean()),
                legacy_folds=len(set(old)),variance=float(shared.mean()),omitted=sum(j==0 for a,b0,j in tune))


def trajectory(n,s,world,dose,r,level):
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
        sigma=.25 if level is None else np.sqrt(variance(level))
        return ((z@load+sigma*temporal.errors((n,T,14),r))/np.sqrt(1+sigma**2))/chi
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


def history(label,dose,i,r,noise,level):
    s,world,*_=label.split('-')
    rows=temporal.layout(s)
    g=trajectory(len(rows),s,world,dose,r,level)
    gain,chosen=temporal.forecast(g,rows)
    delta=gain.mean(0)
    sign=-1 if s.endswith('5') else 1
    if dose==.85:
        paired=temporal.forecast(dict(g,future=g['paired']),rows)[0].mean(0)
    result=dict(call=bool(np.any(delta[1:]>=.005)),floor=float((g['history']==0).mean()),
                origins=len(rows),two_axis=float(delta[0]),omit=float(np.mean([b0==0 for _,b0 in chosen])))
    for j in range(1,16):
        if dose==.85:
            result['M%02d_fast_minus_late'%j]=float(sign*(delta[j]-paired[j]))
        result['M%02d_gain'%j]=float(delta[j])
        result['M%02d_call'%j]=int(delta[j]>=.005)
        result['M%02d_over_axes'%j]=float(delta[j]-delta[0])
    return result


def site(r,n,label,dose,noise,level,count):
    # Event opportunity is a voiced hesitation or matched silence before a content word.
    person=np.repeat(np.arange(n*4),36)
    group=person//4
    m=len(person)
    context=np.tile(np.repeat([0.,1.],18),4*n)
    length=1+r.poisson(5,size=m)
    duration=np.log1p(length)+.3*r.normal(size=m)
    surprisal=c.z(length*.24+r.normal(size=m))
    speed=r.normal(size=4*n)[person]+.17*r.normal(size=m)
    category=r.integers(2,size=4*n)[person]
    um=r.random(m)<np.where(category==1,.6,.2)
    prob=(.25+.035*length) if label=='silence' else (.36+.12*category-.07*speed)
    filled=r.random(m)<np.clip(prob,.08,.92)
    hm=filled*um
    hu=filled*(~um)
    high=(surprisal>0)*(context==0)
    low=(surprisal<0)*(context==1)
    baseline=r.normal(size=4*n)[person]
    partner=r.normal(size=m)
    uptake=baseline-.15*length+.3*surprisal-.2*speed+r.normal(size=m)+dose*high*filled
    standing=baseline+.3*speed+.10*length+r.normal(size=m)-dose*low*filled
    pitch=baseline+.25*partner-.1*speed+r.normal(size=m)-dose*context
    surprisal=measure(surprisal,noise,level)
    high=(surprisal>0)*(context==0)
    low=(surprisal<0)*(context==1)
    controls=[speed,speed**2,speed**3,length,length**2,length**3,surprisal,duration,context,partner]
    # Two coefficients against the common silence reference, averaged at equal weight.
    effects=[]
    for good,y in ((high,uptake),(low,standing)):
        for left,right in ((hm,hu),(hu,hm)):
            k=good
            num,den=c.partial(left[k],y[k],[v[k] for v in controls]+[right[k]],person[k],(person[k],))
            _,who=np.unique(person[k],return_inverse=True)
            rows=np.unique(person[k])//4
            effects.append((np.bincount(rows,num,minlength=n),np.bincount(rows,den,minlength=n)))
    effects.append(c.partial(context,pitch,controls[:8]+[partner],group,(person,)))
    q=joint(r,*effects,count=count)
    return paired.combine(q,[.5,.5,-.5,-.5,0]),q[-1]


def speech(label,dose,i,r,noise,level,count=5000):
    data=[site(r,n,label,dose,noise,level,count) for n in [108,75,171,27]]
    index=paired.combine([x for x,y in data])
    pitch=paired.combine([y for x,y in data])
    return dict(call=bool(paired.positive(index) and pitch[0]<0),index=index[0],
                clamping=-pitch[0],lower=float(paired.bounds(index)[0]))


def diary(r,n,m,dose,bounded,noise,level,count,first=False):
    g=np.repeat(np.arange(n),m)
    size=len(g)
    dt=r.uniform(.1,4.,size)
    inertia=np.exp(-.45*dt)
    person=r.normal(size=n)[g]
    pleasant=r.normal(size=size)
    prior=.35*pleasant+.3*person+r.normal(size=size)
    error=r.normal(size=size)
    noisy= -.10*error+np.sqrt(.99)*r.normal(size=size)
    play=.65*pleasant+.25*person+error
    next_play=r.normal(size=size)+.4*pleasant
    k=next_play<np.repeat(np.median(next_play.reshape(n,m),axis=1),m)
    outcome=.3*person+.3*pleasant+inertia*prior+dose*play+r.normal(size=size)
    latent_play=play
    play=measure(play,noise,level)
    cues=[pleasant,pleasant**2,prior,dt,inertia*prior]
    carry=c.partial(play[k],outcome[k],[v[k] for v in cues],g[k],(g[k],))
    if not first:
        return c.draws(r,*carry,n=count),None
    need=r.normal(size=size)
    meaning=.5*pleasant+.5*need+.35*person+noisy-dose*latent_play*need
    if bounded:
        play=np.clip(play,-1.25,1.25)
        meaning=np.clip(meaning,-1.25,1.25)
    interaction=c.partial(play*need,meaning,[play,need,pleasant,pleasant**2,pleasant**3,need**2],g,(g,))
    return joint(r,carry,interaction,count=count)


def play(label,dose,i,r,noise,level,count=5000):
    a,x=diary(r,174,50,dose,label=='bounded',noise,level,count,True)
    b0,_=diary(r,1678,20,dose,False,noise,level,count)
    c0,_=diary(r,1284,9,dose,False,noise,level,count)
    lead=paired.combine([a,b0,c0])
    negative=bool(paired.bounds(x)[1]<0)
    call=paired.positive(lead) if label=='inertia' else negative if label=='bounded' else (paired.positive(lead,.02) and negative)
    return dict(call=call,carry=lead[0],attenuation=x[0],lower=float(paired.bounds(lead)[0]))


def spread(label,dose,i,r,noise,level):
    n=260
    length=24
    shape=n,length
    popularity=r.normal(size=(n,1))
    novelty=r.normal(size=shape)+.4*popularity
    hype=.4*novelty+r.normal(size=shape)
    count=1+r.poisson(15,size=shape)
    jargon=label=='jargon'
    # Only past innovations determine the excitation state at each turn.
    rate=np.zeros(shape)
    arrivals=r.poisson(1,size=shape)
    for j in range(1,length):
        rate[:,j]=.6*rate[:,j-1]+.4*arrivals[:,j-1]
    change=.15*rate+.2*hype+.1*popularity+r.normal(size=shape)
    change-=novelty*(.8 if jargon else .15)
    compression=c.z((change/np.log1p(count)).ravel()).reshape(shape)
    authors=r.integers(0,4,size=shape)
    tendency=.35*popularity+.4*rate+.15*hype+.1*novelty
    # Propagate only to the other participants, one window per eligible prefix.
    outcome=tendency+r.normal(size=shape)
    for lag in range(1,5):
        outcome[:,lag:]+=dose*compression[:,:-lag]*(authors[:,lag:]!=authors[:,:-lag])
    compression=measure(compression.ravel(),noise,level).reshape(shape)
    total=np.zeros((n,length-4))
    weight=total.copy()
    for lag in range(1,5):
        eligible=authors[:,lag:length-4+lag]!=authors[:,:-4]
        total+=outcome[:,lag:length-4+lag]*eligible
        weight+=eligible
    ok=weight>0
    g=np.broadcast_to(np.arange(n)[:,None],total.shape)[ok]
    cols=[v[:,:-4][ok] for v in (novelty,rate,hype,np.log1p(count))]
    return c.test(r,c.partial(compression[:,:-4][ok],total[ok]/weight[ok],cols,g,(g,)),both=False)


def support(label,dose,i,r,noise,level):
    g=np.repeat(np.arange(86),28)
    t=np.tile(np.arange(28),86)
    satisfaction=r.normal(size=86)[g]
    weekend=(t%7>=5).astype(float)
    fatigue=r.normal(size=len(g))-.5*weekend
    vulnerable=fatigue-.2*satisfaction+r.normal(size=len(g))
    care=.5*satisfaction+.3*fatigue+dose*vulnerable+r.normal(size=len(g))
    activity=(r.normal(size=len(g))+.45*satisfaction-.5*fatigue+.2*weekend-dose*vulnerable>0).astype(float)
    vulnerable=measure(vulnerable,noise,level)
    pair=lambda y:c.partial(vulnerable,y,[weekend,fatigue],g,(g,))
    a=c.test(r,pair(care),both=False)
    b0=c.test(r,pair(-activity),both=False)
    fail=np.arange(1496)>=1300
    turns=9+r.poisson(15-7*fail)
    # Compare equal fractional thirds. Account for absolute length and initial distress.
    distress=r.normal(size=len(fail))+.3*fail
    earlier=distress+.05*turns+r.normal(size=len(fail))/np.sqrt(turns/3)
    later=.8*distress+.08*turns+dose*fail+r.normal(size=len(fail))/np.sqrt(turns/3)
    earlier=measure(earlier,noise,level)
    later=measure(later,noise,level)
    d=c.test(r,c.partial(fail.astype(float),later-earlier,[turns,distress],np.arange(len(fail))),both=False)
    conj=a['call'] and b0['call']
    return dict(call=bool(conj if label=='fatigue' else d['call'] if label=='truncation' else conj and d['call']),
        support=a['effect'],inhibition=b0['effect'],late=d['effect'])


def writers(label,dose,i,r,noise,level):
    n=868
    m=10
    author=np.repeat(np.arange(n),8)
    trait_value=r.normal(size=n)
    trait=trait_value[author]
    weak=(r.random(len(author))<1/(1+np.exp(-.8*trait))).astype(int)
    # Two anchor comments give every writer exposure to both room types.
    weak[::8]=0
    weak[1::8]=1
    room=r.integers(m//2,size=len(author))+weak*(m//2)
    length=12+r.poisson(12+22*weak)
    style=r.normal(size=len(author))*(.4+.6*weak)+.5*(1-weak)
    ambiguity_index=ambiguity(author,room,style,m)
    slope=.25+dose*weak
    y=slope*trait+.07*np.log(length)+r.normal(size=m)[room]+r.normal(size=len(author))*np.sqrt(40/length)
    cross=measure(trait_value,noise,level)[author]*ambiguity_index
    return c.test(r,c.partial(cross,y,[np.log(length),ambiguity_index],author,(author,room)),both=False)


def family(label,dose,i,r,noise,level):
    if level is not None:
        variance(level)
    # Match the original multiply-then-divide operation order in the moment corrections.
    err,signal=(.35,.65) if level is None else ((100-level)/100,level/100)
    n=3294
    fam=np.arange(n)
    fam[1::5]-=1
    x=r.normal(size=n)
    latent=.55*x+.5*r.normal(size=n)[fam]+np.sqrt(1-.55**2-.5**2)*r.normal(size=n)
    shock=(r.random(size=(2,n)) < 1/(1+np.exp(1.35+.6*x))).astype(float)
    observed=[]
    for j in range(3):
        observed.append(latent+np.sqrt(err/signal)*r.normal(size=n))
        if j<2:
            latent=latent-.4*shock[j]+dose*shock[j]*x
    start,end=np.concatenate(observed[:2]),np.concatenate(observed[1:])
    xx=np.tile(x,2)
    exposure=shock.ravel()
    interval=np.repeat([0,1],n)
    # Change outcome fixes the coefficient of a stable latent baseline to one.
    # Correct its observed covariance with change for shared baseline error.
    X=np.column_stack([np.ones(len(xx)),interval,xx,exposure,start,exposure*xx])
    y=end-start
    G=X.T@X
    G[4,4]-=len(y)*err/signal
    rhs=X.T@y
    rhs[4]+=len(y)*err/signal
    coeff=np.linalg.solve(G,rhs)
    sensitivity=np.linalg.inv(G)[-1]
    score=(X@sensitivity)*(y-X@coeff)+sensitivity[4]*(1+coeff[4])*err/signal
    group=np.tile(fam,2)
    loads=np.bincount(group)
    active=loads>0
    influence=np.bincount(group,score)[active]
    den=loads[active]
    return c.test(r,(coeff[-1]*den+len(y)*influence,den),both=False)


def indicators(r,n,m,dose,which,level,count):
    precision=np.sqrt(3) if level is None else 1/np.sqrt(variance(level))
    # Two independent indicator sets allow an errors-in-variables moment.
    g=np.repeat(np.arange(n),m)
    size=len(g)
    v,a=r.normal(size=(2,size))
    lag=r.uniform(.1,4,size)
    person=r.normal(size=n)[g]
    truth=.22*v+.35*a+.15*v*a+.25*person-.13*lag
    def proxies():
        e,h=r.normal(size=(2,size))
        return v+e/precision,a+(-.1*e+np.sqrt(.99)*h)/precision
    v1,a1=proxies()
    v2,a2=proxies()
    # The two sets of sensor errors are independent conditional on the latent axes.
    # Correct the second moments with the repeat proxy as an instrument.
    def basis(x,y):
        return np.c_[x,y,x*y,x*x,y*y,x**3-1.*x,y**3-1.*y,lag]
    base=basis(v1,a1)
    inst=basis(v2,a2)
    pairs=[]
    for sign in which:
        hit=.28*v+sign*.30*a+r.normal(size=size)
        outcome=truth+dose*hit+r.normal(size=size)
        y=c.z(np.maximum(outcome-np.quantile(outcome,.8),0))
        X=c.absorb(np.c_[base,hit],g)
        Z=c.absorb(np.c_[inst,hit],g)
        yc=c.absorb(y[:,None],g)[:,0]
        score=Z.T@X
        coeff=np.linalg.solve(score,Z.T@yc)
        influence=(Z@np.linalg.inv(score)[-1])*(yc-X@coeff)
        groups=np.bincount(g,influence)
        pairs.append((coeff[-1]+n*groups,np.ones(n)))
    return joint(r,*pairs,count=count)


def exchange(label,dose,i,r,noise,level,count=5000):
    left,right=indicators(r,1678,20,dose,[1,-1],level,count)
    partner=indicators(r,100,40,dose,[1],level,count)[0]
    game=indicators(r,961,11,dose,[-1],level,count)[0]
    spill=paired.combine([left,partner])
    repair=paired.combine([right,game])
    index=paired.combine([spill,repair])
    return dict(call=paired.positive(index,.02),effect=index[0],lower=float(paired.bounds(index)[0]),
                spillover=spill[0],repair=repair[0])


LAWS={'DERIVE-1':voice,'DERIVE-2':history,'SOCIAL-1':speech,'SOCIAL-2':play,'SOCIAL-3':spread,
      'SOCIAL-4':support,'PERSON-3':writers,'PERSON-4':family,'NONFUNG-1':exchange}
