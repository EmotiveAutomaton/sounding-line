"""Rehearse the registered friendship statistic using constructed networks only."""
from pathlib import Path
import os
import subprocess
import sys
import numpy as np
import pandas as pd
from . import week9_r40 as common
from .week9_r40 import check


def design(unit):
    if unit!='KIN1-made':
        raise ValueError('Only constructed networks have an admitted source')
    return common.design('Constructed networks in the Round 40 bundle',[],{},29000,.9,['friends'])


def fixture():
    rng=np.random.default_rng(40)
    n=40
    edges=[(i,(i+1)%n) for i in range(n)]
    op=common.bundle.operator('friends')
    data=op.run(rng.normal(size=(n,4)),np.asarray(edges),n_shuffle=20,seed=40)
    decision=op.verdict(data,'friends_more_alike')
    assert decision['word'] in ('met','missed','undecided')
    return dict(constructed_network=True,finite_decision=True,person_scores_kept_local=True)


def run(unit,directory,mode):
    src=common.bundle.BASE/'pf_friends.py'
    path=directory/'friend-worlds.tsv'
    with (directory/'world.log').open('wb') as log:
        subprocess.run([sys.executable,'-B',str(src)],cwd=src.parent,check=True,
                       env=dict(os.environ,PF_OUT=str(path.resolve())),stdout=log,stderr=subprocess.STDOUT)
    frame=pd.read_csv(path,sep='\t',comment='#')
    ref=pd.read_csv(src.with_suffix('.txt'),sep='\t',comment='#')
    keys=['world','n_people','groups_passed','N_REP']
    measures=['share_alike_met','share_alike_missed','share_dom_met','share_dom_missed']
    if frame[keys].to_dict('records')!=ref[keys].to_dict('records'):
        raise ValueError('Constructed scenario rosters differ')
    common.finish(directory,dict(cells=len(frame),worlds=int(frame.N_REP.sum())),
                  fixture(),dict(scenario_verdict_shares_match=bool(np.allclose(frame[measures],ref[measures])),
                                 scope='constructed networks only'),[path.name])

