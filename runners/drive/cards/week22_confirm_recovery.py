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

from . import week22_confirm as original, week22_recovery_tier as tier
from .week22_confirm import (np, review, fixture, q, ROOT, read, sha, need, SUBSETS, compare,
                             family, adjusted, closed)
HUMAN=True
PEAK=original.PEAK
FILES=original.FILES+tier.FILES+['week22_confirm.py','week22_recovery_tier.py','week22_resume.py']

def execute(d,rec):
    if rec['args']!=['holm']:
        return original.execute(d,rec)
    r=read(q.REG)
    need(r['m']==5 and r['alpha']==.05 and r['family']==rec['parameters']['family'],'Lead positions')
    dep=read(ROOT/'r2-atlas/RESULT.json')
    need(sha(ROOT/'r2-atlas/R1.json')==dep['audit'],'Audit hash')
    deep=tier.audit()
    need(deep==read(ROOT/'r2-atlas/R1.json'),'Second tranche recount')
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
