"""AQ7. Reconcile held-player subsets and count trial support within plays only."""
from pathlib import Path
import numpy as np
from runners.stage14.common import filehash,read
from . import week8_game as game,week5_tr1 as tr
from .week11_ih import design_for,complete,check,fraction,SHEET


def design(unit):
    ref=game.design('ACC1','ACC1-first-plays')
    pins={p:ref['expected'].get(str(p)) or filehash(p) for p in ref['inputs']}
    pins[Path(tr.__file__)]=filehash(Path(tr.__file__))
    card=SHEET.parents[1]/'week9/PACKET.md'
    pins[card]=filehash(card)
    return design_for(unit,7,'Phone game, registered held-out first plays and returning players',
                      pins,peak=2,cap=900,modules=[game,tr])


def measure(x,n):
    p,t,_=x.shape
    if not (x[:,:,0]==np.arange(1,t+1)).all() or not np.isin(x[:,:,6],[0,1]).all():
        raise ValueError('Invalid trial sequence or choice codes')
    win=x[:,:,3]
    lose=x[:,:,4]
    gain=(win>0)&(lose>=0)
    loss=(win<=0)&(lose<0)
    mixed=(win>0)&(lose<0)
    prior=np.isfinite(x[:,:-1,9])
    start=x[:,:,10]
    observed=np.isfinite(start)
    # Reconstruct the end of each trial from the play opening and all its preceding increments.
    rebuilt=start[:,0,None]+np.cumsum(x[:,:,7],axis=1)
    valid=np.isfinite(rebuilt)
    before=np.concatenate([start[:,0,None],rebuilt[:,:-1]],axis=1)
    rt=np.isfinite(x[:,:,8])
    return dict(players=n,plays=p,trials=p*t,previous_row_has_rating=int(prior.sum()),
                previous_row_has_post_trial_rating=int(prior[:,1:].sum()),
                first_row_baselines=int(prior[:,0].sum()),risky_trials=int(x[:,:,6].sum()),
                risky_share=fraction(x[:,:,6].sum(),p*t),choice_rt=int(rt.sum()),choice_rt_share=fraction(rt.sum(),p*t),
                gain=int(gain.sum()),loss=int(loss.sum()),mixed=int(mixed.sum()),other_signs=int((~(gain|loss|mixed)).sum()),
                starts=int(observed.sum()),opening_values=int(observed[:,0].sum()),
                finite_outcomes=int(np.isfinite(x[:,:,7]).sum()),rebuildable_trials=int(valid.sum()),
                complete_totals=int(valid.all(axis=1).sum()),all_totals_rebuildable=bool(valid.all()),
                recorded_starts_match_opening=int((observed&np.isclose(start,start[:,0,None])).sum()),
                recorded_starts_match_pretrial=int((observed&np.isclose(start,before)).sum()))


def fixture():
    t=np.zeros((2,4,15),float)
    t[:,:,0]=np.arange(1,5)
    t[:,:,3]=[1,0,2,1]
    t[:,:,4]=[0,-1,-1,0]
    t[:,:,9]=np.nan
    t[:,[0,2,3],9]=60
    t[0,1,8]=np.nan
    t[:,:,7]=1
    t[1,2,7]=np.nan
    a=measure(t,2)
    assert (a['gain'],a['loss'],a['mixed'])==(4,2,2)
    assert a['previous_row_has_rating']==4 and a['previous_row_has_post_trial_rating']==2
    assert a['choice_rt']==7 and a['rebuildable_trials']==6 and not a['all_totals_rebuildable']
    return dict(no_play_bridge=True,baseline_separate=True,zero_endpoints=True,incomplete_history=True)


def run(unit,d,mode):
    source=read(game.SRC/'SOURCE.json')['counts']
    with np.load(game.SRC/'task.npz',allow_pickle=False) as z:
        dev,test=game.split(len(z['first']))
        first=measure(z['first'][test],len(test))
        # Materialize the compressed roster arrays once before traversing groups.
        compact={k:z[k] for k in ('person','repeat_eligible','counter')}
        keep,person,audit=tr.roster(compact)
        returning=measure(z['plays'][keep],len(np.unique(person)))
    assert len(test)+len(dev)==source['first_play_retained']
    assert audit['plays']==returning['plays'] and audit['people']==returning['players']
    complete(d,unit,dict(first=first,returning=returning,development_players=len(dev),
                        source_counts=source,repeat_audit=audit))
