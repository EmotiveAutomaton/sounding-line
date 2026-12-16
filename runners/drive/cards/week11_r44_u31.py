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
    table=u in ('U31-table-activity','U31-table-company','U31-table-cross')
    if name not in GROUPS and not (name.isdigit() or name in ('instruments','replay','grid') or table):
        raise ValueError('Separate projection required')
    deps=['U31-bind']
    if not cal:
        deps+=['U31-cal-'+('body' if name=='doubt' else name)] if name in GROUPS else ['U31-belonging','U31-competence','U31-body','U31-doubt']
    pins=survey.pins('U31-bind')
    if u=='U31-grid':
        from runners.stage14.common import read
        folder=Path(read(survey.s.atus.SOURCE)['root'])/'_handoffs/repo-requests/DC-20261215-R44-GRID-KEYS'
        pins[folder/'RETURN.md']='c994cf6a907860129a5d5c15290cea1ee82820a8292058da9d7cda7677b95387'
        pins[folder/'DELIVERY.json']='3d3da48937da619fbe1159e694be276b46db74f3d64272ee726ffca5bd6fc7ba'
        deps=['U31-bind','U31-belonging','U31-competence','U31-body','U31-instruments']
        grid_fixture()
    if table:
        source=survey.s.atus
        pins[Path(source.__file__)]=filehash(Path(source.__file__))
        assert source.company([20,22,20])==frozenset([1,2])
        assert not source.company([18,22]) and source.company([18])==frozenset([0])
        x=np.tile([0,1,0,1],60)
        p=np.repeat(np.arange(60),4)
        m=np.tile([1,1,2,2],60)
        reverse=op('held').run(x+2*m,x,p,covars=m,within=True,B=20,n_shuffle=2,x_names=['flag'])
        assert np.isclose(reverse['held']['flag']['b']['est'],1.)
    if u=='U31-replay':
        from statsmodels.sandbox.regression import gmm
        deps=['U31-bind','U31-belonging']
        pins[Path(gmm.__file__)]=filehash(Path(gmm.__file__))
        # A planted contrast must survive arbitrary shifts of each person's baseline.
        rng=np.random.default_rng(13)
        p=np.repeat(np.arange(40),5)
        flags=np.eye(3)[rng.integers(0,3,len(p)),:2]
        z=rng.normal(size=len(p))
        h=z+rng.normal(size=len(p))
        m=flags@np.array([.3,-.1])+h*.75+2*p
        assert np.isclose(replay(p,flags,m,h,z),.4,atol=1e-10,rtol=0)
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


def variants():
    for threshold in (.05,.20):
        yield 'threshold %.2f'%threshold, threshold, list(range(len(Z)))
    for omitted, label in enumerate(LABELS):
        yield 'without '+label, .10, [j for j in range(len(Z)) if j!=omitted]


def grid_fit(d, name, operator, draws):
    # Keep the original complete-case roster fixed when omitting a column.
    cols=GROUPS[name]
    contrast=dict(zip(cols,[1,-1]))
    cells={}
    for label, threshold, keep in variants():
        arm=operator.run(d.WUMEANING,d.WUHAPPY,d[cols].to_numpy(),d.person,
                         d[[Z[j] for j in keep]].to_numpy(),kind_names=cols,
                         other_names=[LABELS[j] for j in keep],contrasts={name:contrast},
                         rmin=threshold,B=draws,seed=0)
        if arm['counts']['rows']!=len(d) or arm['counts']['people']!=d.person.nunique():
            raise ValueError('Changed complete-case sample in sensitivity fit')
        arm['threshold']=threshold
        arm['retained']={k:k in arm['qualifying'] for k in arm['r_h']}
        cells[label]=arm
    return cells


def grid_fixture():
    import pandas as pd
    rng=np.random.default_rng(0)
    p=np.repeat(np.arange(80),4)
    x=np.tile([0.,1.,0.,1.],80)
    h=rng.normal(size=len(p))
    d=pd.DataFrame(dict(person=p,body=x,WUMEANING=2*x+.75*h+p,WUHAPPY=h))
    for k in Z:
        d[k]=h+rng.normal(size=len(h))
    cases=grid_fit(d,'body',op('equal'),30)
    assert len(cases)==6 and len({tuple(k) for _,_,k in variants()})==5
    for label,threshold,keep in variants():
        a=cases[label]
        assert set(a['r_h'])=={LABELS[j] for j in keep}
        assert a['threshold']==threshold and a['counts']['instruments']==len(keep)
        assert np.isclose(a['contrast']['body']['L_min']['est'],2.,atol=1e-10)


def replay(person,flags,m,h,z):
    import pandas as pd
    from statsmodels.sandbox.regression.gmm import IV2SLS
    x=pd.DataFrame(np.column_stack([flags,m,h,z]),dtype=float)
    x=(x-x.groupby(np.asarray(person),sort=False).transform('mean')).to_numpy()
    fit_iv=IV2SLS(x[:,2],x[:,[0,1,3]],x[:,[0,1,4]]).fit()
    return float(fit_iv.params[0]-fit_iv.params[1])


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


def tables(u,directory,f):
    import pandas as pd
    source=survey.s.atus
    groups=source.COMPANY
    mode=u.split('-')[-1]
    if mode!='activity':
        years=[]
        for year,spec in source.sources()[0].items():
            who=source.read_source(spec['who'],[*source.KEYS,'TUWHO_CODE'])
            co=who.groupby(source.KEYS).TUWHO_CODE.agg(source.company).rename('group_set')
            years.append(co.reset_index().assign(year=year))
        f=f.merge(pd.concat(years),on=['year',*source.KEYS],how='left',validate='one_to_one')
        f=f[f.group_set.map(lambda a:isinstance(a,frozenset) and bool(a))].copy()
    codes=[f'{k:02}' for k in range(1,17)]+['18','50']
    if not set(f.family.unique()).issubset(set(codes)):
        raise ValueError('Unregistered activity family')
    activities={k:f.family.eq(k).to_numpy() for k in codes}
    company={name:f.group_set.map(lambda a:j in a).to_numpy() for j,name in enumerate(groups)} if mode!='activity' else {}
    if mode=='cross':
        flags={k+' / '+name:a&c for k,a in activities.items() for name,c in company.items()
               if np.count_nonzero(a&c)>=500}
    else:
        flags=activities if mode=='activity' else company
    equal,held=op('equal'),op('held')
    cells={}
    for label,flag in flags.items():
        meaning=equal.run(f.WUMEANING,f.WUHAPPY,flag,f.person,f[Z].to_numpy(),
                          kind_names=['flag'],other_names=LABELS,rmin=.1,B=2000,seed=0)
        mirror=held.run(f.WUHAPPY,flag,f.person,covars=f.WUMEANING,within=True,
                        B=2000,n_shuffle=200,seed=0,x_names=['flag'])
        cells[label]=dict(episodes=int(flag.sum()),people=int(f.loc[flag,'person'].nunique()),
            meaning=dict(counts=meaning['counts'],void=meaning['void'],reason=meaning['reason'],
                         **{k:v for k,v in meaning['contrast'].get('flag',{}).items()
                            if k in ('plain','held','L_min','L_max')}),
            mirror=dict(counts=mirror['counts'],void=mirror['void'],reason=mirror['reason'],
                        **{k:mirror[k]['flag'] for k in ('plain','held') if mirror[k]}))
    summary(directory,u,decision='descriptive',cells=cells,
            limit='The mirror has no measurement-error model. No rating here can stand as an instrument for meaning. Company categories can overlap.')


def run(u,directory,mode):
    f=survey.episodes()
    name=u.split('-')[-1]
    if u=='U31-grid':
        cells={}
        for key in ('belonging','competence','body'):
            d=projection(f,key)
            prior=result('U31-'+key)['fit']['counts']
            if len(d)!=prior['rows'] or d.person.nunique()!=prior['people']:
                raise ValueError('Historical episode roster changed')
            cells[key]=grid_fit(d,key,op('equal'),2000)
        summary(directory,u,cells=cells,decision='descriptive',
                weekday_split='unavailable',
                limit='The held four-year release lacks the documented diary day. '
                      'Weekdays and weekends could not be compared. The 18 fits describe the '
                      'same respondents under different instrument rules and carry no new verdict.')
        return
    if u.startswith('U31-table-'):
        return tables(u,directory,f)
    if u=='U31-replay':
        prior=result('U31-belonging')['fit']
        d=projection(f,'belonging')
        if len(d)!=prior['counts']['rows'] or d.person.nunique()!=prior['counts']['people']:
            raise ValueError('Different episode roster')
        cells={}
        for label,col in zip(LABELS,Z):
            original=prior['contrast']['belonging']['L'][label]['est']
            independent=replay(d.person,d[GROUPS['belonging']],d.WUMEANING,d.WUHAPPY,d[col])
            if not np.isfinite(independent):
                raise ValueError('Instrument yields no finite contrast')
            cells[label]=dict(registered=original,independent=independent,
                              difference=independent-original,agrees=round(independent,3)==round(original,3))
        summary(directory,u,decision='reproduced' if all(x['agrees'] for x in cells.values()) else 'discrepancy',
                cells=cells,people=d.person.nunique(),episodes=len(d),
                limit='The replay checks the four point estimates. It cannot establish instrument validity.')
        return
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
