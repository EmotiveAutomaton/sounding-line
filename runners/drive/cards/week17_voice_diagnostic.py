"""DERIVE-1 diagnostic replay only. No new estimate or hypothesis.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: exact block omission can collapse the null
interval. Reusing an index could also erase a real alternative. Check finite
shared scales, fitted values, independent solvers and unequal-size group draws.
Verdict bands per arm, exhaustive: a mismatch stops review. Reproduction
retains the hold and cannot grant any scientific decision.
"""
from pathlib import Path
import numpy as np
from runners.stage14.common import freeze, read
from . import week17 as w, week17_derive_1 as main, week17_check_derive_1 as check
from . import week17_gate as gate, week17_check_holm as holm
from .week15 import require, digest

UNIT = 'W17-VOICE-fit-audit'
PARENTS = ['DERIVE-1','CHECK17-DERIVE-1']
SEED = 2026122301


def inputs(u):
    require(u == UNIT, 'Unknown diagnostic')
    return (main.inputs(u) + check.inputs(u)
            + [Path(m.__file__) for m in (main, check, holm)]
            + [w.DESIGN/'STAGE3.md', w.DESIGN/'VOICE_FIT_AUDIT.md',
               Path(__file__).resolve().parents[3]/'tools/week17_voice_diagnostic.py'])


def original():
    require(gate.barrier()['DERIVE-1']['passed'], 'Calibration')
    a,b = [read(gate.authenticated(k)[0]/'RESULT.json')['primary'] for k in PARENTS]
    try:
        holm.pair(PARENTS[0],a,b)
    except ValueError as error:
        require(str(error)=='Collapsed or incomplete bootstrap', 'Other failure')
    else:
        raise ValueError('No interval hold')
    for record in (a,b):
        require(len(record['draws']) == 2000 and set(record['draws']) ==
                {record['estimate']} == {record['lower']} == {record['upper']}
                and np.isfinite(record['estimate'])
                and record['tail']==sum(x<=0 for x in record['draws']), 'Incomplete interval')
    require(a['draws']==b['draws'] and a['sides']==b['sides'], 'Different originals')
    return a,b


def compare(values, saved):
    require(len(values) == len(saved) == 2000 and np.isfinite(values).all()
            and np.isfinite(saved).all() and np.max(np.abs(np.asarray(values)-saved)) <= 1.e-6,
            'Changed draw')


def trace(rows, prior=None):
    ids,speakers,keys,fold,text,voice,y,_=zip(*rows)
    # The primary fits 16 text axes only when the dense block has
    # more than 16 columns. The independent solver always projects.
    require(len(text[0])>21 and len({len(x) for x in text})==1,'Unaligned text basis')
    def indices(items):
        lookup={k:i for i,k in enumerate(sorted(set(items)))}
        return np.array([lookup[k] for k in items])
    sp,cl=indices(speakers),indices(keys)
    f=np.array(fold)
    require(len(rows)>=250 and len(set(ids))==len(rows) and len(set(f))==5
            and len(set(keys))>=11 and min(np.bincount(sp))>=2,'Support')
    if prior is not None:
        for old in prior:
            require(old['membership']==digest(list(ids)) and old['fold_hash']==digest(f.tolist())
                    and old['people']==len(set(speakers)) and old['groups']==len(set(keys))
                    and old['sides']==len(rows), 'Changed membership')
    gain,base,full,scales,picks=main.m.speech(np.stack(text),np.stack(voice),np.stack(y),sp,cl,f)
    require(np.isfinite(scales).all() and np.min(scales)>1.e-14 and len(picks)==5,
            'Invalid training scales')
    draws=main.bank.resample(np.random.default_rng(SEED),gain,cl)
    other=check.score(rows)
    compare(draws,other['draws'])
    require(np.sum(draws<=0)==other['tail'] and abs(gain.mean()-other['estimate'])<=1.e-6,
            'Independent diagnostic mismatch')
    if prior is not None:
        for old in prior:
            compare(draws,old['draws'])
            require(abs(gain.mean()-old['estimate'])<=1.e-6 and
                    np.max(np.abs(np.quantile(draws,[.025,.975])-[old['lower'],old['upper']]))<=1.e-6
                    and int(np.sum(draws<=0))==old['tail'] and np.ptp(draws)==0
                    and np.ptp(other['draws'])==0, 'Interval did not reproduce')
    log=[]
    for j,(a,b,c) in zip(sorted(set(f)),picks):
        mask=f==j
        shared=scales[mask]
        require(np.all(shared==shared[0]), 'Multiple scales in fold')
        same=bool(np.array_equal(base[mask],full[mask]))
        if c==0 and a==b:
            require(same and np.all(gain[mask]==0),'Omitted block changed fit')
        log.append(dict(fold=int(j),test_sides=int(mask.sum()),base=int(a),dual_base=int(b),
                        added=int(c),identical=same,training_variance=shared[0].tolist()))
    return log


def fixture(u):
    require(u==UNIT, 'Wrong unit')
    rnd=np.random.default_rng(312)
    n=330
    text=rnd.normal(size=(n,29))
    voice=rnd.normal(size=(n,8))
    target=voice[:,:3]+rnd.normal(size=(n,3))*.2
    def make(v):
        return [(str(i),str(i//3),str(i//6),i//6%5,text[i],v[i],target[i],0.) for i in range(n)]
    narrow=[(*r[:4],r[4][:21],*r[5:]) for r in make(voice)]
    try:
        trace(narrow)
    except ValueError as error:
        require(str(error)=='Unaligned text basis','Unexpected narrow fixture failure')
    else:
        raise ValueError('Unqualified text projection')
    zero=trace(make(np.zeros_like(voice)))
    require(all(x['identical'] and x['added']==0 for x in zero),'Zero fixture')
    signal=trace(make(voice))
    require(any(not x['identical'] and x['added']!=0 for x in signal),'Signal fixture')
    group=np.array([0,0,0,1,2,2])
    values=np.array([1.,3.,2.,-7.,5.,11.])
    draws=main.bank.resample(np.random.default_rng(SEED),values,group)
    sample=np.random.default_rng(SEED).integers(3,size=(2000,3))
    direct=[np.concatenate([values[group==j] for j in pick]).mean() for pick in sample]
    compare(draws,direct)
    direct[1200]+=1.
    try:
        compare(draws,direct)
    except ValueError:
        pass
    else:
        raise ValueError('Accepted corrupt draw')
    return dict(omission=True,signal=True,unequal_draws=len(draws),corruption_refused=True)


def assemble(u,d,token,replay=False):
    require(u==UNIT,'Wrong diagnostic')
    p=d/'cell-fit.json'
    if not replay:
        old=original()
        log=trace(check.joined(),old)
        freeze(p,dict(token=token,parents=digest(old),trace=log,sha=digest(log)))
    data=read(p)
    require(data['token']==token and data['parents']==digest(original())
            and data['sha']==digest(data['trace']) and len(data['trace'])==5,'Bad replay')
    return dict(unit=u,sample=5,rows=[dict(checked=True,release=False)],
                limit='Internal fit review only. Keep the six-place correction and interval hold.')
