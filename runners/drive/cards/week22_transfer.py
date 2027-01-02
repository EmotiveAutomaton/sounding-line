"""Stage 15 Week 22, OS–OX. Blinded controls only.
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
import numpy as np
from . import week22_bank as b, week22_model as m, week22_schemas as s
from .week22_bank import need
HUMAN=False
PEAK=1
FILES=[*s.FILES,'week22_schemas.py']

def layout():
    mask,sg,ix,obs,folds=m.layout('bri')
    out=mask.copy()
    for j in m.TEST:
        for key in (-1,1):
            idx=np.flatnonzero((ix//2==j)&(sg==key))
            counts=np.bincount(ix[idx]%2)
            # A sample intersects both sisters for EVERY possible split iff
            # its observed count exceeds the size of the larger sister set.
            out[:,idx]&=(mask[:,idx].sum(1)>max(counts))[:,None]
    return out,sg,ix,obs,folds

def review(args):
    need(args==['bri'],'ESCS only')
    return dict(**m.review(args),rule='require both sisters for every count-preserving permutation in a polarity stratum')

def fixture():
    import itertools
    for a,c in [(2,3),(4,4),(6,4)]:
        for n in range(a+c+1):
            ok=all(0<len(set(range(n)) & set(plus))<n for plus in itertools.combinations(range(a+c),a))
            need(ok==(n>max(a,c)), 'Universal support')
    return m.fixture()

def execute(d,rec):
    ref=layout()
    mask,sg,ix,obs,folds=ref
    plans=m.contrast_plan(mask,ix,sg,'bri')
    supported=[]
    for cells in plans:
        v,u=m.contrast(np.zeros_like(mask,dtype=float),mask,cells)
        need(np.all(u==u[:,0:1]),'Unequal eligibility')
        supported.append(u[:,0])
    ids=np.flatnonzero(np.any(supported,axis=0)&obs.any(1))
    proof=s.frame(len(mask),[],ids)
    return b.bank(d,'bri-common',['broad','rotated','d15','d25','d35'],
                  lambda i:m.draw('bri-common',i,ref,plans),3,dict(frame=proof,stage=0,
                  purpose='Universal count support in each keying cell, independent synthetic stream'))
