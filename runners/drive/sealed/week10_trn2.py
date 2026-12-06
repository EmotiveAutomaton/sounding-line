"""TRN2. Release the approved paired trait/need tables and assignment rank.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS sections 3-5. Under the
null a permuted writer can produce a chance pairing. Under the alternative
the essay pairing ranks nearer first. Failure direction: a higher rank number
weakens the pairing. Verdict bands are exhaustive for release: take the
first independent fine, coarse or summary form, or return the registered
withholding code. A score interval cannot stand in for a rank interval.
"""
from itertools import permutations

import numpy as np
import op_trait_need as op
from independent_release import Entry
from runners.drive.sealed import r48_forms, week10_trn1 as prior
from week6_sealed_support_v1 import SealedFailure


def paired_tables(vectors, people, traits, marks):
    result = prior.analyze(vectors, people, traits, marks, both_routes=True)
    topic = result["topic"]
    total = len(traits)
    draws = 2000
    # Recreate the original operator's whole-writer counts, permutations,
    # tie tolerance and pairing order so rank and interval refer to one fit.
    indices = np.random.default_rng([41, 2]).integers(0, total, size=(draws, total))
    counts = np.bincount((indices + total*np.arange(draws)[:, None]).ravel(),
                         minlength=draws*total).reshape(draws, total).astype(float)
    measures = op._Cells(np.asarray(topic["shares"]), counts)
    if not measures.sh_ok.all():
        raise SealedFailure(12, "No complete common roster")
    boot = measures.boot(traits)
    rng = np.random.default_rng([41, 3])
    shuffled = measures.perm(traits, np.stack([rng.permutation(total) for _ in range(200)]))
    assignments = np.array(list(permutations(range(5))))
    def ranks(cells):
        scores = op._assign_scores(cells, assignments, np.ones(5))
        if not np.isfinite(scores).all():
            raise SealedFailure(12, "Incomplete rank support")
        return 1+(scores > scores[..., :1]+1e-12).sum(axis=-1)
    observed = int(ranks(np.asarray(topic["table"])))
    if observed != topic["assignment"]["essay_rank"] or len(assignments)!=120:
        raise SealedFailure(14, "Rank disagrees with registered operator")
    def limits(x):
        return tuple(float(v) for v in np.percentile(x, [2.5, 97.5], axis=0))
    rank = (observed, *limits(ranks(boot)), *limits(ranks(shuffled)))
    def means(cells):
        return np.diagonal(cells, axis1=-2, axis2=-1).mean(axis=-1)
    pooled = (float(means(np.asarray(topic["table"]))), *limits(means(boot)), *limits(means(shuffled)))
    return result, rank, pooled


def forms(analysis, roster, universe, known):
    result, rank, pooled = analysis
    fields = ("estimate","lower","upper","rotation_lower","rotation_upper")
    def entry(cell, values):
        if len(values)!=5 or not np.isfinite(values).all():
            raise SealedFailure(12, "Incomplete common roster statistic")
        return Entry(dict(cell=cell,n=len(roster),**dict(zip(fields,values))), roster)
    fine=[]
    for route in ("topic","direct"):
        rows=result[route]["release25"]
        if len(rows)!=25:
            raise SealedFailure(14, "Incomplete route")
        for j,r in enumerate(rows):
            if r["cell"]!=j+1 or r["n"]!=len(roster):
                raise SealedFailure(12, "Contributor count differs")
            fine.append(entry(len(fine)+1, [r[k] for k in fields]))
    fine.append(entry(51,rank))
    return r48_forms.choose({"fine":[(1,"comparisons",fine)],
        "coarse":[(1,"comparisons",[fine[0],fine[6]])],
        "summary":[(1,"comparisons",[entry(0,pooled)])]},universe,known)


def run(root,out,config):
    prior.run(root,out,config,fit=paired_tables,forms=forms)
