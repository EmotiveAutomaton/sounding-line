"""Common keyed Columbia panel for the registered warmth and standing comparisons."""
from pathlib import Path
import numpy as np
import pandas as pd

from runners.stage14.common import read,filehash
from . import week11_topup_survey as source
from .week11_topup_gear import ROOT


def consensus(frame,field):
    ratings=frame[field].where(frame[field].between(1,10))
    votes=ratings.groupby([frame.pid,frame.iid]).mean().rename('vote').reset_index()
    group=votes.groupby('pid').vote
    remaining=group.transform('count')-votes.vote.notna().astype(int)
    votes['other']=(group.transform('sum')-votes.vote.fillna(0))/remaining.replace(0,np.nan)
    return frame.set_index(['pid','iid']).index.map(votes.set_index(['pid','iid']).other)


def panel():
    all_rows,_=source.columbia()
    f=all_rows.dropna(subset=['iid','pid','wave']).copy()
    for key in ('attr','intel','amb','sinc','fun'):
        f['c_'+key]=consensus(f,key)
    f['warmth']=(f.c_sinc+f.c_fun)/2
    fun=f.fun3_1.where(f.fun3_1.between(1,10));sinc=f.sinc3_1.where(f.sinc3_1.between(1,10))
    f['own_warmth']=(fun+sinc)/2
    directory=ROOT/'T71-bind'
    file=directory/'local-preference-shares.tsv'
    assert filehash(file)==read(directory/'execute_SUMMARY.json')['local_files'][file.name]
    allocations=pd.read_csv(file,sep='\t',usecols=['iid','wave','amb1_1_share'])
    f=f.merge(allocations,on=['iid','wave'],how='left',validate='many_to_one')
    return f


def fixture():
    f=pd.DataFrame({'pid':[8]*3,'iid':[1,1,2],'fun':[1.,3.,9.]})
    if list(consensus(f,'fun'))!=[9,9,2]:raise ValueError('A rater cannot vote for their own consensus')
    return {'whole_rater_contribution_removed':True}


def pins():
    existing=source.pins('T71-bind')
    return [Path(__file__),Path(source.__file__),*existing],existing
