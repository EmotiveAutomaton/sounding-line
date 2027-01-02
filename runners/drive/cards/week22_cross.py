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
from . import week22_model as m, week22_bank as b, week22_transfer as common, week22_schemas as s
from .week22_bank import need, rng

HUMAN=False
FILES=['week22_model.py','week22_transfer.py','week22_schemas.py']+s.FILES
PEAK=2

def layout(k):
    return common.layout() if k=='bri' else m.layout(k)

def review(args):
    need(args in (['bri'],['sun'],['tzjgat'],['c2b']), 'Polarity stream')
    return dict(parent=m.review(args),key=args[0],trials=200,plant=.25,
                nulls=['broad, signed halo and social rotation','opposed sister response across polarity'],
                decision='both directions independently positive with cluster t > 2.8')

def halves(x,ref):
    mask,sg,ix,_,_=ref
    a=np.zeros((len(x),3,2))
    support=np.ones((len(x),3),bool)
    for domain,j in enumerate(m.TEST):
        for pol,k in enumerate([1,-1]):
            for sister in [0,1]:
                sel=(ix==2*j+sister)&(sg==k)
                n=mask[:,sel].sum(1)
                support[:,domain]&=n>0
                a[:,domain,pol]+=(.5-sister)*np.where(mask[:,sel],x[:,sel],0.).sum(1)/n.clip(min=1)
    return a,support

def results(a,support,y,ref):
    # Same person set per direction. No test-set standardization or target selection.
    obs,folds=ref[-2:]
    out=np.zeros((len(a),2))
    hits=np.zeros(len(a),int)
    for j in range(3):
        for t in range(y.shape[1]):
            rows=np.flatnonzero(support[:,j]&obs[:,t])
            for f in range(5):
                tr=rows[folds[rows]!=f]
                te=rows[folds[rows]==f]
                if len(tr)<11 or not len(te):continue
                v=np.column_stack([a[:,j],y[:,t]])
                mu=v[tr].mean(0)
                sd=v[tr].std(0)
                need(sd.min()>1e-10,'Constant item group')
                def prod(idx):
                    z=(v[idx]-mu)/sd
                    return z[:,:2]*z[:,2:]
                out[te]+=prod(tr).mean(0)*prod(te)[:,::-1]
                hits[te]+=1
    ok=hits>0
    return out[ok]/hits[ok,None],ok

def panel(k,i,ref,robust=False):
    r=rng('both-shores',k,i)
    mask,sg,ix,obs,folds=ref
    n=len(mask)
    d,u=r.normal(size=(2,n,5))
    h,style=r.normal(size=(2,n,1))
    base=d[:,ix//2]+.35*style*sg+h*r.uniform(-.30,.30,len(ix))
    side=1-2*(ix%2)
    base+=r.normal(size=mask.shape)*np.where(side>0,.70,1.15)
    j=np.arange(obs.shape[1])
    null=.65*d[:,j%5]+.35*style+.32*u[:,[0,2]][:,j%2]+h*r.uniform(-.35,.35,len(j))+r.normal(size=obs.shape)
    plant=null+.25*u[:,np.array(m.TEST)[j%3]]
    effect=.55*u[:,ix//2]*side
    if robust:
        base+=.22*r.standard_t(4,mask.shape)
        mask=mask&(r.random(mask.shape)>.04)
        ref=(mask,sg,ix,obs,folds)
    def score(x,outcomes):
        if robust:x=np.digitize(x,[-1.4,-.5,.15,.9])
        a,supp=halves(x,ref)
        scores,ok=results(a,supp,outcomes,ref)
        need(len(scores)>=11 and np.isfinite(scores).all(),'Cross-polarity support')
        return np.all(scores.mean(0)*np.sqrt(len(scores))>2.8*scores.std(0,ddof=1))
    return [score(base+effect,null),score(base+effect*sg,plant),score(base+effect,plant)]

def fixture():
    r=rng('polarity-unit')
    ix=np.repeat(np.arange(10),4)
    sign=np.tile([1,-1],20)
    mask=np.ones((150,40),bool)
    ref=(mask,sign,ix,np.ones((150,1),bool),np.arange(150)%5)
    x=r.normal(size=(150,5))[:,ix//2]+r.normal(size=(150,1))*sign
    z=r.normal(size=(150,1))
    a,ok=halves(x+z*(1-2*(ix%2)),ref)
    need(ok.all() and np.max(abs(a-z[:,None]))<1e-12,'Balance')
    pos,allrows=results(a,ok,z,ref)
    a[:,:,0]*=-1
    neg,_=results(a,ok,z,ref)
    need(allrows.all() and np.allclose(neg,-pos) and pos.min()>0,'Sign reversal')
    mask[0]=False
    need(not halves(x,ref)[1][0].any(),'Absent polarity')
    return b.fixture()

def execute(d,rec):
    k=rec['args'][0]
    ref=layout(k)
    return b.bank(d,'cross-'+k,['rotation','sign-reversal','common'],lambda i:panel(k,i,ref),2,
                  rec['parameters'])
