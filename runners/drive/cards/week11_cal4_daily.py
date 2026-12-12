"""Source-shaped daily anger calibrations on 0062 and 0072.

DESIGN CHECK (2026-12-10). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: Under the null, a shared pleasantness
factor can lower both feelings and mimic a respect-specific reduction in
anger. The source's ordinal cuts and missing-day rate can inflate this false
positive. Under the alternative, planting a respect-specific reduction in
anger should recover a positive crossed contrast. Bridging a missing day can
instead attenuate it into a false negative. These daily instruments have no
criticism episode. Only adjacent days contribute.
Verdict bands per arm, exhaustive: an absent source margin or insufficient
pair support is void. A null pass rate above 0.10 or recovery below 0.50 at
the smallest plant restricts the reading to description. Otherwise the
registered operator supplies met, missed, undecided or void. A carry miss
alone cannot establish absence.
"""
from pathlib import Path
import sys
import tempfile
import numpy as np
import pandas as pd
from runners.stage14.common import atomic, filehash, read
from . import week11_bindings_clock as bind, week11_bundle as bundle, week11_cal4 as base
from . import week11_diary_shapes as shapes, week11_rge1 as empirical

UNITS = {'CAL4-'+u for u in empirical.DAILY}


def design(unit):
    if unit not in UNITS:
        raise ValueError(unit)
    pins = bind.files('RGE1-bind')
    return dict(inputs=[*pins,Path(__file__),Path(shapes.__file__),Path(empirical.__file__),
                        Path(bind.__file__),Path(bundle.__file__),bundle.BASE/'pf_closes.py',
                        bundle.BASE/'ops/op_closes.py'],
                expected=pins,requires=[empirical.original.UNIT],peak=1.8,cap=24000,
                operations=['execute'],source='Source-shaped invented daily diaries '+unit[-4:])


def shape(frame, feelings, features):
    valid = frame.dropna(subset=feelings+features)
    if valid.empty or frame.duplicated(['id','day']).any():
        raise ValueError('Unsupported daily shape')
    people = int(frame.id.nunique())
    days = int(frame.day.max()-frame.day.min()+1)
    if not 0 < len(valid) <= people*days:
        raise ValueError('Invalid daily coverage')
    return dict(people=people,days=days,prompts=1,valid_days=len(valid),dated_days=len(frame),
                answers={k:shapes.hist(valid[c]) for k,c in zip(('anger','sad','resp','conn'),feelings+features,strict=True)})


def edits(source, unit, s):
    cuts = {k:(v['values'],v['cumulative_below_max']) for k,v in s['answers'].items()}
    if any(len(a)<2 or len(b)!=len(a)-1 for a,b in cuts.values()):
        raise ValueError('An item has insufficient response support')
    setup = 'DAILY_CUTS = '+repr(cuts)+'\ndef diary_answer(z, name):\n    values, cum = DAILY_CUTS[name]\n    return np.asarray(values)[np.searchsorted(cuts(cum), z)]\n'
    original = source.read_text('utf8')
    episode = original[original.index('    if "ep" in w:'):original.index('    return (pid, sl // K')]
    presence = s['valid_days']/(s['people']*s['days'])
    return [
        ('def simulate(rng, P, D, K, w):',setup+'\ndef simulate(rng, P, D, K, w):'),
        ('SHAPES = [("big", 2270, 8, 3, 20), ("small", 330, 19, 5, 10)]',
         'SHAPES = '+repr([(unit[-4:],s['people'],s['days'],1,20)])),
        ('rng.random((P, slots)) < 0.6 * 0.9','rng.random((P, slots)) < '+repr(presence)),
        ('cut(lat[0], CUT["anger_x"] if fl else CUT["anger"])','diary_answer(lat[0], "anger")'),
        ('cut(lat[1], CUT["sad"])','diary_answer(lat[1], "sad")'),
        ('cut(lat[2], CUT["resp_x"] if fl else CUT["mid"])','diary_answer(lat[2], "resp")'),
        ('cut(lat[3], CUT["mid"])','diary_answer(lat[3], "conn")'),
        (episode,'    episode = None  # daily questionnaire has no episode item\n'),
        ('r, float(ep.mean())','r, None')]


def fixture():
    f = pd.DataFrame(dict(id=['a','a','b','b','c'],day=[1,3,1,2,3],
                          x=[1.,2.,3.,2.,3.],y=[4.,3.,2.,1.,2.],
                          r=[-3.,-1.,-2.,-2.,-1.],c=[1.,np.nan,4.,1.,4.]))
    s = shape(f,['x','y'],['r','c'])
    assert (s['people'],s['valid_days'],s['days'])==(3,4,3)
    source = bundle.BASE/'pf_closes.py'
    sys.path.insert(0,str(bundle.BASE/'ops'))
    with tempfile.TemporaryDirectory() as tmp:
        p = base.copyedit(source, Path(tmp), edits(source,'CAL4-RGE1-0062',s))
        sim = base.load('round42_daily_fixture',p)
        pid,day,prompt,feel,feat,ep = sim.simulate(np.random.default_rng(4),50,3,1,sim.WORLDS['ONE_ep05'])
        assert ep is None and set(prompt)=={0} and set(day)<={0,1,2}
        assert set(feat[:,0])<=set(s['answers']['resp']['values'])
    return dict(daily_only=True,calendar_gaps_preserved=True,native_answer_cuts=True)


def run(unit, directory, mode):
    if unit not in UNITS or mode!='execute':
        raise ValueError((unit,mode))
    daily_unit=unit.removeprefix('CAL4-')
    prior=read(bundle.gear.ROOT/empirical.original.UNIT/'execute_SUMMARY.json')['diaries'][unit[-4:]]
    frame,feel,feat,_,pairs=empirical.inputs(daily_unit,prior)
    s=shape(frame,feel,feat)
    source=bundle.BASE/'pf_closes.py'
    program=base.copyedit(source,directory,edits(source,unit,s))
    sys.path.insert(0,str(bundle.BASE/'ops'))
    sim=base.load('round42_daily_calibration',program)
    labels=list(sim.WORLDS)
    cases={}
    for wi,name in enumerate(labels):
        results=[]
        for rep in range(20):
            p=directory/f'world-{wi:02d}-{rep:02d}.json'
            if p.exists():
                r=read(p)
            else:
                _,_,_,r,_=sim.task((0,wi,rep))
                atomic(p,r)
            results.append(r)
        cases[name]=results
    out=[];margins={}
    for kind,stat,floor in [('closes_specifically','angle',.11),('ends_carry','angle_carry',.53)]:
        estimates=[a[stat]['est'] for name in sim.NOTHING for r in cases[name]
                   if (a:=r['fit'].get('all')) and a[stat]['est'] is not None]
        m=max(floor,float(np.quantile(estimates,.95))) if estimates else None
        key=kind+'-all';margins[key]=m
        for name,results in cases.items():
            verdicts=[sim.O.verdict(r,kind,m=m,which='all')['verdict'] for r in results] if m is not None else ['void']*len(results)
            out.append(dict(world=name,contrast=key,worlds=len(results),counts={k:verdicts.count(k) for k in ('met','missed','undecided','void')}))
    atomic(directory/'execute_SUMMARY.json',dict(unit=unit,margins=margins,worlds=out,
        counts={k:v for k,v in s.items() if k!='answers'}|dict(complete_pairs=pairs),source_answer_counts=s['answers'],
        bootstrap=sim.B_RUN,shuffles=sim.N_SH,limit='One opportunity per calendar day with independently sampled missing days. This cannot reproduce person-specific missingness. The daily source supplies no episode comparison.'))


def check(unit,directory):
    p=directory/'execute_SUMMARY.json'
    s=read(p)
    if s['unit']!=unit or len(s['worlds'])!=32 or set(s['margins'])!={'closes_specifically-all','ends_carry-all'}:
        raise ValueError('Incomplete daily calibration')
    return {v.name:filehash(v) for v in (p,directory/'pf_closes.py.diff')}
