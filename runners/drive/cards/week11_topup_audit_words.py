"""Refit the D33 own-history surprise slope on the frozen evaluation words.

DESIGN CHECK (2026-12-12). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: under the null session progress and total
writing activity account for the old positive slope. Under the alternative
the adjusted slope is positive. Failure direction: a longer session can make the unadjusted slope higher than its true value, increasing false positive findings.
Verdict bands per arm, exhaustive: a nonpositive upper bound is gone. A
crossing interval or a positive slope without a matched world is could not say.
"""
import gzip
import json
from pathlib import Path

import numpy as np
from runners.stage14.common import read,filehash
from . import timing_checkpoint as fit, timing_stats, timing_d33 as original
from . import week11_topup_taud as audit, week11_topup_worlds as worlds

PUBLIC=audit.STAGE/'DRIVE/D33.json'
SOURCE=audit.ROOT.parent/'drive-wave-20261017-w1/D33'


def design():
    old=read(PUBLIC);complete=read(SOURCE/'COMPLETE.json');plan=read(SOURCE/'PLAN.json')
    p=Path(plan['inputs']['p6_index']);terminal=Path(plan['inputs']['p6_completion'])
    name=p.resolve().relative_to(terminal.parent.resolve()).as_posix()
    pins={SOURCE/'COMPLETE.json':old['complete_sha256'],SOURCE/'PLAN.json':old['plan_sha256'],
          p:read(terminal)['outputs'][name]}
    for n in ('output/D33_INTERMEDIATES.json.gz','output/D33_PRIMARY.json'):
        pins[SOURCE/n]=complete['outputs'][n]
    if not np.array_equal(np.sign(standardize([[1,3,5],[2,4,6]])),[[-1,-1,-1],[1,1,1]]):
        raise ValueError('Position, duration and count fixture failed')
    return dict(source='CoAuthor D33 original evaluation words and P6 verified session clocks',
                cap=12000,peak=2.8,requires=['TAUD-class','TAUD-SL-D17'],operations=['execute'],
                inputs=[Path(__file__),Path(original.__file__),Path(fit.__file__),Path(timing_stats.__file__),PUBLIC,terminal,*pins],expected=pins)


def standardize(rows):
    a=np.log1p(np.asarray(rows,float))
    if not np.isfinite(a).all() or np.any(a.std(axis=0)==0):raise ValueError('Unusable session column')
    return (a-a.mean(axis=0))/a.std(axis=0)


def run(u,d):
    plan=read(SOURCE/'PLAN.json');p=Path(plan['inputs']['p6_index'])
    with gzip.open(SOURCE/'output/D33_INTERMEDIATES.json.gz','rt',encoding='utf8') as stream:rows=json.load(stream)['rows']
    needed={r['session'] for r in rows};clock={}
    for f in read(p):
        k=f['session']
        if k not in needed:continue
        path=(p.parent/f['file']).resolve();path.relative_to(p.parent.resolve())
        if k in clock or filehash(path)!=f['sha256']:raise ValueError('Ambiguous or changed session')
        record=original.gzread(path);seconds=(record['end_at']-record['timestamp'])/1000
        if seconds<0:raise ValueError('Session ends before its recorded start')
        clock[k]=(seconds,sum(bool(w['is_word']) for w in record['words']))
    if set(clock)!=needed:raise ValueError('A session clock is missing')
    y=[r['log_pause'] for r in rows];writers=[r['writer'] for r in rows]
    x=np.array([[r['personal_surprise'],1.,r['population_surprisal'],r['length'],r['log_frequency'],
                 r['sentence_start'],r['after_punctuation']] for r in rows])
    old=read(SOURCE/'output/D33_PRIMARY.json')
    value,_=timing_stats.fit(timing_stats.sufficient(x,y,writers),True)
    if not np.isclose(value,old['effect'],rtol=0,atol=1e-8):raise ValueError('Original fit differs')
    extra=standardize([(r['index'],*clock[r['session']]) for r in rows])
    r=fit.regression(np.column_stack((x,extra)),y,writers,random_intercept=True,
                     draws=plan['config']['bootstrap_draws'],seed=plan['config']['seed'])
    if r.get('effect') is None:raise ValueError('Adjusted coefficient is not estimable')
    pack=lambda v:dict(effect=v['effect'],ci95=[v['ci_low'],v['ci_high']])
    worlds.summary(d,u,people=len(set(writers)),words=len(rows),original=pack(old),adjusted=pack(r),
        reading='gone' if r['ci_high']<=0 else 'could not say',
        world='No matching bundle world for this augmented word-pause model was verified.',
        limit='Recorded pauses include several activities. Total session length and word count are measured after the word.')
