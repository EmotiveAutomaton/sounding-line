"""Predict the five traits from comment topics on the TRT2 whole-writer roster.

DESIGN CHECK (2026-12-03). Lessons read: LESSONS §§3–5.
Under the null of unrelated topic mix and traits the predicted/observed
rank correlation lies in its shuffled-writer reference apart from sampling
variation. Under the alternative the registered positive correlation clears
the upper end. The bands are exhaustive. A value below the lower end points the other way. A value
inside the band is undecided. Invalid rosters, training counts, or intervals
withhold the cell. Equal-size halves must average to the full prediction.
Only the original three release forms can reach the writer. Coefficients and
the full, odd and even predictions are private in-memory intermediates.
"""
import csv
import importlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
import op_topics as op
from runners.drive.cards.week6_sealed_support_v1 import SealedFailure, write_tables
from runners.drive.sealed import week7_tmp1_shell as shell, week8_dp_source as dp
from runners.drive.sealed import week8_tmp2_source as dj, week8_tmp4 as census, week9_trt1 as trt

SEED = 40
TOPICS = 32
NAMES = [name for name,_ in trt.CELLS]


def split_predictions(vectors, person, traits, folds):
    # Rebuild exactly the registered training folds with their original seeds.
    # Both halves then use the same held-out person's training-fold model.
    count = len(traits)
    parity = np.arange(len(person)).reshape(count,-1) % 2
    parity = parity.ravel()
    result = np.empty((2,count,len(NAMES)))
    for f in range(5):
        train, test = np.flatnonzero(folds!=f), np.flatnonzero(folds==f)
        tr = folds[person]!=f
        te = ~tr
        loc = np.full(count,-1)
        loc[train] = np.arange(len(train))
        model,_,training = op._fit_fold(vectors[tr],np.zeros(tr.sum(),int),loc[person[tr]],
                          len(train),TOPICS,np.random.default_rng([SEED,1,f]),50,True)
        labels = op._assign(vectors[te],np.zeros(te.sum(),int),model)
        loc[test] = np.arange(len(test))
        for side in (0,1):
            keep = parity[te]==side
            mix = op._mix(labels[keep],loc[person[te][keep]],len(test),TOPICS)
            centered, held, inverse = op._ridge_parts(training,mix,1.)
            for j in range(len(NAMES)):
                result[side,test,j] = op._ridge_predict(centered,held,inverse,traits[train,j])
    return result


def released_rows(vectors, traits):
    count, rounds, dim = vectors.shape
    if rounds!=100 or count!=len(traits) or not np.isfinite(traits).all() or not np.isfinite(vectors).all():
        raise SealedFailure(12,'Registered complete roster unavailable')
    person=np.repeat(np.arange(count),rounds)
    v=vectors.reshape(-1,dim)
    result=op.run(v,person,np.zeros(len(v),int),traits[person],k=TOPICS,n_folds=5,
                  n_perm=200,B=2000,seed=SEED,score_names=NAMES)
    if result['void']:
        raise SealedFailure(12,'Registered topic model unavailable')
    private=result.pop('writers')
    whole=np.asarray(private['pred']).T
    halves=split_predictions(v,person,traits,np.asarray(private['fold']))
    if not np.allclose(whole,halves.mean(axis=0),rtol=1e-6,atol=1e-8):
        raise SealedFailure(12,'Held-out half prediction check failed')
    rows=[]
    for j,name in enumerate(NAMES):
        x=result['stage1'][name]
        half=float(op._spear(*halves[:,:,j]))
        vals=[x[k] for k in ('skill','lo','hi','band_lo','band_hi')]
        if x['n']!=count or not all(a is not None and np.isfinite(a) for a in [*vals,half]):
            raise SealedFailure(12,'Registered whole-roster cell unavailable')
        rows.append(dict(cell=j+1,n=count,estimate=vals[0],lower=vals[1],upper=vals[2],
                         rotation_lower=vals[3],rotation_upper=vals[4],split_half=half,
                         ceiling=float(np.sqrt(2*half/(1+half))) if half>0 else 0.))
    return rows


def made():
    rng=np.random.default_rng(4001)
    counts=48
    rounds=100
    centers=np.eye(TOPICS)*8.
    mixtures=rng.dirichlet(np.full(TOPICS,.3),size=counts)
    labels=np.asarray([rng.choice(TOPICS,rounds,p=p) for p in mixtures])
    vectors=centers[labels]+rng.normal(0,.12,(counts,rounds,TOPICS))
    traits=mixtures@rng.normal(size=(TOPICS,5))
    return vectors,traits


def run(root,out,config):
    if config['target']:
        shell.check_image()
    layout={'payload'} if config['fixture'] else {'payload','projection'}
    if root.is_symlink() or {p.name for p in root.iterdir()}!=layout:
        raise SealedFailure(13,'Registered source layout differs')
    payload=root/'payload'
    shell.verify_bundle(payload,config['payload'])
    if config['fixture']:
        vectors,traits=made()
        roster=frozenset(range(len(traits)))
        write_tables(out,trt.release(released_rows(vectors,traits),roster,roster,[roster]))
        return
    sys.path.insert(0,str(payload))
    try:
        panels,hist=(importlib.import_module(name) for name in ('panels','history'))
        if any(Path(m.__file__).resolve().parent!=payload.resolve() for m in (panels,hist)):
            raise SealedFailure(13,'Reader pin differs')
        with TemporaryDirectory() as temp:
            work=Path(temp)
            data=root/'projection'
            dj.verify(data,config['files'])
            clean=work/'clean'
            universe,groups=dp.repair(data,config['files'],work,clean)
            roster=frozenset(groups['kept'])
            history=census.forms(universe,groups)
            if len(roster)!=868 or history!=config['historical_counts']:
                raise SealedFailure(12,'Registered common roster unavailable')
            known=[frozenset(groups['profiles']),roster]
            known.extend(frozenset(groups[dp.MEASURES[r['measure']-1]]) for r in history.get('counts',[]))
            excluded=set(json.loads((clean/'excluded_communities.json').read_bytes()))
            with (clean/'traits.csv').open(newline='',encoding='utf8') as stream:
                profiles={r['author']:[float(r[t]) for t in NAMES] for r in csv.DictReader(stream)}
            if set(profiles)!=roster:
                raise SealedFailure(12,'Registered trait roster unavailable')
            authors=sorted(roster)
            texts=trt.first_rounds(hist.eligible_rows(clean,roster,excluded,set()),roster,100)
            cache=hist.VectorCache(panels.Frozen())
            vectors=np.empty((len(authors),100,768))
            for i,author in enumerate(authors):
                block=texts.pop(author)
                if len(block)!=100:
                    raise SealedFailure(12,'Registered comment count unavailable')
                batch=cache.get(block)
                for j,text in enumerate(block):
                    first,second=batch[text]
                    vectors[i,j,:384],vectors[i,j,384:]=first,second
            traits=np.asarray([profiles[a] for a in authors])
            write_tables(out,trt.release(released_rows(vectors,traits),roster,universe,known))
    finally:
        sys.path.remove(str(payload))

