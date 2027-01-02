"""Independent preparation-clock readback. Never publishes a group or a row.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Gates, null/alternative/direction:
Under the null ordinal errors inflate support. Under the alternative
reversed signs erase real signal. The failure direction is false support
from incomplete resampling or sign reversal. Rebuild independently.
Verdict bands per arm, exhaustive:
All membership, finite differences below 1e-8 and identical bands
or hold. No automatic release or human admission.
"""
from collections import defaultdict
from decimal import Decimal
from hashlib import sha256
import csv
import numpy as np
from scipy.stats import t as tail
from . import week21_bind as binding, week21_bank as ledger
from .week21_run import need,sha,read,LOCAL,DESIGN
HUMAN=True
PEAK=2
FILES=ledger.FILES+['week21_bind.py','week18_forced_response.py','week18_promotion_queue.py','../../../docs/design/stage-15/week21/HORIZON_INFERENCE.md',
        '../../../docs/design/stage-15/week21/HORIZON_WINDOW.md']
def authorize():
    scope=read(DESIGN/'BIND_VERIFIED.json')
    need('W21-EXT-FORCED-HORIZON' in scope['units'] and not scope['release'],'Scope')
    need(scope['source_proofs']['hardwick']==sha(LOCAL/'horizon-control/BLOCK_DONE.json'),'Control identity')
    o=ledger.accept('horizon-control')
    return o['active_people']==14 and o['timing_error']<=50 and ledger.receipt('horizon-primary')['human_fold']
def review(args):
    need(args==['hardwick'] and authorize(),'Preconditions')
    return dict(parent=sha(LOCAL/'horizon-primary/BLOCK_DONE.json'),scope=sha(DESIGN/'BIND_VERIFIED.json'))
def line(values):
    x,y=np.asarray(values,float).T
    need(len(x)>2 and np.ptp(x)>0,'Slope')
    return np.linalg.lstsq(np.c_[np.ones_like(x),x],y,rcond=None)[0]
def fixture():
    return bool(np.max(np.abs(line([[-1,-.75],[0,.05],[1,.85]])-[.05,.8]))<1e-8)
def execute(d,rec):
    provider,=binding.base_sources('hardwick')
    item,=[v for v in provider['local_files'] if v['path'].endswith('Experiment2.tsv')]
    mapping=defaultdict(set);later=[];allkeys=set()
    with binding.prior.pin(item).open(encoding='utf-8-sig',newline='') as f:
        for row in csv.DictReader(f,delimiter='\t'):
            if Decimal(row['ResponseNum'])!=0:continue
            unit=(row['source_file'],Decimal(row['Trial']))
            need(unit not in allkeys,'Multiple first responses')
            allkeys.add(unit)
            speaker=row['Subject']
            key=(speaker,Decimal(row['Stimulus']))
            visit=int(row['Session']);target=Decimal(row['TargetButton'])
            if visit<=24:mapping[key].add(target)
            if visit in (25,26):
                z=(Decimal(row['RT'])-Decimal(row['DesOnset']))*1000
                if z.is_finite() and 50<=z<=1000:
                    later.append((key,target,Decimal(row['ResponseButton']),float(z)))
    need(len(later)==5548 and len(allkeys)==301048,'First responses')
    # Rebuild the importer order from the provider map, separately verifying
    # the literal label relation. The independent fit uses provider order.
    have=set(k[0] for k in mapping)
    need(len(have)==14 and binding.prior.history(have,[have],[have]),'Repeated group history')
    # Numeric literal subject codes are not assumed to encode importer order.
    from .week18_forced_response import source
    tasks=source()[0]['Experiment2']
    order={}
    with binding.prior.pin(item).open(encoding='utf-8-sig',newline='') as f:
        for row in csv.DictReader(f,delimiter='\t'):
            i=tasks[int(row['source_file'])][0]
            need(order.setdefault(i,row['Subject'])==row['Subject'],'Literal mapping')
    ids=[order[i]for i in sorted(order)]
    need(len(ids)==len(have) and set(ids)==have,'Coverage')
    changes=defaultdict(list);stable=defaultdict(list)
    for key,target,choice,t in later:
        old,=mapping[key];p=key[0]
        if old==target:stable[p].append(choice==target)
        else:changes[p].append(((t-525.)/475.,1. if choice==target else -1. if choice==old else 0.))
    need(set(changes)==have and set(stable)==have,'Complements')
    betas=np.vstack([line(changes[i]) for i in ids])
    X=[np.array(changes[i])[:,0] for i in ids]
    low=max(map(min,X));high=min(map(max,X))
    ends=betas@np.array([[1,1],[low,high]])
    tscore=ends.mean(0)/ends.std(0,ddof=1)*np.sqrt(14)
    crit=tail.ppf(.975,13)
    ok=tscore[0]<-crit and tscore[1]>crit
    seed=int.from_bytes(sha256(b'W21/20261230/NV/horizon/bootstrap').digest()[:16],'big')
    draws=np.random.default_rng(seed).integers(0,14,size=(2000,14))
    means=betas.mean(axis=0);delta=betas-means
    sigma=delta.T@delta/(13*14)
    whitened=np.linalg.solve(np.linalg.cholesky(sigma),delta[draws].mean(1).T)
    radius=np.quantile((whitened**2).sum(0),.95)
    outer=np.outer(means,means)-radius*sigma
    roots=np.roots([outer[1,1],2*outer[1,0],outer[0,0]])
    ok=bool(ok and means[1]>0 and outer[1,1]>0 and len(roots)==2 and np.isreal(roots).all()
        and low<min(roots)<max(roots)<high)
    ref=ledger.receipt('horizon-primary')
    need(ref['people']==14 and ref['observations']==5548 and ref['supported']==ok and
         ref['changed']==sum(map(len,changes.values())) and ref['unchanged']==sum(map(len,stable.values())),'Different disposition')
    u=np.array([np.average(stable[i]) for i in ids])
    gaps=[max(np.abs(np.r_[u.mean(),np.percentile(u[draws].mean(1),[2.5,97.5])]-ref['unchanged_accuracy']))]
    if ok:
        gaps.extend([abs(525.-475.*means[0]/means[1]-ref['crossing_ms']),max(abs(525.+475.*np.sort(roots)-ref['interval_ms']))])
    else:need(ref['interval_ms'] is None and ref['crossing_ms'] is None,'Extraneous root')
    need(np.isfinite(gaps).all() and max(gaps)<1e-8,'Replay discrepancy')
    return dict(agreement=True,maximum_difference=float(max(gaps)),same_support=True,products={},human_fold=True,release=False)
