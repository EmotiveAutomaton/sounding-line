"""Replay one complete Week 12 jump cell before evaluating signed events."""
from pathlib import Path
import numpy as np
from runners.stage14.common import atomic, read
from . import week12_stretch as st, week12_grid as grid
from .week11_r44_common import op, bundle_file
from .week13 import report, require, PUB

SAVED=PUB.parent/'WEEK12/X23-grid-14.json'

def inputs(u):
    s=st.design('U10-W12-X23-time')
    return {**{p:s['expected'].get(str(p)) for p in s['inputs']},SAVED:None,
            Path(st.__file__):None,Path(grid.__file__):None,bundle_file('ops/op_weights.py'):None}

def fixture(u):
    require(st.old.CELLS[2]=='jump' and st.LENGTHS[0]==14,'Wrong jump fixture')
    return grid.fixture()

def run(u,d):
    cell=read(SAVED)['aggregate']['cells'][2]
    require(cell['seed']==[0,0,0,2] and cell['world']=='jump' and cell['draws']==200,'Different anchor')
    source=st.prepare(st.old.frame())
    operator=op('weights')
    g=np.random.default_rng(cell['seed'])
    tally=np.zeros(3,dtype=int)
    for k in range(200):
        layout=st.stretch(source,14,150,1.,g)
        tally+=st.one(layout,'jump',g,operator)
        if (k+1)%10==0:
            atomic(d/'PROGRESS_ANCHOR.json',dict(done=k+1,seed=cell['seed'],tally=tally.tolist(),state=g.bit_generator.state))
    reproduced=dict(zip(st.FORMS,tally.tolist()))
    require(reproduced==cell['passes'],'Jump audit differs from saved cell')
    rows=[[k+' false calls',v,'of 200 generated sets'] for k,v in reproduced.items()]
    for baseline in read(SAVED)['aggregate']['cells'][:7]:
        rows.extend([['reference '+baseline['world']+' '+k,v,'of 200 archived sets'] for k,v in baseline['passes'].items()])
    return report('Can one abrupt change fool the whole-half learning detectors?',
                  'Generated responses on the 0057 layout, 150 people, 14 days, full reporting.',
                  'Replay the entire original jump cell on its original random stream. Compare every count with the saved grid. Show the other archived cases for orientation.',
                  rows,'A false call here disqualifies that detector for distinguishing cause. Replaying an old cell adds no independent evidence.')
