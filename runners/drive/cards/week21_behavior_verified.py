"""Week 21 behavioral WASH. Private on W, no publication.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null a broken clock or repeated exposure inflates support.
Under the alternative omitted resets or leakage can erase real signal.
The failure direction is false support from incomplete participant refits.
Verdict bands per arm, exhaustive:
Both parents, full person history and all 2,000 finite refits must pass
or withhold. Require an independent replay for every release.
"""
import csv
import numpy as np
from . import week21_bank as bank, week21_stable_behavior as model
from . import week21_twostep_keys as keys,week21_receipts as checks
from .week21_run import sha,read,need,LOCAL,DESIGN,atomic,now,freeze
HUMAN=True
PEAK=3
FILES=model.FILES+['week21_stable_behavior.py','week21_stable_run.py','week21_receipts.py',
    '../../../docs/design/stage-15/week21/TWOSTEP_ESTIMATION.md','../../../docs/design/stage-15/week21/TWOSTEP_ADMISSION.json']
def authorize():
    record=read(DESIGN/'TWOSTEP_ADMISSION.json')
    need(record['authority']==sha(DESIGN/'BIND_VERIFIED.json') and record['eligible'],'Scope confirmation')
    need(record['sources']==['twostep'] and record['units']==['W21-WASH-TREE'] and not record['release'],'Scope')
    proof=bank.receipt('twostep-keys')
    need(proof['mask_agreement'] and proof['minimum_atom']==189 and proof['prior_whole'],'Coverage')
    for tag,pin in record['parents'].items():
        need(sha(LOCAL/tag/'BLOCK_DONE.json')==pin,'Precondition changed')
    need(set(record['parents'])=={'twostep-keys','nv-twostep-repair1','transfer-twostep','basis-behavior','basis-run'},'Parents')
    need(len(keys.profile())==189 and checks.audit_control('nv-twostep-repair1')['eligible'],'History or control')
    for tag in ('basis-behavior','basis-run'):
        q=bank.accept(tag)
        need(q['power']==185 and q['stop']==200 and checks.decide(q['counts'],185),'Corrected gate')
    o=bank.accept('transfer-twostep')
    need(o['power']==185 and o['stop']==200 and checks.decide(o['counts'],185),'Transfer')
    return keys.bind.prior.history(set(range(189)),[set(range(189))],[set(range(189))])
def review(args):
    need(args==['twostep'] and authorize(),'Eligibility')
    return dict(site='W',source='twostep',control=sha(LOCAL/'transfer-twostep/BLOCK_DONE.json'),
                draws=2000,admission=sha(DESIGN/'BIND_VERIFIED.json'))
def arrays():
    source,=keys.bind.base_sources('twostep')
    files=sorted([f for f in source['local_files'] if f['path'].endswith('.csv')],key=lambda f:f['path'])
    roster=keys.profile();people=set();chunks=[];layout=[]
    for file in files:
        who,n=roster[file['sha256']]
        need(who not in people and n==file['bytes'],'Changed group')
        people.add(who)
        visits={};output=[]
        with keys.bind.prior.pin(file).open(encoding='utf-8-sig',newline='') as s:
            for row in csv.DictReader(s):
                valid=not keys.missing(row['Resp1'])
                visits.setdefault(row['runID'],[]).append(valid)
                if valid:
                    v=float(row['Resp1']);r=float(row['doRareTrans']);y=float(row['outcomeBin']);t=float(row['RT1'])
                    need(v in (1.,2.) and r in (0.,1.) and y in (0.,1.) and np.isfinite(t) and t>0,'Task codes')
                    output.append([2*v-3,r,y,np.log(t)])
                else:output.append([0,0,0,0])
        need(len(output)==259 and len(visits)==3,'Lost block')
        chunks.append(output);layout.append([np.array(x,bool)for x in visits.values()])
    need(len(people)==189 and keys.bind.prior.history(people,[people],[people]),'Participant partition')
    return layout,np.array(chunks,float)
def draw(rows):
    n=len(rows);se=rows.std(axis=0,ddof=1)/np.sqrt(n)
    need(np.all(se>0) and np.isfinite(rows).all(),'Variance')
    return rows.mean(axis=0),se
def infer(mu,se,t):
    t=np.asarray(t)
    need(t.shape==(2000,2) and np.isfinite(t).all(),'Invalid bootstrap')
    low,high=np.quantile(t,[.025,.975],axis=0)
    return dict(mean=mu.tolist(),lower=(mu-high*se).tolist(),upper=(mu-low*se).tolist(),
                probabilities=((1+(np.abs(t)>=np.abs(mu/se)).sum(axis=0))/2001.).tolist())
def sample(i,n):
    return bank.rng('NV','twostep','bootstrap',i).integers(0,n,n)
def one(layout,values,sel):
    runs=[r for i in sel for r in layout[i]]
    return model.estimate(model.design(runs),*values[sel].reshape(-1,4).T)
def fixture():
    x=bank.rng('W21','fixture')
    layout=[[np.ones(60,bool)for j in range(3)] for i in range(18)]
    data=x.normal(size=(18,180,4))
    data[:,:,0]=np.sign(data[:,:,0]);data[:,:,1:3]=data[:,:,1:3]>0
    result,c,counts=one(layout,data,np.arange(18))
    need((counts==162).all() and np.isfinite(c),'Lags')
    b=one(layout,data,np.arange(18)[::-1])[0]
    need(np.max(np.abs(result-b[::-1]))<1.e-8,'Dependence on subject order')
    mu,se=draw(result)
    trial=infer(mu,se,np.tile([[-1.,-1.],[1.,1.]],(1000,1)))
    return bool(np.allclose(trial['lower'],mu-se) and np.allclose(trial['upper'],mu+se))
def execute(d,rec):
    roster,data=arrays()
    main,c,counts=one(roster,data,np.arange(189))
    mu,se=draw(main)
    fixed=[];refit=[];chunks=[]
    for i in range(2000):
        idx=sample(i,189)
        f,fs=draw(main[idx])
        z,_,n=one(roster,data,idx)
        need((n==counts[idx]).all(),'Changed mask')
        a,b=draw(z)
        fixed.append((f-mu)/fs);refit.append((a-mu)/b)
        if (i+1)%20==0:
            p=d/'work'/f'refit-{i-19:04}.json'
            freeze(p,[v.tolist()for v in refit[-20:]])
            chunks.append(sha(p))
        atomic(d/'STEP.json',dict(at=now(),completed=i+1,expected=2000))
    need(authorize(),'Recheck')
    return dict(refit=infer(mu,se,refit),diagnostic=infer(mu,se,fixed),coef=float(c),trials=int(sum(counts)),people=189,
        chunks=chunks,products={},human_fold=True,release=False)
