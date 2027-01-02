"""NU speaker controls on observed frame spacing. No audio responses.
DESIGN CHECK (2026-12-30)
Lessons read: LESSONS §§2–5 and CONTROLS §6.
Under the null leakage or polarity errors inflate calls. Under a planted
alternative a weak, missigned or over-shrunk instrument loses recovery.
Require both nulls <=10/200 and sum <=18, nondecreasing recovery and the
registered middle minimum. Incomplete, nonfinite or other failures hold
this arm. No human admission from an engineering test.
"""
import numpy as np
from . import week21_oscillate as nu, week21_bank as bank, week20_source as source
from .week21_run import need,sha
HUMAN=False
FILES=bank.FILES+['week21_oscillate.py']
PEAK=2

def review(args):
    k=args[0]
    need(k=='crema','Audio layout')
    r=bank.receipt('bind-voice')['checks'][k]
    f=source.completed('frame-crema')
    need(f['rows']==r['rows']==54309 and r['frame']['floor'] and f['labels'] is False,'Inventory')
    return dict(**bank.review_slice(args),frame=f['frame'],hop_samples=2000,rate=16000,
                purpose='synthetic control only',admission=False)

def segments(who,clip,offset):
    split=np.r_[True,(np.diff(who)!=0)|(np.diff(clip)!=0)|(np.diff(offset)!=2000)]
    return np.arange(len(who))-np.maximum.accumulate(np.arange(len(who))*split)

def fixture():
    c=np.array([0,0,0,0,1,1,1,1,1])
    o=np.array([0,2000,6000,8000,0,2000,4000,6000,8000])
    w=np.r_[np.zeros(8),1]
    return nu.fixture() and segments(w,c,o).tolist()==[0,1,0,1,0,1,2,3,0]

def execute(d,rec):
    p=source.LOCAL/'frame-crema/work/frame.npz'
    need(sha(p)==rec['parameters']['frame'],'Input pin')
    with np.load(p,allow_pickle=False) as z:
        a,c,t=[np.asarray(z[k],dtype=np.int64)for k in ('actor','clip','offset')]
    g=np.unique(a,return_inverse=True)[1].ravel()
    age=segments(g,c,t)
    need(len(a)==54309 and max(g)==90 and len(np.unique(g[age>=3]))>=11,'Speaker support')
    return bank.run(d,rec,nu.panel_factory('crema',g,age),180,nu.DOSES,2)
