"""Stage 15 Week 22, OS–OX. Blinded controls only.
DESIGN CHECK (2027-01-01)
Lessons read: LESSONS §§2–5, CONTROLS §6.
Gates, null/alternative/direction:
Under the null leakage inflates apparent detection in either direction.
Under the alternative missing support attenuates true effects towards zero.
Demand low false calls and high recovery separately before using a test.
Verdict bands per arm, exhaustive:
Withhold incomplete coverage, more than 10 calls per null or 18 combined,
or fewer than 185 mid-dose detections. Controls never grant release.
"""
import numpy as np
from . import week22_bank as b, week22_leak as leak, week22_stats as st, week20_source as src
from .week22_bank import need, rng, sha

HUMAN=False
PEAK=2
FILES=['week22_stats.py','week22_leak.py','week20_frames.py']+src.BASE

def review(args):
    k,=args
    need(k in ('c1','urai'),'Trial scope')
    return dict(source=k,layout=sha(leak.design(k)),arm='signed decision bias only',
                panels=200,plant=.30,unit='respondent',score='out-of-fold squared error, signed choice',
                variance='unavailable for binary choices',primary=False)

def design(s,win,prev,low,ev):
    # Positive means repeat the previous choice after a win or switch after a loss.
    pos=prev*win
    neg=-prev*(1-win)
    return np.column_stack([np.ones(len(s)),s,ev,low,low*s,low*ev,win,pos,neg,low*neg,low*pos])

def estimate(g,f,x,y):
    # Predict the signed response, with an equal-weight score for each subject.
    # Sufficient statistics permit exact subtraction of a held fold.
    score=np.empty((g.max()+1,y.shape[1],4))
    z=np.column_stack([x,y])
    order=np.argsort(g,kind='stable')
    blocks=np.split(order,np.bincount(g).cumsum()[:-1])
    gram=np.stack([(z[t].T@z[t])/len(t) for t in blocks])
    folds=f[np.array([t[0] for t in blocks])]
    need(np.array_equal(folds[g],f) and len(set(folds))==5,'Whole-person folds')
    for j in range(5):
        te=folds==j
        a=gram[~te].mean(0)
        errors=[]
        for n in [9,10,11]:
            b0=a[:n,:n]
            need(np.linalg.matrix_rank(b0)==n,'Nonidentifiable')
            coef=np.linalg.solve(b0,a[:n,11:])
            pred=np.vstack([-coef,np.zeros((11-n,y.shape[1])),np.eye(y.shape[1])])
            errors.append(((gram[te]@pred)*pred).sum(1))
        # Held-cluster influence of the two interaction slopes.
        gradient=np.linalg.solve(b0,np.eye(11))[-2:]
        step=-gradient@(gram[te,:11]@pred)
        score[te,:,:2]=(coef[-2:]+step).transpose(0,2,1)[:,:,::-1]
        score[te,:,2:]=np.stack([v-errors[-1] for v in errors[:-1]],axis=2)
    need(np.isfinite(score).all(),'Trial estimates')
    return score

def panel(k,i,g,f,treat,stress=False):
    r=rng('decision-only',k,i)
    n=len(g)
    low=treat if treat is not None else r.uniform(-1.,1.,n)
    win=r.random(n)<.70
    prev=r.choice([-1.,1.],n)
    s=r.choice([-1.,1.],n)
    ev=s*r.uniform(0,1,n)
    x=design(s,win,prev,low,ev)
    bias=.05*r.normal(size=g.max()+1)[g]
    base=.08*s+.5*ev+.10*low-.1*ev*low+.05*x[:,7]+.06*x[:,8]+bias
    # Both adverse worlds contain scale drift, one also contains loss persistence.
    noise=r.standard_t(5,n) if stress else r.normal(size=n)
    latent=base+noise*np.exp(.12*low)
    y=np.column_stack([latent+.30*x[:,-2],latent,latent+.30*x[:,-2:].sum(1)])
    vals=estimate(g,f,x,np.where(y>0,1.,-1.))
    return leak.detect(vals)

def fixture():
    r=rng('choice-layout')
    g=np.repeat(np.arange(20),150)
    cond=r.normal(size=len(g))
    z=design(r.choice([-1.,1.],len(g)),r.random(len(g))<.7,
             r.choice([-1.,1.],len(g)),cond,r.normal(size=len(g)))
    need(np.all(z[:,7]*z[:,8]==0),'Overlapping signs')
    v=estimate(g,st.folds(g,'fixture'),z,(z[:,10]-.6*z[:,9])[:,None])
    need(np.max(abs(v[:,0,:2]-np.array([1.,-.6])))<1.e-12,'Trial slopes')
    return st.fixture() and b.fixture()

def execute(d,rec):
    k=rec['args'][0]
    g,dt,treat=leak.prior_rows(k)
    fold=st.folds(g,'bias-'+k)
    return b.bank(d,'decision-'+k,['loss-only','scale','both'],lambda i:panel(k,i,g,fold,treat),
                  2,dict(**rec['parameters'],records=len(g),people=len(set(g))))
