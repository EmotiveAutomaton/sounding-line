"""Authenticate each diary's catalogue entry, classify its fields, and count SAD1 runs.

DESIGN CHECK (2026-11-28). Lessons read: LESSONS §§2–5. Under the null an
unbound item has no run count. Under the alternative complete consecutive
observations supply an exact count. The failure direction is treating a missing
binding as zero runs or admitting a changed source. Verdict bands, exhaustive:
bound descriptive count or an explicit missing binding.
"""
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import pandas as pd

from . import week8_adm3 as inventory, week8_atl2 as atlas, week8_diary_items as diary
from . import week8_nky1 as weights, week8_pbk2 as play, week8_sad1 as sad
from runners.stage14.common import filehash, freeze, read

UNIT='ADM3-diary-fields-and-runs-v2'
CAPSULE=atlas.gear.REPO/'.agent-state/drive-20261127/week8/source-entries/ADM3-v2.json'


def scope():
    root=inventory.data_root()
    entries={}
    for filename in ('REGISTRY.json','REPORTING_R48_INDEX.json'):
        rows=read(root/'_registry'/filename)['sources']
        selected={}
        for member in inventory.ROSTER:
            slug='openesm-'+member
            matches=[r for r in rows if r['slug']==slug]
            if len(matches)!=1:raise ValueError('Missing or duplicate registry row: '+slug)
            selected[member]=matches[0]
        entries[filename]=selected
    return entries


def design():
    rows,inputs,expected=inventory.bindings()
    capsule=scope()
    freeze(CAPSULE,capsule)
    root=inventory.data_root()
    public=['REGISTRY.json','REPORTING_R48_INDEX.json']
    indexes={root/'_registry'/v for v in public}
    paths=[p for p in inputs if p not in indexes]
    for member,r in capsule[public[1]].items():
        path=(root/r['card']).resolve()
        path.relative_to(root.resolve())
        paths.append(path)
        expected[path]=r['card_sha256']
    return dict(inputs=list(dict.fromkeys([*paths,CAPSULE,atlas.REG/'items.csv',
                *[Path(m.__file__) for m in (atlas,diary,sad,weights,play,inventory)],Path(__file__)])),
                expected=expected,operations=['execute','verify'],cap=7500,peak=1.2,
                source='35 original diary editions with per-source catalogue and terms receipts')


@lru_cache(maxsize=1)
def studied():
    out=defaultdict(set)
    for r in atlas.csv_rows(atlas.REG/'items.csv'):
        for role in ('event','feeling'):
            out[r['member'],r[role]].add((role,r[role+'_family']))
    return out


def annotate(member,field):
    key=field['field']
    bound=set(studied().get((member,key),()))
    for family,spec in diary.NEEDS.get(member,{}).items():
        if key in spec:bound.add(('need',family))
    for family,keys in weights.FEELINGS.get(member,{}).items():
        if key in keys:bound.add(('feeling',family))
    if member in diary.PLAY:
        bound.update(('feeling or appraisal',family) for family,k in
                     zip(('sadness','anxious','interest','play'),diary.PLAY[member]) if k==key)
    provider=[t.strip() for t in (field['construct'] or '').split(',') if t.strip()]
    return dict(**field,registered_roles=sorted(bound),
                provider_family=provider[0] if provider else None,
                binding='registered' if bound else ('provider construct only' if provider else 'unclassified'))


def runs(member):
    if member not in diary.SAD:
        return {'status':'No registered same-occasion rated sadness and shortfall pair.'}
    frame,clock=diary.load(member,sad.study_fields(member))
    if clock is None:return {'status':'No bound study-day order.'}
    roster=pd.Index(sorted(frame.id.unique()))
    minimum=1 if member in diary.DAILY else 2
    cells=[]
    for family,fields in diary.NEEDS[member].items():
        for item,sign in fields.items():
            for feeling in diary.SAD[member]:
                days=sad.daily(frame,item,feeling,sign,minimum)
                _,_,_,_,candidates,complete=sad.sample_rows(days,roster)
                cells.append(dict(need_family=family,need=item,feeling=feeling,shortfall_runs=len(candidates),
                                  complete_runs=len(complete),binary_description=member=='0060'))
    return dict(status='counted',clock=clock,minimum_prompts=minimum,pairs=cells)


def fixture():
    import numpy as np
    item=annotate('0072',{'field':'excluded_ostracized','construct':'social exclusion'})
    assert ('need','belonging') in item['registered_roles']
    assert annotate('invented',{'field':'unknown','construct':''})['binding']=='unclassified'
    days=pd.DataFrame({'id':['a']*6,'ordinal':[1,2,3,5,6,7],
                       'x':[.8]*6,'y':[.2,.3,.4,np.nan,.3,.5]})
    _,_,_,_,candidates,complete=sad.sample_rows(days,pd.Index(['a']))
    assert len(candidates)==2 and len(complete)==1
    return dict(unknown_field_retained=True,source_roles_checked=True,complete_and_incomplete_runs_checked=True)


def expand(table):
    if scope()!=read(CAPSULE):raise ValueError('A reviewed diary catalogue or terms entry changed')
    for member,row in table.items():
        if 'fields' in row:
            row['fields']=[annotate(member,f) for f in row['fields']]
            row['sad1']=runs(member)
    if scope()!=read(CAPSULE):raise ValueError('A reviewed entry changed during measurement')
    return table
