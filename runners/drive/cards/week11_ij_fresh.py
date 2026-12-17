"""Exploratory follow-ups to AQ14. Fresh null draws against the frozen extremes.

DESIGN CHECK (2026-12-16)
Lessons read: LESSONS §§2–5, L73 and L132, CONTROLS §1.
Gates, null/alternative/direction: Under the null a new simulation can still exceed an old extreme.
The alternative could produce many crossings. The direction of failure is as follows. reusing the
old draws forces zero. Never update the threshold or any study reading.
Verdict bands per arm, exhaustive: Report every attempted count out of 20 in each
original no-effect cell. An unavailable comparison is not a pass. In the
diary, the point screen only bounds possible passes of the full interval rule.
The game uses the entire frozen rule. No decision or smaller-sample route.
"""
from pathlib import Path
import numpy as np
from scipy.special import logit
from runners.stage14.common import read,filehash,atomic
from . import week11_ij as ij,week11_ij_7 as game,week11_ij_m1 as m
from .week11_r44_common import check,op

PREREG=ij.SHEET.with_name('AQ14_FRESH_NULLS.md')

def design(unit):
    tag=ij.key(unit)
    if tag=='AQ7-extra-nulls':
        info=game.design('U10-AQ7-even')
        modules=[m,game,game.prior,game.prior.game,game.prior.tr]
        deps=['AQ7-cal','AQ7-even']
    elif tag=='AQ13-extra-nulls':
        info=m.design('U10-AQ13-cal-0056')
        modules=[game,m,m.a,m.a.old,m.di,m.di.aq2]
        deps=['AQ13-cal-0056','AQ13-anger-0056','AQ13-cross-0056']
    else:raise ValueError(tag)
    inputs={Path(mod.__file__):filehash(Path(mod.__file__)) for mod in modules}
    inputs[PREREG]=filehash(PREREG)
    needs=info['requires']+[ij.parent(t) for t in deps+['AQ14-tally']]
    for parent in needs:
        f=ij.c.ROOT/parent/'execute_SUMMARY.json'
        inputs[f]=filehash(f)
    return ij.c.design_for('Independent simulations using frozen Week 11 null thresholds',list(dict.fromkeys(needs)),
                           {**info['expected'],**inputs},cap=1200,peak=info['peak'])

def below(values,bounds):
    return {k:int(values[j]<bounds[k]['floor']) for k,j in [('Q1',0),('Q2d',3)]}

def fixture():
    assert below([-.1,0,0,-.21],{'Q1':dict(floor=-.1),'Q2d':dict(floor=-.2)})=={'Q1':0,'Q2d':1}
    assert game.reading(dict(est=.05,lo=.01,hi=.09),dict(highest=.04,size=.05))=='met'
    assert game.reading(dict(est=.04,lo=.01,hi=.07),dict(highest=.04,size=.05))!='met'
    return dict(strict_extremes=True,known_step=True,holdout_seeds=True)

def diary(d):
    ref=ij.cells('AQ13-bind-0056')
    b=ref['joint']
    w=read(m.WEIGHTS)['aggregate']['cells']
    weights=np.array([[w[k]['forward']['coef']['held_'+f.removeprefix('status_')]['est']
                       for f in m.di.FIVE] for k in m.FEEL])
    shares=[[v['share'] for v in ref['levels'][k]['levels']] for k in m.di.FIVE+m.FEEL]
    base=ij.cells('AQ13-cal-0056')
    args=(b['people'],b['pairs']/(2*b['people']),shares,weights,np.array(base['spread']))
    bounds=base['bounds']
    operator=op('pairs')
    out={}
    for i,cell in enumerate(m.ABSENT):
        bank=[]
        for j in range(20):
            x=m.draw(cell,20000+20*i+j,*args)
            bank.append(m.measure(x,operator))
            if j%4==3:atomic(d/'METER.json',dict(cell=cell,draw=j+1))
        out[cell]={k:dict(hits=sum(below(v,bounds)[k] for v in bank),floor=bounds[k]['floor'],**m.stats(np.array(bank)[:,col])) for k,col in [('Q1',0),('Q2d',3)]}
    return dict(draws=160,cells=out,anger=sum(v['Q1']['hits'] for v in out.values()),joint=sum(v['Q2d']['hits'] for v in out.values()))

def phone(d):
    with np.load(game.prior.game.SRC/'task.npz',allow_pickle=False) as raw:
        keep,person,audit=game.prior.tr.roster({k:raw[k] for k in ('person','repeat_eligible','counter')})
        plays=raw['plays'][keep]
    cal=ij.cells('AQ7-cal')
    fold=np.array_split(np.random.default_rng(0).permutation(audit['people']),5)[0]
    take=np.isin(person,fold)
    x,ids=plays[take],person[take]
    assert len(fold)==cal['people'] and len(ids)==cal['plays']
    scale=cal['total_sd']
    X,y,_=game.build(x,scale)
    base=logit(y.mean(1).clip(.05,.95))
    center=X.mean(1)
    operator=op('pairs')
    out={}
    for i,cell in enumerate(['nothing','smooth']):
        beta=np.array([0]+[cal['baseline'][n]['est'] for n in game.NAMES[1:]])
        if cell=='smooth':beta[game.NAMES.index('total')]=-.5
        a=[]
        for j in range(20):
            rng=np.random.default_rng(30000+20*i+j)
            z,choices,_=game.build(x,scale,(rng,base,center,beta,cal['win_share']))
            s=game.fit(operator,z,choices,ids,game.NAMES)['coef']['behind']
            a.append(s)
            atomic(d/'METER.json',dict(cell=cell,draw=j+1))
        out[cell]=dict(hits=sum(game.reading(s,cal)=='met' for s in a),games=a,**m.stats(np.array([s['est'] for s in a])))
    return dict(draws=40,threshold=cal['highest'],hits=sum(c['hits'] for c in out.values()),cells=out)

def run(unit,d,mode):
    game_check=ij.key(unit).startswith('AQ7-')
    cells=phone(d) if game_check else diary(d)
    ij.c.summary(d,unit,cells=cells,decision='description',limit='Fresh draws reuse the original simulation assumptions. They do not independently replicate a human result.')
