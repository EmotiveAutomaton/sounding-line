"""TXT1 compares five traits from topic shares, nineteen tags and both together.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS sections 3–5 on held-out
comparisons, matched controls and calibrated thresholds. Under the null a
redundant block gives no consistent gain over the single-block fit. Under
the alternative both independent planted signals improve held-out skill.
Failure direction: a favourable sample association or label mismatch can
inflate an apparent improvement. Compare the lower bound to zero and the
upper permutation bound, and void a cell if over ten percent of shuffles pass.
Verdict bands per arm, exhaustive: apply the supplied operator's met, missed,
undecided and void rules, with each missed threshold from TXT1-cal.
Writers are held out whole. A redundant tag block can appear
useful by chance. Each trait receives both registered comparisons, its label
permutation band and its 200 shuffled-block controls. The same writer draw is
used for every trait in the summary. Any incomplete trait roster voids the
common-roster release. The product of this job is an aggregate table.
"""
import numpy as np
import op_topics_extra as op
from independent_release import Entry
from runners.drive.sealed import week10_trn1 as common
from runners.drive.sealed.r48_forms import choose
from runners.drive.cards.week6_sealed_support_v1 import SealedFailure


def all_tags(vectors, panels, frozen):
    directions = frozen.directions("trained", 0)
    tags = list(panels.TAGS)
    names = list(frozen.names)
    if len(tags) != 19 or len(set(tags)) != 19 or any(names.count(tag) != 1 for tag in tags):
        raise SealedFailure(22, "Unexpected trained tag panel")
    columns = [names.index(tag) for tag in tags]
    means = np.empty((len(vectors), 3, 19))
    for i, block in enumerate(vectors):
        full = panels.project(block[:, :384], block[:, 384:], directions)
        if full.shape != (100, len(names)):
            raise SealedFailure(22, "Projection differs from the named reader panel")
        selected = full[:, columns]
        if not np.isfinite(selected).all():
            raise SealedFailure(12, "Incomplete trained tag profile")
        means[i] = [selected.mean(0), selected[::2].mean(0), selected[1::2].mean(0)]
    return means


def check_tag_binding():
    from types import SimpleNamespace
    tags = [f"test{i}" for i in range(19)]
    names = ["extra", *reversed(tags), "another"]
    source = np.arange(100 * len(names)).reshape(100, len(names))
    panels = SimpleNamespace(TAGS=tags, project=lambda a, b, d: source)
    frozen = SimpleNamespace(names=names, directions=lambda kind, idx: None)
    sample = np.zeros((1, 100, 768))
    expected = source[:, 19:0:-1]
    np.testing.assert_array_equal(all_tags(sample, panels, frozen)[0],
                                  [expected.mean(0), expected[::2].mean(0), expected[1::2].mean(0)])
    for invalid in (names[:-2], names + [tags[0]]):
        frozen.names = invalid
        try:
            all_tags(sample, panels, frozen)
        except SealedFailure as exc:
            if exc.code == 22:
                continue
            raise
        raise ValueError("Invalid constructed tag binding accepted")


def invented():
    rng = np.random.default_rng(4102)
    v, people, _, scores, tags = op._toy(rng, 200, 100, 32, 32, .67, .67, q=19)
    traits = scores[::100,None] + rng.normal(0,.05,(200,5))
    jitter = rng.normal(0,.04,tags.shape)
    return v, people, traits, np.stack([tags,tags+jitter,tags-jitter],axis=1)


def pooled(prefit, traits, tags, result):
    # Reproduce the operator's two held-out predictions. Verify the per-trait
    # estimates and intervals against the operator before forming a joint draw.
    n = len(traits)
    writer_draws = np.random.default_rng([41,2]).integers(0,n,(2000,n))
    counts = np.bincount((writer_draws+n*np.arange(2000)[:,None]).ravel(),
                         minlength=2000*n).reshape(2000,n).astype(float)
    topics, both = np.empty_like(traits), np.empty_like(traits)
    for fold in prefit["folds"]:
        train, test = fold["wtr"], fold["wte"]
        mixes = fold["Mall"]
        t, v = [mixes[train]], [mixes[test]]
        topics[test] = op._fit_predict(t,[v],traits[train],1.)[0]
        both[test] = op._fit_predict(t+[tags[train]],[v+[tags[test]]],traits[train],1.)[0]
    draws, estimates = [], []
    for j, trait in enumerate(common.NAMES):
        score = traits[:,j]
        gain = op._spear(both[:,j],score)-op._spear(topics[:,j],score)
        boot = op._boot_spear(both[:,j],score,counts)-op._boot_spear(topics[:,j],score,counts)
        check = result["combined"][trait]["both_minus_topics"]
        if not np.allclose([gain,*op._pi(boot)],[check[k] for k in ("est","lo","hi")],atol=1e-10,rtol=0):
            raise SealedFailure(14, "Summary did not reproduce the registered contrasts")
        estimates.append(gain)
        draws.append(boot)
    lo,hi = op._pi(np.mean(draws,axis=0))
    return dict(cell=0,n=n,estimate=float(np.mean(estimates)),lower=lo,upper=hi)


def fit(v, people, traits, tags):
    n = len(traits)
    if (traits.shape!=(n,5) or tags.shape!=(n,3,19) or
        not np.isfinite(traits).all() or not np.isfinite(tags).all() or
        not np.array_equal(people,np.repeat(np.arange(n),100))):
        raise SealedFailure(12,"Common writer profile unavailable")
    types = np.zeros(len(v),dtype=int)
    prefit = op.prepare(v,people,types,k=32,n_folds=5,seed=41)
    result = op.run(v,people,types,traits[people],tags[:,0],k=32,score_names=common.NAMES,
                    extra_odd=tags[:,1],extra_even=tags[:,2],prefit=prefit,seed=41,B=2000,n_perm=200,n_shuffle=200)
    if result["void"]:
        raise SealedFailure(12,"Registered topic fit unavailable")
    rows = []
    for trait in common.NAMES:
        for kind in ("topics_add","extra_adds"):
            cell = op.release_rows(result,kind,[trait])[0]
            cell = {k:cell[k] for k in ("n","estimate","lower","upper","rotation_lower","rotation_upper")}
            control = result["combined"][trait]["shuffles"][kind]
            cell.update(cell=len(rows)+1,shuffles=control["n"],shuffle_met=control["met"])
            if cell["n"]!=n or cell["shuffles"]!=200 or any(x is None or not np.isfinite(x) for x in cell.values()):
                raise SealedFailure(12,"Incomplete contribution or control")
            rows.append(cell)
    return rows,pooled(prefit,traits,tags[:,0],result)


def forms(result, roster, universe, known):
    rows, summary = result
    if any(cell["n"]!=len(roster) for cell in [*rows,summary]):
        raise SealedFailure(12,"Distinct writer count differs")
    entries = [Entry(cell,roster) for cell in rows]
    return choose(dict(fine=[(1,"comparisons",entries)],coarse=[(1,"comparisons",entries[:2])],
                       summary=[(1,"comparisons",[Entry(summary,roster)])]),universe,known)


def run(root,out,config):
    check_tag_binding()
    common.run(root,out,config,fit,forms,project=all_tags,example=invented)
