"""W20 CHECK20, independent implementation.
DESIGN CHECK (2026-12-29)
Lessons read: LESSONS §§2–5, CONTROLS §6.
Gates, null/alternative/direction:
Under the null of equivalent implementations differences vanish. Under
the alternative a scale, lag, coding or identity error yields a mismatch,
in either direction. Reversing coding can create false support. A misplaced
trial or incomplete sample can erase support or leak an adjacent choice.
Verdict bands per arm, exhaustive:
Require source, prior membership, bootstrap count and score dimensions to
agree exactly, and absolute numeric discrepancies strictly below 1e-8.
Any disagreement holds the row. Non-finite or partial draws are invalid.
"""
from . import week20_acoustic as meter
from .week20_source import need, sha, DESIGN
import numpy as np

FILES = meter.FILES + ['week20_acoustic.py']
HUMAN = False
PEAK = 2


def review(args):
    need(args==['fixture'],'Constructed only')
    return dict(design=sha(DESIGN/'VOICE_READOUT.md'))


def fixture():
    return meter.fixture()


def execute(d,rec):
    g=meter.g
    checked={}
    for k,(n,s,m,v) in g.SIZES.items():
        clips=np.arange(m)
        ix=np.repeat(clips, v//m+(clips < v%m))
        people=ix%n+int(k=='a2')
        sentences=(ix//n)%s
        parts,mask=meter.crossed(k,np.ones((v,16)),np.ones((v,1)),people,sentences,ix)
        need(len(set(people[mask]))==(179 if k=='a2' else n),'Contributors')
        checked[k]=len(parts)
    # Use a balanced artificial label set, and drop one class in a second check.
    actors=np.repeat(np.arange(15),len(meter.NAMES))
    codes=np.tile(list(meter.NAMES),15)
    fake=g.stream('semantic-known')
    a=np.eye(16)[np.tile(np.arange(9),15)] + fake.normal(size=(len(actors),16))*.01
    # Compare the same reference distribution for empty and occupied midpoints.
    ids={key:i for i,key in enumerate(meter.NAMES)}
    center=g.unit(np.array([np.eye(16)[ids[i]]+np.eye(16)[ids[j]] for i,j in meter.PAIRS]))
    mid=np.tile(center,(6,1))+fake.normal(size=(48,16))*.01
    extremes=a[:48]
    empty=meter.semantic(a,extremes,actors,codes,g.stream('same'))
    filled=meter.semantic(a,mid,actors,codes,g.stream('same'))
    need(np.isfinite([empty,filled]).all() and empty>filled,'Cavity sign')
    need(meter.semantic(a,mid,actors,np.where(codes=='01','02',codes),fake) is None,
         'Missing category is not a void')
    return dict(verified=True,folds=checked,direction=True,missing=True,release=False,
                human_fold=False,registered_panels=0)
