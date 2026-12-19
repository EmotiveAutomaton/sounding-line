"""Independent raw roster reconstruction without the prior player-index transform."""
from pathlib import Path
import numpy as np
from .week14 import require,report,result
from . import week11_ih_7 as aq
def inputs(u):
    spec=aq.design('U10-AQ7-bind')
    return {**{p:spec['expected'].get(str(p)) for p in spec['inputs']},Path(aq.__file__):None}
def fixture(u):
    require(np.maximum(np.array([2,3,4,7])-3,0).sum()==5,'Fourth visit')
    return dict(fourth=True)
def run(u,d):
    with np.load(aq.game.SRC/'task.npz',allow_pickle=False) as z:
        ok=z['repeat_eligible'].astype(bool).ravel()
        names=z['person'].ravel()
        _,groups,sizes=np.unique(names,return_inverse=True,return_counts=True)
        excluded=np.bincount(groups,weights=~ok)>0
        ok=(~excluded & (sizes>=2))[groups]
        ids=names[ok]
        counter=z['counter'].ravel()[ok]
        uniq,counts=np.unique(ids,return_counts=True)
        require(len(uniq)==15463 and len(ids)==59291,'Raw selector')
        require(len(np.unique(np.stack([ids,counter],1),axis=0))==len(ids),'Counter duplicates')
        rows=[['Returning players evaluated',int(sum(counts>=4)),'players'],['Plays from fourth onward',int(np.maximum(counts-3,0).sum()),'plays'],['Within-play lag-one evaluations',int(np.maximum(counts-3,0).sum()*29),'choices']]
    expected={k:v for k,v,_ in result('OVERLAY-game')['rows']}
    require(all(expected[k]==v for k,v,_ in rows),'Discrepancy')
    return report('Does an independent count recover the lag-one panel?', 'Rutledge phone-game roster. Only repeat eligibility, person and counter fields.',
        'Group original eligible rows by key, reject duplicate counters, subtract three visits and count 29 lagged choices per remaining play. Open the earlier totals after counting.',rows,'This verifies counts only. It cannot check fitted coefficients or demonstrate a personal return.')
