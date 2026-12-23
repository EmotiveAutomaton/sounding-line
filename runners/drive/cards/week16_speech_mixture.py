"""Person-cluster fallback descriptions for SPEECH-3. No recovery or retention decision.
DESIGN CHECK (2026-12-22)
Lessons read: LESSONS sections 2 through 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null, a new proxy has zero
incremental signal and crossing respondents can create a false positive
by inflating its held score. Under the alternative, ignoring censoring can
yield a false negative by masking a genuine difference in slopes.
The leakage bias points in the positive direction, while loss of censored
responses biases power in the negative direction. Require disjoint
training people and a complete held score under both.
The scale derivative must match finite differences for every person.
The synthetic nonzero slopes must recover both planted signs.
Verdict bands per arm, exhaustive: fail a broken fit. Otherwise describe
joint held scores and weights under the original failed component screen.
"""
from hashlib import sha256
import numpy as np
from scipy.optimize import minimize

from . import week16_diary_integral as integral, week16_bank as bank
from .week15 import require


class Sample:
    """One row per prompted answer, in contiguous blocks of whole people."""
    def __init__(self,x,y,lengths):
        self.x=np.asarray(x,dtype=float)
        self.y=np.asarray(y,dtype=float)
        self.n=np.asarray(lengths,dtype=int)
        self.starts=np.r_[0,self.n.cumsum()]
        require(self.x.ndim==2 and self.y.shape==(len(self.x),) and np.all(self.n>0)
                and self.starts[-1]==len(self.x) and (self.y>=0).all()
                and np.isfinite(self.x).all() and np.isfinite(self.y).all(),'Invalid diary layout')
        self.pos=(self.y>0).astype(float)
        z=np.zeros_like(self.y)
        # Positive residuals enter as X theta - y / sigma. At the floor
        # y is zero, so the censoring argument is exactly X theta.
        self.pack=(self.starts,z,1-self.pos,self.pos,z,z)

    def subset(self,people,columns):
        rows=np.repeat(people,self.n)
        return Sample(self.x[rows][:,columns],self.y[rows],self.n[people])

    def reduce(self,v):
        return np.add.reduceat(v,self.starts[:-1],axis=0)

    def evaluate(self,p):
        c=np.exp(p[-2])
        # Outcomes affect the density only. The conditional mean is a
        # function of X and the training parameters alone.
        eta=self.x@p[:-2]-self.y*c
        ll,g,s=integral.marginal(*self.pack,eta,np.exp(p[-1]),.125,NODES,WEIGHTS)
        ll+=self.reduce(self.pos)*p[-2]
        columns=np.column_stack((self.x*g[:,None],self.pos-self.y*c*g))
        return ll,np.column_stack((self.reduce(columns),s))


NODES,_prob=np.polynomial.hermite_e.hermegauss(7)
WEIGHTS=np.log(_prob/np.sqrt(2*np.pi))+.5*NODES**2
RIVALS=('threat','stress','two')


def fit(sample):
    def obj(p):
        v,g=sample.evaluate(p)
        return -v.mean(),-g.mean(axis=0)
    n=sample.x.shape[1]
    init=np.r_[np.zeros(n),0.,np.log(.5)]
    opt=minimize(obj,init,jac=True,method='L-BFGS-B',
                 bounds=[(None,None)]*n+[(-5.,4.),(-7.,3.)],
                 options=dict(maxiter=300,maxls=60,ftol=1.e-12,gtol=1.e-6))
    require(opt.success and np.isfinite(opt.fun) and np.isfinite(opt.x).all()
            and np.max(np.abs(opt.jac))<.001,'Diary convergence')
    return opt.x


def slopes(p):
    return p[1:-2]*np.exp(-p[-2])


def information(sample,p):
    def gradient(v):
        return sample.evaluate(v)[1].sum(axis=0)
    h=1.e-5
    H=np.column_stack([(gradient(p-d)-gradient(p+d))/(2*h) for d in np.eye(len(p))*h])
    require(np.allclose(H,H.T,rtol=1e-4,atol=1.e-4) and np.linalg.eigvalsh((H+H.T)/2).min()>1.e-6,
            'Unidentified slope uncertainty')
    jac=np.eye(len(p))[1:-2]*np.exp(-p[-2])
    jac[:,-2]=-slopes(p)
    return np.linalg.solve((H+H.T)/2,jac.T)


def split(label,ids):
    return np.asarray([int(sha256(('W16|'+label+'|'+str(k)).encode()).hexdigest(),16)%5 for k in ids])


def train_models(sample,fold):
    require(fold.shape==sample.n.shape and set(fold)==set(range(5)),'Person folds')
    # First two columns after the intercept are threat and sadness.
    # Stress always comes last. These same columns are used in every fold.
    cols=[list(range(sample.x.shape[1])),[0,1],[0,sample.x.shape[1]-1],[0,1,2]]
    return [[(c,fit(sample.subset(fold!=j,c))) for c in cols] for j in range(5)]


def score(sample,fold,models):
    held=np.full((len(fold),4),np.nan)
    for j,collection in enumerate(models):
        test=fold==j
        for i,(cols,param) in enumerate(collection):
            held[test,i]=sample.subset(test,cols).evaluate(param)[0]
    require(np.isfinite(held).all(),'Incomplete held predictions')
    return held[:,[0]]-held[:,1:]


def bootstrap(label,matrix):
    """Use the same person draws for estimates which will be differenced."""
    rng=bank.stream('SPEECH-3',label,0)
    return np.vstack([matrix[rng.integers(len(matrix),size=(40,len(matrix)))].mean(axis=1)
                      for _ in range(50)])


def root(matrix):
    e,v=np.linalg.eigh(matrix.T@matrix/len(matrix))
    require(e.min()>-1.e-9,'Covariance support')
    return np.sqrt(np.maximum(e,0.))[:,None]*v.T


def worlds(sample,label,index):
    values=np.column_stack([sample.x[:,1:],sample.y])
    means=sample.reduce(values)/sample.n[:,None]
    local=np.repeat(means,sample.n,axis=0)
    n,p=values.shape
    row=bank.stream('SPEECH-3',label+' smooth',index)
    shift=row.normal(size=means.shape)@root(local-values.mean(axis=0))
    gaussian=values.mean(axis=0)+np.repeat(shift,sample.n,axis=0)+row.normal(size=(n,p))@root(values-local)
    r=bank.stream('SPEECH-3',label+' noise',index)
    z=r.normal(size=(n,p))@np.linalg.cholesky(1.1*np.eye(p)-.1).T
    noisy=values+.3*z*values.std(axis=0)
    for m in (gaussian,noisy):
        yield Sample(np.column_stack([np.ones(n),m[:,:-1]]),np.maximum(m[:,-1],0.),sample.n)


def describe(sample,fold,label,draw_label,progress):
    p=fit(sample)
    inverse=information(sample,p)
    base=slopes(p)
    models=train_models(sample,fold)
    gains=score(sample,fold,models)
    value=np.r_[base,gains.mean(axis=0)]
    scores=sample.evaluate(p)[1]@inverse
    weights=base+(scores-scores.mean(axis=0))*len(scores)
    draws=bootstrap(draw_label,np.column_stack([weights,gains]))
    screens=[]
    for i in range(-3,200):
        pair=[]
        for test in worlds(sample,label,i):
            slope=base+test.evaluate(p)[1].sum(axis=0)@inverse
            pair.append(np.r_[slope,score(test,fold,models).mean(axis=0)])
        require(np.isfinite(pair).all(),'Invalid rival panel')
        if i<0:
            continue
        screens.append(pair)
        if i%10==9:
            progress(label,i+1)
    return value,draws,np.asarray(screens)


def check():
    rng=np.random.default_rng(103)
    n=np.full(80,8)
    x=np.column_stack([np.ones(n.sum()),rng.normal(size=(n.sum(),3))])
    y=np.maximum(0.,x[:,1]-.5*x[:,2]+np.repeat(rng.normal(size=len(n)),n)+rng.normal(size=len(x)))
    sample=Sample(x,y,n)
    p=fit(sample)
    actual=sample.evaluate(p)[1]
    h=1.e-5
    approx=np.column_stack([(sample.evaluate(p+d)[0]-sample.evaluate(p-d)[0])/(2*h)
                            for d in np.eye(len(p))*h])
    require(np.allclose(actual,approx,atol=1.e-5,rtol=1.e-5) and slopes(p)[0]>.5
            and slopes(p)[1]<-.1 and information(sample,p).shape==(len(p),3),'Censoring gradient')
    return True
