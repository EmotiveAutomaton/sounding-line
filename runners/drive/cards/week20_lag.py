"""Stage 15 Week 20, amendments MX through NC.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2, 3, 4 and 5, CONTROLS §6.
Under the null, leakage inflates calls. Under a planted alternative missing
support and reversed keys suppress recovery. Refuse mismatched provenance,
unsafe atoms and unverified clocks. Hold a failed arm, keep its siblings.
A qualified control only admits its own next step, never a release.
"""
from .week20_controls import *
from .week20_controls import fixture as baseline
FILES=FILES+['../../../docs/design/stage-15/week20/CONTROL_RULES.md']
HUMAN=False
PEAK=1
DOSES=(.2,.3,.45)
def review(args):
    k=args[0]
    need(k in ('0019','0052') and args in [[k],[k,'lag-'+k]],'Route')
    return dict(bind=admissible(k),layout=completed('time02')['checks'][k]['mask'])
def statistic(who,dt):
    near=(dt>=30)&(dt<=180)
    far=(dt>180)&(dt<=480)
    n=int(who.max()+1)
    need(not near[0] and not far[0] and np.all((who==np.roll(who,1))[near|far]),'Boundary reset')
    def fold(ix):
        key=who[ix]
        freq=np.bincount(key,minlength=n)
        def proxy(v):return np.bincount(key,v[ix],minlength=n)/freq.clip(min=1)
        return freq,proxy
    m,a=fold(near);q,b=fold(far)
    support=(m*q)>0
    def score(x):
        # Negative half squared differences estimate covariance for
        # equal-variance epochs and cancel the stable person intercept.
        v=-.5*((x-np.roll(x,1,axis=0))**2).mean(1)
        return (a(v)-b(v))[support]
    return support,score
def fixture():
    ok,evaluate=statistic(np.repeat(np.arange(48),3),np.tile([np.nan,60,240],48))
    x=np.tile([0.,0.,2.],48)[:,None]
    return baseline() and bool(ok.all() and np.all(evaluate(x)==2) and np.all(evaluate(x*0)==0))
def execute(d,rec):
    k=rec['args'][0];p=LOCAL/'time02/work'/(k+'.npz')
    need(sha(p)==rec['parameters']['layout'],'Clock mask')
    with np.load(p,allow_pickle=False)as z:who,dt=z['person'],z['dt']
    support,score=statistic(who,dt)
    joint=history(set(who),[],[set(np.flatnonzero(support))])
    need(joint and support.sum()>=11,'Paired coverage')
    n=len(who);idx=np.flatnonzero(np.isfinite(dt))
    def model(i):
        r=rng(k,i,'diary')
        def z():return r.normal(size=(n,3))
        shifted=r.normal(size=(len(support),3))[who]+np.linspace(-.6,.6,n)[:,None]
        e=z()
        def plant(delta):
            v=e.copy()
            alpha=delta*np.exp(-dt[idx]/120)
            for t,a in zip(idx,alpha):
                v[t]=v[t-1]*a+np.sqrt(1-a*a)*e[t]
            return compare(score(v))
        return [compare(score(z()[r.permutation(n)])),compare(score(z()+shifted)),*[plant(dose)for dose in DOSES]]
    return bank(d,k,model,180,DOSES,start=rec['args'][1]if len(rec['args'])==2 else None)
