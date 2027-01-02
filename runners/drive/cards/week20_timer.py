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
PEAK=2
HUMAN=False
DOSES=(.20,.30,.45)
def review(args):
    need(args in [['rt'],['rt','rt01']],'Route')
    return dict(bind=admissible('rt'),key=completed('timer01')['checks']['rt']['key'])
def demean(v):
    return v-v.mean(0)-v.mean(1,keepdims=True)+v.mean()
def slope(x,y):
    r=demean(x);q=demean(np.abs(x));v=demean(y)
    def partial(z,c):
        a=np.sum(c*c,axis=1,keepdims=True)
        return z-c*((z*c).sum(1,keepdims=True)/np.maximum(1e-10,a))
    # Respondent-level linear drift across the published presentation order.
    order=np.arange(50).reshape(10,5).T[[0,3,1,2,4]].ravel()[None,:]-24.5
    q=partial(q,order);v=partial(v,order);r=partial(r,order)
    q=partial(q,r)
    return (q*v).sum(1)/np.maximum((q*q).sum(1),1.e-10)
def fixture():
    x=rng('timer fixture').integers(-2,3,size=(120,50)).astype(float)
    return baseline() and bool(np.max(abs(slope(x,.8*np.abs(x)+2*x+np.arange(50))-.8))<1e-9)
def execute(d,rec):
    need(completed('timer01')['checks']['rt']['n']>=100000,'Frame')
    def model(i):
        r=rng('timer',i)
        # 100,000 respondent trajectories. Column projection and signs use
        # the exact item order. No raw timer is opened by the control.
        n=100000
        x=r.integers(-2,3,size=(n,50),dtype=np.int8).astype(float)
        b=r.normal(size=(n,1));pos=np.arange(50)[None,:]/50
        v=r.normal(size=x.shape)+b+r.normal(size=(1,50))
        q=v+r.normal(size=(n,1))*pos+.18*x
        first=slope(x,v);second=slope(x,q)
        shift=slope(x,np.abs(x))
        return [compare(first),compare(second),*[compare(second+delta*shift) for delta in DOSES]]
    return bank(d,'rt',model,180,DOSES,start=rec['args'][1] if len(rec['args'])==2 else None)
