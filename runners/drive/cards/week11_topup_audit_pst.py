"""Deal complete second-half slope profiles among the original eligible diary participants.

DESIGN CHECK. A personal event response recurring across halves can give a
larger adjusted covariance than a deal of second halves. A fabricated repeat
and its reversal check direction. Each permutation carries the slope, event
counts, baseline and spread together. The two original splits and all nine
slopes are retained. Undefined deals cannot silently narrow the chance band.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import atomic, filehash, now, read
from . import week6_person_more_sources_v1 as source, week6_person_more_v1 as original
from . import week11_topup_taud as audit, week11_topup_worlds as worlds

UNIT = 'TAUD-S15-W6-PST-0056-MORE-20261121'
PUBLIC = audit.STAGE / 'WEEK5/PST_PERSON_SLOPES_0056_MORE_20261121.json'
BASE = audit.ROOT.parent / 'drive-week6-20261115'
ANCHOR = BASE / 'LD1-rows-0056-full-20261120'


def bindings():
    old = read(PUBLIC)
    run = BASE / old['attempt']
    plan = read(run/'PLAN.json')
    historical = Path(plan['inputs']['data_root'])/'open/openesm-0056'
    anchor = read(ANCHOR/'PLAN.json')
    tab = Path(anchor['inputs']['source_path'])
    folder = tab.parent.parent
    pin = plan['inputs']['source_sha256']
    if folder.name != 'openesm-0056' or anchor['config']['panel_config']['source_pin']['sha256'] != pin:
        raise ValueError('Wrong diary or historical table')
    pins = {run/'COMPLETE.json':old['terminal_sha256'], run/'PLAN.json':old['plan_sha256'],
            run/'output/execute/ENGINE_RESULT.json':old['original_aggregate_sha256'],
            ANCHOR/'PLAN.json':read(ANCHOR/'COMPLETE.json')['outputs']['PLAN.json'], tab:pin,
            Path(anchor['inputs']['source_admission_path']):anchor['inputs']['source_admission_sha256']}
    for filename in ('SOURCE.json','LICENCE_RECORD.json','SCHEMA.json','DOCUMENTED_METADATA.json'):
        pins[folder/filename] = plan['pins'][str(historical/filename)]
    cols = {'id','day',*source.SOURCES['0056'][0],*source.SOURCES['0056'][1]}
    schema, = [v for v in read(folder/'SCHEMA.json')['files'] if v['file']==tab.name]
    if schema['sha256'] != pin or schema['malformed_row_count'] or cols-{v['name'] for v in schema['columns']}:
        raise ValueError('Diary columns or source provenance differ')
    return tab, sorted(cols), pins


def adjusted(a, b, order):
    weights = np.minimum(a['n1'], b['n1'][order])
    spread = b['S'][order]
    covariates = [(a['L'],b['L'][order])]
    if np.isfinite(a['S']).all() and original.op.wpearson(weights,a['S'],spread)>=.30:
        covariates.append((a['S'],spread))
    _, fit, _ = original.op.adjust(weights[None,:],(a['b'],b['b'][order]),covariates)
    return float(fit[0])


def design(unit):
    if unit != UNIT:
        raise ValueError(unit)
    n = 40
    b = np.linspace(-1.,1.,n)
    example = dict(b=b,L=np.zeros(n),S=np.full(n,np.nan),n1=np.full(n,5))
    ix = np.arange(n)
    if not adjusted(example,example,ix)>0>adjusted(example,example,ix[::-1]):
        raise ValueError('Constructed repeat and reversal did not separate')
    _, _, pins = bindings()
    return dict(source='Byte-matched openESM 0056 table, dictionary and original nine-slope release',
                cap=7200,peak=2.2,operations=['execute'],requires=['TAUD-class'],
                inputs=[Path(__file__),PUBLIC,Path(__file__).with_name('week11_topup_audit_fit.py'),
                        Path(source.__file__),Path(source.base.__file__),Path(original.__file__),
                        Path(original.op.__file__),*pins],expected=pins)


def run(unit, directory):
    tab, cols, _ = bindings()
    data = source.project(pd.read_csv(tab,sep='\t',usecols=cols,dtype=str,keep_default_na=False),'0056')
    saved = read(PUBLIC)['result']
    if data['counts'] != saved['counts']:
        raise ValueError('Diary counts differ from the original')
    panels = []
    for split, half in sorted(data['splits'].items()):
        reference = saved['splits'][split]
        groups,_ = original.half_panel(data,half,False)
        if original.slope_support(groups) != reference['support']:
            raise ValueError('Diary half support differs')
        for name,parts in sorted(groups.items()):
            only = np.isfinite(parts[0]['b']) & np.isfinite(parts[1]['b'])
            a,b = original.supported(parts,only)
            n = len(a['b'])
            if n < 2:
                panels.append(dict(split=split,name=name,people=n,estimable=False))
                continue
            old = reference['PST1'][name]['adjusted_variance']
            point = adjusted(a,b,np.arange(n))
            if not np.isclose(point,old['estimate'],rtol=0,atol=1e-8):
                raise ValueError('Original adjusted covariance differs')
            draws = []
            for draw in range(200):
                # Random ranks identify participants consistently across slopes;
                # restriction preserves each cell's original supported roster.
                ranks = np.random.default_rng([43,56,draw]).random(data['n'])
                draws.append(adjusted(a,b,np.argsort(ranks[only])))
            valid = int(np.isfinite(draws).sum())
            band = np.quantile(draws,[.025,.975]).tolist() if valid==200 else None
            panels.append(dict(split=split,name=name,people=n,estimable=True,original=point,
                               interval=old['interval'],null95=band,valid=valid,
                               above=bool(point>band[1]) if band else None))
        atomic(directory/'PST_PROGRESS.json',dict(at=now(),completed_split=split))
    worlds.summary(directory,unit,people=data['n'],prompts=data['counts']['dated_context_reports'],
                   deals=200,panels=panels,reading='could not say',
                   limit='The two scores come from separate diary halves. Each slope is already an event-versus-other '
                         'comparison within the same person. Event severity and reporting habits can persist across halves.',
                   world='The historical ranking benchmark concerns identification of people. No source-sized null simulation for these adjusted covariances was verified.')
