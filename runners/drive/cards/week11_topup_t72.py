"""Calibrate the original band operator on the actual eligible date roster.

DESIGN CHECK (2026-12-12). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: under the null, a monotone warmth effect has no peak at
the rater's own warmth. Under the alternative, a peak gives a negative distance coefficient
and declines on both sides. Failure direction: a compressed self-rating scale can make the apparent peak higher than the true peak.
Verdict bands per arm, exhaustive: both cluster intervals beyond the calibrated
negative margin support a peak. Inside requires both intervals to fit the
band. Crossing intervals or inadequate planted recovery give could not say.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import read
from . import week9_bundle as bundle, week11_cal4 as calibration
from . import week11_topup_dating as dating, week11_topup_worlds as worlds
from .week11_topup_gear import ROOT

fixture=dating.fixture
FIELDS=['dec','iid','pid','c_intel','warmth','c_attr','own_warmth']


def design(u):
    if u not in ('T72-cal','T72'):raise ValueError(u)
    inputs,pins=dating.pins();prior=bundle.materialize()
    return dict(source='Keyed Columbia speed-dating release, warmth from fun and sincerity',
                operations=['execute'],cap=65000 if u.endswith('-cal') else 1000,peak=1.8,
                inputs=[*inputs,Path(bundle.__file__),Path(calibration.__file__),*prior],expected={**pins,**prior},
                requires=['T71-bind'] if u.endswith('-cal') else ['T71-bind','T72-cal'])


def run(u,d,mode):
    f=dating.panel().dropna(subset=FIELDS)
    f=f[f.dec.isin([0,1])]
    n=f.iid.nunique();count=len(f)
    op=bundle.operator('band')
    if u=='T72-cal':
        from pandas import factorize
        mod=calibration.load('round43_made_band',bundle.BASE/'pf_band.py')
        ids,_=factorize(np.concatenate([f.iid.to_numpy(),f.pid.to_numpy()]),sort=True)
        mod.RATER,mod.PARTNER=ids[:count],ids[count:];mod.NP=int(ids.max()+1)
        panels={};null=[]
        for wi,kind in enumerate(mod.WORLDS):
            repeats=[]
            for rep in range(mod.NREP):
                rng=np.random.default_rng([39,mod.SCRIPT,wi,rep])
                y,intel,warm,attr,self_warm=mod.simulate(rng,kind)
                fit=op.run(y,mod.RATER,mod.PARTNER,intel,warm,attr,self_warm,B=mod.NB,seed=int(rng.integers(2**31)))
                distance=fit['dist']
                repeats.append(dict(est=distance['est'],hi=max(distance['hi_r'],distance['hi_p']),
                                    width=max(abs(distance[k]) for k in ('lo_r','hi_r','lo_p','hi_p')),
                                    band=op.verdict(fit,'band')['verdict']=='met'))
            if kind in ('BAND0','DIMRET','SCALE'):null.append(float(np.quantile([r['width'] for r in repeats],.8)))
            panels[kind]=repeats
        # Use the smallest registered candidate covering the 80th-percentile
        # null interval width in each no-peak world, as in the original table.
        m=next((v for v in mod.MS if v>=max(null)),None)
        cells={k:dict(worlds=len(v),mean_distance=np.mean([r['est'] for r in v]),band_met=sum(r['band'] for r in v),
                      upper_width_80=np.quantile([r['width'] for r in v],.8),
                      peak_beyond_margin=sum(r['band'] and r['hi'] < -m for r in v) if m is not None else None) for k,v in panels.items()}
        worlds.summary(d,u,people=n,dates=count,cells=cells,margin=m,bootstrap_per_world=mod.NB);return
    cal=read(ROOT/'T72-cal/execute_SUMMARY.json')
    if (cal['people'],cal['dates'])!=(n,count):raise ValueError('The calibrated roster changed')
    fit=op.run(*(f[k].to_numpy() for k in FIELDS),seed=39)
    m=cal['margin'];distance=fit['dist'];band=op.verdict(fit,'band')
    inside=op.verdict(fit,'inside',m=m) if m is not None else None
    peak=m is not None and band['verdict']=='met' and max(distance['hi_r'],distance['hi_p']) < -m
    sensitive=m is not None and cal['cells']['BAND']['peak_beyond_margin']>=.8*cal['cells']['BAND']['worlds']
    reading='own-level peak' if peak else 'inside calibrated band' if sensitive and inside['verdict']=='met' else 'could not say'
    worlds.summary(d,u,people=n,dates=count,fit=fit,margin=m,band=band,inside=inside,
                   planted_sensitivity=sensitive,reading=reading,
                   limit='Warmth is an average of fun and sincerity ratings. Measurement noise remains in the rater’s self-rating and in other raters’ consensus.')


check=worlds.check
