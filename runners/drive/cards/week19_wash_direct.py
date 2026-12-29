"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""

"""WASH direct shift, serial slope, feedback carry and uncertainty controls."""
from .week19_run import need,now,read,sha,atomic,freeze,LOCAL
from . import week19_wash_exact as base, week19_wash as wash
from .week19_kernel import rng
import numpy as np
PEAK=2
HUMAN=False
FILES=base.FILES+['week19_wash_exact.py','../../../docs/design/stage-15/week19/WASH_DIRECT.md']
LABELS={'c1':['tonic','serial'],'urai':['decision','feedback','carry']}
def review(args):
    src,=args
    return dict(source=src,endpoints=LABELS[src],prior=base.review(args),support=sha(LOCAL/('wash-local-'+src)/'STRUCTURE.json'))
def z(x):return (x-x.mean())/max(float(x.std()),1.e-10)
def coefficient(terms,x,y,method):
    a,b=wash.project(np.column_stack(terms),np.column_stack([x,y]),method).T
    need(a@a>1.e-10,'No variation')
    return a@b/(a@a)
def estimates(src,groups,signals,method='qr'):
    pupil,phase,rt,evidence,hist,correct,y,feedback,uncertainty=signals
    out=[]
    for ids,t,m in groups:
        common=[np.ones(len(ids)),t,t*t,z(rt[ids])]
        if src=='c1':
            serial=coefficient(common+[m,evidence[ids],correct[ids],z(pupil[ids])],
                               hist[ids],y[ids],method)
            out.append([pupil[ids].mean(),serial])
        else:
            tonic=z(pupil[ids])
            u=z(uncertainty[ids])
            nuisance=common+[tonic,z(pupil[ids-1]),z(pupil[ids-2])]
            first=[coefficient(nuisance,u,z(a[ids]),method)for a in (phase,feedback)]
            last_t=z(pupil[ids-1])
            last_f=z(feedback[ids-1])
            carry=coefficient(nuisance+[hist[ids],correct[ids],evidence[ids],last_f,
                           z(uncertainty[ids-1]),z(rt[ids-1])],last_t*last_f,y[ids],method)
            out.append([*first,-carry])
    a=np.array(out)
    return (a[1::2]-a[::2])*np.array([1.,-1.]) if src=='c1'else a
def generate(data,src,i,world):
    q=rng('direct19',src,i,world)
    p=data['people'];n=len(p)
    starts=np.flatnonzero(np.r_[True,np.diff(data['runs'])!=0])
    sizes=np.diff(np.r_[starts,n])
    run=data['runs']
    t=(np.arange(n)-starts[run])/sizes[run]-.5
    h=q.choice([-1.,1.],n);prior=q.choice([0.,1.],n)
    x=q.normal(size=n)
    u=-abs(x)
    k=np.arange(1,161)
    impulse=.87**k-.51**k
    slow=np.convolve(q.normal(size=n),impulse)[:n]/np.linalg.norm(impulse)
    practice=np.linspace(0,1,n)
    # Session-order drift within each person rather than across the roster.
    onset=np.flatnonzero(np.r_[True,np.diff(p)!=0])
    practice=(np.arange(n)-onset[p])/np.diff(np.r_[onset,n])[p]-.5
    b=slow+.25*t+.13*practice+q.normal(size=p.max()+1)[p]
    rt=np.exp(.25*slow+.3*q.normal(size=n))
    a=.5*rt+.2*b+q.normal(size=n)
    f=.25*rt+.2*b+q.normal(size=n)
    y=.3*rt+.2*practice+.1*t+.2*x+.24*h+.28*data['mapping']+q.normal(size=n)
    if world=='shift':
        delta=1+(q.random(len(starts))*(sizes-1)).astype(int)
        use=starts[run]+(np.arange(n)-starts[run]+delta[run])%sizes[run]
        b,a,f=b[use],a[use],f[use]
    return b,a,rt,x,h,prior,y,f,u
def planted(data,src,a,dose):
    b,p,rt,x,h,c,y,f,u=a
    if src=='c1':
        drug=data['drug']
        return b+dose*drug,p,rt,x,h,c,y-dose*drug*h,f,u
    trial=z(u)
    feedback=f+dose*trial
    return b,p+dose*trial,rt,x,h,c,y-dose*np.roll(z(b)*z(feedback),1),feedback,u
def fixture():
    t=np.arange(33,dtype=float);a=np.cos(t)
    y=2*a-.5*t
    need(abs(coefficient([t,t],a,y,'qr')-2.)<1e-10,'Repeated columns')
    return base.fixture()
def passes(x):
    return max(x[:2])<=10 and sum(x[:2])<=18 and x[2]<=x[3]<=x[4] and x[3]>=180
def execute(d,rec):
    src,=rec['args']
    data=base.bind(src)
    group=base.prepare(data,src)
    need(read(LOCAL/('wash-local-'+src)/'STRUCTURE.json')['support']==int(data['valid'].sum()),'Mask drift')
    freeze(d/'STRUCTURE.json',dict(parent=rec['parameters']['support'],people=wash.SHAPE[src][0],support=int(data['valid'].sum())))
    counts=np.zeros((len(LABELS[src]),5),int)
    for i in range(200):
        calls=[]
        for world in ('drift','shift','plant'):
            a=generate(data,src,i,world)
            for dose in (wash.DOSES if world=='plant'else (0.,)):
                b=planted(data,src,a,dose)
                scores=estimates(src,group,b)
                if i==0:need(np.max(abs(scores-estimates(src,group,b,'svd')))<1.e-8,'Fit parity')
                decision=[]
                for v in scores.T:
                    _,lo,hi=wash.interval(v,rng('direct',src,i,world))
                    decision.append(int(lo>0 or (dose==0 and hi<0)))
                calls.append(decision)
        row=np.array(calls).T
        counts+=row
        freeze(d/'work'/f'{i:04d}.json',dict(panel=i,calls=row.tolist()))
        if i%4==3:atomic(d/'STEP.json',dict(at=now(),source=src,completed=i+1))
    return dict(human_fold=False,release=False,counts=counts.tolist(),structure=sha(d/'STRUCTURE.json'),
               ledger=[sha(d/'work'/f'{i:04d}.json')for i in range(200)],
               admitted=[label for label,n in zip(LABELS[src],counts.tolist())if passes(n)])
