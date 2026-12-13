"""Individual weights beyond the common response, with diary-specific simulated margins."""
from pathlib import Path
import numpy as np
from runners.stage14.common import read, filehash, freeze
from . import week11_topup_diary as diary, week11_topup_worlds as worlds
from .week11_topup_gear import ROOT

BIND='T21-bind-repair1'


def design(u):
    if 'feelings' in u or u.startswith('T21-cal-') and len(u.split('-'))>3:
        from . import week11_topup_feelings as feelings
        return feelings.design(u)
    k=u.split('-')[-1]
    if k not in ('0057','0056') or u not in (f'T21-cal-{k}',f'T21-{k}', 'T21-strata-0057'):
        raise ValueError(u)
    p=diary.pins('T21-bind')
    return dict(source=diary.SOURCE,operations=['execute'],peak=2.5,cap=65000,
                inputs=[*p,Path(diary.__file__),*worlds.provenance('weights')],expected=p,
                requires=[BIND]+([] if '-cal-' in u else [f'T21-cal-{k}']))


def halves(frame):
    group=frame.groupby('id').day
    rank=group.rank(method='dense')
    early=np.ceil(group.transform('nunique')/2)
    return frame.day.mod(2).to_numpy(int),rank.gt(early).to_numpy(int)


def fixture():
    import pandas as pd
    a,b=halves(pd.DataFrame(dict(id=['a']*5,day=[1,1,3,6,9])))
    assert list(a)==[1,1,1,0,1] and list(b)==[0,0,0,1,1]
    return dict(actual_day_parity=True,later_distinct_days=True)


def run(u,d,mode):
    if 'feelings' in u or u.startswith('T21-cal-') and len(u.split('-'))>3:
        from . import week11_topup_feelings as feelings
        return feelings.run(u,d)
    k=u.split('-')[-1]; bound=read(ROOT/BIND/'execute_SUMMARY.json')['cells'][k]
    if '-cal-' in u:
        path=ROOT/BIND/bound['count_file']
        n=np.loadtxt(path,dtype=int,ndmin=1)
        if n.size!=bound['people'] or int(n.sum())!=bound['complete_interactions'] or np.any(n<=0):
            raise ValueError('Calibration counts do not reconstruct the binding')
        settings=dict(PF_COUNTS=path,PF_SHAPES=f"{len(n)}:{round(n.mean())}:{round(bound['days_quartiles'][1])}",
                      PF_TOP=max(bound['slider_zero'],bound['slider_hundred']),PF_NEG_FLOOR=bound['negative_floor'])
        worlds.summary(d,u,**worlds.run_world('weights',d,settings));return
    margin=read(ROOT/('T21-cal-'+k)/'execute_SUMMARY.json')['margins']
    op=worlds.operator('weights')
    names=bound['features'];f=diary.interactions(k,['int_pleasure',*names]).dropna(subset=['int_pleasure',*names])
    counts=f.groupby('id').id.transform('size')
    panels={'all':f}
    if '-strata-' in u:
        panels={'under16':f[counts<16],'16to24':f[counts.between(16,24)],'over24':f[counts>24]}
    results={};local={}
    for group,frame in panels.items():
        half,half2=halves(frame)
        for label in (['features'] if group!='all' else ['features','net']):
            X=frame[names];cols=names
            if label=='net':
                status=frame.status_respected-frame[['status_criticised','status_upstaged']].mean(axis=1)
                belonging=-frame[['status_sidelined','status_ignored']].mean(axis=1)
                if 'comfort' in names:belonging=belonging+frame.comfort
                X=np.column_stack([status,belonging]);cols=['status_net','belonging_net']
            r=op.run(frame.int_pleasure,X,frame.id,half,half2=half2,levels=(label!='net'),B=2000,n_shuffle=200,
                     seed=0,outcome_names=['int_pleasure'],feature_names=cols,keep_people=(group=='all' and label=='features'))
            if 'people' in r:
                path=d/'local-weights.json';freeze(path,worlds.json_value(r.pop('people')));local[path.name]=filehash(path)
            r['readings']={title:op.verdict(r,kind,m=margin[key],part=part) for title,kind,key,part in (
                ('a','repeats','m_split','split'),('b','own_beats_common','m_gain','all'),
                ('dial','repeats','m_dial','dial'),('whole','repeats','m_repeat','all'))}
            results[group+'-'+label]=r
    worlds.summary(d,u,margins=margin,panels=results,local_files=local,
        limit='The interaction features and pleasure were reported at the same prompt.')


check=worlds.check
