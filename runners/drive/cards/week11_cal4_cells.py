"""The source-sized first table of the Round 42 trait calibration.
DESIGN CHECK (2026-12-10). Lessons read: LESSONS sections 2, 3 and 5. Gates, null/alternative/direction: Under the null, unequal response calendars and item counts can shift raw and corrected cell differences. A made person inherits an anonymous pattern of eligible prompts only. Only marginal response cuts enter the generator. A planted tie or shared item is a null for a preference between marks. Under the alternative a planted tie to only one mark should select it. Dropping a missing corrected comparison would inflate passes. Verdict bands per arm, exhaustive: require both corrected and raw comparisons. Unsupported cells are void. False-positive rates above 0.10 or recovery below one half at the smallest matching plant restrict the real comparison to description. Every other complete fit retains the supplied operator verdict.
"""
from pathlib import Path
import sys,tempfile
import numpy as np
import pandas as pd
from . import week11_bundle as bundle,week11_cal4 as base,week11_bindings as bind,week11_trc_tables as trial,week11_diary_shapes as src
from runners.stage14.common import atomic,read,filehash
UNIT='CAL4-TRC1-0057'
EXTRAS=['proud','superior','excluded','envious','resentful','ashamed','insecure','relaxed','pleasure','active','pleasant','bored']
def design(u):
    if u!=UNIT:raise ValueError(u)
    d=trial.design('TRC1-levels')
    d['inputs'] += [Path(trial.__file__),Path(base.__file__),Path(src.__file__),bundle.BASE/'pf_cells.py']
    d.update(peak=3.,cap=48000,requires=['TRC1-bind-clock2'],source='Invented trait and occasion data matched to marginal response counts and the eligible calendars of diary 0057.')
    return d
def setup():
    f=bind.get('0057',bind.trc_fields()).dropna(subset=['day']).copy()
    p,_,_=trial.base.sources()
    s=pd.read_csv(p,usecols=['id_for_merging',*trial.base.BASELINE],dtype={'id_for_merging':str}).set_index('id_for_merging')
    if not s.index.is_unique:raise ValueError('Duplicate linked baseline')
    tr=trial.base.traits(s);ids=pd.Index(f.id.unique()).sort_values()
    if not ids.isin(tr.index).all():raise ValueError('Unbound participant link')
    tnames=[x[0] for x in trial.PAIRS]
    valid=tr.reindex(ids)[tnames].notna().to_numpy()
    take=valid.any(axis=1);ids=ids[take];valid=valid[take];f=f[f.id.isin(ids)]
    labels=[p[2] for p in trial.PAIRS]+[p[1] for p in trial.PAIRS]+EXTRAS
    marks=bind.marks(f)
    mask=marks[labels].notna().to_numpy()
    hh=lambda v:src.hist(v)
    comps={}
    for name in dict.fromkeys(labels):
        if name=='Respect':
            a=f.loc[f.interaction.eq(1),['status_admired','status_respected','status_criticised','status_ignored']].dropna()
            comps[name]=[hh(a.iloc[:,i] if i<2 else 7-a.iloc[:,i]) for i in range(4)]
        else:comps[name]=[hh(marks[name])]
    if any(not h['counts'] for hs in comps.values() for h in hs):raise ValueError('No response support for a registered item')
    return dict(N=len(ids),pid=ids.get_indexer(f.id),day=f.day.to_numpy(int),mask=mask,trait_present=valid,labels=labels,components=comps)
GEN='''
def source_item(rng, level, mood, spec):
    from scipy.special import ndtri
    values = np.asarray(spec["values"],float)
    cuts = np.sqrt(.7**2+.6**2+1.)*ndtri(np.asarray(spec["cumulative_below_max"]))
    z = .7*level+.6*mood+rng.standard_normal(level.shape)
    return values[np.searchsorted(cuts,z)]
'''
def edits(shape):
    return [('P = 1578','P = '+str(shape['N'])),('def simulate(rng, h, cn, cf, shared):',GEN+'\ndef simulate(rng, h, cn, cf, shared):'),
      ('    n = P * NOCC\n    pid = np.repeat(np.arange(P), NOCC)\n    day = np.tile(np.arange(NOCC) // 3, P)','    traits = np.where(SOURCE["trait_present"],traits,np.nan)\n    pid = SOURCE["pid"]\n    day = SOURCE["day"]\n    n = len(pid)'),
      ('''        if shared:
            f = item(rng, lev, mood)
            comp = (2 * f + item(rng, lev, mood) + item(rng, lev, mood)) / 4.0
            fe = f
        else:
            comp = np.mean([item(rng, lev, mood) for _ in range(4)], axis=0)
            fe = item(rng, feel[pid, t], mood)
        asked = rng.random(n) < 0.4
        marks[:, t] = comp
        marks[:, 4 + t] = np.where(asked, fe, np.nan)''','''        need_specs = SOURCE["components"][SOURCE["labels"][t]]
        feel_spec = SOURCE["components"][SOURCE["labels"][4+t]][0]
        items = [source_item(rng,lev,mood,s) for s in need_specs]
        if shared:
            fe = items[0]
            if len(items)>1: items[1] = fe
        else:
            fe = source_item(rng,feel[pid,t],mood,feel_spec)
        comp = np.mean(items,axis=0)
        marks[:,t] = np.where(SOURCE["mask"][:,t],comp,np.nan)
        marks[:,4+t] = np.where(SOURCE["mask"][:,4+t],fe,np.nan)'''),
      ('        marks[:, 8 + k] = item(rng, lev[pid], rng.standard_normal(n))','        spec=SOURCE["components"][SOURCE["labels"][8+k]][0]\n        val=source_item(rng,lev[pid],rng.standard_normal(n),spec)\n        marks[:,8+k]=np.where(SOURCE["mask"][:,8+k],val,np.nan)')]
def fixture():
    sh=dict(N=9,pid=np.repeat(np.arange(9),6),day=np.tile([1,1,2,3,4,6],9),mask=np.ones((54,20),bool),trait_present=np.ones((9,4),bool),labels=list(range(20)),components={i:[src.hist([1,1,3,4,6])] for i in range(20)})
    sh['mask'][0,1]=False;sh['trait_present'][1,3]=False
    with tempfile.TemporaryDirectory() as t:
        sys.path.insert(0,str(bundle.BASE/'ops'));p=base.copyedit(bundle.BASE/'pf_cells.py',Path(t),edits(sh));mod=base.load('w11_cardinalities_fixture',p);mod.SOURCE=sh
        tr,m,pid,day,_=mod.simulate(np.random.default_rng(87),0.,.3,0.,False)
        assert np.isnan(m[0,1]) and np.isnan(tr[1,3]) and (np.isfinite(m)==sh['mask']).all() and np.array_equal(day,sh['day'])
    return dict(unequal_prompt_masks=True,missing_trait_excluded=True,whole_study_day_preserved=True,source_ordinal_support=True)
def run(u,d,mode):
    if u!=UNIT or mode!='execute':raise ValueError((u,mode))
    sh=setup();sys.path.insert(0,str(bundle.BASE/'ops'))
    p=base.copyedit(bundle.BASE/'pf_cells.py',d,edits(sh));w=base.load('w11_calibrated_cells',p);w.SOURCE=sh
    nulls={'NONE','HALO','EQUAL','SHARED'};worlds=[z[0] for z in w.WORLDS]
    rows=[];margins={}
    def world(wi,rep):
        fn=d/('w'+str(wi)+'-r'+str(rep)+'.json')
        if fn.is_file():return read(fn)
        _,h,cn,cf,shared=w.WORLDS[wi];rng=np.random.default_rng([42,301,wi,rep])
        tr,mk,pid,day,_=w.simulate(rng,h,cn,cf,shared)
        res=w.O.run(tr,mk,person=pid,day=day,pairs=w.pairs_list(),general=list(range(20)),B=w.B_RUN,n_perm=40,n_shuffle=8 if rep<3 else 0,B_shuffle=100,seed=rep,trait_names=w.NTR,loo=True)
        if res is None:raise ValueError('Source-shaped operator provided no table')
        atomic(fn,res);return res
    def pair(f,j,adj):
        return (f['general']['after_general'] if adj else f)['pairs'][j]
    for j in range(8):
        for adj in (False,True):
            raw=[];corr=[]
            for name in nulls:
                wi=worlds.index(name)
                for rep in range(w.NREP):
                    a=pair(world(wi,rep),j,adj)
                    if a['raw']['est'] is not None and a.get('corrected') and a['corrected']['est'] is not None:raw.append(a['raw']['est']);corr.append(a['corrected']['est'])
            margins[f'{j}/{int(adj)}']=max(.05,float(np.quantile(raw,.95)),float(np.quantile(corr,.95))) if raw else None
    for wi,name in enumerate(worlds):
        fs=[world(wi,r) for r in range(w.NREP)]
        for adj in (False,True):
            for j in range(8):
                margin=margins[f'{j}/{int(adj)}'];vs=[]
                for fit in fs:
                    q=pair(fit,j,adj);co=q.get('corrected')
                    vs.append('void' if margin is None or not co or co['lo'] is None else w.O.verdict(fit,'larger',m=margin,pair=j,after_general=adj)['verdict'])
                rows.append(dict(world=name,pair_index=j,after_general=adj,margin=margin,worlds=len(fs),counts={k:vs.count(k) for k in ('met','missed','undecided','void')}))
    atomic(d/'execute_SUMMARY.json',dict(unit=u,people=sh['N'],prompts=len(sh['pid']),marks=sh['labels'],answers_by_mark=sh['mask'].sum(0).tolist(),people_with_trait=sh['trait_present'].sum(0).tolist(),margins=margins,worlds=rows,pairs=trial.PAIRS,shuffles='Eight in the first three repetitions of every world, as in the bundle.',limit='The four simulated contrasts retain the independent traits of the supplied made world. The two real Neuroticism contrasts share one scale. The twelve auxiliary items in the world leave the complete 23-mark general-factor comparison and the need-row ranking without a separate source-matched calibration.'))
def check(u,d):
    p=d/'execute_SUMMARY.json';r=read(p)
    if r['unit']!=u or len(r['margins'])!=16:raise ValueError('Incomplete trait calibration')
    return {p.name:filehash(p),'pf_cells.py.diff':filehash(d/'pf_cells.py.diff')}
