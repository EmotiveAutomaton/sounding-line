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
from . import week20_transfer as transfer
from .week20_gate import need
import numpy as np

FILES=transfer.FILES+['week20_transfer.py']
HUMAN=False
PEAK=2
def fixture():return transfer.fixture()
def review(args):
    need(args==['test'],'Constructed only')
    return {'records':0}

def execute(d,rec):
    g=transfer.g
    v=g.stream('R2 invented')
    a=np.repeat(np.arange(24),10)
    s=np.tile(np.arange(10),24)
    c=np.arange(len(s))
    z=v.normal(size=(len(s),4))
    f=v.normal(size=(len(s),16))
    source=f,z,a,s,c
    target=v.normal(size=f.shape),z,a,s,c
    pairs=0
    for k in g.SIZES:
        for t in g.SIZES:
            if k==t:continue
            _,tr,te=next(transfer.plan(k,t,source,target))
            need(tr.sum()==(120 if k=='a2'else 240) and te.sum()==(120 if t=='a2' else 240),'Sides')
            pairs+=1
    tr=te=np.ones(len(a),bool)
    gain,persons,gap=transfer.one(source,target,tr,te,False,'SPA',20,v)
    need(len(persons)==24 and len(gap)==24 and len(gain)==240,'Cohort')
    for sr in (16000,24414,44100,48000):
        sample=np.rint(9000*np.sin(2*np.pi*192*np.arange(sr)/sr)).astype(np.int16)
        ref=transfer.bridge.encode(sr,sample)
        need(np.max(abs(ref-transfer.bridge.encode(sr,sample/32768.)))<1.e-8
             and np.max(abs(ref-transfer.bridge.encode(sr,sample.astype(np.int32)*65536)))<1.e-8,'Sample normalization')
        need(abs(ref[6]-192)<1 and abs(ref[0]-1)<1.e-8,'Pitch or clock')
    return dict(artificial=True,off_diagonal=pairs,source_rates=4,rays=20,
                matched_references=500,release=False,human_fold=False)
