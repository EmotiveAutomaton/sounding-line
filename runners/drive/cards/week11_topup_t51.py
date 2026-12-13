"""Test whether the two offered explanations can be recovered with one play per responder.

DESIGN CHECK (2026-12-12). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: under the null neither reference nor slope
wins reproducibly. Under the alternative the correct candidate beats its
competitor in at least 16 of 20 worlds for each plant. Failure direction: counting an invented second play as observed biases recovery upward.
Verdict bands per arm, exhaustive: both recoveries open the empirical call;
any lower recovery or a void paired fit closes it as could not say.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import read,filehash
from . import week11_bundle as bundle, week11_cal4 as cal4, week11_topup_worlds as worlds
from .week11_topup_gear import ROOT


def block_features(op,signal,after):
    fast=op.features(signal,after,.5,K=4,first=1)
    slow=op.features(signal,after,.8,K=4,first=1)
    return {'event':signal[:,1:,:],'second_reference':slow['level'],'slope':fast['slope']}


def coefficients(op,ratio):
    # The common contemporaneous event has coefficient ten. Match the sum
    # of lag 1–3 coefficients divided by the contemporaneous coefficient.
    impulse=np.zeros((1,7,1));impulse[0,1,0]=1
    basis=block_features(op,impulse,np.arange(1,8)[None,:])
    result={}
    for name in ('second_reference','slope'):
        b=basis[name][0,:4,0]
        c=10*ratio/(b[1:].sum()-ratio*b[0])
        if not np.isclose(c*b[1:].sum()/(10+c*b[0]),ratio):raise ValueError('Lobe plant does not reproduce its target')
        result[name]=float(c)
    return result


def design(u):
    if u!='T51-forms-cal':raise ValueError(u)
    paths=[]
    for k in ('GEN3-ugm-kernel','CAL4-GEN3-ugm'):
        t=ROOT/k/'COMPLETE.json';pins=read(t)['results']
        p=ROOT/k/'execute_SUMMARY.json'
        if pins[p.name]!=filehash(p):raise ValueError('Original source-specific calibration or kernel changed')
        paths.extend((t,p))
    verified=bundle.materialize()
    return dict(source='December 9 made offers game, observed 201-person roster and expectation-adjusted lobe',
                cap=1800,peak=.45,operations=['execute'],requires=['T51-bind'],
                inputs=[Path(__file__),Path(cal4.__file__),Path(bundle.__file__),*verified,*paths],expected=verified)


def fixture():
    op=bundle.operator('kernel')
    c=coefficients(op,-.08)
    assert c['second_reference']<0<c['slope']
    return {'two_impulse_responses_match_negative_lobe':True}


def run(u,d,mode):
    cal=read(ROOT/'CAL4-GEN3-ugm/execute_SUMMARY.json')
    n=cal['people'];trials=cal['trials']
    # The earlier receipt's trials field is the length per responder.
    if n!=201 or trials!=20:raise ValueError('Unexpected shape of the original game')
    op=bundle.operator('kernel')
    target=read(ROOT/'GEN3-ugm-kernel/execute_SUMMARY.json')['panels']['offer_minus_expected']['fit']['streams'][0]['lobe_ratio']['est']
    coef=coefficients(op,target)
    mod=cal4.load('round43_offers_made_world',bundle.BASE/'pf_kernel_every.py')
    mod.P,mod.T,mod.NOISE=n,trials,cal['noise']
    after=np.tile(np.arange(1,trials+1),(n,1))
    person=np.arange(n);half=person%2
    models={k:['event',k] for k in coef}
    evidence={}
    for i,(kind,c) in enumerate(coef.items()):
        other=next(k for k in coef if k!=kind)
        wins=voids=0;gains=[]
        for j in range(20):
            signal,y,_=mod.world(np.random.default_rng([43,51,i,j]),0.)
            blocks=block_features(op,signal,after)
            observed=y[:,1:]+c*blocks[kind][:,:,0]
            fit=op.gains(observed,blocks,models,person,half,pairs=[(kind,other)],B=2000,seed=j)
            if fit['void']:
                voids+=1
            else:
                contrast=next(iter(fit['diff'].values()))
                gains.append(contrast);wins+=int(contrast['lo']>0)
        evidence[kind]=dict(correct=wins,void=voids,worlds=20,coefficient=c,gains=gains)
    opens=all(v['correct']>=16 for v in evidence.values())
    worlds.summary(d,u,people=n,trials_per_person=trials,paired_people=0,matched_lobe_ratio=target,
                   reference_retention=.8,slope_reference_retention=.5,plants=evidence,opens=opens,
                   reading='met' if opens else 'could not say',
                   limit='Each responder contributes one 20-trial play. The registered comparison requires the same responder in both play halves.')


check=worlds.check
