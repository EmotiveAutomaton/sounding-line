"""Compare the shared pleasure/feeling dial with the registered baseline traits.

DESIGN CHECK (2026-12-12). Lessons read: LESSONS sections 2, 3 and 5.
Gates, null/alternative/direction: the null is an association inside the
dealt-trait band. The alternative is a repeatable dial with a trait link
outside that band. Failure direction: a reused response scale biases repeat upward and makes the estimated trait link higher than the true link.
Verdict bands per arm, exhaustive: skip
an outcome if any unplanted cell fires more than once in twenty. Without
eligible outcomes or demonstrated calibration sensitivity, file could not say.
"""
import csv
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from runners.stage14.common import read,filehash
from . import week11_topup_t81 as trait, week11_topup_worlds as worlds
from .week11_topup_gear import ROOT


def design():
    parent=ROOT/'T21-feelings-0057'
    if not (parent/'COMPLETE.json').is_file():raise ValueError('Joint feelings fit outstanding')
    rows=read(parent/'execute_SUMMARY.json')
    expected={parent/n:h for n,h in read(parent/'COMPLETE.json')['results'].items()}
    facets=ROOT/'T23-facets-bind'
    expected.update({facets/n:h for n,h in read(facets/'COMPLETE.json')['results'].items()})
    # A different stored order would change the person's mean dial.
    weights=read(parent/'local-weights.json')
    trait.fitted_order(rows['joint'],['int_pleasure',*rows['eligible']],weights['w'])
    paired=np.array([[0.,1.,2.,3.],[0.,1.,2.,3.]])
    if not np.isclose(spearmanr(*paired).statistic,1.):raise ValueError('Paired rank fixture')
    return dict(source='0057 joint diary weights and keyed baseline BFI-2-S responses',peak=.7,cap=850,
                operations=['execute'],requires=['T21-feelings-0057','T23-facets-bind','T23-drift-0057','T81-cal-0057'],
                inputs=[Path(__file__),Path(trait.__file__),*expected,*worlds.provenance('weights')],expected=expected)


def run(unit,d):
    f=ROOT/'T21-feelings-0057';r=read(f/'execute_SUMMARY.json');private=read(f/'local-weights.json')
    names=['int_pleasure',*r['eligible']]
    trait.fitted_order(r['joint'],names,private['w'])
    kept=[];gates={}
    for index,name in enumerate(names):
        cal=ROOT/('T21-cal-0057'+('' if name=='int_pleasure' else '-'+name.replace('_','-')))
        cs=read(cal/'execute_SUMMARY.json');path=cal/cs['table']
        if filehash(path)!=cs['table_sha256']:raise ValueError('Outcome calibration changed')
        with path.open(encoding='utf8') as stream:
            cells=list(csv.DictReader((l for l in stream if l.strip() and not l.startswith('#')),delimiter='\t'))
        null=[c for c in cells if c['cell'].startswith('NOTHING')]
        if len(null)!=3 or any(int(c['N_REP'])!=20 for c in null):raise ValueError('Incomplete null calibration')
        rates={c['cell']:float(c['dial_met']) for c in null}
        gates[name]=rates
        if max(rates.values())<=.05:kept.append(index)
    if not kept:
        worlds.summary(d,unit,eligible=[],null_rates=gates,reading='could not say',people=0);return
    pe=pd.Index([str(x) for x in private['id']])
    own=np.asarray(private['dial'],float)[kept].mean(axis=(0,1))
    facets=pd.read_csv(ROOT/'T23-facets-bind/local-facets.tsv',sep='\t',dtype={'id':str}).set_index('id')
    if not pe.is_unique or not facets.index.is_unique:raise ValueError('Repeated respondent key')
    covars=trait.baseline()[['Conscientiousness']].join(facets[['Productiveness','Organization']]).reindex(pe)
    op=worlds.operator('weights')
    links={k:op.link(own,covars[k].to_numpy(),n_deal=200,B=2000,seed=0) for k in covars}
    both=covars[['Productiveness','Organization']].notna().all(axis=1).to_numpy() & np.isfinite(own)
    a=own[both];x,y=covars.loc[both,['Productiveness','Organization']].to_numpy().T
    def diff(i):
        return float(spearmanr(a[i],x[i]).statistic-spearmanr(a[i],y[i]).statistic)
    rng=np.random.default_rng(0);draws=[diff(rng.integers(len(a),size=len(a))) for _ in range(2000)]
    lo,hi=np.nanquantile(draws,[.025,.975])
    correlation=r['joint']['dials'];arr=np.asarray(correlation['matrix'])[np.ix_(kept,kept)]
    repeat=dict(same=float(np.diag(arr).mean()),cross=float(arr[~np.eye(len(kept),dtype=bool)].mean()) if len(kept)>1 else None)
    cal=ROOT/'T81-cal-0057/pf_weights.txt'
    with cal.open(encoding='utf8') as stream:
        cells={v['cell']:v for v in csv.DictReader((l for l in stream if l.strip() and not l.startswith('#')),delimiter='\t')}
    power={k:float(cells['DIAL_0.2']['dlink_seen_'+k]) for k in ['0.2','0.3']}
    drift=read(ROOT/'T23-drift-0057/execute_SUMMARY.json')['reading']['verdict']
    seen=links['Conscientiousness']['seen']
    reading=('dial link outside dealt band' if seen else 'missed for fast drift and calibrated link'
             if drift=='missed' and power['0.3']>=.8 else 'could not say')
    worlds.summary(d,unit,eligible=[names[i] for i in kept],null_rates=gates,links=links,
                   facet_difference=dict(est=diff(np.arange(len(a))),lo=lo,hi=hi,n=len(a)),dials=repeat,
                   drift=drift,power=power,reading=reading,people=len(pe))
