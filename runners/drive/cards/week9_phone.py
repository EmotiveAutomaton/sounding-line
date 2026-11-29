"""Week 9 game rows on actual attempted plays in the verified TR1 population."""
from pathlib import Path
import numpy as np
from scipy.signal import lfilter
from . import week5_tr1 as tr1, week8_game as game, week8_cluster_ols as ols
from . import week9_local as local
from runners.stage14.common import filehash, read

RATE = game.gear.ROOT/'ACC1-first-plays'/'execute_SUMMARY.json'


def design(card,unit):
    if unit!=card+'-phone':
        raise ValueError('Unknown phone unit')
    info=game.design('ACC1','ACC1-first-plays')
    if filehash(RATE)!=read(RATE.parent/'COMPLETE.json')['results'][RATE.name]:
        raise ValueError('Development rate lost its first-play provenance')
    extra=[RATE,RATE.parent/'COMPLETE.json',Path(tr1.__file__),Path(ols.__file__),Path(__file__)]
    return local.design(card,'Rutledge verified actual attempts, class P',info['inputs']+extra,
                        info['expected'],56000 if card=='SET2' else 27000,4.0,
                        ['SET1-operator-replay'] if card=='SET2' else [])


def consecutive(person,attempt):
    return np.flatnonzero((person[1:]==person[:-1]) & (np.diff(attempt)==1))


def fixture():
    who=np.array([1,1,1,2,2,3])
    ix=consecutive(who,np.array([1,2,4,1,2,1]))
    np.testing.assert_array_equal(ix,[0,3])
    p=np.zeros((1,30,15))
    p[:,:,9]=np.nan
    p[:,[0,3,5,8,10,13,15,18,20,23,26,29],9]=50
    p[:,:,6]=1
    p[:,:,7]=2
    x,y=game.md.rating_history(p,.5)
    assert x[0,0,2]==0 and x[0,1,2]>0 and np.all(y==50)
    return {'constructed':True,'checks':['same player','actual consecutive attempt','first rating precedes first reward']}


def history(plays,rate):
    x,y=game.md.rating_history(plays,rate)
    _,clock=game.clock(plays)
    shock=(plays[:,:,7]-(plays[:,:,3]+plays[:,:,4])/2)*plays[:,:,6]
    signed=[]
    for signal in (shock.clip(min=0),shock.clip(max=0)):
        a=np.pad(lfilter([1.],[1.,-rate],signal,axis=1),((0,0),(1,0)))
        signed.append(np.take_along_axis(a,clock,axis=1))
    xsign=np.stack(signed,axis=2)
    np.testing.assert_allclose(xsign.sum(axis=2),x[:,:,2],atol=1e-9)
    return x[:,:,:3],y,xsign


def run(card,unit,d,mode):
    rate=read(RATE)['panels']['all_players']['development_rates'][0]
    with np.load(game.SRC/'task.npz',allow_pickle=False) as data:
        keep,who,audit=tr1.roster(data)
        plays=data['plays'][keep]
        counter=data['counter'][keep]
        if audit['people']!=15463 or len(plays)!=59291:
            raise ValueError('TR1 population count differs')
        if card=='SET2':
            first=data['first']
            _,test=game.split(len(first))
            first=first[test]
    counts=dict(**audit,retained_ratings=len(plays)*12,missing_first_or_clock=read(game.SRC/'SOURCE.json')['counts'],
                plays_with_unexpected_rating_count=int((np.isfinite(plays[:,:,9]).sum(axis=1)!=12).sum()))
    if card=='ADP2':
        left=consecutive(who,counter)
        y0=plays[:,0,9]
        centered_reward=(plays[:,:,7]-(plays[:,:,3]+plays[:,:,4])/2)*plays[:,:,6]
        net=centered_reward.sum(axis=1)[left]
        design=np.column_stack([net.clip(min=0),net.clip(max=0),y0[left]])
        people=who[left]
        roster=np.unique(people)
        estimates,support=ols.fit(design,y0[left+1],people,people,roster,ols.draws(len(roster),39),
                                  [[1,0,0],[0,1,0],[-1,1,0],[0,0,1]])
        values={k:ols.summary(estimates[:,i]) for i,k in enumerate(('good','bad','bad_minus_good','previous_first'))}
        if (values['previous_first']['estimate'] or 0)<=0:
            raise ValueError('Previous first rating control failed')
        counts.update(consecutive_pairs=len(left),people_with_pairs=len(roster),operator=support)
        local.summary(d,mode,counts,{'previous_first':values['previous_first']},values)
        return
    results={}
    controls={}
    for label,block,persons,attempts in [('heldout_first',first,np.arange(len(first)),None),('repeat',plays,who,counter)]:
        x,y,sign=history(block,rate)
        y_flat=y.ravel()
        personal=np.repeat(persons,12)
        half=np.tile(np.arange(12)%2,len(block)) if attempts is None else np.repeat(attempts%2,12)
        within_x=x[:,:,2]-x[:,:,2].mean(axis=1,keepdims=True)
        within_y=y-y.mean(axis=1,keepdims=True)
        control=float((within_x*within_y).sum()/np.square(within_x).sum())
        if not control>0:
            raise ValueError('Group surprise slope failed')
        controls[label]=control
        for name,features in [('surprise',x[:,:,2:3]),('standard',x),('gains_losses',sign)]:
            tests=[('heldout_slopes',None,'pooled_slopes_beat_group',.5)]
            if attempts is not None:
                tests.append(('level','level','repeats',.7))
            answer=local.slopes(y_flat,features.reshape(len(y_flat),-1),personal,half,tests)
            answer['dial_scope']='Descriptive across these counts; middle-spread recovery falls below .70 at one and two plays.'
            results[label+'_'+name]=answer
        if attempts is not None:
            four=np.bincount(persons)[persons]==4
            if four.any():
                results['four_play_dial']=local.slopes(y[four].ravel(),x[four,:,2].reshape(-1,1),
                    np.repeat(persons[four],12),np.repeat(attempts[four]%2,12),[('dial','dial','repeats',.5)])
        counts[label+'_people']=int(len(np.unique(persons)))
    local.summary(d,mode,counts,controls,results)
