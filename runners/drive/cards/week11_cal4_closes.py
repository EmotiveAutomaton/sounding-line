"""Match the Round 42 crossed anger simulation to the recorded 0057 diary shape.
DESIGN CHECK (2026-12-10). Lessons read: LESSONS sections 2, 3 and 5. Gates, null/alternative/direction: Under the null a common pleasantness factor makes both feelings fall and can imitate specific closing. Use four published null worlds and the 95th percentile of their angles, separately for all pairs, episode pairs and carry. Under the alternative the planted status-specific coefficient should pass its own threshold. Ignoring half-points in the joint respect item or filling unanswered prompts with zero can inflate apparent closure. Verdict bands per arm, exhaustive: below-floor or unsupported cells are void, false positives above one tenth or fewer than half the smallest plants recovered limit the real result to a description. Every other world keeps its met, missed, undecided or void reading from the shipped operator.
"""
from pathlib import Path
import sys,tempfile
import numpy as np
from . import week11_cal4 as base,week11_diary_shapes as src,week11_bundle as bundle,week11_bindings as bind,week7_answered_v1 as clock
from runners.stage14.common import read,atomic,filehash
UNIT='CAL4-RGE1-0057'
def design(u):
    if u!=UNIT:raise ValueError(u)
    f=bind.files('RGE1-bind')
    return dict(inputs=[*f,Path(bind.__file__),Path(base.__file__),Path(src.__file__),Path(clock.__file__),bundle.BASE/'pf_closes.py',bundle.BASE/'ops/op_closes.py'],expected=f,operations=['execute'],peak=2.,cap=46000,requires=['RGE1-bind-answered-h1'],source='Made diaries using the published angles and the aggregate clock, routing and ordinal support of 0057.')
def edits(s):
    p,d,k=(s[n] for n in ('people','days','prompts'));presence=s['valid_interaction_rows']/(p*d*k)
    if not 0<presence<=1:raise ValueError('Inconsistent interaction slots')
    ans=s['answers'];names={'anger':'int_angry','sad':'int_sad','resp':'respect','conn':'connection','crit':'status_criticised'}
    config={k:(ans[v]['values'],ans[v]['cumulative_below_max']) for k,v in names.items()}
    if any(len(v)<2 or len(c)!=len(v)-1 or c!=sorted(set(c)) or min(c)<=0 or max(c)>=1 for v,c in config.values()):raise ValueError('Unsupported source cuts')
    fixed="""ORDINALS = %s
def observed_answer(z, name):
    values, cum = ORDINALS[name]
    return np.asarray(values, dtype=float)[np.searchsorted(cuts(cum), z)]
""" % repr(config)
    return [
      ('def simulate(rng, P, D, K, w):',fixed+'\ndef simulate(rng, P, D, K, w):'),
      ('SHAPES = [("big", 2270, 8, 3, 20), ("small", 330, 19, 5, 10)]',repr('SHAPES').strip("'")+' = '+repr([('0057',p,d,k,20)])),
      ('rng.random((P, slots)) < 0.6 * 0.9','rng.random((P, slots)) < '+repr(presence)),
      ('cut(lat[0], CUT["anger_x"] if fl else CUT["anger"])','observed_answer(lat[0], "anger")'),
      ('cut(lat[1], CUT["sad"])','observed_answer(lat[1], "sad")'),
      ('cut(lat[2], CUT["resp_x"] if fl else CUT["mid"])','observed_answer(lat[2], "resp")'),
      ('cut(lat[3], CUT["mid"])','observed_answer(lat[3], "conn")'),
      ('cut(lat[4], CUT["crit"])','observed_answer(lat[4], "crit")')]
def fixture():
    h=src.hist([1,1,2,4,6,6]);a={k:h for k in ('int_angry','int_sad','connection','status_criticised')};a['respect']=src.hist([1,2.5,2.5,3,4.5,6])
    s=dict(people=50,days=4,prompts=3,valid_interaction_rows=400,answers=a)
    with tempfile.TemporaryDirectory() as t:
        sys.path.insert(0,str(bundle.BASE/'ops'));path=base.copyedit(bundle.BASE/'pf_closes.py',Path(t),edits(s));mod=base.load('w11_closes_fixture',path)
        pid,day,pr,fe,ft,ep=mod.simulate(np.random.default_rng(3),50,4,3,mod.WORLDS['ONE'])
        assert 0<len(pid)<600 and set(np.unique(ft[:,0]))<=set(a['respect']['values']) and np.any(ft[:,0]%1!=0)
        assert max(day)<4 and max(pr)<3 and len(ep)==len(pid)
    return dict(real_answer_support_retained=True,half_point_respect=True,missing_slots_excluded=True)
def run(u,d,mode):
    if u!=UNIT or mode!='execute':raise ValueError((u,mode))
    shape=src.closes();p=base.copyedit(bundle.BASE/'pf_closes.py',d,edits(shape));sys.path.insert(0,str(bundle.BASE/'ops'));w=base.load('w11_crossed_simulation',p)
    worlds=list(w.WORLDS);reps=w.SHAPES[0][-1];axes=[('closes_specifically','all','angle',.11),('closes_specifically','episode','angle',.18),('ends_carry','all','angle_carry',.53)]
    def saved(name,rep):
        wi=worlds.index(name);fn=d/f'w{wi}-r{rep}.json'
        if fn.exists():return read(fn)['fit']
        _,_,_,f,_=w.task((0,wi,rep));atomic(fn,dict(fit=f));return f
    thresholds={};rows=[]
    for kind,subset,stat,floor in axes:
        null=[]
        for name in w.NOTHING:
            for rep in range(reps):
                fit=saved(name,rep)['fit'].get(subset)
                if fit is not None and fit[stat]['est'] is not None:null.append(fit[stat]['est'])
        thresholds[kind+'-'+subset]=max(floor,float(np.quantile(null,.95))) if null else None
    for name in worlds:
        records=[saved(name,rep) for rep in range(reps)]
        for kind,subset,stat,_ in axes:
            key=kind+'-'+subset;margin=thresholds[key];verdicts=[]
            for a in records:
                if margin is None or a['fit'].get(subset) is None:verdicts.append('void')
                else:verdicts.append(w.O.verdict(a,kind,m=margin,which=subset)['verdict'])
            rows.append(dict(world=name,contrast=key,worlds=reps,counts={k:verdicts.count(k) for k in ('met','missed','undecided','void')}))
    atomic(d/'execute_SUMMARY.json',dict(unit=u,counts={k:shape[k] for k in ('people','days','prompts','valid_prompt_rows','valid_interaction_rows','complete_pairs','episode_pairs')},source_answer_counts=shape['answers'],margins=thresholds,worlds=rows,bootstrap=w.B_RUN,shuffles=w.N_SH,limit='The simulation samples the measured interaction share independently across the available slots. Fitting source-specific thresholds makes the two floor-only null variants alike. The result cannot calibrate person-specific missingness.'))
def check(u,d):
    p=d/'execute_SUMMARY.json';s=read(p)
    if s['unit']!=u or not s['worlds'] or len(s['margins'])!=3:raise ValueError('Missing world or margin')
    return {p.name:filehash(p),'pf_closes.py.diff':filehash(d/'pf_closes.py.diff')}
