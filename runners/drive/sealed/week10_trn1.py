"""TRN1. Five cross-fitted topic contrasts on the previously released TOP1 roster.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS sections 3-5, held-out controls.
Under an unpaired trait null, the paired-minus-other contrast is inside the
trait-permutation band apart from sampling variation. Under the alternative, with specific planted
trait-to-need associations it tends above the upper bound. A met rate above
one tenth on whole-writer shuffles voids the comparison before reading it.
Verdict bands are exhaustive. A positive interval above the registered band is met under the supplied
operator; an interval below the calibrated margin is missed only under its
margin rule, and all remaining intervals are undecided. Until a margin is
filed no miss is called. A roster, article pin or disclosure failure withholds
the affected release. Invented diagonals, a weak null and a small-cell refusal
are checked before research. No change in the predictor follows these checks.
"""
import csv
import importlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np
import op_trait_need as op
from independent_release import Entry
from runners.drive.sealed import r48_forms
from runners.drive.cards.week6_sealed_support_v1 import SealedFailure, write_tables
from runners.drive.sealed import week7_tmp1_shell as shell, week8_dp_source as dp
from runners.drive.sealed import week8_tmp2_source as dj, week8_tmp4 as census, week9_trt1 as trt

NAMES = ("Openness","Neuroticism","Extraversion","Agreeableness","Conscientiousness")


def comment_marks(vectors, panels, frozen):
    directions = frozen.directions("trained",0)
    names = list(frozen.names)
    means = vectors.mean(axis=1)
    reference = panels.project(means[:,:384], means[:,384:], directions)
    tags = dict(trt.CELLS)
    marks = np.empty((*vectors.shape[:2],5))
    for index, block in enumerate(vectors):
        projected = panels.project(block[:,:384], block[:,384:], directions)
        for column, trait in enumerate(NAMES):
            key = tags[trait]
            if key in names:
                marks[index,:,column] = projected[:,names.index(key)]
            else:
                cols = [names.index(k) for k in panels.GROUPS[key]]
                scale = reference[:,cols].std(axis=0)
                if np.any(scale <= 0):
                    raise SealedFailure(12,"Composite undefined")
                marks[index,:,column] = ((projected[:,cols] - reference[:,cols].mean(axis=0))/scale).mean(axis=1)
    return marks.reshape(-1,5)


def analyze(vectors, people, traits, marks, both_routes=False):
    if (traits.shape != (len(np.unique(people)),5) or
        not np.all(np.bincount(people)==100) or not np.isfinite(traits).all() or
        not np.isfinite(marks).all() or not np.isfinite(vectors).all()):
        raise SealedFailure(12,"Registered complete roster unavailable")
    result = op.run(vectors,people,traits,marks,pairing=(0,1,2,3,4),k=32,direct=True,
                    B=2000,n_perm=200,n_shuffle=200,seed=41)
    if result["void"]:
        raise SealedFailure(12,"Registered model unavailable")
    return result if both_routes else result["topic"]


def release(route, roster, universe, known):
    shuffles = route["shuffles"]
    summary = dict(cell=0,n=len(roster),estimate=route["contrast_all"],
                   lower=route["contrast_all_lo"],upper=route["contrast_all_hi"],
                   rotation_lower=route["contrast_all_band_lo"],rotation_upper=route["contrast_all_band_hi"],
                   shuffles=shuffles["diagonal"]["n"],shuffle_met=shuffles["diagonal"]["met"])
    fine, pairs = [], []
    for index,row in enumerate(route["release5"]):
        if row["n"] != len(roster) or row["cell"] != index+1:
            raise SealedFailure(12,"Contributor roster differs")
        sh = shuffles[f"pair_{index}"]
        pair = dict(row, shuffles=sh["n"], shuffle_met=sh["met"])
        both = dict(pair, **{"diagonal_"+k:v for k,v in summary.items() if k not in ("cell","n")})
        if any(x is None or not np.isfinite(x) for x in both.values()):
            raise SealedFailure(12,"Incomplete comparison")
        pairs.append(Entry(pair,roster))
        fine.append(Entry(both,roster))
    if len(fine)!=5:
        raise SealedFailure(12,"Incomplete comparisons")
    return r48_forms.choose({"fine":[(1,"comparisons",fine)],
        "coarse":[(1,"comparisons",pairs[:2])],
        "summary":[(1,"comparisons",[Entry(summary,roster)])]},universe,known)


def run(root,out,config,fit=analyze,forms=release):
    if config['target']:
        shell.check_image()
    layout={'payload'} if config['fixture'] else {'payload','projection'}
    if root.is_symlink() or {p.name for p in root.iterdir()}!=layout:
        raise SealedFailure(13,'Registered source layout differs')
    payload=root/'payload'
    shell.verify_bundle(payload,config['payload'])
    if config['fixture']:
        vectors,people,traits,marks=op._toy(np.random.default_rng(4101), 96, 100, 32, 16, 5, 0.95, rel=0.95)
        roster=frozenset(range(len(traits)))
        result = fit(vectors,people,traits,marks)
        write_tables(out, forms(result,roster,roster,[roster]))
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
            frozen=panels.Frozen()
            cache=hist.VectorCache(frozen)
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
            marks = comment_marks(vectors,panels,frozen)
            result = fit(vectors.reshape(-1,768), np.repeat(np.arange(len(authors)),100), traits,marks)
            write_tables(out, forms(result,roster,universe,known))
    finally:
        sys.path.remove(str(payload))

