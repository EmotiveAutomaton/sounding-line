"""Digitized reference only. No recovered participant or stimulus mapping."""
from pathlib import Path
import numpy as np
import pandas as pd
from . import week11_r44_bst as b
from .week14 import require,report
def inputs(u):return {**b.pins(u),Path(b.__file__):None}
def fixture(u):
    grid=np.array([[0,1],[0,0]])
    require(grid[0,1]==1 and grid[1,0]==0,'Grid transpose')
    path=[(0,0),(1,0),(1,1)]
    require(all(not grid[p] for p in path+path[::-1]),'Reversal')
    return dict(orientation=True,reversal=True)
def run(u,d):
    x=pd.read_csv(next(b.REF.glob('SL_BST2009_exp2*csv')))
    y=pd.read_csv(next(b.REF.glob('SL_BST2009_exp3*csv')))
    require(len(x)==285 and len(y)==32 and y.iloc[:,-1].count()==20,'Missing points')
    rows=[['Complete point triples',95,'triples'],['Experiment three human means',int(y.iloc[:,-2].count()),'means'],['Experiment three model entries',20,'means']]
    for c in x.columns[1:]:
        a=x[c].to_numpy()
        require(np.isfinite(a).all(),'Non-finite')
        error=abs(a.reshape(3,95).sum(0)-1)
        rows.append([c+' maximum sum error',float(error.max()),'probability'])
        if c!='human_mean':rows.append([c+' correlation',float(np.corrcoef(a,x.human_mean)[0,1]),'Pearson r'])
    return report('What can the digitized benchmark check independently of path order?',b.SOURCE+'. Only published aggregate points in Experiments 2 and 3.',
        'Read three blocks of 95 in parallel. Check normalization and Pearson agreement with the human column. Preserve absent predictions.',rows,
        'No independently verified association between goals, paths and digitized points. No new fits or person-level intervals. Twelve absent third-experiment forecasts stay absent.')
