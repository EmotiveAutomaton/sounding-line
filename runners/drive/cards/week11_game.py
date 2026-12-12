"""Round 42 registered phone fits. The original training rates and parity roster stay frozen.
DESIGN CHECK (2026-12-10). Lessons read: LESSONS, sections 3 to 5. Under the null, a faster leak can improve the slope fit with positive oldest weights. Under the alternative, an older negative weight survives person resampling and disappears under trial shuffling. Failure direction: treating a faster leak as a preferred rise produces a false positive. Verdict bands per arm, exhaustive: admit a negative lobe only with its interval below zero and the newest weight above zero. A supported lobe smaller than the registered size is missed. Insufficient support or excess shuffle hits void the comparison. Otherwise it remains undecided. A faster exponential can imitate a slope. Only a signed free kernel
with a positive newest weight separates a negative lobe. Registered within-play
shuffles preserve all three event streams together. A made game precedes admission.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import read, atomic, filehash
from . import week9_block2_game as game, week11_bundle as bundle

CAPS = {'GEN2-weights':10000,'GEN2-kernel':36000,'GEN2-free':42000,'GEN2-bands':49000,
        'PSL1-run':32000,'PSL1-peak':32000,'PSL1-ends':36000}
VARIANTS = {'SEN3-GEN2-K6':(6,3),'SEN3-GEN2-K10':(10,3),'SEN3-GEN2-lobe2':(8,2),'SEN3-GEN2-lobe4':(8,4)}
PREV=game.phone.RATE.parents[2].parent/'drive-week10-20261205/GEN1-rate'
# Bind the previous campaign by its official path, independent of the mounted source.
from .week10_gear import ROOT as W10
PREV=W10/'GEN1-rate'
STREAMS=['certain','gamble_mean','prediction_error']
def design(unit):
    if unit == 'PSL1-pws-pairs':
        from . import week11_cleaning_reference
        return week11_cleaning_reference.design(unit)
    if unit not in CAPS and unit not in VARIANTS: raise ValueError(unit)
    info=game.design('SET4',10000,5.)
    files=bundle.materialize()
    deps=[bundle.BASE/'ops'/n for n in ['op_kernel.py','op_model_compare.py']]
    receipt=bundle.BASE.parent/'SELFTESTS.json'
    assert 'op_kernel.py: selftest ok' in read(receipt)['lines'] and 'op_model_compare.py: selftest ok' in read(receipt)['lines']
    p=PREV/'execute_SUMMARY.json'
    assert filehash(p)==read(PREV/'COMPLETE.json')['results'][p.name]
    return dict(inputs=[*info['inputs'],Path(bundle.__file__),*deps,receipt,p,PREV/'COMPLETE.json'],
                expected={**info['expected'],**{d:files[d] for d in deps}}, operations=['execute'],
                cap=CAPS.get(unit,30000),peak=5.8,source='Rutledge phone game, previously qualified repeat plays, class P')
def signals(plays):
    take=plays[:,:,6]; ev=(plays[:,:,3]+plays[:,:,4])*.5
    return np.stack([plays[:,:,2]*(1-take),ev*take,(plays[:,:,7]-ev)*take],axis=-1)
def fixture():
    from . import week11_cleaning_reference
    op=bundle.operator('kernel')
    p=np.zeros((2,30,15));p[:,:,9]=np.nan;p[:,[0,3,5,8,10,13,15,18,20,23,26,29],9]=50
    p[:,:,2]=2.;p[:,:,3]=3;p[:,:,4]=1.;p[:,:,6]=np.arange(30)%2;p[:,:,7]=4
    y,c=game.phone.game.clock(p);x,yy,_=game.phone.history(p,.7)
    np.testing.assert_allclose(op.features(signals(p),c,.7,first=2)['level'],x[:,2:],atol=1e-10)
    np.testing.assert_array_equal(y,yy)
    return dict(clock_and_three_streams=True,operator_selftest=True,known_answer=True,
                cleaning_reference=week11_cleaning_reference.fixture())
def gains(op,y,f,models,comp,who,half,added,dir,key):
    def call(ff):return op.gains(y,ff,models,who,half,pairs=comp,B=2000,seed=42,min_gain=.002)
    fit=call(f)
    if fit.get('void'): return {'fit':fit,'shuffles':None}
    ck=dir/(key+'-shuffle.json'); state=read(ck) if ck.exists() else dict(done=0,met={k:0 for k in fit['diff']})
    for i in range(state['done'],200):
        rng=np.random.default_rng([42,11,i])
        # For a running/peaked slope, the first rating has no previous slope.
        # Keep its missingness in place on every copy.
        start=1 if added[0] in ('run','peak') else 0
        ix=rng.random(y[:,start:].shape).argsort(axis=1)[:,:,None]
        repl={k:np.concatenate([f[k][:,:start,:],np.take_along_axis(f[k][:,start:,:],ix,axis=1)],axis=1) for k in added}
        cp=call(dict(f,**repl))
        if cp.get('void') or cp['n_obs_used']!=fit['n_obs_used']: raise ValueError('Shuffle changed support')
        for k,v in cp['diff'].items():state['met'][k]+=int(v['verdict']=='met')
        state['done']=i+1;atomic(ck,state)
    return dict(fit=fit,shuffles=state)
def run(unit,d,mode):
    if unit == 'PSL1-pws-pairs':
        from . import week11_cleaning_reference
        return week11_cleaning_reference.run(unit, d, mode)
    if mode!='execute':raise ValueError(mode)
    op=bundle.operator('kernel')
    plays,who,attempt,counts=game.source()
    half=attempt%2
    common=np.intersect1d(who[half==0],who[half==1]); keep=np.isin(who,common)
    if len(common)!=14808 or int(keep.sum())*10!=579320: raise ValueError('Parity roster differs from GEN1')
    plays,who,half=plays[keep],who[keep],half[keep]
    y,c=game.phone.game.clock(plays); s=signals(plays);del plays
    rates=list(read(PREV/'execute_SUMMARY.json')['selected_by_training_half_and_fold'].values())
    if set(rates)!={.7}:raise ValueError('Training selections changed')
    chosen=rates[0]; fixed=read(game.phone.RATE)['panels']['all_players']['development_rates'][0]
    res={'unit':unit,'people':len(common),'plays':len(who),'registered_rates':[fixed,chosen],'panels':{}}
    if unit=='GEN2-weights':
        for label,r in [('fixed',fixed),('chosen',chosen),('two_rates',chosen)]:
            f=op.features(s,c,r,first=2)
            b={'level':f['level']}
            if label=='two_rates':b['level2']=op.features(s,c,r/2,first=2)['level']
            b.update({k:f[k] for k in ('slope','bend')})
            res['panels'][label]=op.weights(y[:,2:],b,who,half,B=2000,seed=42,streams=STREAMS)
    elif unit in {'GEN2-kernel','GEN2-bands'} or unit in VARIANTS:
        keys,inv,n=np.unique(who,return_inverse=True,return_counts=True)
        pop=n[inv];parts={'all':np.ones(len(who),bool)}
        if unit=='GEN2-bands': parts={str(a)+'-'+str(b): (pop>=a)&(pop<=b) for a,b in [(2,2),(3,3),(4,5),(6,7),(8,int(pop.max()))]}
        K,k=VARIANTS.get(unit,(8,3))
        for label,ix in parts.items():
            f=op.kernel(y[ix],s[ix],c[ix],who[ix],half[ix],chosen,K=K,lobe_from=k,first=2,B=2000,n_shuffle=200,seed=42,streams=STREAMS)
            res['panels'][label]=dict(fit=f,readings={kind:op.verdict(f,kind,stream=2) for kind in ['negative_lobe','shorter_memory','longer_memory']})
            atomic(d/('part-'+label+'.json'),res['panels'][label])
    else:
        if unit=='PSL1-ends':
            res['endpoints']={str(v):float(np.mean(y==v)) for v in (0,100)}
            take=~np.isin(y,[0,100]).any(axis=1)
            y,c,s,who,half=(a[take] for a in (y,c,s,who,half))
        f=op.features(s,c,chosen,first=2);y=y[:,2:]
        if unit=='GEN2-free':
            res['panels']['free']=gains(op,y,f,{'free':['lags','tail'],'free_sb':['lags','tail','slope','bend']},[('free_sb','free')],who,half,['slope','bend'],d,'free')
        else:
            for add in (['run','peak'] if unit=='PSL1-ends' else [unit.split('-')[-1]]):
                models={}; pairs=[]
                for m,bb in [('lsb',['level','slope','bend']),('fsb',['lags','tail','slope','bend'])]:
                    models[m]=bb;models[m+'_'+add]=bb+[add];pairs.append((m+'_'+add,m))
                p=gains(op,y,f,models,pairs,who,half,[add],d,add)
                p['weights']={v:op.weights(y,{k:f[k] for k in models[v]},who,half,B=2000,seed=42) for v,_ in pairs}
                res['panels'][add]=p
    atomic(d/'execute_SUMMARY.json',res)
def check(unit,d):
    if unit == 'PSL1-pws-pairs':
        from . import week11_cleaning_reference
        return week11_cleaning_reference.check(unit, d)
    p=d/'execute_SUMMARY.json';r=read(p)
    if r['unit']!=unit or not r['panels']:raise ValueError('Missing fit')
    for v in r['panels'].values():
        if 'shuffles' in v and v['shuffles'] is not None and v['shuffles']['done']!=200:raise ValueError('Incomplete shuffles')
        if 'readings' in v and v['fit']['shuffles']['n']!=200:raise ValueError('Incomplete kernel shuffles')
    return {p.name:filehash(p)}
