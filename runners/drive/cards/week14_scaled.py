"""Offer-scaled adverse draws and their frozen sham clocks.

DESIGN CHECK (2026-12-19)
Lessons read: LESSONS sections 2–5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null the private direction adds
no information to the direct predictor, so held gain is zero or negative
after fitting noise. Under the alternative a prior low draw specifically
restores the player's early tendency. Expect gain above .005, a positive
lower bound and an advantage over the matched donor. Neither an independent
sign nor a later draw should reproduce that effect under either hypothesis.
Failure direction: selective gambling can inflate apparent specificity.
Verdict bands per arm, exhaustive: invalid input voids the fit. Below margin
or an interval including zero is descriptive. Even above margin the lead,
sham, donor and other policy controls are required. No mechanism verdict.
"""
from pathlib import Path
import numpy as np
from . import week14_windows as windows
from .week14 import DESIGN, REPO, require, rng

def inputs(u):
    return {**windows.inputs(u), Path(windows.__file__):None,
            DESIGN/'SCALED_CLOCKS.md':None, REPO/'tools/week14_scaled.py':None}

def signal(plays, sham):
    hi, lo, chosen, paid = (plays[:,:,k] for k in (3,4,6,7))
    require(np.isfinite(hi).all() and np.isfinite(lo).all() and (hi >= lo).all(), 'Offer ordering')
    bet = chosen == 1
    span = hi-lo
    valid = bet & (span > 0)
    require(np.all(~bet | np.isclose(paid,hi,rtol=0,atol=1e-6) |
                    np.isclose(paid,lo,rtol=0,atol=1e-6)), 'Unknown gamble payment')
    if sham:
        # The same pseudo-draw per play and trial is reused across the five clocks.
        direction = rng('w14-sham-v1').choice([-1.,1.],size=hi.shape)
    else:
        direction = np.sign((hi+lo)/2-paid)
    return np.where(valid, direction, 0.), bet

def clocks(plays, shifts, sham):
    adverse, bet = signal(plays, sham)
    ix = np.arange(12,29)[:,None]-np.asarray(shifts)
    require(ix.min() >= 0 and ix.max() < plays.shape[1], 'Cross-play clock')
    return adverse[:,ix].mean(2), bet[:,ix].mean(2)

def fixture(u):
    a = np.zeros((4,30,10))
    a[:,:,3] = 2
    a[1,:,3] = 20
    a[:3,11,6] = 1
    a[2,11,7] = 2
    a[3,11,7] = 77
    require(clocks(a,(1,),False)[0][:,0].tolist() == [1.,1.,-1.,0.], 'Scale or safety')
    sham = signal(a,True)[0]
    a[:3,11,7] = [2,20,0]
    require(np.array_equal(sham,signal(a,True)[0]), 'Sham saw draw')
    a[0,11,3] = a[0,11,7] = 0
    require(all(signal(a,s)[0][0,11] == 0 for s in (True,False)), 'Constant support')
    return dict(**windows.fixture(u), fixed_support=True, sham_seed='w14-sham-v1')

def panel(x,start,count,u,d):
    sham = u.startswith('OVERLAY-sham-')
    name = u.split('-')[-1]
    require(u == 'OVERLAY-'+('sham' if sham else 'scaled')+'-'+name, 'Unknown comparison')
    out = windows.panel(x,start,count,u,d,clock_fn=lambda p,t: clocks(p,t,sham))
    out['question'] = ('Can a fixed sham draw mimic personal gain' if sham else
                       'Does offer-scaled surprise improve personal prediction')+' on the '+name+' clock?'
    out['method'] = ('Replace the added feedback clock by fixed independent signs on nonconstant chosen gambles. Keep the actual payment history in all rivals. ' if sham else
                     'Under the equal-probability offer reference, code a low draw +1 and a high draw -1, zero for constant support. ') + out['method']
    out['limit'] += ' Single seeded specificity diagnostic only.' if sham else ' Equal odds are a reference assumption. Assignment is unverified.'
    return out

def run(u,d):
    x,start,count,_ = windows.g.data()
    return panel(x,start,count,u,d)
