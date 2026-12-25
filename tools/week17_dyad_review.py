"""Verification only. No admission, raw audio, publication, or acknowledgement.
DESIGN CHECK (2026-12-25)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: count complete components, never treat
two sides as unrelated, and use both fixed rivals on the same scheduled rows.
Verdict bands per arm, exhaustive: reject broken records, withhold missing
support and flat intervals, retain only local eligible descriptions.
"""
import argparse
from collections import Counter
from pathlib import Path
import time
import numpy as np
from runners.stage14.common import REPO,now,read,filehash,freeze
from runners.drive.cards.week15 import digest,require
from tools import week17_dyad_successor as hand,week17_turn_review as old

slots=hand.slots
w=slots.w
PHASES=('controls','measurements','forecasts')
DOC=w.DESIGN/'REVIEW_DYAD.md'
TEST=REPO/'tests/test_week17_dyad_review.py'


def reduce_folds(folds,counts,methods,seed):
    keys=sorted(counts)
    require(len(folds)==4 and len(keys)>=11 and all(counts[k]>=2 and counts[k]%2==0
            for k in keys),'Incomplete dyad components')
    rows=[]
    holds=[]
    for i,out in enumerate(folds):
        if 'hold' in out:
            require(out==dict(hold='Degenerate common variance' if methods else 'No eligible method'),
                    'Invalid hold')
            holds.append(i)
            continue
        r=out['rooms']
        expected=[(k,counts[k]) for k in keys[i::4]]
        require(methods and sorted((x['group'],x['n']) for x in r)==expected
                and out['n']==sum(n for k,n in expected),'Changed fold')
        require(np.asarray([z['gain'] for z in r]).shape==(len(expected),1+len(methods))
                and all(np.isfinite(z['gain']).all() for z in r),'Partial scores')
        rows.extend(r)
    if holds:
        return dict(unavailable=holds,release=False)
    rows.sort(key=lambda z:z['group'])
    n=np.asarray([r['n'] for r in rows])
    v=np.asarray([r['gain'] for r in rows])
    paired=np.c_[v[:,1:],v[:,1:]-v[:,[0]]]
    weights=np.random.default_rng(seed).multinomial(len(n),np.full(len(n),1/len(n)),size=2000)
    means=weights@(n[:,None]*paired)/(weights@n)[:,None]
    require(np.isfinite(means).all(),'Undefined resample')
    for j in (0,731,1999):
        selected=np.repeat(np.arange(len(n)),weights[j])
        require(np.allclose(means[j],np.average(paired[selected],axis=0,weights=n[selected]),
                        rtol=1e-12,atol=1e-14),'Paired resampling')
    low,high=np.quantile(means,[.025,.975],axis=0)
    return dict(methods=methods,order=['drift','axes'],groups=len(n),sides=int(n.sum()),
                dominant=bool(2*n.max()>=n.sum()),seed=seed,draws=len(weights),
                mean=np.average(paired,axis=0,weights=n).tolist(),
                equal=paired.mean(0).tolist(),low=low.tolist(),high=high.tolist(),
                withheld=(high<=low).tolist(),release=False)


def verify(op):
    d=w.RAW/op.UNITS[0]
    folder=w.STATE/'blocks'/read(d/'RESERVATION.json')['block']
    hand.complete(folder,op)
    evidence=old.verify_block(op)
    for u in op.UNITS:
        d=w.RAW/u
        usage=read(d/'EXECUTE_JOB_USAGE.json')
        shim=read(d/'CHILD.json')['native']
        process=read(d/'PROFILE.json')['native']
        # The Windows venv launcher and the worker in its native job
        # have different executable paths and creation timestamps.
        require(usage['cpu_seconds']==evidence[u]['cost']==usage['measured_cpu_seconds']
                and usage['includes_all_descendants_and_exited_processes'] and usage['exit_code']==0
                and read(d/'START.json')['reservation_sha256']==filehash(d/'RESERVATION.json')
                and shim['created_ticks']<=process['created_ticks']
                and Path(shim['executable']).resolve()==(REPO/'.venv/Scripts/python.exe').resolve()
                and Path(process['executable']).name.lower()=='python.exe'
                and not old.is_same_live_process(process),'Start, charge or worker changed')
    return evidence


def inspect(phase):
    level=PHASES.index(phase)
    c,m,f=[slots.register('dyad_'+n) for n in ('control','clock','forecast')]
    evidence=verify(c)
    c.ready()
    prior=read(c.gate.authenticated('DERIVE-2-cal')[0]/'RESULT.json')['decision']['methods']
    rows={u:read(w.RAW/u/'RESULT.json')['rows'][0] for u in c.UNITS}
    keep=m.eligible(prior,rows)
    paired={}
    for u,(h,world,_) in c.GRID.items():
        by_label=paired.setdefault(world.split('-')[1],{})
        for k in range(0,200,5):
            chunk=read(w.RAW/u/f'cell-pair-{k:03d}.json')['data']
            floors=[v['floor'] for v in chunk]
            require(by_label.setdefault(k,floors)==floors,'History pairing')
    gradient={}
    for h in (1,5):
        for rank in (4,8,10,14):
            z={wld.split('-')[-1]:rows[u] for u,(k,wld,_) in c.GRID.items()
               if k==h and wld.split('-')[1]=='k'+str(rank)}
            gradient[f'{h}-k{rank}']={r:(np.asarray(z['high'][r])-z['low'][r]).tolist()
                for r in ('calls','mean','equal')}
    missing=None
    forecasts={}
    if level>=1:
        require(any(keep.values()),'Admission without qualified methods')
        evidence.update(verify(m))
        seen=[]
        missing=0
        for u in m.UNITS:
            cell=read(w.RAW/u/'cell-paired.json')
            require(cell['methods']==keep,'Eligibility drift')
            seen.extend(cell['calls'])
            missing+=len(cell['missing'])
        require(sorted(seen)==list(range(1065)),'Incomplete coverage')
    if level==2:
        require(missing==0,'Changed support')
        evidence.update(verify(f))
        groups=Counter(c.layout()[:,0].tolist())
        for h in (1,5):
            folds=[None]*4
            for u,(k,i) in f.GRID.items():
                if k==h:
                    cell=read(w.RAW/u/'cell-forecast.json')
                    require(cell['methods']==keep[str(h)] and folds[i] is None,'Forecast methods')
                    folds[i]=cell['data']
            forecasts[str(h)]=reduce_folds(folds,groups,keep[str(h)],18019300+h)
    return dict(phase=phase,local_only=True,release=False,eligible=keep,unavailable=missing,
                dose_differences=gradient,evidence=evidence,forecasts=forecasts,
                cpu_seconds=sum(e['cost'] for e in evidence.values()),
                pins=[filehash(p) for p in (Path(__file__),Path(old.__file__),TEST,DOC)])


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('phase',choices=PHASES)
    args=cli.parse_args()
    slots.q.apply_profile()
    try:
        verified=inspect(args.phase)
        proof=w.STATE/'inspections'/('paired-'+digest(verified)+'.json')
        if not proof.exists():
            freeze(proof,verified)
        require(verified==read(proof),'Verification changed')
        print(args.phase,len(verified['evidence']),'verified',filehash(proof))
    finally:
        freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
               dict(at=now(),kind='Paired acoustic review',cpu_seconds=time.process_time()))
