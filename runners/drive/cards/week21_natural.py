"""NT synthetic transfer controls at the connected component level.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Under the null leakage or polarity errors inflate calls. Under a planted
alternative a weak, missigned or over-shrunk instrument loses recovery.
Require both nulls <=10/200 and sum <=18, nondecreasing recovery and the
registered middle minimum. Incomplete, nonfinite or other failures hold
this arm. No human admission from an engineering test.
"""
import numpy as np
from . import week21_bridge as bridge,week21_bank as bank
from .week21_bridge import nuisance,simplex,support,call,transfer,DOSES
from .week21_run import need,sha,LOCAL,freeze
FILES=bridge.FILES+['week21_bridge.py']
HUMAN=False
PEAK=2

def population(k):
    need(k in ('ami','icsi'),'Unknown target')
    tag=k+'-components'
    o=bank.receipt(tag)
    g=np.load(bank.verify_product(tag,'components.npy'),allow_pickle=False)
    n=len(set(g))
    need(len(g)==o['assigned']==(288 if k=='ami' else 468) and n==o['components'] and n>=11,'Independent components')
    return n

def review(args):
    k=args[0]
    return dict(**bank.review_slice(args),inventory=sha(LOCAL/(k+'-components')/'BLOCK_DONE.json'),
                groups=population(k),layout='equal simulated panels per component',human_admission=False)

def panel(k,i,n):
    r=bank.rng('NT',k,i)
    # Vary full-dimensional K-1 cloud size, without looking up a fitted W20 model.
    K=(3,5,6,8,10,12,15,20)[i%8]
    N=max(1000,n*10)
    word=np.arange(N)%200
    b=r.normal(size=(K-1,K-1))/np.sqrt(K-1)
    base=r.normal(size=(N,K-1))@b+.4*r.normal(size=(N,K-1))
    carrier=r.normal(size=(200,4))@r.normal(size=(4,K-1))*.25
    p=simplex(base+carrier[word])
    fp=support(p,r)
    leak=nuisance(n,r)
    # Matched timing and meter strata. Distinct synthetic speakers share
    # the design of turns but differ in lexical content.
    m=max(12,800//n)
    g=np.repeat(np.arange(n),m);L=len(g)
    folds=r.permutation(n)%5
    text=r.normal(size=(L,32))
    text[:,0]=np.tile(np.linspace(-1.,1.,m),n)
    text[:,:8]*=1.8
    v=text[:,8:]@r.normal(size=(24,K))/np.sqrt(24)
    voice=np.exp(v+.15*r.normal(size=v.shape))
    voice/=voice.sum(1,keepdims=True)
    p0=voice@r.normal(size=K);p0=(p0-p0.mean())/p0.std()
    response=.1*text[:,0]+r.normal(size=L)+.18*r.normal(size=n)[g]
    y=np.column_stack([response+dose*p0 for dose in DOSES])
    # Move entire voices within the fold so no train/test audio is exchanged.
    partner=np.empty(n,dtype=int)
    for f in range(5):
        idx=np.flatnonzero(folds==f)
        need(len(idx)>1,'No stranger')
        partner[idx]=np.roll(idx,1)
    need((partner!=np.arange(n)).all(),'Self yoke')
    yoked=voice[partner[g]*m+np.arange(L)%m]
    alarm=call(transfer(text,yoked,y[:,[1]],g,folds))[0]
    planted=call(transfer(text,voice,y,g,folds))
    return [fp,alarm,*planted],leak

def fixture():
    return bridge.fixture() and all(len(set(np.arange(m)%5))==5 for m in (11,32))

def execute(d,rec):
    k=rec['args'][0];values=[]
    def single(i):
        flag,leak=panel(k,i,rec["parameters"]["groups"])
        need(np.isfinite(leak).all(),'Invalid leakage')
        values.append(leak.tolist())
        return flag
    out=bank.run(d,rec,single,180,DOSES)
    p=d/'work/leakage.json';freeze(p,values)
    out.update(leakage=sha(p),peak=np.max(values,axis=0).tolist())
    out['leakage_gate']=bool(max(out['peak'][1:])<.15)
    out['eligible']=out['eligible'] and out['leakage_gate']
    return out
