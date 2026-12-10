"""Trait and momentary-mark tables on the linked 0057 roster.
DESIGN CHECK (2026-12-10). Lessons read: LESSONS sections 2, 3 and 5. Gates, null/alternative/direction: Under the null equal cells or a shared factor can yield raw differences through reliability. Under the alternative the registered raw and corrected comparisons agree. Failure direction: outcome-dependent filtering, polarity errors or a shared item inflate gaps. Verdict bands per arm, exhaustive: descriptive until its calibration qualifies, then apply the registered operator and all guardrails. CARE remains an act.
"""
import numpy as np,pandas as pd
from pathlib import Path
from runners.stage14.common import atomic,read,filehash
from . import week11_bundle as bundle,week11_bindings as binding,week10_trd1 as base
NEEDS=['Competence','Respect','Belonging','Stress']
MARKS=NEEDS+['PLAY','FEAR','SADNESS','SEEKING','CARE']
PAIRS=[('Extraversion','PLAY','Respect'),('Neuroticism','FEAR','Stress'),('Neuroticism','SADNESS','Stress'),('Openness','SEEKING','Competence')]
def design(u):
    if u not in ('TRC1-levels','TRC1-needs-row','TRC2-general'):raise ValueError(u)
    b=base.design('TRD1-levels-routing1');book=Path(binding.__file__)
    return dict(inputs=b['inputs']+[book,Path(base.__file__),bundle.BASE/'ops/op_cells.py'],expected=b['expected'],operations=['execute'],cap=29000 if u.startswith('TRC1') else 53000,peak=3.,source='OpenESM 0057 with the EMOTIONS Study 2 baseline BFI-2-S. No demographic fields.',requires=['TRC1-bind-clock2'])
def config(u,names):
    if u=='TRC1-needs-row':return [(t,k,'row') for t,k in [('Openness','Competence'),('Extraversion','Respect'),('Agreeableness','Belonging')]],[1,1,1,-1],None
    pairs=[x for t,c,n in PAIRS for x in [(t,c,n,1,1),(t,n,c,1,1)]]
    return pairs,[1]*len(names),list(range(len(names))) if u=='TRC2-general' else None
def fixture():
    pre=base.fixture()
    assert len(config('TRC1-levels',MARKS)[0])==8 and config('TRC1-needs-row',NEEDS)[1][-1]==-1
    assert config('TRC2-general',list(range(23)))[2]==list(range(23))
    return dict(baseline=pre,ordered_reverse_pairs=True,held_out_item_factor=True)
def run(u,d,mode):
    if mode!='execute':raise ValueError(mode)
    p,_,_=base.sources();static=pd.read_csv(p,usecols=['id_for_merging',*base.BASELINE],dtype={'id_for_merging':str}).set_index('id_for_merging')
    tr=base.traits(static);f=binding.get('0057',binding.trc_fields());ids=pd.Index(f.id.unique()).sort_values()
    if not tr.index.is_unique or not ids.isin(tr.index).all() or tr.reindex(ids).Neuroticism.count()!=1647:raise ValueError('Source linking does not match the previously verified baseline')
    f=f.dropna(subset=['day']);m=binding.marks(f);names=list(m) if u=='TRC2-general' else NEEDS if u=='TRC1-needs-row' else MARKS
    names=list(names);pairs,signs,general=config(u,names)
    op=bundle.operator('cells');res=op.run(tr.reindex(ids).to_numpy(),m[names].to_numpy(),person=ids.get_indexer(f.id),day=f.day.to_numpy(int),pairs=pairs,general=general,signs=signs,B=2000,n_perm=200,n_shuffle=200,seed=42,trait_names=list(tr.columns),mark_names=names)
    if not res:raise ValueError('No table')
    atomic(d/'execute_SUMMARY.json',dict(unit=u,fit=res,registered_pairs=pairs,people=len(ids),calibration='CAL4-TRC1-0057',decision='File estimates before the calibrated margin. Read no empirical verdict until the calibration is available.'))
def check(u,d):
    p=d/'execute_SUMMARY.json';r=read(p);assert r['unit']==u and r['fit']
    return {p.name:filehash(p)}
