"""U27. Source clocks, measurement error and paired-change simulations.

DESIGN CHECK (2026-12-15)
Lessons read: L132 on gate direction and L73 on exhaustive bands.
Gates, null/alternative/direction: Under the null with level alone a second noisy rating
should absorb part of the level slope. The earlier rating enters change with
the opposite sign, so the change coefficient should tend positive. Fewer
than two negative-interval calls in twenty at either noise scale guard a
false claim about falls. Under the alternative a genuine fall should give a
negative coefficient in at least sixteen diaries at a named size.
Verdict bands per arm, exhaustive: failed controls or no sensitive size
close a line. A negative interval beyond the margin meets it. An interval
reaching zero that excludes the calibrated negative size misses it.
All other cases are undecided. The across-branch route is descriptive.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import ndtri
from runners.stage14.common import filehash
from . import week11_r44_clock as clocks
from .week11_r44_common import result,summary,check,bundle_file,op,design_for

FEELINGS=['angry','ashamed']


def design(u):
    deps={'U27-build':['U27-bind'],'U27-cal':['U27-build'],'U27-0057':['U27-cal'],
          'U27-0056':['U27-cal'],'U27-prompts':['U27-cal']}[u]
    pins=clocks.pins('U27-bind')
    for p in [Path(clocks.__file__),bundle_file('ops/op_pairs.py')]:
        pins[p]=filehash(p)
    return design_for('Same-day OpenESM sequences and source-sized level-only controls',deps,pins,cap=24000)


def frame(k,prompts=False):
    cols=['status_respected','int_angry','int_ashamed']
    if prompts:
        cols+=['int_superior','occup_superior','occup_angry','occup_ashamed']
    f,_=clocks.answered(k,cols)
    if prompts:
        f=f.copy()
        for c in ['superior',*FEELINGS]:
            f['int_'+c]=f['int_'+c].where(f.interaction.eq(1),f['occup_'+c])
        f['status_respected']=f.int_superior
    else:
        f=f.loc[f.interaction.eq(1)].copy()
    use=clocks.pairs(f)
    f['prev']=f.status_respected.shift()
    f['hours']=f.answered.diff()/3600
    return f[use].dropna(subset=['prev','status_respected'])


def call(operator,people,previous,now,y):
    x=np.column_stack([now,now-previous])
    out=operator.run(y,x,people,x_names=['now','change'],linear=True)
    if out['void']:
        raise ValueError(out['reason'])
    return dict(change=out['coef']['change'],linear=out['linear']['change'],pairs=len(y),
                comparisons=out['counts']['pairs'],people=len(np.unique(people)))


def simulate(rng,ids,repeat,freq,noise,change):
    # One latent pair per actual earlier/current pair, preserving person cluster sizes.
    a=rng.normal(size=len(ids))
    b=.8*a+.6*rng.normal(size=len(ids))
    sd=np.sqrt(.8/repeat-1)*noise
    observed=np.array([a,b])+rng.normal(size=(2,len(ids)))*sd
    signal=b+change*(b-a)
    z=(-.5*signal+rng.normal(size=len(ids)))/np.sqrt(1+.25*(1+.4*change*(1+change)))
    ratings=np.searchsorted(ndtri(np.cumsum(freq)[:-1]),z)+1
    return (*observed,ratings)


def fixture():
    rng=np.random.default_rng(0)
    ids=np.repeat(np.arange(200),25)
    a,b,y=simulate(rng,ids,.2,np.ones(6)/6,1,0)
    assert abs(np.corrcoef(a,b)[0,1]-.2)<.04
    planted=np.digitize(-3*(b-a)+rng.normal(size=len(ids)),[-2,0,2])+1
    assert call(op('pairs'),ids,a,b,planted)['change']['hi']<0
    return dict(known_negative=True,repeat_checked=True,latent_correlation=.8)


def run(u,directory,mode):
    operator=op('pairs')
    rng=np.random.default_rng(0)
    cells={}
    for k in ['0057','0056']:
        if u not in ['U27-build','U27-cal','U27-'+k] and not (u=='U27-prompts' and k=='0057'):
            continue
        prompts=u=='U27-prompts'
        f=frame(k,prompts)
        bound=result('U27-bind')['cells'][k]['all' if prompts else 'interaction']
        if len(f)!=bound['pairs']:
            raise ValueError('Different support')
        r=bound['repeat']
        cells[k]={}
        for name in FEELINGS:
            col='int_'+name
            z=f.dropna(subset=[col])
            ids=pd.factorize(z.id)[0]
            freq=z[col].value_counts(normalize=True).reindex(range(1,7),fill_value=0).to_numpy()
            record=dict(pairs=len(z),people=len(np.unique(ids)),repeat=r,floors=freq)
            if u=='U27-build':
                a,b,y=simulate(rng,ids,r,freq,1,0)
                record.update(simulated_repeat=clocks.within(a,b,ids),pilot=call(operator,ids,a,b,y))
            elif u=='U27-cal':
                rows={}
                for noise,c in [(1,0),(2,0),(1,.25),(1,.5),(1,1)]:
                    t=[call(operator,ids,*simulate(rng,ids,r,freq,noise,c))['change'] for _ in range(20)]
                    rows[f'{noise}-{c}']=dict(passes=sum(int(a['hi']<0) for a in t),median=np.median([a['est'] for a in t]),
                                               margin=np.quantile([-a['est'] for a in t],.95))
                size=next((c for c in [.25,.5,1] if rows['1-'+str(c)]['passes']>=16),None)
                record.update(worlds=rows,smallest=size,margin=max(0,rows['1-0']['margin'],rows['2-0']['margin']),
                              eligible=bool(size and max(rows['1-0']['passes'],rows['2-0']['passes'])<2))
            else:
                if not result('U27-cal')['cells'][k][name]['eligible']:
                    record.update(held='sensitivity or level control')
                else:
                    record['hours']=z.hours.quantile([.25,.5,.75]).tolist()
                    for label,s in [('all',z),('six',z[z.hours.between(0,6)])]:
                        record[label]=call(operator,s.id,s.prev,s.status_respected,s[col])
            cells[k][name]=record
    summary(directory,u,cells=cells,decision='standing level and change',
            limit='Pairs use two reports on one day. The simulation matches support, repeat and floors in expectation. Pairs are simulated separately, with adjacent latent correlation 0.8 and a level slope of minus 0.5.')
