"""Independent CHECK21 behavioral refits from the W-only two-step edition.

DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null duplicated trials could inflate reset gains.
Under the alternative swapped reward coding could erase a reset.
The failure direction is false support from a changed roster, block
leakage, an ineligible parent or an incomplete bootstrap.
Verdict bands per arm, exhaustive:
Every observed quantity and bootstrap pivot must agree below 1e-8,
including support and signs, or hold the entire comparison.
No release. This module does not import the first estimator.
"""
import csv
import hashlib
import itertools
import math
import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.special import expit
from . import week21_bank as bank, week21_bind as source
from .week21_run import need, sha, read, atomic, now, LOCAL, DESIGN, REPO

HUMAN=True
PEAK=3
PARENT='twostep-primary'
FILES=bank.FILES+['week21_bind.py','../../../docs/design/stage-15/week21/TWOSTEP_ADMISSION.json',
    '../../../docs/design/stage-15/week21/TWOSTEP_BASIS.md',
    '../../../docs/design/stage-15/week21/TWOSTEP_ESTIMATION.md',
    '../../../docs/design/stage-15/week21/TWOSTEP_BEHAVIOR.md']
def authorize():
    scope=read(DESIGN/'TWOSTEP_ADMISSION.json')
    need(scope['authority']==sha(DESIGN/'BIND_VERIFIED.json') and scope['eligible']
         and scope['units']==['W21-WASH-TREE'] and scope['sources']==['twostep'] and not scope['release'],'Scope')
    need(set(scope['parents'])=={'twostep-keys','nv-twostep-repair1','transfer-twostep','basis-behavior','basis-run'},'Parents')
    for name,pin in scope['parents'].items():
        need(sha(LOCAL/name/'BLOCK_DONE.json')==pin,'Parent checksum')
        o=bank.receipt(name)
        if name=='twostep-keys':
            need(o['minimum_atom']==189 and o['mask_agreement'] and o['prior_whole'],'Identity')
        else:
            a,b,lo,mid,hi=o['counts']
            need(o['eligible'] and o['panels']==200 and max(a,b)<=10 and a+b<=18
                 and lo<=mid<=hi and mid>=185,'Control')
    return (bank.receipt(PARENT)['human_fold'] is True and
            sha(REPO/'docs/exchange/r48/W16-WASH-habit-prune.md')=='f0d5d19281b2adeac755320d8738d0fdae592f2ccda174a131e546decb537f2d')

def review(args):
    need(args==['twostep'] and authorize(),'History and controls')
    return dict(primary=sha(LOCAL/PARENT/'BLOCK_DONE.json'),draws=2000,source='twostep')

def historical():
    notice=source.prior.path('_handoffs/repo-requests/DC-20261230-R51/W21-SUPPORT-03/READY.json')
    need(sha(notice)=='d725af8e49d5c88ca2f30ebaa8b3934a7adc7d937653a7c927b56afb495eea48','Supplement')
    entries={}
    for file in read(source.prior.pin(read(notice)['evidence']))['local_metadata']:
        if 'OSF_FOLDER_0_PAGE_' not in file['path']:continue
        for item in read(source.prior.pin(file))['entries']:
            name=item['name'];code=item['hashes']['sha256']
            need(name.startswith('sub') and name[7]=='s' and item['version']==1 and code not in entries,'Version')
            entries[code]=(int(name[3:7]),item['bytes'])
    need(len(entries)==len({i for i,_ in entries.values()})==189,'Provider identity')
    return entries

def collect():
    original=historical()
    dataset,=source.base_sources('twostep')
    seq=[];groups=set();prior=set();current=set();previous_rows=0;missing=0
    empty={'','na','n/a','nan'}
    for item in sorted(dataset['local_files'],key=lambda t:t['path']):
        if not item['path'].endswith('.csv'):continue
        pid,size=original[item['sha256']]
        need(size==item['bytes'] and pid not in groups,'Repeated person')
        groups.add(pid)
        with source.prior.pin(item).open(newline='',encoding='utf-8-sig') as f:
            stream=csv.reader(f)
            columns=next(stream)
            selected=list(map(columns.index,['trialID','Resp1','doRareTrans','outcomeBin','RT1','isStay','isPrevWin','isPrevRare']))
            seen=set();n=0
            for rid,rows in itertools.groupby(stream,lambda x:x[columns.index('runID')]):
                need(rid and rid not in seen,'Run clock')
                seen.add(rid)
                run=[];last=None
                for row in rows:
                    t,answer,event,pay,rt,*history=(row[q].strip().lower() for q in selected)
                    need(last is None or float(t)==last+1,'Order')
                    if last is not None and not empty.intersection(history):
                        prior.add(pid);previous_rows+=1
                    last=float(t)
                    if answer in empty:
                        need(pay in empty,'Omission')
                        run.append([0]*4);missing+=1
                    else:
                        c,r,y,t=map(float,(answer,event,pay,rt))
                        need(c in (1,2) and r in (1,0) and y in (1,0) and 0<t<math.inf,'Code')
                        run.append([1 if c==2 else -1,r,1-y,math.log(t)])
                n+=len(run)
                need(any(all(data[0] for data in run[j-6:j+1]) for j in range(6,len(run))),'Unsupported visit')
                current.add(pid);seq.append(np.asarray(run,float))
            need(n==259 and len(seen)==3,'Layout')
    need(groups==current==prior and len(groups)==189 and missing==897 and previous_rows==46789,'History change')
    # Rebuild all nonempty partition atoms without borrowing the production gate.
    atoms=[groups]
    for mask in (prior,current):
        atoms=[cell for block in atoms for cell in (block-mask,block&mask) if cell]
    need([len(cell) for cell in atoms]==[189] and source.prior.history(groups,[prior],[current]),'Disclosure')
    return seq

def matrix(blocks):
    weights=np.asarray([math.exp(-0.24*t) for t in range(6)])
    distant=np.arange(2,7)*weights[1:]
    distant/=math.sqrt(sum(distant**2));weights/=math.sqrt(sum(weights**2))
    parts=[]
    for b,run in enumerate(blocks):
        choice,rare,error,delay=run.T
        windows=np.lib.stride_tricks.sliding_window_view(choice,7)
        use=np.flatnonzero(windows.all(axis=1))
        need(len(use)>0,'Unsupported fold')
        p=use+5
        lags=windows[use,:6][:,::-1]
        when=2*(p+1)/(len(choice)-1)-1
        pulse=rare[p]+error[p]
        plan=choice[p]*np.where(rare[p]==error[p],1.,-1.)
        speed=np.lib.stride_tricks.sliding_window_view(delay,5)[use].mean(1)
        parts.append(np.column_stack((np.full(len(p),b//3),np.full(len(p),b%3),choice[p+1]>0,
                 when,plan,lags@weights,lags[:,0],pulse,error[p]*choice[p],delay[p],speed,lags[:,1:]@distant)))
    return np.concatenate(parts).T

def train(x,y,w):
    # Duplicated people have integer likelihood weights. Penalize each coefficient once.
    beta=np.zeros(x.shape[1]);eye=np.eye(len(beta))
    for _ in range(40):
        p=expit(x@beta)
        h=x.T@(x*(w*p*(1-p))[:,None])+eye
        score=x.T@(w*(y-p))-beta
        delta=cho_solve(cho_factor(h,check_finite=False),score,check_finite=False)
        beta+=delta
        if np.linalg.norm(delta,ord=np.inf)<1.e-10:
            need(np.isfinite(beta).all(),'Nonfinite coefficients')
            return beta
    raise ValueError('No convergence')

def fit(frame,draw):
    who=frame[0].astype(int)
    mult=np.bincount(draw,minlength=len(draw))
    repeat=mult[who]
    keep=repeat>0
    who=who[keep];cnt=repeat[keep]
    _,fold,y,t,m,mem,h,s,e,l,v,old=frame[:,keep]
    total=np.bincount(who,minlength=len(draw))
    losses=np.zeros((3,len(draw)));coeff=[]
    for j in range(3):
        test=fold==j;training=~test
        w=cnt[training]
        def std(a):
            center=np.average(a[training],weights=w)
            scale=np.average((a[training]-center)**2,weights=w)**.5
            return (a-center)/max(1.e-6,scale)
        z=std(v)
        # Different column order and a full-rank parameterization.
        core=[h,m,mem,e,s*h,s,np.ones_like(t),t,t*t,t*t*t,std(l),z,z*mem,z*m]
        for arm,terms in enumerate(([mem*s],[old*z],[old*z,mem*s,-old*s])):
            x=np.array(core+terms).T
            beta=train(x[training],y[training],w)
            margin=(2*y[test]-1)*(x[test]@beta)
            losses[arm]+=np.bincount(who[test],np.logaddexp(0.,-margin),minlength=len(draw))
        coeff.append(beta[-1])
    need((total[draw]>0).all(),'Support')
    return ((losses[:2,draw]-losses[2,draw])/total[draw]).T,np.mean(coeff),total[draw]

def statistics(gains):
    center=gains.mean(0)
    spread=np.sqrt(((gains-center)**2).sum(0)/(len(gains)*(len(gains)-1)))
    need((spread>0).all(),'Spread')
    return center,spread

def fixture():
    rng=np.random.default_rng(166)
    blocks=[]
    for i in range(24):
        a=np.column_stack((rng.choice([-1,1],48),rng.integers(0,2,(48,2)),rng.normal(size=48)))
        a[9]=0;blocks.append(a)
    data=matrix(blocks)
    obs=np.array([0,0,2,2,4,5,7,7])
    v,c,n=fit(data,obs)
    cloned=matrix([blocks[3*i+k] for i in obs for k in range(3)])
    u,a,count=fit(cloned,np.arange(8))
    return bool((count==105).all() and np.array_equal(count,n) and abs(c-a)<1e-9 and np.max(abs(v-u))<1e-9)

def execute(d,rec):
    frame=matrix(collect())
    base,c,counts=fit(frame,np.arange(189))
    mu,se=statistics(base)
    pivots=[];fixed=[];checks=[]
    for i in range(2000):
        label=f'W21/20261230/NV/twostep/bootstrap/{i}'.encode()
        rng=np.random.default_rng(int(hashlib.sha256(label).hexdigest()[:32],16))
        ids=rng.integers(189,size=189)
        scores,_,n=fit(frame,ids)
        need(np.array_equal(n,counts[ids]),'Draw membership')
        for dest,arr in ((pivots,scores),(fixed,base[ids])):
            center,spread=statistics(arr)
            dest.append((center-mu)/spread)
        if len(pivots)%20==0:
            atomic(d/'STEP.json',dict(at=now(),completed=len(pivots),expected=2000))
    first=bank.receipt(PARENT)
    need(first['people']==189 and first['trials']==int(sum(counts)) and len(first['chunks'])==100,'Mask or panel')
    for j,code in enumerate(first['chunks']):
        part=LOCAL/PARENT/'work'/f'refit-{20*j:04}.json'
        need(code==sha(part),'Original refit')
        checks.append(np.max(abs(np.asarray(read(part))-pivots[20*j:20*j+20])))
    checks.append(abs(float(c)-first['coef']))
    for key,panel in [('refit',pivots),('diagnostic',fixed)]:
        sim=np.array(panel)
        q=np.percentile(sim,[2.5,97.5],axis=0)
        tail=(1+np.count_nonzero(abs(sim)>=abs(mu)/se,axis=0))/2001
        for name,estimate in dict(mean=mu,lower=mu-se*q[1],upper=mu-se*q[0],probabilities=tail).items():
            ref=np.array(first[key][name])
            need(ref.shape==(2,) and np.array_equal(estimate>0,ref>0),'Direction')
            checks.append(np.max(abs(estimate-ref)))
    err=float(np.max(checks))
    need(err<1e-8 and authorize(),'Independent refits disagree')
    return dict(agreement=True,maximum_difference=err,people=189,minimum_atom=189,draws=2000,
                trials=int(sum(counts)),human_fold=True,release=False,products={})
