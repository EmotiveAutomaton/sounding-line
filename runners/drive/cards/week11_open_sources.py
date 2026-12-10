"""Bound sources for the two Round 42 calibrations.
DESIGN CHECK (2026-12-10). Lessons read: LESSONS sections 2, 3 and 5. Gates, null/alternative/direction: Under the null a past offer cannot be inferred through a gap or from another responder. Under the alternative the ordered trial prefix distinguishes independent plays. Failure direction: joining across a gap can create a spurious carry. Verdict bands per arm, exhaustive: a verified prefix contributes or its absence is counted. No verdict comes from the binding.
"""
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from runners.stage14.common import read
from . import week10_tus1 as tus
from . import week11_bundle as bundle
def ugm_inputs():
    root=Path(read(bundle.gear.REPO/'.agent-state/data_collection_root.json')['root'])/'open/ultimatum-epe-2021'
    return {root/'raw/study1_ug.csv':'5aebf979021a6bf0d071e5ea86ec159b684425ba0225cdc474caa21f736af04a',root/'raw/README.md':'a91d55a4102813bd4056cf570fcd47aa2f1bec4b326a0c7ffe403db0bdbacee1'}
def prefix(gr):
    gr=gr.sort_values('trial')
    if gr.trial.duplicated().any():raise ValueError('Duplicate responder trial')
    ok=gr[['trial','reward','RP','feedback_X1']].notna().all(axis=1).to_numpy(copy=True)
    if not len(ok):return gr
    ok[1:] &= gr.trial.diff().iloc[1:].eq(1).to_numpy()
    idx=np.flatnonzero(~ok);return gr.iloc[:int(idx[0]) if len(idx) else len(gr)]
def ugm():
    frame=pd.read_csv(next(iter(ugm_inputs())),usecols=['sub','role','trial','reward','RP','feedback_X1'])
    if not frame.role.isin(['self','other']).all() or frame.groupby('sub').role.nunique().max()!=1:raise ValueError('Role binding')
    gs=[(pid,prefix(g)) for pid,g in frame[frame.role.eq('self')].groupby('sub',sort=True)]
    if len(gs)!=201:raise ValueError('Verified responder roster differs')
    n=np.array([len(g) for _,g in gs]); t=int(n.max());y=np.full((len(gs),t),np.nan);signals=np.zeros((len(gs),t,2))
    half=[];after=np.tile(np.arange(1,t+1),(len(gs),1))
    for i,(pid,g) in enumerate(gs):
        y[i,:n[i]]=g.feedback_X1;signals[i,:n[i],0]=g.reward;signals[i,:n[i],1]=g.reward-g.RP
        half.append(int.from_bytes(hashlib.sha256(('42|'+str(pid)).encode()).digest()[:8],'big')%2)
    return y,signals,after,np.arange(len(gs)),np.array(half),n
def tus_episodes(offset=0):
    f,_=tus.load_episodes()
    # Preserve the reviewed loader's archive order within respondent. Select an episode
    # using the release's respondent key, independent of its rating and the fitted scores.
    h=f.groupby('person',sort=False).cumcount();n=f.groupby('person',sort=False).person.transform('size')
    keys=f[['person','year','TUCASEID']].drop_duplicates()
    if keys.person.duplicated().any():raise ValueError('Nonunique person key')
    draw={r.person:int.from_bytes(hashlib.sha256(f'42|{r.year}|{r.TUCASEID}'.encode()).digest()[:8],'big') for r in keys.itertuples()}
    # Do modulo in Python integers to preserve every bit.
    sizes=f.groupby('person').size().to_dict()
    ix=f.person.map({p:(v+offset)%sizes[p] for p,v in draw.items()}).eq(h)
    if int(ix.sum())!=len(keys):raise ValueError('Episode selector')
    return f,ix
