"""Source-matched Round 42 calibrations. Each simulation uses only permitted source-shape edits.
DESIGN CHECK (2026-12-10). Lessons read: LESSONS sections 2, 3 and 5. Gates, null/alternative/direction: Under the null the original false-positive rate can change with reliability and discretisation. Under the alternative the planted signal is recovered. Failure direction: an insensitive simulator cannot support a negative empirical finding. Verdict bands per arm, exhaustive: below 0.50 planted recovery or above 0.10 null passes limits a verdict to description; invalid inputs withhold calibration.
"""
from pathlib import Path
import difflib, importlib.util, math, sys, time
import numpy as np
from scipy.special import ndtri
from runners.stage14.common import read,atomic,filehash
from . import week11_open_sources as src,week11_bundle as bundle
def design(unit):
    if unit == 'CAL4-TRC1-0056':
        from . import week11_lat2_calibration as calibration
        spec = calibration.design(unit)
        spec['inputs'].append(Path(calibration.__file__))
        return spec
    if unit=='CAL4-replay':
        from . import week11_full_replay as replay
        return replay.design()
    if unit in ('CAL4-RGE1-0062','CAL4-RGE1-0072'):
        from . import week11_cal4_daily as daily
        return daily.design(unit)
    pins=bundle.materialize()
    if unit=='CAL4-GEN3-ugm':
        b=src.ugm_inputs(); cap=18000;peak=2
    elif unit=='CAL4-MNP2-tus':
        spec=src.tus.design('TUS1-product');b=spec['expected'];cap=165000;peak=4
    else:raise ValueError(unit)
    extra=[Path(src.__file__),Path(src.tus.__file__)]
    if unit.endswith('tus'):extra+=spec['inputs']
    return dict(inputs=[*pins,*b,*extra],expected={**pins,**b},cap=cap,peak=peak,source='Round 42 invented data with source-level counts and response distribution.',operations=['execute'])
def fixture():
    import pandas as pd
    f=pd.DataFrame(dict(trial=[1,2,4,5],reward=[1]*4,RP=[.5]*4,feedback_X1=[2]*4))
    assert src.prefix(f).trial.tolist()==[1,2]
    x=np.arange(8,dtype=float).reshape(2,4);assert abs(signal_fraction(x,2*x+5)-1)<1e-12
    cuts=38+7*ndtri(np.arange(1,7)/7);assert np.all(np.diff(cuts)>0)
    from . import week11_cal4_daily as daily
    from . import week11_full_replay as replay
    from . import week11_lat2_calibration as calibration
    return dict(first_gap_excluded=True,within_play_signal_recovered=True,seven_answers=True,daily=daily.fixture(),
                full_table_comparator=replay.fixture(), lat2_shape=calibration.fixture())
def signal_fraction(x,y):
    valid=np.isfinite(y)
    x=np.where(valid,x,np.nan);x=x-np.nanmean(x,axis=1,keepdims=True);y=y-np.nanmean(y,axis=1,keepdims=True)
    x=x[valid];y=y[valid];den=float(x@x)*float(y@y);return float((x@y)**2/den) if den>0 else 0
def copyedit(source,d,edits):
    orig=source.read_text('utf8');new=orig
    for before,after in edits:
        if new.count(before)!=1:raise ValueError('Unexpected calibration source: '+source.name)
        new=new.replace(before,after)
    path=d/source.name;path.write_text(new,encoding='utf8')
    (d/(source.name+'.diff')).write_text(''.join(difflib.unified_diff(orig.splitlines(True),new.splitlines(True),fromfile='bundle/'+source.name,tofile='unit/'+source.name)),encoding='utf8')
    return path
def load(name,p):
    spec=importlib.util.spec_from_file_location(name,p); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def run(unit,d,mode):
    if unit == 'CAL4-TRC1-0056':
        from . import week11_lat2_calibration as calibration
        return calibration.run(unit,d,mode)
    if unit=='CAL4-replay' and mode=='execute':
        from . import week11_full_replay as replay
        return replay.run(d)
    if unit in ('CAL4-RGE1-0062','CAL4-RGE1-0072'):
        from . import week11_cal4_daily as daily
        return daily.run(unit,d,mode)
    if mode!='execute':raise ValueError(mode)
    base=bundle.BASE;ops=base/'ops';sys.path.insert(0,str(ops))
    if unit=='CAL4-GEN3-ugm':
        y,s,_,_,_,n=src.ugm()
        if n.min()!=n.max():
            atomic(d/'execute_SUMMARY.json',dict(unit=unit,disposition='Source has unequal trial prefixes. A rectangular world would silently change the sample.',people=len(n),prefix_histogram={str(int(k)):int((n==k).sum()) for k in set(n)}));return
        frac=signal_fraction(s[:,:,0],y)
        if not 0<frac<1:raise ValueError('Signal share cannot set a finite positive noise scale')
        # Uniform event variance is 1/12. Demeaning multiplies independent
        # signal and noise variances by the same within-play correction.
        noise=10*math.sqrt((1-frac)/(12*frac))
        p=copyedit(base/'pf_kernel_every.py',d,[('P, T = 200, 19',f'P, T = {len(n)}, {n[0]}'),('A_COEF, NOISE = 10.0, 6.0',f'A_COEF, NOISE = 10.0, {noise!r}')])
        m=load('pf_ugm42',p); rows=[]; null=[]
        for i,v in enumerate(m.FS):
            cache=d/f'world-{i}.json';items=read(cache) if cache.exists() else []
            for k in range(len(items),m.N_REP):
                items.append(m.job((i,k)))
                if len(items)%5==0:atomic(cache,items)
            atomic(cache,items);rows.append(dict(plant=v,worlds=len(items),met=sum(x['vmet'] for x in items),void=sum(x['void'] for x in items),shuffle_met=sum(x['sh'] for x in items),shuffles=sum(x['shn'] for x in items)))
            if v==0:null=[-q['lr'] for q in items]
        atomic(d/'execute_SUMMARY.json',dict(unit=unit,people=len(n),trials=int(n[0]),measured_within_play_signal_fraction=frac,noise=noise,worlds=rows,margin=max(.1,float(np.quantile(null,.95))),script=filehash(p),limit='The offer alone estimates the within-player signal in this one-session game.'))
    elif unit=='CAL4-MNP2-tus':
        f,sel=src.tus_episodes();y=f.WUMEANING[sel].to_numpy()
        if not np.isin(y,np.arange(7)).all():raise ValueError('Answer outside 0–6')
        counts=np.bincount(y.astype(int),minlength=7); n=len(y);probs=np.cumsum(counts)[:-1]/n
        if np.any((probs<=0)|(probs>=1)):raise ValueError('Boundary response absent')
        # One set of fixed cut points preserves the differences between the four response functions.
        cuts=(38+7*ndtri(probs)).tolist()
        op=copyedit(ops/'op_thirds.py',d,[('y = np.clip(np.rint(mean + 7.0 * v), 7, 49)','y = np.searchsorted('+repr(cuts)+', mean + 7.0 * v, side="right")')])
        mod=load('op_thirds42_tus',op);sys.modules['op_thirds']=mod
        p=copyedit(base/'pf_thirds.py',d,[('SIZES = [(805, 40), (4000, 20)]','SIZES = [('+str(n)+', 40)]')]);m=load('pf_thirds42_tus',p)
        # Probe a WHOLE world with its registered bootstrap and shuffles under this reservation.
        start=time.process_time();zz=m.O._simulate(np.random.default_rng([42,303,0,0,0,0]),n,'sum',resp='lin')
        probe=m.O.run(*zz,B=m.B_RUN,n_shuffle=m.NSH,B_shuffle=100,seed=0,y_max=6)
        first=time.process_time()-start;start=time.process_time()
        m.O.run(*zz,B=m.B_RUN,n_shuffle=0,B_shuffle=100,seed=3,y_max=6);other=time.process_time()-start
        projected=12*(3*first+37*other);row_cap=bundle.gear.ROW_LIMITS['CAL4']
        basis=dict(unit=unit,people=n,answer_counts=counts.tolist(),cutpoints=cuts,script=filehash(p),operator=filehash(op),cpu_with_shuffle=first,cpu_no_shuffle=other,projected_cpu_seconds=projected,row_limit=row_cap)
        if projected>row_cap:
            atomic(d/'execute_SUMMARY.json',{**basis,'disposition':'Cost-held at the full CAL4 row limit; no margin or empirical verdict.'});return
        if projected>165000:
            atomic(d/'execute_SUMMARY.json',{**basis,'disposition':'Larger measured reservation required; no margin or empirical verdict.'});return
        rows=[];null=[]
        for ki in range(3):
            for ri in range(4):
                target=d/f'cell-{ki}-{ri}.json'
                values=read(target)['values'] if target.exists() else m.cell((0,ki,ri))
                atomic(target,dict(values=values));rows.append(values)
                if ki==0:
                    for j in range(40):
                        yy,a,b=m.O._simulate(np.random.default_rng([42,303,0,ki,ri,j]),n,'sum',resp=m.RESPS[ri])
                        # Point estimator uses the registered tie-breaking. No new draws enter the percentile.
                        q=m.O.run(yy,a,b,B=20,n_shuffle=0,seed=j,y_max=6);null.append(q['tau_contrast']['est'])
        atomic(d/'execute_SUMMARY.json',{**basis,'world_rows':rows,'null_95':float(np.quantile(null,.95)),'margin_product':max(.10,float(np.quantile(null,.95))),'margin_sum':max(.15,float(np.quantile(null,.95))),'limit':'The same sampled episode and seven-answer scale as the time-use comparison; response functions share fixed cuts.'})
    else:raise ValueError(unit)
def check(unit,d):
    if unit == 'CAL4-TRC1-0056':
        from . import week11_lat2_calibration as calibration
        return calibration.check(unit,d)
    if unit=='CAL4-replay':
        from . import week11_full_replay as replay
        return replay.check(d)
    if unit in ('CAL4-RGE1-0062','CAL4-RGE1-0072'):
        from . import week11_cal4_daily as daily
        return daily.check(unit,d)
    p=d/'execute_SUMMARY.json'
    if read(p)['unit']!=unit:raise ValueError('Missing calibration summary')
    return {p.name:filehash(p)}
