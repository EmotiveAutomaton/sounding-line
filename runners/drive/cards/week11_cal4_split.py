"""Source-matched ANG1 made diaries. This adapter changes only source shape, setting frequencies and answer cuts in a working copy of pf_split.py.

DESIGN CHECK (2026-12-10). Lessons read: LESSONS sections 2, 3 and 5 on mock worlds, statistical controls and exhaustive verdicts.
Gates, null/alternative/direction: Under the null an even split on the latent scale can look setting-bound because rounding at the floor shifts the observed fraction upward. Move the upper margin up or the lower one down until neither direction meets in more than one of twenty equal-split worlds. Under the alternative a setting share of 0.6 should clear the upper margin and a share of 0.4 should clear the lower margin. Using two halves of the same study day can falsely reproduce a setting effect, so keep day parity, the published day effect and whole-person resampling. A missing ordinal category stops this implementation before any threshold is selected.
Verdict bands per arm, exhaustive: for each direction, report the registered operator's met, missed, undecided and void counts at each plant. If no margin qualifies in the allowed range, report void. If the even-split pass rate is over 0.10 or the corresponding smallest plant is recovered in fewer than half of its worlds, the real comparison remains descriptive. No duration or causal origin is inferred from the split.
"""
from pathlib import Path
import numpy as np
from . import week11_diary_shapes as shapes,week11_cal4 as original,week11_ang1 as empirical,week11_bindings as bind,week11_bundle as bundle
from runners.stage14.common import atomic,read,filehash
U={'CAL4-ANG1-0057':'0057','CAL4-ANG1-0056':'0056'}
def design(unit):
    code=U[unit];f=bind.files('ANG1-bind'); src=bundle.BASE/'pf_split.py'
    return dict(inputs=[*f,Path(bind.__file__),Path(shapes.__file__),Path(empirical.__file__),Path(original.__file__),src,bundle.BASE/'ops/op_split.py'],expected=f,source='Made diaries matched to the public EMOTIONS study '+code,operations=['execute'],cap=36000,peak=1.5,requires=['ANG1-bind'])
def edits(s):
    n=s['people']; counts=np.asarray(s['kind_counts']); y=np.asarray(s['answer_counts'])
    if n<1 or len(counts)!=3 or len(y)!=6 or (y==0).any() or (counts<=0).any() or y.sum()!=counts.sum():raise ValueError('Source cannot bind every ordinal cut or the three reviewed kinds.')
    days=int(s['calendar_days']); t=float(s['mean_interactions']); n_kind=len(counts)
    if days<2 or not (np.isfinite(t) and t>0):raise ValueError('Insufficient study days or nonpositive source mean')
    return [
      ('def simulate(rng, P, T, vp, vs, mode):', 'ROWS = [(label, '+str(n)+', '+repr(t)+', vp, vs, half) for label, _, __, vp, vs, half in ROWS]\n\ndef simulate(rng, P, T, vp, vs, mode):'),
      ('PROBS = np.array([0.35, 0.25, 0.15, 0.10, 0.10, 0.05])','PROBS = np.array('+repr((counts/counts.sum()).tolist())+')'),
      ('OFF = np.array([0.3, 0.0, -0.2, 0.5, 0.1, -0.3])','OFF = np.array([0.3, 0.0, -0.2, 0.5, 0.1, -0.3])[:'+str(n_kind)+']'),
      ('CUM = np.array([0.70, 0.82, 0.90, 0.95, 0.98])','CUM = np.array('+repr((y.cumsum()[:-1]/y.sum()).tolist())+')'),
      ('rng.choice(6, size=n','rng.choice('+str(n_kind)+', size=n'),
      ('rng.integers(0, 8, size=n)','rng.integers(0, '+str(days)+', size=n)'),
      ('rng.standard_normal((P, 6))','rng.standard_normal((P, '+str(n_kind)+'))'),
      ('rng.standard_normal((P, 8))','rng.standard_normal((P, '+str(days)+'))')]
def thresholds(evaluate,even):
    high,low=55,45
    while high<=100 and sum(evaluate(f,'setting_bound',high/100)=='met' for f in even)>1:high+=1
    while low>=0 and sum(evaluate(f,'person_bound',low/100)=='met' for f in even)>1:low-=1
    return (None if high>100 else high/100,None if low<0 else low/100)
def fixture():
    import tempfile,sys
    ref=dict(people=40,kind_counts=[80,60,40],answer_counts=[65,50,30,20,10,5],calendar_days=7,mean_interactions=4.5)
    with tempfile.TemporaryDirectory() as tmp:
        s=bundle.BASE/'pf_split.py';d=Path(tmp);sys.path.insert(0,str(bundle.BASE/'ops'))
        p=original.copyedit(s,d,edits(ref));w=original.load('w11_invented_kind_check',p)
        for planted in (.4,.5,.6):
            out=w.simulate(np.random.default_rng(42),40,4.5,1-planted,planted,'day')
            assert np.all(np.isin(out[2],[0,1,2])) and np.all(np.isin(out[3],[0,1])) and out[0].min()>=1 and out[0].max()<=6
    hi,lo=thresholds(lambda f,k,m:'met' if k=='setting_bound' and m<.57 or k=='person_bound' and m>.44 else 'undecided',[{}]*20)
    assert (hi,lo)==(.57,.44)
    return dict(three_source_settings=True,published_offsets_in_provider_order=True,observed_ordinals=True,even_world_margin_moves_separately=True)
def run(unit,d,mode):
    import sys
    if mode!='execute':raise ValueError(mode)
    s=shapes.split(U[unit]);base=bundle.BASE;sys.path.insert(0,str(base/'ops'))
    p=original.copyedit(base/'pf_split.py',d,edits(s));w=original.load('w11_fitted_split_world',p)
    # Keep the original rows and their seed indices when replacing P and T. Choose only the three shares the sheet registers on each source.
    ix={round(vs,1):i for i,(name,_,__,vp,vs,half) in enumerate(w.ROWS) if name=='big' and half=='day' and abs(vp+vs-1)<1e-10 and round(vs,1) in (.4,.5,.6)}
    if set(ix)!={.4,.5,.6}:raise ValueError('Missing a registered planted share')
    results={}
    for share in (.5,.4,.6):
        a=[]
        for rep in range(w.NREP):
            q=d/('world-'+str(int(share*100))+'-'+str(rep)+'.json')
            if q.is_file():f=read(q)['fit']
            else:
                _,_,f=w.task((ix[share],rep));atomic(q,dict(source_script=filehash(p),fit=f))
            a.append(f)
        results[share]=a
    evaluate=lambda f,k,m:w.O.verdict(f,k,m=m)['verdict']
    high,low=thresholds(evaluate,results[.5]);rows=[]
    for share,fs in results.items():
        for code,threshold in [('setting_bound',high),('person_bound',low)]:
            futures=[evaluate(f,code,threshold) for f in fs] if threshold is not None else ['void']*len(fs)
            rows.append(dict(planted_share=share,contrast=code,margin=threshold,worlds=len(futures),counts={v:futures.count(v) for v in ('met','missed','void','undecided')}))
    atomic(d/'execute_SUMMARY.json',dict(unit=unit,shape=s,registered_worlds=rows,setting_margin=high,person_margin=low,shuffles_per_world=w.N_SH,bootstrap_per_world=w.B_RUN,script_sha256=filehash(p),diff_sha256=filehash(d/(p.name+'.diff')),limit='Fixed day effects and published kind offsets survive the change to three kinds. How anger is reported in each kind can still shape the measured split.'))
def check(unit,d):
    p=d/'execute_SUMMARY.json';r=read(p)
    if r['unit']!=unit or len(r['registered_worlds'])!=6:raise ValueError('Incomplete calibration grid')
    return {p.name:filehash(p),'pf_split.py.diff':filehash(d/'pf_split.py.diff')}
