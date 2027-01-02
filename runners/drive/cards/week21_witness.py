"""W21-CHECK21 numerical witnesses. Constructed data only on W.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null a tied ranking or changed support can create false calls.
Under the alternative dropped controls can conceal a true difference.
The failure direction is false support from conflating fixture parity, a
recount, and real-data replay. Keep those outputs separate.
Verdict bands per arm, exhaustive:
Every finite witness below 1e-8 and identical boundaries or hold.
No study admission, real outcome loading or publication.
"""
from pathlib import Path
import numpy as np
from . import week21_second as alt, week21_bank as bank
from . import week21_care as care,week21_bridge as bridge,week21_negotiation as nego
from . import week21_model as model,week21_oscillate as osc,week21_scrub as scrub
from . import week21_stable_behavior as wash,week21_behavior_replay as audit
from .week21_run import need,sha,LOCAL,DESIGN,atomic,now
HUMAN=False
PEAK=2
FILES=sorted(set(sum([m.FILES+[Path(m.__file__).name] for m in
                     (care,bridge,nego,model,osc,scrub,wash,audit)],[])+['week21_second.py']))
def family(p):
    order=np.argsort(p,kind='stable')
    out=np.empty(5)
    out[order]=np.minimum(1.,np.maximum.accumulate(np.asarray(p)[order]*np.arange(5,0,-1)))
    return out

def fixture():
    for p in ([.01,1.,1.,1.,1.],[.025,.035,.002,.025,.8],[.45,.4,.3,.2,.1],[0.,0.,1.,1.,.5]):
        need(np.array_equal(family(p),alt.adjust(p)),'Holm ties or positions')
    vs=set(range(44));a=set(range(22))
    need(alt.partitions(vs,[a],[vs])==(22,2),'Universal')
    need(alt.partitions(vs,[a],[set(range(11,33))])==(11,4),'Boundary')
    return alt.partitions(vs,[a],[set(range(10,33))])==(10,4)

def compare(x,y):
    x,y=np.asarray(x),np.asarray(y)
    need(x.shape==y.shape and x.size and np.isfinite(x).all() and np.isfinite(y).all(),'Shape or nonfinite')
    return float(np.max(abs(x-y)))

def witness(index):
    rng=bank.rng('R4','independent',index)
    delta={}
    n=90
    ix=np.repeat(np.arange(10),10)
    sg=np.tile([1.,-1.],50)
    ref=rng.random((n,100))>.05,sg,ix,rng.random((n,6))>.09,rng.permutation(n)%5
    x,y,z=model.draw(ref,rng,index%2==0)
    grid=[y,y+z*.25]
    shams=model.shams(ix,sg)
    delta['traits']=compare(alt.traits(x,grid,ref,shams),model.panels(x,grid,ref,shams))
    g=np.repeat(np.arange(30),12);f=rng.permutation(30)%5
    tr=rng.normal(size=(len(g),32))
    voice=bridge.simplex(rng.normal(size=(len(g),4)))
    scores=rng.normal(size=(len(g),3))
    args=tr,voice,scores,g,f
    delta['transfer']=compare(bridge.transfer(*args),alt.speech(*args))
    ref=bridge.simplex(rng.normal(size=(240,5)))
    a=bridge.support(ref,np.random.default_rng(index));b=alt.concentration(ref,np.random.default_rng(index))
    need(a==b,'Held-tick decision')
    carrier=rng.normal(size=(len(g),4));script=np.eye(5)[g%5]
    _,ladder=scrub.ladder(tr,carrier,script)
    delta['erasure']=max(compare(ladder[2],alt.carrier(tr,carrier)),compare(ladder[3],alt.carrier(tr,np.c_[carrier,script])))
    dynamic=np.logaddexp(0.,rng.normal(size=(len(g),2))),g,np.tile(np.arange(12),30),f
    delta['oscillate']=compare(osc.score(*dynamic),alt.dynamics(*dynamic))
    x=rng.normal(size=(len(g),7))
    first,coef=care.estimate(g,f,x,scores)
    second,slope=alt.partner(g,f,x,scores)
    delta['care']=max(compare(first,second),compare(coef,slope))
    x[:,6]=np.maximum(0.,-.5-x[:,1]);x[:,4]=x[:,2]>0.
    a,b=nego.estimate(x,scores,g,f[g])
    gain,theta=alt.partner(g,f,x,scores,True)
    flag=(gain.mean(0)>alt.student.ppf(.975,len(f)-1)*gain.std(0,ddof=1)/np.sqrt(len(f))).all(1)
    need(np.array_equal(a,flag) and np.array_equal(b,(theta>0).all(0)),'Negotiation signs')
    mask=np.ones(55,bool);mask[25]=False
    blocks=[]
    for j in range(45):
        v=np.column_stack([rng.choice([-1.,1.],55),rng.integers(2,size=55),rng.integers(2,size=55),rng.normal(size=55)])
        v[25]=0
        blocks.append(v)
    packed=np.concatenate(blocks)
    x,c,m=wash.estimate(wash.design([mask]*45),*packed.T)
    copied=packed.copy()
    copied[mask.tolist()*45,2]=1-copied[mask.tolist()*45,2]
    y,k,l=audit.fit(audit.matrix(np.split(copied,45)),np.arange(15))
    need(np.array_equal(m,l),'Run masks')
    delta['wash']=max(compare(x,y),abs(float(c-k)))
    return delta
def review(args):
    need(args==['synthetic'],'Only constructed witnesses')
    return dict(cases=12,scope='synthetic only',roster=sha(DESIGN/'REGISTRATION.json'))
def execute(d,rec):
    values=[]
    for i in range(rec['parameters']['cases']):
        values.append(witness(i))
        atomic(d/'STEP.json',dict(at=now(),completed=i+1,expected=12))
    errs={k:max(row[k]for row in values)for k in values[0]}
    need(max(errs.values())<1e-8 and fixture(),'Witness drift')
    return dict(maxima=errs,agreement=True,generated_inputs=12,real_replay=False,products={},release=False,human_fold=False)
