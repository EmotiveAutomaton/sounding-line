"""
DESIGN CHECK (2026-12-16) · Round 44 historical controls.
Lessons read: sections 2–5, L73 and L132. Compare each frozen interval
with the absolute 95th percentile under broken alignment. A stable effect
can clear either boundary. Full inclusion is gone, overlap is inconclusive.
Changing the eligible roster or splitting a response vector can narrow the
reference and favour retention. Check exact support and replay before use.
"""

"""OWN1, held back, not later. Use only the original assignment sizes.
In the bundle's NONE world, each count is a sum of independent Bernoulli
draws with the same rate. Drawing that binomial directly preserves the law
and avoids materializing 23 million synthetic records per replicate.
"""
from contextlib import closing
import gzip
from itertools import groupby
import json
from pathlib import Path
import sqlite3

import numpy as np
from runners.stage14.common import read, filehash, atomic, now
from . import week10_own1 as own, week11_topup_own1_positions as frozen
from .week11_r44_common import design_for
from .week11_r44_bank_nulls import measure

OLD=own.gear.ROOT/own.PARENT
WORLD=own.bundle.BASE/'pf_own_choice.py'
OP=own.bundle.BASE/'ops/op_own_choice.py'
RATES=np.array([.85,.75,.60,.55])


def gains(op,k,n,hk,hn,counts):
    losses,_,_=op._core(k,n,hk,hn,counts['a_grid'],counts['n_strangers'],counts['min_trace'],np.random.default_rng(41))
    values=op._person_loss(losses,hn)
    return np.array([(values[other]-values['own_plus']).mean() for other in ('crowd','stranger_plus')])


def design(u,parent,verdict):
    spec=read(OLD/'LOCAL_REVIEW.json')
    receipt=read(OLD/'COMPLETE.json')
    if filehash(OLD/'LOCAL_REVIEW.json')!=receipt['review_sha256'] or not receipt['verified']:
        raise ValueError('Unverified original assignment')
    pins={p:spec['pins'][str(p)] for p in [OP,own.DATA/'source.sqlite',own.DATA/'PRIVATE_COUNTS.jsonl.gz']}
    pins[frozen.ORIGINAL]=spec['pins'][str(Path(own.__file__))]
    pins[Path(own.__file__)]=filehash(own.__file__)
    pins[Path(frozen.__file__)]=filehash(frozen.__file__)
    split=frozen.original_split()
    if split([(0,str(i)) for i in range(12)])!=own.held_keys([(0,str(i)) for i in range(12)]):
        raise ValueError('Splitter mismatch')
    if list(own.DIMS)!=read(OLD/'execute_SUMMARY.json')['dimensions']:
        raise ValueError('Choice dimension order changed')
    pins[WORLD]='104d73e56504e31e6eadb541f44ada71d84fc11f01f88447b5ae9a0273424ecb'
    pins[OLD/'execute_SUMMARY.json']=receipt['results']['execute_SUMMARY.json']
    pins[OLD/'LOCAL_REVIEW.json']=receipt['review_sha256']
    pins[OLD/'COMPLETE.json']=filehash(OLD/'COMPLETE.json')
    pins[Path(own.bundle.__file__)]=filehash(own.bundle.__file__)
    if filehash(WORLD)!=pins[WORLD] or 'CROWD = np.array([0.85, 0.75, 0.60, 0.55])' not in WORLD.read_text(encoding='utf8'):
        raise ValueError('Changed NONE-world probabilities')
    op=own.bundle.operator('own_choice')
    n=np.full((40,4),4.)
    k=(np.arange(40)[:,None]%2)*n
    cfg=dict(a_grid=[.5,1,2,4,8,16,32,64,128,256],n_strangers=20,min_trace=1)
    point=gains(op,k,n,k,n,cfg)
    # Reproduce full toy operator including its fixed stranger draws.
    person=np.repeat(np.arange(40),32)
    dim=np.tile(np.repeat(np.arange(4),4),80)
    block=np.tile(np.repeat([0,1],16),40)
    fitted=op.run(person,dim,person%2,block,seed=41,B=20,n_shuffle=2)
    assert np.all(point>0) and np.allclose(point,[fitted[k]['d'] for k in ('own_over_crowd','own_over_stranger')])
    # The first measured pass pinned the source, split, generator and bank
    # but omitted this adapter. Bind it as well on the streaming replay.
    pins[Path(__file__)]=filehash(__file__)
    from .week11_r44_common import ROOT
    first=ROOT/u
    cap=6400
    if (first/'COMPLETE.json').is_file():
        before=read(first/'COMPLETE.json')
        metered=read(first/'COST.json')
        if (not before['verified'] or before['review_sha256']!=filehash(first/'LOCAL_REVIEW.json')
                or metered['reservation_sha256']!=filehash(first/'RESERVATION.json')
                or before['results']['execute_SUMMARY.json']!=filehash(first/'execute_SUMMARY.json')):
            raise ValueError('Original visitor review or charge changed')
        for name in ['LOCAL_REVIEW','RESERVATION','COST','COMPLETE','execute_SUMMARY']:
            path=first/(name+'.json')
            pins[path]=filehash(path)
        cap=int(cap-metered['charged_cpu_seconds'])
    return design_for('Awad et al., Moral Machine. Held back, not later. Original support and simulated choices.',
                      [parent],pins,cap=cap,peak=2.5)


def counts(d,old):
    with gzip.open(own.DATA/'PRIVATE_COUNTS.jsonl.gz','rt',encoding='utf8') as source:
        members={v['user'] for v in map(json.loads,source) if v['eligible']}
    if len(members)!=old['n_people']:
        raise ValueError('Returning visitor count differs')
    sizes=np.zeros((len(members),2,4),dtype=np.int64)
    # Only choice design keys, never demographic fields or actual decisions.
    query="""SELECT usr,rid,dim,levels FROM pairs
             WHERE n=2 AND saved=1 AND interventions=1 AND bad=0 ORDER BY usr,rid"""
    index=0
    with closing(sqlite3.connect((own.DATA/'source.sqlite').as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
        db.execute('PRAGMA query_only=ON')
        db.execute('PRAGMA cache_size=-32768')
        db.execute('PRAGMA temp_store=FILE')
        for user,records in groupby(db.execute(query),key=lambda r:r[0]):
            if user not in members:
                continue
            rows=list(records)
            held=frozen.original_split()(rows)
            for _,key,dim,levels in rows:
                side=int(key in held)
                sizes[index,side,1]+=1
                if dim in own.DIMS and dim!='Intervention' and levels==1:
                    sizes[index,side,own.DIMS.index(dim)]+=1
            index+=1
            if index%10000==0:
                atomic(d/'COUNT_PROGRESS.json',dict(at=now(),visitors=index))
    if index!=len(members) or list(sizes.sum(axis=(0,2)))!=[old['n_trace'],old['n_heldout']]:
        raise ValueError('Assignment counts changed')
    return sizes[:,0],sizes[:,1]


def sample(u,module,parent,d,verdict):
    from .week11_r44_bank_nulls import progress
    original=read(OLD/'execute_SUMMARY.json')
    fit=original['fit']
    cfg=fit['counts']
    if original['label']!=own.LABEL or (cfg['n_people'],cfg['n_rows'],cfg['n_refused'])!=(301689,23373600,0):
        raise ValueError('Held-back definition changed')
    op=own.bundle.operator('own_choice')
    n,hn=counts(d,cfg)
    samples=[]
    for j in range(20):
        rng=np.random.default_rng([44,41,j])
        k=rng.binomial(n,RATES).astype(float)
        hk=rng.binomial(hn,RATES).astype(float)
        samples.append(gains(op,k,n.astype(float),hk,hn.astype(float),cfg))
        progress(d,'NONE',j+1)
    cells=[]
    for name,draws in zip(('own_over_crowd','own_over_stranger'),np.asarray(samples).T,strict=True):
        x=fit[name]
        cells.append(measure('held back, not later / '+name,x['d'],[x['lo'],x['hi']],draws,
                             cfg['n_people'],cfg['n_heldout'],verdict,'fingerprints'))
    return (cells,'Awad et al., Moral Machine. Returning browser fingerprints, held back, not later.',
            'Reconstructed the size of each original hashed split. Drew binomial counts under the four fixed '
            'crowd rates of the NONE simulation. Refit shrinkage and the two original loss differences in each world.',
            'The split is not in time. A fingerprint can represent more than one visitor. '
            'Associations between choices cannot establish prediction of later choices.')
