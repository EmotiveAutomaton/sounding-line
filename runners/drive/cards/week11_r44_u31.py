"""Episode comparisons with a separate source-sized measurement-error calibration.

DESIGN CHECK (2026-12-15)
Lessons read: LESSONS on planted recovery and silent bands, L73 and L132.
Gates, null/alternative/direction: under the null a noisy happiness rating
can leave an upward meaning lift even for one shared goodness. Check the
largest null 95th percentile after instrumenting. Under the alternative an
independent contribution should raise the smallest retained lift. Failure
direction: a mood shared only by the feeling questions can raise it too.
Verdict bands per arm, exhaustive: the supplied above rule tests the lower
bound and margin, then excludes the recoverable size, otherwise undecided.
The doubt uses both intervals inside the positive and negative size, loses
to a met lift, otherwise cannot say. Missing instruments make it void.
"""
from pathlib import Path
import os
import sys
import subprocess
import time
import numpy as np
from runners.stage14.common import filehash
from . import week11_r44_survey as survey
from .week11_r44_common import check,summary,result,op,design_for,bundle_file,BUNDLE

GROUPS={'belonging':['company','alone'],'competence':['skilled','television'],
        'body':['body'],'doubt':['body','company','alone','skilled','television']}
Z=['WUSAD','WUSTRESS','WUPAIN','WUTIRED']
LABELS=['sad','stressed','pain','tired']


def design(u):
    name=u.split('-')[-1]
    cal=u.startswith('U31-cal-')
    if name not in GROUPS and not (name.isdigit() or name in ('instruments','replay')):
        raise ValueError('Separate projection required')
    deps=['U31-bind']
    if not cal:
        deps+=['U31-cal-'+('body' if name=='doubt' else name)] if name in GROUPS else ['U31-belonging','U31-competence','U31-body','U31-doubt']
    pins=survey.pins('U31-bind')
    for p in [Path(survey.__file__),bundle_file('ops/op_equal.py'),bundle_file('ops/op_held.py'),bundle_file('pf_equal.py')]:
        pins[p]=filehash(p)
    return design_for('Four corrected BLS ATUS activity projections and registered equal-pleasantness worlds',
                      deps,pins,cap=45000,peak=3.5)


def fixture():
    x=np.tile([0,1,0],120)
    p=np.repeat(np.arange(120),3)
    rng=np.random.default_rng(0)
    g=rng.normal(size=len(x))
    z=-g[:,None]+rng.normal(size=(len(x),4))
    v=op('equal').run(g+2*x,g+rng.normal(size=len(x)),x,p,z,kind_names=['kind'],B=80,seed=0)
    assert v['contrast']['kind']['L_min']['est']>1
    return dict(known_lift=True,missing_and_mixed=survey.classify([18,54])==(None,None))


def projection(f,name):
    columns=GROUPS[name]
    d=f.dropna(subset=['WUMEANING','WUHAPPY',*Z,*columns]).copy()
    return d[d.groupby('person').person.transform('size').ge(2)]


def fit(f,name,B=2000,seed=0):
    cols=GROUPS[name]
    contrast={c:v for c,v in zip(cols,[1,-1])} if len(cols)==2 else {cols[0]:1}
    d=projection(f,name)
    return op('equal').run(d.WUMEANING,d.WUHAPPY,d[cols].to_numpy(),d.person,d[Z].to_numpy(),
                  kind_names=cols,other_names=LABELS,contrasts={name:contrast},rmin=.1,B=B,seed=seed)


def calibration(u,directory,f,name):
    d=projection(f,name)
    n=int(d.person.nunique())
    share=float(d[GROUPS[name]].mean().min())
    table=directory/'pf_equal.txt'
    if table.exists() or not 0<share<1:
        raise ValueError('Invalid shape or existing table')
    env={k:v for k,v in os.environ.items() if not k.startswith('PF_')}
    env.update(PF_P=str(n),PF_E='3',PF_REP='20',PF_SHARE=str(share),PF_OUT=str(table.resolve()))
    start=time.monotonic()
    with (directory/'calibration.log').open('xb') as stream:
        subprocess.run([sys.executable,'-B',str(bundle_file('pf_equal.py'))],cwd=BUNDLE,env=env,
                       stdout=stream,stderr=subprocess.STDOUT,check=True)
    minutes=(time.monotonic()-start)/60
    lines=table.read_text().splitlines()
    margin,=[float(s.split('\t')[1]) for s in lines if s.startswith('# m_L\t')]
    size,=[s.split('\t')[-1] for s in lines if s.startswith('# smallest feed') and 'with a better episode' in s]
    summary(directory,u,decision='calibration',people=n,episodes=len(d),share=share,minutes=minutes,
            margin=margin,smallest=None if size=='none' else float(size),table=table.name,table_sha256=filehash(table),
            limit='A momentary mood shared by the feeling answers but absent from meaning can imitate a separate contribution.')


def run(u,directory,mode):
    f=survey.episodes()
    name=u.split('-')[-1]
    if u.startswith('U31-cal-'):
        return calibration(u,directory,f,name)
    if name=='instruments':
        cells={}
        for c in GROUPS:
            a=result('U31-'+c)['fit']
            cells[c]=dict(slopes=a['c'],correlations=a['r_h'],retained=a['qualifying'])
        summary(directory,u,decision='descriptive',cells=cells,limit='The instruments can share an episode-specific mood.')
        return
    if name.isdigit():
        f=f[f.year.eq(int(name))]
        summary(directory,u,decision='year description',cells={k:fit(f,k) for k in GROUPS},
                limit='Differences across years have no calibrated decision.')
        return
    if name not in GROUPS:
        raise ValueError('Separate secondary required')
    if '-null-' in u:
        rng=np.random.default_rng(0)
        d=projection(f,name).sort_values('person').reset_index(drop=True)
        cols=GROUPS[name]
        flags=d[cols].to_numpy()
        obs=result('U31-'+name)['fit']['contrast'][name]['L_min']['est']
        values=[]
        for j in range(100):
            order=np.lexsort((rng.random(len(d)),d.person.to_numpy()))
            d[cols]=flags[order]
            values.append(fit(d,name,300)['contrast'][name]['L_min']['est'])
        summary(directory,u,decision='within-person null',cells=dict(copies=100,observed=obs,below=sum(v<obs for v in values),
                bounds=np.quantile(values,[.025,.975])),limit='The deal preserves companion and activity combinations within a person.')
        return
    a=fit(f,name)
    cal=result('U31-cal-'+('body' if name=='doubt' else name))
    word=op('equal').verdict(a,name,'near_zero' if name=='doubt' else 'above',m=cal['margin'],s_min=cal['smallest'])
    summary(directory,u,decision=word,fit=a,margin=cal['margin'],smallest=cal['smallest'],
            limit='Activities are not randomized. Each person rates episodes on one day. A mood shared by the four instruments and happiness may imitate a feed.')
