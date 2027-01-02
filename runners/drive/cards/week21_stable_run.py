"""NV two-step run-support repair. Hold complete runs within file. No person join.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Under the null leakage or polarity errors inflate calls. Under a planted
alternative a weak, missigned or over-shrunk instrument loses recovery.
Require both nulls <=10/200 and sum <=18, nondecreasing recovery and the
registered middle minimum. Incomplete, nonfinite or other failures hold
this arm. No human admission from an engineering test.
"""
import csv
from collections import defaultdict
import numpy as np
from scipy.special import expit
from . import week21_bank as bank, week21_bind as bind, week21_wash as wash
from .week21_run import sha, need, LOCAL
HUMAN=False
PEAK=2
FILES=wash.FILES+['week21_twostep.py','../../../docs/design/stage-15/week21/TWOSTEP_LAYOUT.md','week21_wash.py','week21_bind.py']
CLOCK='3adac6fecb05d15f847a8b7ee42cd3081618873d25892eea40bcc4904152390d'
FILES=FILES+['../../../docs/design/stage-15/week21/TWOSTEP_BASIS.md', 'week21_twostep_run.py']
def canonical(temp,drift,full):
    # The column for shock times planning is an exact redundant product.
    need(temp.shape[1]==16 and drift.shape[1]==15 and full.shape[1]==18,'Column order')
    for x in (temp,full):
        need(np.array_equal(x[:,14],x[:,4]+x[:,10]-x[:,6]),'Interaction identity')
    return np.delete(temp,14,axis=1),drift,np.delete(full,14,axis=1)

def stable(x,y,te):
    need(len(wash.cl.identified(x))==x.shape[1],'Unexpected rank loss')
    return wash.ridge(x,y,te)

def review(args):
    need(args[0]=='twostep','Control identity')
    a=bank.receipt('bind-streams')['checks']['twostep']
    need(a['rows']==48951 and a['files']==189 and
         sha(bind.prior.path('open/twostep-planning-ctfzd/CLOCK_CHECKS.json'))==CLOCK,'Trial frame')
    need(not list((LOCAL/'nv-twostep/work').glob('*.json')) and not (LOCAL/'nv-twostep/STEP.json').exists(),'Prior attempt reached scoring')
    return dict(**bank.review_slice(args),failure=sha(LOCAL/'nv-twostep/FAILED.json'),bind=sha(LOCAL/'bind-streams/BLOCK_DONE.json'),
                clock=CLOCK,group='synthetic participant per file, three held runs',admission=False)

def layout():
    src,=bind.base_sources('twostep')
    files=sorted([q for q in src['local_files'] if q['path'].endswith('.csv')],key=lambda q:q['path'])
    runs=[]
    for q in files:
        u=defaultdict(list)
        with bind.prior.pin(q).open(encoding='utf-8-sig',newline='') as f:
            for row in csv.DictReader(f):
                # Read indices and availability, never response values.
                u[row['runID']].append((int(float(row['trialID'])),row['Resp1'].strip().lower() not in {'na','','nan','n/a'}))
        need(len(u)==3,'Run coverage')
        for v in u.values():
            need(np.all(np.diff([i for i,_ in v])==1),'Gap or tied trial')
            runs.append(np.array([ok for _,ok in v]))
    need(len(runs)==567 and sum(map(len,runs))==48951 and sum((~r).sum() for r in runs)==897,'Availability')
    return runs

def frame(runs):
    block=np.repeat(np.arange(len(runs)),list(map(len,runs)))
    mask=np.concatenate(runs)
    pos=np.arange(len(mask));starts=np.maximum.accumulate(np.where(np.r_[True,block[1:]!=block[:-1]],pos,0))
    ordinal=pos-starts
    origins=np.maximum.accumulate(np.where(mask,starts,pos+1))
    age=pos-origins
    prior=pos[:,None]-np.arange(1,7)
    ix=np.flatnonzero(age>=6)
    valid=age[:,None]>=np.arange(1,7)
    need(len(ix)>0 and (block[ix,None]==block[prior[ix]]).all() and mask[prior[ix]].all(),'History reset')
    return block,ordinal,age,prior,ix,valid

def simulator(runs):
    block,j,age,prior,ix,valid=frame(runs)
    n=len(block);who=block//3
    u=2.*j/(np.bincount(block)[block]-1.)-1.
    bins=[np.flatnonzero((j==t)&(age>=0))for t in range(max(j)+1)]
    w=np.exp(-.24*np.arange(6));w/=np.linalg.norm(w)
    long=w[1:]*np.arange(2,7);long/=np.linalg.norm(long)
    rows=block[ix]
    people=who[ix]
    # File/run edges remain impermeable. A run shorter than seven
    # observations has no lag-six risk set, even before omissions.
    counts=np.bincount(rows,minlength=len(runs)).reshape(-1,3)
    folds=np.flatnonzero(counts.sum(axis=0))
    need(len(folds)>=2 and (counts.sum(1)>0).all() and
         (np.count_nonzero(counts,axis=1)>=2).all(),'No independent training block')
    for idx in folds:
        need(counts[:,idx].sum()>20 and counts[:,folds[folds!=idx]].sum()>20,'Fold support')
    def generator(i,world):
        r=bank.rng('NV','twostep',i,world)
        rare=(r.random(n)<.30).astype(float)
        pay=(r.random(n)<.6).astype(float)
        surprise=rare+(1.-pay)
        pressure=.4*u+.25*u*u-.24*u**3
        noise=r.normal(size=n);slow=r.normal(size=n)
        for t in bins[1:]:
            slow[t]=.9*slow[t-1]*(age[t]>0)+.43*slow[t]
        rt=noise+.4*(1.-pay)
        draw=r.random(n)
        def produce(dose):
            y=np.zeros(n);plan=np.zeros(n)
            for t in bins:
                h=y[prior[t]]*valid[t];p=t-1
                mb=(1-2*rare[p])*(2*pay[p]-1.)*h[:,0]
                plan[t]=mb
                sh=surprise[p]*(age[t]>0)
                gain=.24*(sh if world==0 else slow[t])
                logit=(.6*mb+.38*(h@w))*(1.+gain)+pressure[t]+.15*slow[t]
                logit+=.1*rt[p]*(age[t]>0)-.22*(1-pay[p])*h[:,0]-dose*sh*(h[:,1:]@long)
                y[t]=2*(draw[t]<expit(logit))-1
            return estimate(y,plan,surprise,pay,rt,slow,dose==0.)
        return produce

    def estimate(y,plan,surprise,pay,rt,slow,null):
        p=ix-1;h=y[prior[ix]];v=u[ix];s=surprise[p];m=plan[ix];z=slow[ix]
        memory=h@w;older=h[:,1:]@long
        common=np.column_stack((np.ones(len(ix)),v,v*v,v**3,m,memory,h[:,0],s,
                rt[p],(1-pay[p])*h[:,0],s*h[:,0],z,z*m,z*memory))
        a=np.column_stack((common,s*m,s*memory))
        b=np.column_stack((common,z*older))
        full=np.column_stack((a,z*older,-s*older))
        out=np.zeros((len(runs)//3,2));sign=[]
        y0=(y[ix]+1.)/2.
        for r in folds:
            te=rows%3==r;tr=~te
            loss=[]
            for x in canonical(a,b,full):
                pred,c=stable(x[tr],y0[tr],x[te])
                loss.append(np.logaddexp(0.,pred)-y0[te]*pred)
            sign.append(c)
            np.add.at(out,people[te],np.stack([loss[0]-loss[2],loss[1]-loss[2]],axis=1))
        out/=np.bincount(people)[:,None]
        # Both legs must improve. Count null excursions in either direction.
        need(np.isfinite(out).all() and (out.std(0)>1e-12).all(),'Cluster variance')
        return bool(np.min(out.mean(0)*np.sqrt(len(out))/out.std(0,ddof=1))>
                    wash.student.ppf(.975,len(out)-1) and (null or np.mean(sign)>0))
    def panel(i):
        p=generator(i,2)
        return [generator(i,0)(0.),generator(i,1)(0.),*[p(d) for d in wash.DOSES]]
    return panel

def fixture():
    x=np.ones(84,dtype=bool);x[36]=False
    runs=[x.copy() for _ in range(60)]
    _,j,age,_,ix,_=frame(runs)
    if set(j[ix])!=set(range(6,36))|set(range(43,84)):return False
    short=[np.ones(3,dtype=bool) if i%3==0 else v for i,v in enumerate(runs)]
    return bool(wash.fixture() and len(simulator(runs)(0))==len(simulator(short)(0))==5)

def execute(d,rec):
    runs=layout()
    count=np.bincount(frame(runs)[0][frame(runs)[4]],minlength=len(runs))
    bank.freeze(d/'work/LAYOUT.json',dict(rows=sum(map(len,runs)),blocks=len(runs),
                structurally_short=sum(len(v)<7 for v in runs),usable_blocks=int(np.count_nonzero(count)),
                complete_files=int((count.reshape(-1,3).sum(1)>0).sum())))
    return bank.run(d,rec,simulator(runs),185,wash.DOSES)
