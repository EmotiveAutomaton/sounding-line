"""NW. Person-held paired score controls, with positive and negative halo.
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
from .week21_run import sha,need,LOCAL
FILES=bank.FILES
HUMAN=False
PEAK=1
DOSES=(.15,.25,.40)

def review(args):
    k=args[0]
    need(k in ('0046','winczewski'),'No independent worker frame')
    check=bank.receipt('bind-streams')['checks'][k]
    if k=='0046':
        need(check['frame']['floor'] and check['rows']==21521,'Respondent coverage')
        bank.verify_product('bind-streams','0046.npy')
    else:need(check['metadata']==['held'],'Couples source')
    return dict(**bank.review_slice(args),bind=sha(LOCAL/'bind-streams/BLOCK_DONE.json'),
                cluster='dyad' if k=='winczewski' else 'respondent')

def fit(X,Y,tr,te):
    A=X[tr];scale=A.std(0).clip(.05)
    reg=np.diag(scale**2*.02*len(A));reg[0,0]=0
    beta=np.linalg.solve(A.T@A+reg,A.T@Y[tr])
    return X[te]@beta,beta

def estimate(g,F,X,Y):
    u,v,care,reading,lag,warm,halo=X.T
    one=np.ones(len(u))
    # All three models share context and surface warmth. The equal-weight
    # model has a single coefficient on the sum, not two free slopes.
    base=np.column_stack((one,lag,warm,halo,care,reading,care*reading))
    self_only=np.column_stack((base,u))
    equal=np.column_stack((base,u+v))
    breach=np.maximum(0.,-.5-v)
    gate=care*reading
    main=np.column_stack((base,u,v,breach,care*v,reading*v))
    full=np.column_stack((main,gate*v,-gate*breach))
    gains=np.zeros((len(Y),Y.shape[1],3));theta=[]
    for fold in range(5):
        tr=np.flatnonzero(F[g]!=fold);te=np.flatnonzero(F[g]==fold)
        need(len(te)>0 and len(tr)>full.shape[1],'Insufficient fold')
        pred,b=fit(full,Y,tr,te)
        theta.append(b[-2:])
        var=((Y[tr]-self_only[tr]@fit(self_only,Y,tr,te)[1])**2).mean(0)
        need(np.isfinite(var).all() and min(var)>1.e-9,'Degenerate scale')
        for j,alt in enumerate((self_only,equal,main)):
            p,_=fit(alt,Y,tr,te)
            gains[te,:,j]=((p-Y[te])**2-(pred-Y[te])**2)/(2.*var)
    out=np.zeros((len(F),Y.shape[1],3))
    np.add.at(out,g,gains)
    out/=np.bincount(g)[:,None,None]
    need(np.isfinite(out).all(),'Nonfinite cluster')
    return out,np.mean(theta,axis=0)

def signal(gains,theta):
    std=gains.std(0,ddof=1)
    need((std>1e-12).all(),'Zero variance')
    return ((gains.mean(0)*np.sqrt(len(gains))/std)>student.ppf(.975,len(gains)-1)).all(1),theta.sum(0)>0

def fixture():
    r=bank.rng('NW','fixture')
    g=np.repeat(np.arange(130),3)
    X=r.normal(size=(len(g),7));F=np.arange(130)%5
    y=X[:,0]+2*X[:,1]*X[:,2]*X[:,3]+.01*r.normal(size=len(g))
    gain,coef=estimate(g,F,X,np.column_stack((y,-y)))
    flag,sign=signal(gain,coef)
    return bool(flag.all() and sign.tolist()==[True,False] and
                abs(gain[:,0]-gain[:,1]).max()<1e-10 and abs(coef.sum(1)).max()<1e-10)

def execute(d,rec):
    k=rec['args'][0]
    if k=='0046':g=np.load(bank.verify_product('bind-streams','0046.npy'),allow_pickle=False)
    else:g=np.repeat(np.arange(91),2)
    n=len(g);G=max(g)+1
    f=bank.rng('NW',k,'folds').permutation(G)%5
    def panel(i):
        r=bank.rng('NW',k,i)
        h=r.normal(size=G)[g]
        X=r.normal(size=(n,7))
        if k=='winczewski':X[:,1]=X[np.arange(n)^1,0]
        else:X[:,1]+=.35*X[:,0]
        u,v,c,a,lag,warm,halo=X.T
        warm+=.4*h;halo+=.6*h
        c+=.3*h;a+=.25*h
        y=.55*u+.22*warm+.14*lag+.30*h+r.normal(size=n)
        add=.50*u+.50*v+.25*warm+.15*lag+.25*h+r.normal(size=n)
        q=c*a*(v-np.maximum(0.,-.5-v))
        q=q/q.std()
        responses=np.column_stack([y,add,*[add+dose*q for dose in DOSES]])
        flag,signed=signal(*estimate(g,f,X,responses))
        # Count false calls of either sign, demand the planted direction.
        return [*flag[:2],*(flag[2:]&signed[2:])]
    return bank.run(d,rec,panel,180,DOSES)
