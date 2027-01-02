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
from scipy.special import expit
from . import week22_bank as b, week22_stats as st
from .week22_bank import need,rng

HUMAN=False
PEAK=1
FILES=['week22_stats.py']

def review(args):
    need(args==['isear'],'Tears control')
    return dict(layout=[1096,7],positive='joy',rage='anger',
                worlds=['sadness_only','arousal_only','surrender_gate','blocked_striving'],
                population='synthetic ideal item layout, no implication that observed surveys contain the constructs')

def evaluate(g,f,sad,arousal,importance,strive,guard,positive,rage,blocked,y):
    surrender=importance*(1-strive)
    intercept=np.ones(len(g))
    # Both rival gains and incremental interaction over matched main effects.
    simple=np.column_stack([intercept,sad,strive])
    raw=np.column_stack([intercept,arousal,importance])
    base=np.column_stack([simple,arousal,importance,guard])
    full=np.column_stack([base,surrender,guard*surrender])
    scores=st.cv_logit([simple,raw,base,full],y,f)
    delta=scores[:,:,-1:]-scores[:,:,:-1]
    signs=st.logistics(full,y)[-2:]
    verdict=(signs[0]>0)&(signs[1]<0)
    blocks=[]
    for ok in (np.ones(len(g),bool),positive):
        ids=np.unique(g[ok],return_inverse=True)[1]
        gains=st.mean(ids,delta[ok])
        verdict&=st.ztest(gains).all(1)
        blocks.append(gains)
    # A positive striving slope would disconfirm pure surrender in blocked anger.
    h=rage&blocked
    need(len(np.unique(g[h]))>=11,'Blocked anger support')
    X=np.column_stack([intercept,importance,arousal,guard,strive])[h]
    beta=st.logistics(X,y[h])
    prob=expit(X@beta)
    # Whole-person scores for the prespecified opposite direction.
    scores=[]
    for j,pr in enumerate(prob.T):
        info=(X.T*(pr*(1-pr)))@X+.01*np.diag([0,1,1,1,1])
        wt=np.linalg.solve(info,np.eye(len(info))[-1])
        ind=(X@wt)*(y[h,j]-pr)
        influence=np.bincount(np.unique(g[h],return_inverse=True)[1],weights=ind)
        scores.append(float(np.linalg.norm(influence)))
    return verdict,beta[-1],np.array(scores),blocks

def panel(i):
    r=rng('OV',i)
    g=np.repeat(np.arange(1096),7)
    f=st.folds(g,'OV')
    j=np.arange(len(g))%7
    joy,sad,rage=j==0,j==1,j==2
    important,a,drive,guard,obstacle=r.uniform(size=(5,len(g)))
    baseline=-2+.3*r.normal(size=1096)[g]
    gate=important*(1-drive)
    rival1=baseline+1.4*sad-.7*drive
    rival2=baseline+1.2*a+.5*important
    plant=baseline+.6*sad+.35*a+5.*gate*(1-.85*guard)
    blocked=obstacle>.4
    opposing=plant+np.where(rage&blocked,6*(drive-.5),0.)
    prob=expit(np.column_stack([rival1,rival2,plant,opposing]))
    y=1.*(r.uniform(size=(len(g),1))<prob)
    flag,slope,se,_=evaluate(g,f,sad,a,important,drive,guard,joy,rage,blocked,y)
    return [*flag[:3],slope[3]>1.96*se[3],slope[2]<-1.96*se[2]]

def fixture():
    x=np.column_stack([np.ones(100),np.linspace(-2,2,100)])
    u=np.array([[-1.,.5],[.7,-.6]])
    y=expit(x@u)
    return b.fixture() and st.fixture() and bool(np.max(np.abs(st.logistics(x,y)-u))<.001)

def execute(d,rec):
    out=b.bank(d,'OV',['sad','arousal','surrender','blocked_reverse','blocked_forward'],
               panel,2,rec['parameters'])
    out['mechanism_qualified']=bool(out['qualified'] and min(out['counts'][3:])>=185)
    return out
