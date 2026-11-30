"""Within-person shuffle checks on the late-play and six-need comparisons.

DESIGN CHECK (2026-11-30). Lessons read: LESSONS §§2–5, positive controls and
keeping dependent observations together. Gates, null/alternative/direction:
shuffling removes occasion alignment under the null, while intact slopes
under the alternative reproduce the parent. Reject mismatched original
estimates or intervals before any shuffle. Verdict bands per arm, exhaustive:
the registered positive contrast is met above zero, missed below zero,
undecided across zero and void without a complete interval.
"""
from collections import Counter
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

from . import week9_local as local, week9_nky3 as needs, week9_phone as phone

PARENTS = {"NUL9-ADP2-phone":"ADP2-phone", "NUL9-NKY3-six-needs":needs.UNIT}


def design(unit):
    parent = PARENTS[unit]
    info = phone.design("ADP2",parent) if parent == "ADP2-phone" else needs.design(parent)
    return local.design("NUL9", info["source"], [*info["inputs"], Path(__file__), Path(needs.__file__),
                        Path(needs.source.__file__), Path(phone.__file__)], info["expected"], 24000, info["peak"], [parent])


def decision(interval):
    if interval is None or not np.isfinite(interval).all():
        return "void"
    if interval[0] > 0:
        return "met"
    if interval[1] < 0:
        return "missed"
    return "undecided"


def fixture():
    assert [decision(v) for v in ([1,2], [-2,-1], [0,2], None)] == ["met","missed","undecided","void"]
    return "each interval boundary and missing interval checked"


def play_arrays():
    with np.load(phone.game.SRC/"task.npz",allow_pickle=False) as data:
        keep, who, counts = phone.tr1.roster(data)
        plays = data["plays"][keep]
        left = phone.consecutive(who, data["counter"][keep])
    opening = plays[:,0,9]
    surprise = ((plays[:,:,7]-(plays[:,:,3]+plays[:,:,4])/2)*plays[:,:,6]).sum(axis=1)[left]
    x = np.column_stack((surprise.clip(min=0),surprise.clip(max=0),opening[left]))
    people = who[left]
    roster = np.unique(people)
    weights = phone.ols.draws(len(roster),39)
    def evaluate(y):
        estimates, _ = phone.ols.fit(x,y,people,people,roster,weights,[[-1,1,0]])
        return {"bad_minus_good":phone.ols.summary(estimates[:,0])}
    return opening[left+1], people, dict(counts, pairs=len(left), paired_players=len(roster)), evaluate


def diary_arrays():
    frame, counts = needs.source.neubauer()
    groups = local.read(needs.source.folder(needs.source.DIARY)/"SCHEMA.json")["daily_need_items"]
    raw = [item for key in needs.KEYS for item in groups[key]]
    frame = frame.dropna(subset=raw+needs.FEELINGS)
    z = needs.prior.within(frame[raw+needs.FEELINGS],frame.id)
    predictors, products = [], []
    for key in needs.KEYS:
        a = z[groups[key]]
        predictors.append(needs.prior.within(a.mean(axis=1,skipna=False),frame.id))
        products.append(sum(a[i]*a[j] for i,j in combinations(a.columns,2))/3)
    x, pairs, y = np.column_stack(predictors), np.column_stack(products), z[needs.FEELINGS].to_numpy()
    keep = np.isfinite(x).all(1) & np.isfinite(pairs).all(1) & np.isfinite(y).all(1)
    people, ids = pd.factorize(frame.id.to_numpy()[keep], sort=True)
    x, pairs, y = x[keep], pairs[keep], y[keep]
    n = len(ids)
    g = np.zeros((n,6,6))
    pr = np.zeros((n,6))
    np.add.at(g,people,x[:,:,None]*x[:,None,:])
    np.add.at(pr,people,pairs)
    w = np.vstack((np.ones(n),needs.prior.model.draws(n,39,2000)))
    gram = (w@g.reshape(n,-1)).reshape(-1,6,6)
    product, size = w@pr, w@np.bincount(people)
    def evaluate(values):
        h = np.zeros((n,6,10))
        np.add.at(h,people,x[:,:,None]*values[:,None,:])
        beta,_ = needs.fit(gram,(w@h.reshape(n,-1)).reshape(-1,6,10),product,size)
        readings = {}
        for feeling,key in needs.REGISTERED.items():
            i, j = needs.FEELINGS.index(feeling), needs.KEYS.index(key)
            readings[feeling] = needs.prior.model.summary(beta[:,j,i]-np.delete(beta[:,:,i],j,axis=1).max(axis=1))
        return readings
    return y, people, dict(counts,complete_varied_people=n,complete_varied_days=len(y)), evaluate


def run(unit,directory,mode):
    parent = PARENTS[unit]
    original = local.read(local.bundle.gear.ROOT/parent/"execute_SUMMARY.json")["readings"]
    if parent == "ADP2-phone":
        y,people,counts,evaluate = play_arrays()
    else:
        y,people,counts,evaluate = diary_arrays()
        original = original["contrasts"]
    checked = evaluate(y)
    decisions = {}
    for key,row in checked.items():
        assert row["finite_draws"] == original[key]["finite_draws"]
        np.testing.assert_allclose(row["estimate"],original[key]["estimate"])
        np.testing.assert_allclose(row["interval"],original[key]["interval"])
        decisions[key] = decision(row["interval"])
    allowed = np.flatnonzero(np.isfinite(y) if y.ndim == 1 else np.isfinite(y).all(1))
    blocks = list(pd.Series(allowed).groupby(people[allowed]).agg(list))
    blocks = [np.asarray(b) for b in blocks if len(b)>1]
    rng = np.random.default_rng(20261129)
    tally = {key:Counter() for key in checked}
    for _ in range(200):
        shuffled = y.copy()
        for ix in blocks:
            shuffled[ix] = y[rng.permutation(ix)]
        for key,row in evaluate(shuffled).items():
            tally[key][decision(row["interval"])] += 1
    share = {key:counts["met"]/200 for key,counts in tally.items()}
    local.summary(directory,mode,dict(counts,shuffles=200),dict(unshuffled=decisions),
                  dict(verdict_counts=tally,met_share=share,flagged={k:v>.10 for k,v in share.items()}))
