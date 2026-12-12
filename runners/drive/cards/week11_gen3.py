"""Round 42 offers game and source binding.
DESIGN CHECK (2026-12-10). Lessons read: LESSONS sections 2, 3 and 5. Gates, null/alternative/direction: Under the null older offers have no signed push after recent ones. Under the alternative their joint weight is negative with a positive immediate weight. Failure direction: a gap or an ineligible one-play half can produce a misleading comparison. Verdict bands per arm, exhaustive: use the supplied margin, shuffle, support and sensitivity guardrails. A paired gain without any paired player is void.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import read,atomic,filehash
from . import week11_gen3_powerwash as pws,week11_open_sources as src,week11_bundle as bundle
def design(u):
    if u=='GEN3-pws-kernel':
        from . import week11_cleaning as cleaning
        return cleaning.design(u)
    if u=='GEN3-pws-bind':
        d=pws.design(u);d['inputs'].append(Path(pws.__file__));return d
    if u not in ('GEN3-ugm-kernel','GEN3-ugm-terms'):raise ValueError(u)
    q=src.ugm_inputs();pins=bundle.materialize()
    return dict(inputs=[*q,*pins,Path(src.__file__)],expected={**q,**pins},operations=['execute'],peak=.6,cap=7000 if u.endswith('kernel') else 1200,requires=['CAL4-GEN3-ugm'],source='Heffner, Son and FeldmanHall, Study 1, UGM1 responder roster. Tests-only source, R48 aggregate report.')
def fixture():
    op=bundle.operator('kernel');rng=np.random.default_rng(42);n=40;T=10;x=rng.normal(size=(n,T,1));y=rng.normal(size=(n,T));a=np.tile(np.arange(1,T+1),(n,1));p=np.arange(n);h=p%2
    f=op.features(x,a,.5,K=4,first=2);r=op.gains(y[:,2:],f,{'level':['level'],'lsb':['level','slope','bend']},p,h,B=30,pairs=[('lsb','level')])
    if not r['void']:raise ValueError('The registered gain no longer excludes unpaired people')
    from . import week11_cleaning as cleaning
    return dict(single_play_has_no_comparable_halves=True,wellbeing_clock=pws.fixture(),cleaning_histories=cleaning.fixture())
def run(u,d,mode):
    if u=='GEN3-pws-kernel':
        from . import week11_cleaning as cleaning
        return cleaning.run(u,d,mode)
    if u=='GEN3-pws-bind':return pws.run(u,d,mode)
    if mode!='execute':raise ValueError(mode)
    y,s,a,p,h,n=src.ugm();op=bundle.operator('kernel')
    if n.min()!=n.max():raise ValueError('Unequal prefixes need a registered ragged binding')
    cal=read(bundle.gear.ROOT/'CAL4-GEN3-ugm/execute_SUMMARY.json')
    if u.endswith('terms'):
        f=op.features(s[:,:,:1],a,.5,K=4,first=2)
        pilot=op.gains(y[:,2:],f,{'level':['level'],'lsb':['level','slope','bend']},p,h,B=2000,pairs=[('lsb','level')])
        if not pilot['void']:raise ValueError('Registered paired eligibility changed')
        out=dict(unit=u,people=len(p),trials=int(n.sum()),paired_people=0,decision='Void. Each responder supplies one play, so no responder occurs in both play halves. GEN1 cannot select its rate or estimate the paired held-out gain. The fixed-rate operator check reproduces the structural refusal. No substitute gain or directional verdict.',shuffles=None)
    else:
        out=dict(unit=u,people=len(p),trials=int(n.sum()),margin=cal['margin'],shape_rates=cal['worlds'],panels={})
        for j,name in enumerate(('offer','offer_minus_expected')):
            k=op.kernel(y,s[:,:,j:j+1],a,p,h,.5,K=4,lobe_from=1,first=0,B=2000,n_shuffle=200,seed=42,streams=[name])
            v=op.verdict(k,'negative_lobe',m=cal['margin'])
            if len(p)<100 or cal['worlds'][0]['met']/cal['worlds'][0]['worlds']>.10 or cal['worlds'][1]['met']/cal['worlds'][1]['worlds']<.5:v={'verdict':'descriptive','reason':'Registered support or shape sensitivity was insufficient'}
            out['panels'][name]=dict(fit=k,reading=v)
        out['decision']='The primary stream is the actual offer. Offer minus the elicited expectation is a separately labelled table.'
    atomic(d/'execute_SUMMARY.json',out)
def check(u,d):
    if u=='GEN3-pws-bind':return pws.check(u,d)
    p=d/'execute_SUMMARY.json';assert read(p)['unit']==u
    return {p.name:filehash(p)}
