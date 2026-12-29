"""Week 19, MB–MG. Design check dated 28 December 2026.
Lessons 2, 3 and 5 and Controls 6. Leakage inflates null calls and noise hides
plants. Test constructed rivals and recoveries independently. Fail closed on
source drift, a missing condition or disagreement. No partial release.
"""
from .week19_run import read,need,freeze,now,sha,LOCAL,atomic
from . import week19_bind as b, week19_wash as v, week19_reconcile as rc
from .week19_history import release_check
from .week19_kernel import rng
import numpy as np
import pandas as pd
FILES=b.FILES+['week19_kernel.py','week19_cal.py','week19_wash.py','week19_history.py','week19_reconcile.py']
PEAK=2
HUMAN=False
KEYS={'c1':['subject_id','session_id','run_id','trial_id'],'urai':['subjnr','sessionnr','blocknr','trialnr']}
def review(args):
    src,=args
    need(src in KEYS,'Scope')
    d=LOCAL/('history-'+src)
    history=rc.local(d.name)
    gate=rc.bcheck()
    need(read(d/'RESULT.json')['eligible'] and gate['sources'][src]['eligible'],'Prior gates')
    return dict(source=src,history=history['terminal'],calibration=gate['terminal'],operator='full block nuisance')

def bind(src,real=False):
    fields=KEYS[src]
    if src=='c1':
        extra=['drug','sr_mapping','choice','pupil_raw','prev_choice','prev_correct','strength','rt','stimulus']
        p=b.one(src,'df.csv')
    else:
        extra=['resp','stim','coherence','decision_pupil','feedback_pupil','baseline_pupil','rt','correct']
        p=b.one(src)
    f=pd.read_csv(p,usecols=fields+extra)
    groups=f.groupby(fields[:3],sort=False)
    need(not f.duplicated(fields).any() and groups[fields[3]].diff().dropna().gt(0).all(),'Clock')
    f=f.sort_values(fields).reset_index(drop=True)
    subjects=f[fields[0]]
    universe=set(subjects)
    need(len(universe)==v.SHAPE[src][0] and release_check(universe,[] if src=='c1' else [universe]),'History')
    runs,levels=pd.factorize(pd.MultiIndex.from_frame(f[fields[:3]]),sort=False)
    people,_=pd.factorize(subjects,sort=False)
    rt=f.rt.gt(0).to_numpy()
    mask=f[extra].notna().all(axis=1).to_numpy()&rt
    trial=f[fields[3]].to_numpy()
    # Delete a gap and the following lagged comparisons, never bridge exclusions.
    ok=(np.arange(len(f))>=2)&mask&np.roll(rt,1)&np.roll(rt,2)&(runs==np.roll(runs,2))&(trial==np.roll(trial,2)+2)
    if src=='urai':
        ok &= np.roll(mask,1)&np.roll(mask,2)
    else:
        ok &= np.roll(f.pupil_raw.notna().to_numpy(),1)&np.roll(f.pupil_raw.notna().to_numpy(),2)
    design=dict(runs=runs,people=people,valid=ok,drug=f.drug.to_numpy() if src=='c1' else np.zeros(len(f)),
                mapping=f.sr_mapping.to_numpy() if src=='c1' else np.zeros(len(f)),clock=trial)
    if real:design['frame']=f
    return design

def group_index(data):
    p=data['people']
    keys=data['drug'].astype(int)+p*2
    indices=np.flatnonzero(data['valid'])
    splits=np.split(indices,np.flatnonzero(np.diff(keys[indices])!=0)+1)
    result={}
    for part in splits:
        result.setdefault(int(keys[part[0]]),[]).append(part)
    return {k:np.concatenate(rows) for k,rows in result.items()}

def z(x):
    return (x-x.mean())/max(x.std(),1.e-10)

def prepare(data,src):
    groups=group_index(data)
    need(len(groups)==(38 if src=='c1' else 27),'Whole cluster design')
    group=[]
    for key,idx in sorted(groups.items()):
        t=z(np.arange(len(idx),dtype=float))
        group.append((idx,t,data['mapping'][idx]))
    return group

def effects(src,group,signal,method='qr'):
    base,phase,rt,strength,prior,success,response=signal
    scores=[]
    for idx,t,mapping in group:
        tonic=z(base[idx])
        phasic=z(phase[idx])
        rt0=z(rt[idx])
        history=prior[idx]
        nuisance=np.column_stack([np.ones(len(idx)),t,t*t,z(base[idx-1]),z(base[idx-2]),rt0,
                   strength[idx],history,success[idx],tonic,mapping])
        if src=='c1':
            interaction=tonic*history
            nuisance=np.column_stack([nuisance,history*success[idx],mapping*history])
        else:
            interaction=tonic*phasic
            nuisance=np.column_stack([nuisance,phasic])
        x,y=v.project(nuisance,np.column_stack([interaction,response[idx]]),method).T
        need(x@x>1.e-9,'Singular interaction')
        scores.append(x@y/(x@x))
    scores=np.array(scores)
    if src=='c1':return scores[::2]-scores[1::2]
    return -scores

def synthetic(data,src,i,world):
    r=rng('exact-wash',src,world,i)
    n=len(data['people'])
    order=np.linspace(-1.,1.,n)
    prev=r.choice([-1.,1.],n)
    correct=r.choice([0.,1.],n)
    strength=r.normal(size=n)
    ar=np.arange(200)
    impulse=(.88**(ar+1)-.5**(ar+1))/.38
    base=np.convolve(r.normal(size=n),impulse)[:n]/np.linalg.norm(impulse)+.3*order
    rt=np.exp(.25*base+.25*r.normal(size=n))
    phase=.4*strength+.35*rt+r.normal(size=n)
    outcome=.19*prev+.2*strength+.18*base+.16*rt+.2*order+.06*order**2+r.normal(size=n)
    if src=='c1':outcome+=.20*data['mapping']
    else:outcome+=.21*phase
    if world=='shift':
        runs=data['runs']
        start=np.flatnonzero(np.r_[True,np.diff(runs)!=0])
        size=np.diff(np.r_[start,n])
        distance=np.maximum(1,(r.random(len(start))*(size-1)).astype(int)+1)
        take=start[runs]+(np.arange(n)-start[runs]+distance[runs])%size[runs]
        base=base[take]
        phase=phase[take]
    return base,phase,rt,strength,prev,correct,outcome

def fixture():
    need(v.fixture(),'QR')
    g={'people':np.array([0,0,1,1,2]),'valid':np.array([1,1,1,0,1],bool),'drug':np.array([0,1,1,0,1])}
    need(list(group_index(g))==[0,1,3,5],'Paired keys')
    return True

def execute(d,rec):
    src=rec['parameters']['source']
    data=bind(src)
    group=prepare(data,src)
    freeze(d/'STRUCTURE.json',dict(people=len(set(data['people'])),rows=len(data['runs']),
        blocks=len(np.unique(data['runs'])),support=int(data['valid'].sum()),
        constant_mapping=bool(all(x.min()==x.max()for _,_,x in group)),
        changing_between_visits=bool(src=='c1' and any(a[2].mean()!=z0[2].mean() for a,z0 in zip(group[::2],group[1::2])))))
    counts=np.zeros(5,int)
    for i in range(200):
        row=[]
        for world in ('drift','shift','plant'):
            a=synthetic(data,src,i,world)
            for dose in (v.DOSES if world=='plant' else (0.,)):
                interaction=a[0]*(a[4]*data['drug'] if src=='c1' else a[1])
                observed=(*a[:-1],a[-1]-dose*interaction)
                diff=effects(src,group,observed)
                if not i: need(np.max(abs(diff-effects(src,group,observed,'svd')))<1.e-8,'SVD')
                _,lo,hi=v.interval(diff,rng(src,i,world,'exact-student'))
                row.append(int(lo>0 or (world!='plant' and hi<0)))
        counts+=row
        freeze(d/'work'/f'{i:04d}.json',dict(panel=i,calls=row))
        if (i+1)%5==0:atomic(d/'STEP.json',dict(at=now(),source=src,completed=i+1))
    c=counts.tolist()
    return dict(source=src,release=False,human_fold=False,geometry=sha(d/'STRUCTURE.json'),
        counts=c,passed=max(c[:2])<=10 and sum(c[:2])<=18 and c[2]<=c[3]<=c[4] and c[3]>=180,
        ledger=[sha(d/'work'/f'{j:04d}.json') for j in range(200)])
