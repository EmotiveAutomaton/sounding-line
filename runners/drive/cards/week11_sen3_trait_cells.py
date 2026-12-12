"""Registered one-setting TRC1 sensitivities on EMOTIONS diary 0057.

DESIGN CHECK (2026-12-10). Lessons read: LESSONS sections 2, 3 and 5. Gates, null/alternative/direction: Under the null trait differences can reflect unequal reliability of items or selective prompts. Under the alternative a registered pair retains its direction across the applicable prompt sets. Failure direction: a shared anxiety item can give a false pass, and inventing responses on a skipped branch would inflate support. Verdict bands per arm, exhaustive: keep shared-item comparisons descriptive, unsupported comparisons void, and show the other sensitivity readings at the parent margins with their calibration limits.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import atomic, filehash
from . import week11_trc_tables as parent


SETTINGS = {
    'SEN3-TRC1-stress':'Replace overwhelmed with the original TRD1 stress composite.',
    'SEN3-TRC1-interactions':'Use interaction prompts only (provider code 1).',
    'SEN3-TRC1-other':'Use other prompts only (provider code 2).'}


def design(unit):
    if unit not in SETTINGS:
        raise ValueError(unit)
    spec = parent.design('TRC1-levels')
    spec['inputs'] += [Path(parent.__file__),Path(parent.bundle.__file__)]
    spec['requires'] += ['TRC1-levels','CAL4-TRC1-0057']
    spec.update(cap=26000,source='EMOTIONS Study 2 diary 0057 and baseline. '+SETTINGS[unit])
    return spec


def select(unit, f):
    if unit not in SETTINGS:
        raise ValueError(unit)
    f = f.dropna(subset=['day'])
    if not f.interaction.dropna().isin([1,2]).all():
        raise ValueError('Unknown prompt branch')
    if unit != 'SEN3-TRC1-stress':
        f = f.loc[f.interaction.eq(1 if unit.endswith('interactions') else 2)]
    m = parent.binding.marks(f)
    if unit.endswith('stress'):
        m['Stress'] = parent.base.marks(f)['Stress']
    return f,m[parent.MARKS]


def fixture():
    fields = list(dict.fromkeys([*parent.binding.trc_fields(),*parent.base.RATINGS]))
    f = pd.DataFrame(2.,index=range(8),columns=fields)
    f['id'] = ['a']*4+['b']*4
    f['day']=[1,2,3,4]*2
    f['interaction']=[1,2]*4
    f['int_anxious']=6
    f['overwhelmed']=5
    a,m = select('SEN3-TRC1-stress',f)
    assert m.Stress[a.interaction.eq(1)].eq(4).all() and m.Stress[a.interaction.eq(2)].isna().all()
    i,m = select('SEN3-TRC1-interactions',f)
    assert len(i)==4 and m.Stress.isna().all() and m.Respect.notna().all()
    o,m = select('SEN3-TRC1-other',f)
    assert len(o)==4 and m.Stress.eq(5).all() and m.Respect.isna().all() and m.CARE.isna().all()
    rng = np.random.default_rng(42)
    people, days = 42,8
    names = list(parent.base.DOMAINS)
    traits = rng.normal(size=(people,len(names)))
    marks = rng.normal(size=(people*days,len(parent.MARKS)))
    respect = parent.MARKS.index('Respect')
    marks[:,respect]=np.nan
    pairs,signs,_=parent.config('TRC1-levels',parent.MARKS)
    op=parent.bundle.operator('cells')
    test=op.run(traits,marks,np.repeat(np.arange(people),days),np.tile(np.arange(days),people),
                pairs=pairs,signs=signs,B=40,n_perm=5,n_shuffle=3,B_shuffle=20,
                trait_names=names,mark_names=parent.MARKS)
    assert test['table']['n'][0][respect]==0 and op.verdict(test,'larger',pair=0)['verdict']=='void'
    assert test['table']['n'][0][parent.MARKS.index('FEAR')]==people
    return dict(original_stress_formula=True,provider_branch_labels=True,structural_missingness_preserved=True,
                unavailable_cell_void_and_other_cell_scored=True)


def run(unit,directory,mode):
    if mode != 'execute':
        raise ValueError(mode)
    base, binding = parent.base,parent.binding
    source,_,_ = base.sources()
    baseline = pd.read_csv(source,usecols=['id_for_merging',*base.BASELINE],dtype={'id_for_merging':str})
    traits = base.traits(baseline.set_index('id_for_merging'))
    fields = binding.trc_fields()+ (base.RATINGS if unit.endswith('stress') else [])
    frame = binding.get('0057',fields)
    ids = pd.Index(frame.id.unique()).sort_values()
    if not traits.index.is_unique or not ids.isin(traits.index).all() or traits.reindex(ids).Neuroticism.count()!=1647:
        raise ValueError('Original baseline roster differs')
    f,m = select(unit,frame)
    selected = pd.Index(f.id.unique()).sort_values()
    pairs,signs,_ = parent.config('TRC1-levels',parent.MARKS)
    fit = parent.bundle.operator('cells').run(traits.reindex(selected).to_numpy(),m.to_numpy(),
                person=selected.get_indexer(f.id),day=f.day.to_numpy(int),pairs=pairs,signs=signs,
                B=2000,n_perm=200,n_shuffle=200,seed=42,trait_names=list(traits),mark_names=parent.MARKS)
    support = {}
    for name in m:
        present=m[name].notna()
        n=f.loc[present,['id','day']].copy()
        n['half']=n.day.astype(int)%2
        by=n.groupby('id').half.agg(['size','nunique'])
        support[name]=dict(rows=int(present.sum()),people=len(by),
                           both_halves=int(((by['size']>=4)&(by['nunique']==2)).sum()))
    atomic(directory/'execute_SUMMARY.json',dict(unit=unit,setting=SETTINGS[unit],fit=fit,registered_pairs=pairs,
           calibration='CAL4-TRC1-0057',variant_support=support,
           shared_fear_stress=unit.endswith('stress'),source_people=len(ids),people=len(selected)))


def check(unit,directory):
    p=directory/'execute_SUMMARY.json'
    d=parent.read(p)
    if d['unit']!=unit or d['setting']!=SETTINGS[unit] or len(d['fit']['pairs'])!=8:
        raise ValueError('Wrong sensitivity or pair roster')
    if d['shared_fear_stress'] != unit.endswith('stress'):
        raise ValueError('Shared-item registration differs')
    return {p.name:filehash(p)}
