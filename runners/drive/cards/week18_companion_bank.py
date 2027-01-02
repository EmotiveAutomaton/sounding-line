"""Five freshly seeded control worlds per registration. No source scores.
DESIGN CHECK (2026-12-28)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 6.
Gates, null/alternative/direction: under the null, selected replies, shared
speakers and common budgets can produce false precision. Under the alternative,
reversing the roles or using a post-offer predictor can mask a true effect.
Check both directions with ordered fixtures and intact cluster resampling.
Verdict bands per arm, exhaustive: hold on broken support, missing evidence,
excess null calls, weak or decreasing recovery or replay disagreement.
A pass qualifies the named description alone. No protected vote changes.
"""
import hashlib
import numpy as np

WORLDS = ('curvature','dependence','low','middle','high')


def need(test):
    if not test:
        raise ValueError('Unsupported control or incomplete draw')


def seed(study,index,world,stream):
    token = f'W18-EXT-{study}/v1/{min(world,2)}/{index}/{stream}'
    return int.from_bytes(hashlib.sha256(token.encode()).digest()[:12],'big')


def standard(x):
    spread = np.std(x)
    need(spread>1.e-12 and np.isfinite(spread))
    return (x-np.mean(x))/spread


def counts(n,key,reps=2000):
    rng = np.random.default_rng(key)
    index = rng.integers(n,size=(reps,n))
    return np.bincount((index+n*np.arange(reps)[:,None]).ravel(),
                       minlength=n*reps).reshape(reps,n)


def fit(data,group,key,reps=2000):
    """Case weight recomputation on every draw, including repeated components."""
    n = int(group.max())+1
    w = counts(n,key,reps)
    if data.ndim==1:
        totals = np.bincount(group,weights=data)
        draws = w@totals/(w@np.bincount(group))
        estimate = [float(data.mean())]
    else:
        c,k,y = map(standard,data.T)
        x = np.column_stack((np.ones(len(c)),c,k,((c+k)/2)**2,c*k))
        a = np.zeros((n,5,6))
        np.add.at(a,group,x[:,:,None]*np.column_stack((x,y))[:,None,:])
        def solve(m):
            need(np.all(np.linalg.eigvalsh(m[:,:,:5])[:,0]>1e-10))
            return np.linalg.solve(m[:,:,:5],m[:,:,5:])[:,:,0]
        estimate = solve(a.sum(0,keepdims=True))[0].tolist()
        draws = solve((w@a.reshape(n,-1)).reshape(reps,5,6))[:,4]
    need(np.isfinite(draws).all() and np.ptp(draws)>1.e-12)
    bounds = np.quantile(draws,[.025,.975]).tolist()
    call = bounds[0]>0 and (len(estimate)==1 or estimate[4]>abs(estimate[1]))
    return dict(beta=estimate,interval=bounds,call=bool(call),replicates=reps)


def simulate(study,sizes,index,world,form):
    rng = np.random.default_rng(seed(study,index,world,'sample'))
    level = 0 if world<2 else form['doses'][world-2]
    g = np.repeat(np.arange(len(sizes)),sizes)
    n = len(g)
    shock = rng.normal(size=len(sizes))[g]
    if study=='ROLES':
        # Shared propensity cancels in expectation but speech opportunities differ.
        room = rng.normal(size=n)
        common = .4*room+.32*room**2 if world==0 else .6*shock+.22*np.sin(np.arange(n))
        prob = (.04+.21/(1+np.exp(-common)))[:,None]
        acts = rng.integers(60,160,size=(n,4))
        acts[:,0] *= 2
        variation = np.sqrt(prob[:,0]*(1-prob[:,0])*(1/acts[:,0]+(1/acts[:,1:]).sum(1)/9))
        probs = np.broadcast_to(prob,acts.shape).copy()
        probs[:,0] += level*variation
        rates = rng.binomial(acts,probs)/acts
        return rates[:,0]-rates[:,1:].mean(1),g
    if study=='REPLY':
        # Sample conditional on having a reply but retain the observed game sizes.
        candidates = rng.normal(size=(n,4))+.25*shock[:,None]
        truth = rng.choice([-1.,1.],size=(n,4))
        eligible = np.argmax(.5*candidates+.25*truth+rng.gumbel(size=(n,4)),axis=1)
        c = candidates[np.arange(n),eligible]
        k = truth[np.arange(n),eligible]
    else:
        need(study=='SPECIFICITY' and np.all(np.asarray(sizes)==2))
        turns = np.asarray(form['turns'])
        need(len(turns)==n and min(turns)>0)
        c = rng.binomial(turns,.10+.25/(1+np.exp(-shock)))/turns
        k = rng.choice([-1.,1.],size=n)
    c,k = standard(c),standard(k)
    halo = (c+k)*.5
    e = rng.normal(size=n)+.35*shock
    if world==0:
        y = np.clip(.42*halo+.6*halo**2+e,-1.75,1.75)
    elif world==1 and study=='REPLY':
        # Scores from a common finite stock. The second seat takes the remainder.
        share = rng.binomial(34,1/(1+np.exp(.48*c+.28*shock)))
        y = (34-share)-share
    elif world==1:
        value = rng.uniform(.05,.95,n//2)
        y = np.stack([value,1-value],axis=1).ravel()
    else:
        y = np.clip(.25*halo**2+e+level*c*k,-1.75,1.75)
    return np.column_stack((c,k,y)),g


def gates(calls,middle):
    need(len(calls)==5 and all(type(n) is int and 0<=n<=200 for n in calls))
    return bool(max(calls[:2])<=10 and sum(calls[:2])<=18
                and calls[2]<=calls[3]<=calls[4] and calls[3]>=middle)


def panel(study,sizes,i,j,form):
    data,g = simulate(study,sizes,i,j,form)
    key = seed(study,i,j,'resample')
    return dict(index=i,world=WORLDS[j],draw_key=str(key),**fit(data,g,key))


def fixture():
    from . import week18_companion_check as checker
    need(gates([10,8,1,175,180],175))
    for bad in ([11,0,1,175,180],[10,9,1,175,180],[4,6,1,174,190],[1,2,0,197,190]):
        need(not gates(bad,175))
    for name,sizes in [('REPLY',[18]*12),('SPECIFICITY',[2]*110),('ROLES',[3,5,1]*10)]:
        for world in range(5):
            values,g = simulate(name,sizes,3,world,dict(doses=[.08,.16,.26],turns=[3]*sum(sizes)))
            left = fit(values,g,123,37)
            right = checker.refit(values,g,123,37)
            checker.compare(left,right)
    return True
