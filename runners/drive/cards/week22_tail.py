"""Stage 15 Week 22, OS–OX. Stage 1. Local candidates only.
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

"""Continuation of serial02. Only R2's index container and receipt path change."""
import numpy as np
from . import (week22_tier as base, week22_recovery_tier as tier,
               week22_check as check, week22_confirm_recovery as confirm,
               week22_confirm as family_check,week22_leak as leak)
from .week22_tier import need,read,sha,q,cp,freeze,grid
from .week22_confirm import adjusted, closed, compare, family, SUBSETS, ROOT
HUMAN=True
PEAK=2
FILES=sorted(set(confirm.FILES+tier.FILES+check.FILES+['week22_confirm_recovery.py']))
ATLAS='r2-atlas-repair1'
ATLAS_PATH=ROOT/ATLAS
FAILED=ROOT/'r2-atlas'
PRIOR=ROOT.parent/'serial02'

def verify_predecessor():
    need(sha(PRIOR/'PLAN.json')=='1392e177737cc431a0fa33db9be2b37e5116b8289d2fed5931942807c8d3376e'
         and sha(PRIOR/'FAILED.json')=='400e495883926f067c1cfbe3b15206395cb19d08bb820c2f0fe95da36f65f73a'
         and sha(FAILED/'FAILED.json')=='1127f34a3a49eb114e640e587e6d11c1d6cc4e4e4cdc7246d7eab6cf09047963'
         and sha(FAILED/'REVIEW.json')==read(FAILED/'FAILED.json')['review']
         and not (FAILED/'RESULT.json').exists() and not (FAILED/'BLOCK_DONE.json').exists(),'Failed atlas provenance')
    need(read(PRIOR/'EXIT.json')['parent']==cp.dependency('r1-resume1')==
         '24a2cb51548314861859eb40fdf9c7a9da876e48f6a04816fb14e90526bfd488','R1 terminal')
    return sha(FAILED/'R1.json')

def review(args):
    arg,=args
    proof=verify_predecessor()
    if arg=='atlas':
        spec=tier.review(args)
        need(spec==read(FAILED/'REVIEW.json')['parameters'],'Changed cohort or plan')
        return dict(**spec,prior_depth=proof,failed_attempt=sha(FAILED/'FAILED.json'))
    stamp=cp.dependency(ATLAS)
    need(sha(ATLAS_PATH/'R1.json')==proof==read(ATLAS_PATH/'RESULT.json')['audit'],'Atlas depth')
    if arg=='grid':
        return dict(registry=sha(q.REG),phase=arg,atlas=stamp,
                    speech={k:q.authorize(k)for k in ('ravdess','crema','c3b')})
    if arg in ('bri','sun'):
        return dict(registry=sha(q.REG),source=arg,frame=q.authorize(arg),model=cp.dependency('model-'+arg),
                    extras=cp.dependency('companion-'+arg),sensitivity=cp.dependency('r3-grid'),atlas=stamp)
    need(arg in (*family_check.independent.PANEL,'holm'),'Verification target')
    rec=dict(registry=sha(q.REG),grid=cp.dependency('r3-grid'),atlas=stamp)
    if arg!='holm':
        k=arg.split('-')[0]
        return dict(**rec,source=arg,frame=q.authorize(k),input=cp.dependency(family_check.independent.PANEL[arg]))
    return dict(**rec,verified={k:cp.dependency('check-'+k) for k in SUBSETS},
                family=read(q.REG)['family'],threshold=1.e-12)

def paired_atlas(x,y,ref,people):
    # Boolean masks would turn a selection into positions 0 and 1.
    idx=np.asarray(people)
    need(idx.ndim==1 and idx.dtype.kind in 'iu' and len(idx)>=11 and
         idx[0]>=0 and idx[-1]<len(y)==len(x) and np.all(idx[1:]>idx[:-1]),'Invalid atlas index')
    return base.atlas(x,y,ref,idx.astype(np.intp,copy=False))

def fixture():
    g=np.random.default_rng(41)
    x=g.normal(size=(52,10))
    rows=list(range(1,52,2))
    y=np.column_stack([x,x[:,:2]])
    y[::2]*=-1
    mask=np.ones_like(x,dtype=bool)
    ref=(mask,None,np.arange(10),np.ones_like(y,dtype=bool),None)
    estimate=paired_atlas(x,y,ref,rows)
    need(estimate.shape==(10,12,3) and np.all(np.isfinite(estimate)) and
         np.max(abs(estimate[np.arange(10),np.arange(10)]-1))<1.e-12,'Paired resample failed')
    return tier.fixture() and check.fixture() and confirm.fixture()

def execute(d,rec):
    arg,=rec['args']
    if arg in ('bri','sun'):return check.execute(d,rec)
    if arg=='holm':return reconcile(rec)
    if arg not in ('atlas','grid'):return confirm.execute(d,rec)
    if arg=='atlas':
        r1=tier.audit()
        need(r1==read(FAILED/'R1.json'),'Recount drift')
        freeze(d/'R1.json',r1)
        need(sha(d/'R1.json')==rec['parameters']['prior_depth'],'Receipt drift')
        if not r1['os-bri-common']['passed']:
            return dict(hold='Depth gate',audit=sha(d/'R1.json'),human_fold=True,release=False)
        ids=sorted(q.proof.persons('bri')['atlas'])
        need(len(ids)==rec['parameters']['source']['history']['atlas']['people'],'Atlas support')
        v=paired_atlas(*q.project('bri'),ids)
        return dict(candidate=v.tolist(),people=len(ids),draws=2000,audit=sha(d/'R1.json'),release=False,human_fold=True)
    root=ATLAS_PATH
    need(sha(root/'R1.json')==read(root/'RESULT.json')['audit'],'Depth drift')
    r1=read(root/'R1.json')
    trials={'OT':'No calibrated diary lag. Trial response descriptions do not measure elapsed diary effects.',
            'OU':'Incomplete channel and reliability support. No human Tobit or POMP comparison.',
            'C3B_levels':'No intensity annotations', 'C3':'Matched positive control held'}
    for k,arm in [('ravdess','positive'),('crema','spoken'),('c3b','spoken')]:
        tag='layout-'+k+'-'+arm
        trials[tag]=grid(k,arm) if r1[tag]['passed'] else 'Depth gate'
    with np.load(leak.design('0019'),allow_pickle=False)as z:
        same=z['same']&np.isfinite(z['dt'])
        counts=np.histogram(z['dt'][same],bins=[15,60,180,360])[0].tolist()
    return dict(candidate=trials,timing_support=counts,human_fold=True,release=False)


def reconcile(rec):
    r=read(q.REG)
    need(r['m']==5 and r['alpha']==.05 and r['family']==rec['parameters']['family'],'Lead positions')
    dep=read(ATLAS_PATH/'RESULT.json')
    need(sha(ATLAS_PATH/'R1.json')==dep['audit'],'Audit hash')
    deep=tier.audit()
    need(deep==read(ATLAS_PATH/'R1.json'),'Second tranche recount')
    errors={}
    for key in SUBSETS:
        v=read(ROOT/('check-'+key)/'RESULT.json')
        need(v['draws']==2000 and v['source']==key and v['maximum_error']<1.e-12,'Replay')
        errors[key]=v['maximum_error']
    gates=[]
    raw=[]
    for k in ('bri','sun'):
        a=read(ROOT/('model-'+k)/'RESULT.json')['candidate']
        guard=deep[q.proof.BASE[k]]['passed']
        gates.append(a['gated'] if guard else 1.)
        raw.append(a['p'] if (guard and a['rank']<3 and a['peak']>2.8 and a['lower']>0.) else 1.)
    compare(gates,raw)
    p=family(*gates)
    direct=[min(1.,max(4*max(raw),2*raw[0])),1.,1.,1.,1.]
    compare(p,direct)
    holm=adjusted(p)
    err=compare(holm,closed(direct))
    return dict(source='holm',family=r['family'],probabilities=p,adjusted=holm.tolist(),unavailable=r['family'][1:],
                architecture='withheld',depth=dep['audit'],maximum_error=max(err,*errors.values()),
                scope='Step 1 only. Descriptions do not enter the lead family.',release=False,human_fold=True)
