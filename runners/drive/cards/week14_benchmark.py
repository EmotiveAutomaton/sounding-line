"""Aggregate comparison without estimating any missing paths.
DESIGN CHECK (2026-12-20)
Lessons read: LESSONS sections 2 to 5 and CONTROLS section 1.
Gates, null/alternative/direction: under the null rearranged paths do not
change the available aggregate comparison. Under the alternative a model
may have smaller error on aligned points. The direction of this error is a
false positive if one chooses the alignment by minimizing that same error.
Omitting hard cases can push the apparent error too low.
Verdict bands per arm, exhaustive: hold broken triple, orientation or
coverage checks. Otherwise report aggregate descriptions and bounds only.
"""
from pathlib import Path
from collections import deque
import numpy as np
import pandas as pd
from . import week14_bst as old
from .week14 import require,report,DESIGN,REPO


def inputs(u):
    return {**old.inputs(u),Path(old.__file__):None,DESIGN/'BENCHMARK.md':None,
            REPO/'tools/week14_benchmark.py':None,REPO/'tools/week14_bridge.py':None}


def maze(source,target,barriers):
    todo = deque([(source,[source])])
    seen = {source}
    while todo:
        (r,c),path = todo.popleft()
        if (r,c)==target:
            return path
        for z in ((r-1,c),(r+1,c),(r,c+1),(r,c-1)):
            if 0<=z[0]<3 and 0<=z[1]<5 and z not in barriers and z not in seen:
                todo.append((z,path+[z]))
                seen.add(z)
    return []


def fixture(u):
    wall = {(0,2),(1,2)}
    a,b = (0,0),(0,4)
    route = maze(a,b,wall)
    rev = maze(b,a,wall)
    require(len(route)==9 and len(rev)==9 and (2,2) in route and (2,2) in rev,'Detour')
    require(not maze(a,b,wall|{(2,2)}),'Impossible move')
    for path in (route,route[::-1],rev,rev[::-1]):
        require(not set(path)&wall and all(abs(x-r)+abs(y-c)==1 for (x,y),(r,c) in zip(path,path[1:])),'Illegal move')
    def pref(path):
        target = path[-1]
        return [int(target==b),int(target==a)]
    require(pref(route)==pref(route[::-1])[::-1] and pref(route)!=pref(route[::-1]),'Orientation')
    return dict(detour=len(route)-1,reversed=len(rev)-1,blocked=True)


def run(u,d):
    example = fixture(u)
    x = pd.read_csv(next(old.b.REF.glob('SL_BST2009_exp2*csv')))
    y = pd.read_csv(next(old.b.REF.glob('SL_BST2009_exp3*csv')))
    require(len(x)==285 and np.array_equal(x.point_index,np.arange(1,286)),'Point order')
    triples = x.iloc[:,1:].to_numpy(float).reshape(3,95,5).transpose(1,2,0)
    denom = triples.sum(2,keepdims=True)
    require(np.isfinite(triples).all() and np.all(np.abs(denom-1)<.001)
            and np.min(triples)>=-.001 and np.max(triples)<=1.001,'Digitization')
    clean = np.clip(triples,0,1)
    clean = clean/clean.sum(2,keepdims=True)
    rows = [['Published triples',95,'triples'],['Synthetic forward',example['detour'],'moves'],
            ['Synthetic reverse',example['reversed'],'moves'],['Synthetic barrier',int(example['blocked']),'blocked']]
    for j,label in enumerate(x.columns[2:],1):
        err = .5*abs(clean[:,j]-clean[:,0]).sum(1)
        rows.extend([[label+' mean distance',float(err.mean()),'total variation'],
                     [label+' median distance',float(np.median(err)),'total variation'],
                     [label+' pooled correlation',float(np.corrcoef(triples[:,0].flatten(),triples[:,j].flatten())[0,1]),'Pearson r']])
    require(len(y)==32 and y.panel.nunique()==8 and all(sorted(s.trial.tolist())==[1,2,3,4] for _,s in y.groupby('panel')),'Panel order')
    a,b = y.iloc[:,-2].to_numpy(float),y.iloc[:,-1].to_numpy(float)
    keep = np.isfinite(b)
    require(keep.sum()==20 and np.all((a>=0)&(a<=1)) and np.all((b[keep]>=0)&(b[keep]<=1)),'Missing predictions')
    err = abs(a[keep]-b[keep])
    rows.extend([['Third experiment panels',8,'panels'],['Paired reference points',20,'points'],
                 ['Missing printed predictions',12,'points'],['Paired absolute error',float(err.mean()),'probability'],
                 ['All point error lower',float(err.sum()/32),'probability'],
                 ['All point error upper',float((err.sum()+np.maximum(a,1-a)[~keep].sum())/32),'probability']])
    return report('How closely do the published model markers match the digitized judgments without a path mapping?',
        old.b.SOURCE+'. Use the published point order only. No participant records.',
        'Read blocks of 95. For distances only, clip to unit support and normalize each triple. Preserve original coordinates for correlation. Bound absolute error over all 32 later markers by allowing any probability for the twelve gaps. Test path reversal and a closed passage on an invented grid.',
        rows,'The original retrospective query-to-point key, independent Figure 9 path coding, and participant judgments are unavailable in these inputs. No guessed stimulus labels, path fits, independent participant validation or reconstructed predictions. The reversal check is synthetic.')
