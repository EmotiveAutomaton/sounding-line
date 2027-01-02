"""NU. Held-person bivariate transition controls for separate unipolar traces.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Under the null leakage or polarity errors inflate calls. Under a planted
alternative a weak, missigned or over-shrunk instrument loses recovery.
Require both nulls <=10/200 and sum <=18, nondecreasing recovery and the
registered middle minimum. Incomplete, nonfinite or other failures hold
this arm. No human admission from an engineering test.
"""
import numpy as np
from scipy.stats import t as student
from . import week21_bank as bank
from .week21_run import need,LOCAL,sha

FILES=bank.FILES
HUMAN=False
PEAK=1
DOSES=(.20,.30,.45)

def review(args):
    k=args[0]
    need(k in ('0036','0059','0041'),'Route')
    a=bank.receipt('bind-streams')['checks'][k]
    need(a['channels'] and a['frame']['floor'],'Channel layout')
    path=bank.verify_product('bind-streams',k+'.npy')
    return dict(**bank.review_slice(args),mask=sha(path),clock='ordered responses only',human=False)

def history(g):
    z=np.arange(len(g));cut=np.r_[True,g[1:]!=g[:-1]]
    start=np.maximum.accumulate(z*cut)
    return z-start

def designs(x,y):
    # All predictors are measured before y. A predicts switches from
    # inhibited basins. C requires two elevated prior ticks plus a third.
    z,p,q=x
    one=np.ones(len(z));u,v=z.T
    old=z[:,0]-z[:,1]
    joint=(np.minimum(u,v)>1.).astype(float)
    earlier=(p.min(1)>1.).astype(float)
    baseline=np.column_stack((one,z,p))
    # A jump and a slowly decaying impulse on one signed mood axis.
    mood=np.column_stack((old,p[:,0]-p[:,1],q[:,0]-q[:,1]))
    fade=mood@np.array([1.,.65,.65**2])
    jump=np.maximum(0.,mood[:,1]-old-1.)
    sudden=np.column_stack((baseline,fade,jump,np.minimum(0.,old)))
    inhibit=np.column_stack((baseline,np.tanh(2*old),u*v,(old*(p[:,0]-p[:,1])<0).astype(float)))
    chord=np.column_stack((baseline,np.minimum(u,v),joint,earlier*joint))
    return baseline,sudden,inhibit,chord

def likelihood(train,test,target,held):
    reg=np.eye(train.shape[1])*1.;reg[0,0]=0.
    beta=np.linalg.solve(train.T@train+reg,train.T@target)
    r=target-train@beta
    cov=r.T@r/len(r)+np.eye(2)*1.e-6
    e=held-test@beta
    return -.5*(np.linalg.slogdet(cov)[1]+np.sum((e@np.linalg.inv(cov))*e,axis=1))

def score(trace,g,t,fold):
    need(trace.ndim==2 and trace.shape[1]==2 and np.isfinite(trace).all(),'Require two observed poles')
    ix=np.flatnonzero(t>=3);p=g[ix];out=np.zeros((len(ix),4))
    for j in range(5):
        tr=fold[p]!=j;te=~tr
        y=trace[ix[tr]]
        z=(trace-y.mean(0))/y.std(0).clip(1.e-6)
        target=z[ix]
        X=designs([z[ix-l]for l in (1,2,3)],target)
        for b,m in enumerate(X):
            out[te,b]=likelihood(m[tr],m[te],target[tr],target[te])
    table=np.zeros((len(fold),4));np.add.at(table,p,out)
    count=np.bincount(p,minlength=len(fold))
    need((count>0).sum()>=11,'Support')
    return table[count>0]/count[count>0,None]

def calls(tab):
    d=tab[:,2:,None]-tab[:,None,:2]
    s=d.std(0,ddof=1)
    if not np.all(s>1.e-12):return np.zeros(2,bool)
    return (np.sqrt(len(tab))*d.mean(0)/s>student.ppf(.9875,len(tab)-1)).all(1)

def layout(k):
    raw=np.load(bank.verify_product('bind-streams',k+'.npy'),allow_pickle=False)
    # Artificial traces follow the empirical length distribution, never a
    # made-up elapsed-time series. Actual clock segments still need clearance.
    g=np.sort(raw)
    return g,history(g)

def panel_factory(k,g,t):
    n=len(g);size=int(g.max()+1)
    fold=bank.rng('NU',k,'fold').permutation(size)%5
    ix=[np.flatnonzero(t==j) for j in range(t.max()+1)]
    def panel(i):
        r=bank.rng('NU',k,i)
        halo=.28*r.normal(size=(size,1))[g]
        noise=r.normal(size=(n,2))
        y=noise@np.array([[.58,-.09],[.07,.64]])
        latent=np.zeros(n)
        shock=r.poisson(.08,n)*r.exponential(1.3,n)
        switch=r.random(n)<.14;state=r.choice([-1.,1.],n)
        chord=r.random(n)<.08
        for pos in ix[1:]:
            y[pos]+=y[pos-1]@np.array([[.55,-.08],[-.05,.47]])
            latent[pos]=.78*latent[pos-1]+.17*noise[pos,0]-shock[pos]
            state[pos]=state[pos-1]*np.where(switch[pos],-1,1)
            chord[pos]|=chord[pos-1]&(r.random(len(pos))<.8)
        def test(values):
            # Softplus gives independent nonnegative scales without clipping.
            return calls(score(np.logaddexp(0.,values),g,t,fold))
        result=[test(y+halo).any(),test(latent[:,None]*np.array([1.,-1.])+.38*noise+halo).any()]
        for m,pattern in enumerate((state[:,None]*np.array([1.,-1.]),chord[:,None].astype(float))):
            for dose in DOSES:
                detects=test(y+halo+dose*pattern)
                result.append(detects[m] and not detects[1-m])
        return result
    return panel

def fixture():
    r=bank.rng('fixture-NU')
    g=np.repeat(np.arange(25),21);t=history(g);f=np.arange(25)%5
    x=r.normal(size=(len(g),2))
    a=score(x,g,t,f);b=score(x[:,::-1],g,t,f)
    z=np.arange(12)*.05
    prior=np.array([[2.,2.],[2.,0.],[2.,2.]])
    D=designs([prior,prior,prior],None)
    return bool(np.all((t==0)==(np.arange(len(t))%21==0)) and
                (D[3][:,-1]==[1,0,1]).all() and abs(a[:,0]-b[:,0]).max()<1.e-8 and
                not calls(np.column_stack([z,z,z,z])).any())

def execute(d,rec):
    k=rec['args'][0]
    return bank.run(d,rec,panel_factory(k,*layout(k)),180,DOSES,2)
