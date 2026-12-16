"""
DESIGN CHECK (2026-12-16) · Round 44 historical controls.
Lessons read: sections 2–5, L73 and L132. Compare each frozen interval
with the absolute 95th percentile under broken alignment. A stable effect
can clear either boundary. Full inclusion is gone, overlap is inconclusive.
Changing the eligible roster or splitting a response vector can narrow the
reference and favour retention. Check exact support and replay before use.
"""

from pathlib import Path
import numpy as np
import pandas as pd
from runners.stage14.common import atomic, filehash, now, read
from .week11_r44_common import ROOT,result,design_for
from .week11_r44_history import finish


def source(u):
    if 'ACC1' in u:
        from . import week11_topup_acc1_worlds as module
    elif 'ADP1' in u:
        from . import week11_topup_adp1 as module
    elif 'INV4' in u:
        from . import week11_topup_inv4 as module
    elif 'SET2' in u:
        from . import week11_topup_set2 as module
    else:
        from . import week11_r44_visitor_nulls as module
    return module


def design(u,parent,verdict):
    m=source(u)
    if 'OWN1' in u:
        return m.design(u,parent,verdict)
    ref=m.design(parent)
    if 'ADP1' in u:
        # The original simulation retained full point estimates. Bound the
        # exact first twenty instead of recomputing the same model and seeds.
        f=ROOT/parent/'A0_draws.json'
        ref['expected'][f]=result(parent)['local_files'][f.name]
        ref['inputs'].append(f)
        ref['peak']=1.0
    for interval,word in [([2,3],'kept'),([-1,1],'gone'),([.5,2],'could not say')]:
        assert measure('test',2,interval,[-1.]*20,30,60,verdict)['reading']==word
    return ref


def measure(name,p,ci,values,n,obs,verdict,unit='people'):
    data=np.asarray(values,dtype=float)
    if data.shape!=(20,) or not np.isfinite([p,*ci]).all() or ci[0]>ci[1]:
        raise ValueError('Incomplete source-sized comparison')
    n_valid=int(np.isfinite(data).sum())
    margin=float(np.quantile(np.abs(data),.95)) if n_valid==20 else None
    return dict(name=name,estimate=float(p),interval=list(ci),people=int(n),observations=int(obs),
                unit=unit,margin=margin,median=float(np.median(data)) if n_valid==20 else None,
                reading=verdict(*ci,margin) if n_valid==20 else 'could not say',defined=n_valid)


def progress(d,label,n):
    atomic(d/'WORLD_PROGRESS.json',dict(at=now(),panel=label,completed=n,target=20))


def phone(u,m,parent,d,verdict):
    if 'ACC1' in u:
        panel_ids=['all_players','all_players','endpoint_sensitivity']
        names=['common','two_rates','endpoint']
        original=read(m.shuffle.OLD/'verify_SUMMARY.json')
        fits=m.shuffle.three_fits(original)
        with np.load(m.shuffle.game.SRC/'task.npz',allow_pickle=False) as z:
            _,clock=m.shuffle.game.clock(z['first'])
        if clock.shape!=(42380,12):
            raise ValueError('Historical population or rating count changed')
        model=m.world_module()
        worlds=dict(model.WORLDS)
        if worlds['A0']['theta']!=0:
            raise ValueError('Planted acceleration')
        bank=[]
        for j in range(20):
            plays=m.game_table(model,np.random.default_rng([44,19,j]),clock,worlds['A0'])
            sample=m.shuffle.three_fits(m.shuffle.game.study(plays,'ACC1'))
            bank.append([v.get('estimate') for v in sample])
            progress(d,'A0',j+1)
        method=('Used the registered A0 generator with zero acceleration and the 42,380 original first-play clocks. '
                'Re-estimated all three acceleration fits in each simulated population.')
    else:
        panel_ids=names=m.PANELS
        original=read(m.OLD/'verify_SUMMARY.json')
        fits=[original['panels'][key]['values'][0] for key in panel_ids]
        payload=read(ROOT/parent/'A0_draws.json')
        if payload['label']!='A0' or payload['review']!=filehash(ROOT/parent/'LOCAL_REVIEW.json') or len(payload['draws'])!=100:
            raise ValueError('Historical world bank changed')
        bank=[[v.get('estimate') for v in row] for row in payload['draws'][:20]]
        method=('Reused the first 20 authenticated A0 simulations in generation order. '
                'The source clocks and fading rates under gains and losses match by design in the generator. '
                'Used both original fitted rate differences in each simulated population.')
    cells=[]
    for key,name,f,draws in zip(panel_ids,names,fits,np.asarray(bank).T,strict=True):
        n=original['panels'][key]['test']
        cells.append(measure(name,f['estimate'],[f['lower'],f['upper']],draws,n,n*12,verdict))
    return (cells,'Rutledge et al., Great Brain Experiment. Held-out players and first-play ratings.',method,
            'The A0 reference covers equal rates and no acceleration. It leaves other possible response mechanisms open.')


def overnight(u,m,parent,d,verdict):
    model=m.generator()
    adapter=m.registered_clock()
    table=next(Path(k) for k in read(m.INPUTS/'LOCAL_REVIEW.json')['pins'] if k.endswith('0057_ryvkina_ts.tsv'))
    raw=pd.read_csv(table,sep='\t',usecols=[*adapter.diary.clocks.CLOCKS,*m.FIELDS],dtype={'id':str})
    frame=adapter.prepare(raw,m.FIELDS,adapter.diary.items.BOUNDS['0057'])
    prior=result(parent)['panels']
    cells=[]
    for i,item in enumerate(m.FIELDS):
        work=frame.dropna(subset=[item,'ordinal','hour']).sort_values(['id','ordinal','hour'],kind='stable')
        person,day,hour=[work[k].to_numpy() for k in ('id','ordinal','hour')]
        sizes=work.groupby('id',sort=False).size().to_numpy()
        ids=np.repeat(np.arange(len(sizes)),sizes)
        slots=np.arange(len(work))-np.repeat(np.cumsum(sizes)-sizes,sizes)
        times=np.empty((len(sizes),sizes.max()))
        times[ids,slots]=day*24+hour
        for j,size in enumerate(sizes):
            times[j,size:]=times[j,size-1]
        for mode,(kind,name) in enumerate((('RESET','carries'),('DECAY','above_decay'))):
            prior_cell=prior[item][name]
            if (len(sizes),len(work))!=(prior_cell['people'],prior_cell['occasions']):
                raise ValueError('Diary count changed')
            c=prior_cell['original']
            for tau in model.TAUS:
                label=f'{item} {name} {int(tau)} hours'
                draws=[]
                for k in range(20):
                    rng=np.random.default_rng([44,i,mode,int(tau),k])
                    y=m.made_values(model,rng,times,tau,kind)[ids,slots]
                    fit=model.op.run(person,day,hour,y,B=2000,seed=40)
                    draws.append(model.op.verdict(fit,name,-.023 if name=='carries' else None).get('est'))
                    progress(d,label,k+1)
                cells.append(measure(label,c['est'],[c['lo'],c['hi']],draws,len(sizes),len(work),verdict))
    return (cells,'Ryvkina (2023), openESM diary 0057, CC BY 4.0. Original clocks and per-item gaps.',
            'Used the morning reset for carry and ordinary decay for excess carry. Simulated each original '
            'decay time separately and refit each overnight comparison on its own observations.',
            'Sadness was primary. Enthusiasm and fun are descriptive. Missing overnight ratings can select different nights.')


def repeat(u,m,parent,d,verdict):
    model=m.generator()
    history=result(parent)['panels']
    rate=read(m.old.science.RATE)['panels']['all_players']['development_rates'][0]
    _,panels=m.old.panels_for(m.old.PARENT)
    cells=[]
    for i,(label,plays,people,attempts) in enumerate(panels):
        standard,_,signs=m.old.science.history(plays,rate)
        shocks=(plays[:,:,7]-(plays[:,:,3]+plays[:,:,4])/2)*plays[:,:,6]
        scale=np.sqrt(np.mean(shocks**2))
        if not np.isfinite(scale) or scale<=0:
            raise ValueError('Invalid common reward scale')
        _,clocks=m.old.science.game.clock(plays)
        carried=m.drive(model,shocks/scale,clocks)
        draws={}
        for j in range(20):
            y=m.ratings(model,carried,np.random.default_rng([44,i,j]))
            fits=m.old.fit_panel(label,people,attempts,y,standard,signs)
            for key,f in fits.items():
                draws.setdefault(key,[]).append(f['heldout']['pooled_minus_group_slopes'].get('d'))
            progress(d,label,j+1)
        for name,bank in draws.items():
            prior=history[name]
            c=prior['estimate']
            count=prior['counts']
            if count['plays']!=len(plays) or count['people']!=len(np.unique(people)):
                raise ValueError('Historical game panel changed')
            cells.append(measure(name,c['d'],[c['d_lo'],c['d_hi']],bank,count['people'],count['ratings'],verdict))
    if len(cells)!=len(history):
        raise ValueError('Missing a historical fit')
    return (cells,'Rutledge et al., Great Brain Experiment. Repeat, first-play and frequent-player panels.',
            'Kept the recorded reward histories, clocks and train/test split. Simulated a common response '
            'to surprise with no personal slope. Refit every held-out comparison on each population.',
            'Only the surprise model matches the generator directly. Extra predictor fits are sensitivity checks.')


def run(u,parent,d,verdict):
    module=source(u)
    fn=(phone if 'ACC1' in u or 'ADP1' in u else overnight if 'INV4' in u else
        repeat if 'SET2' in u else module.sample)
    cells,source_name,method,limit=fn(u,module,parent,d,verdict)
    finish(d,u,cells,source_name,method+' Each margin uses the 95th percentile of 20 absolute estimates.',
           limit,copies=20)
