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

"""Reconcile one failed attempt and one sealed continuation before using R2."""
from . import week22_tier as original, week22_resume as resume
from .week22_tier import deep, cp, read, sha, need, q, np, freeze, atlas
from tools import week22_depth_recovery as evidence

HUMAN=True
PEAK=original.PEAK
FILES=original.FILES+['week22_tier.py','week22_resume.py']

def owners():
    need(sha(evidence.SEAL)==resume.SEAL_HASH,'Preserved digest')
    new=evidence.W/evidence.NEW
    need(read(new/'REVIEW.json')['parameters']==resume.review(['0']),'Continuation scope')
    return {evidence.OLD:resume.SEAL_HASH,evidence.NEW:cp.dependency(evidence.NEW)}

def manifests(prefixes):
    owners()
    evidence.attempt(evidence.NEW)
    prior=evidence.verify(prefixes)
    after=read(evidence.W/evidence.NEW/'RESULT.json')
    keys=set(resume.remaining(prefixes,prior))
    need(set(after['chunks'])==keys==evidence.inventory(evidence.OUT,'claim')==
         evidence.inventory(evidence.OUT,'json'),'Missing or extra recovery file')
    need(after['lane']==evidence.NEW and after['preserved']==resume.SEAL_HASH and
         after['indices']==len(keys)*deep.WIDTH and not after['release'] and not after['human_fold'],
         'Recovery manifest')
    return {evidence.OLD:prior,evidence.NEW:after}

def audit():
    prefixes=deep.specs()
    manifest=manifests(prefixes)
    check={}
    for owner,record in manifest.items():
        need(len(record['chunks'])*deep.WIDTH==record['indices'],'Measured coverage')
        for key,digest in record['chunks'].items():
            need(key not in check,'Double owner')
            check[key]=(owner,digest)
    totals={}
    for tag,info in prefixes.items():
        parts=[np.array(info['counts'],int)]+[np.zeros(len(info['names']),int) for _ in range(3)]
        for _,first in deep.schedule([tag]):
            key=f'{tag}/{first:04d}'
            owner,digest=check.pop(key)
            folder=deep.R1 if owner==evidence.OLD else evidence.OUT
            p=folder/(key+'.json')
            need(sha(p)==digest and p.with_suffix('.claim').read_text()==owner,'R1 provenance')
            block=read(p)
            rows=block['rows']
            need(block['source']==tag and block['owner']==owner and
                 [a[0]for a in rows]==list(range(first,first+deep.WIDTH)) and
                 all(all(type(x)is bool for x in a[1:]) and len(a)==1+len(info['names']) for a in rows),'R1 coverage')
            parts[1+(first-200)//600]+=np.array([a[1:] for a in rows],int).sum(0)
        total=sum(parts)
        def gate(j,m):
            return bool(max(total[j:j+2])<=100 and sum(total[j:j+2])<=180 and total[m]>=1850)
        passed=gate(0,info['mid'])
        if tag=='os-identify-life':passed=bool(passed and min(total[2:])>=1850)
        row=dict(total=total.tolist(),segments=[a.tolist()for a in parts],passed=passed,panels=2000)
        if tag=='ow-boundary':
            need(len(info['names'])==9,'Three separate voice layouts')
            row['second_layout']=gate(3,5)
            row['third_layout']=gate(6,8)
        totals[tag]=row
    need(not check and sum(rec['indices'] for rec in manifest.values())==1800*len(prefixes),'R1 coverage')
    return totals

def review(args):
    phase,=args
    need(phase in ('atlas','grid'),'R2/R3')
    if phase=='atlas':
        return dict(registry=sha(q.REG),phase=phase,owners=owners(),source=q.authorize('bri'))
    return dict(registry=sha(q.REG),phase=phase,atlas=cp.dependency('r2-atlas'),
                speech={k:q.authorize(k)for k in ('ravdess','crema','c3b')})


def fixture():
    need(len(evidence.expected(deep.specs()))==3960,'Expected tranches')
    return original.fixture()

def execute(d,rec):
    if rec['args']==['grid']:
        return original.execute(d,rec)
    need(rec['args']==['atlas'],'R2 source')
    r1=audit()
    freeze(d/'R1.json',r1)
    if not r1['os-bri-common']['passed']:
        return dict(hold='Depth gate',audit=sha(d/'R1.json'),human_fold=True,release=False)
    ids=sorted(q.proof.persons('bri')['atlas'])
    need(len(ids)==rec['parameters']['source']['history']['atlas']['people'],'Atlas support')
    v=atlas(*q.project('bri'),idx=ids)
    return dict(candidate=v.tolist(),people=len(ids),draws=2000,audit=sha(d/'R1.json'),release=False,human_fold=True)
