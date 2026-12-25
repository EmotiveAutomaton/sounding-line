"""Week 17 · Check the five-turn control and forecast blocks locally.

This reader never admits a study, acknowledges a receipt or publishes a result.
DESIGN CHECK (2026-12-24)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: mixing sessions biases uncertainty.
Verdict bands per arm, exhaustive: refuse a changed input or split, withhold
an empty or flat comparison and retain other estimates privately.

It validates terminal identities first. It reads only the four structural
fields used for the schedule and authenticated local checkpoints.
"""
import argparse
from collections import Counter
from pathlib import Path
import time
import numpy as np

from runners.drive.cards.week15 import digest, require
from runners.drive.cards import week17_turn_endpoint as model
from runners.stage14.common import filehash, freeze, now, read
from runners.stage9.process_identity import is_same_live_process
from tools import week17_dialogue_slots as slots

w = model.w


def verify_block(op):
    evidence = {}
    blocks = set()
    for unit in op.UNITS:
        d = model.auth.engineering(unit)
        event = read(d/'COMPLETE.json')
        reserve = read(d/'RESERVATION.json')
        block = w.STATE/'blocks'/reserve['block']
        plan = read(block/'PLAN.json')
        end = read(block/'BLOCK_DONE.json')
        require(plan['approval'] == digest(plan['items']) and
                reserve['review'] in plan['items'] and
                end['plan'] == filehash(block/'PLAN.json') and
                end['block'] == reserve['block'] and end['states'][unit] == 'complete',
                'Stale block or review')
        require([x['unit'] for x in plan['items']] == op.UNITS and
                end['states'] == dict.fromkeys(op.UNITS, 'complete'), 'Incomplete grid')
        blocks.add(block.name)
        start = read(d/'START.json')
        native = read(d/'CHILD.json')['native']
        require(start['threads'] == 1 and start['gear'] == 2 and
                not is_same_live_process(native) and
                all(n == 1 for _, n in read(d/'THREADS.json')['pools']), 'Process integrity')
        require(not any(read(x).get('attempt_root') == str(d)
                        for x in slots.q.R.lease_paths()), 'Lease retained')
        require(op.assemble(unit, d, event['review'], replay=True) ==
                read(d/'RESULT.json'), 'Replay mismatch')
        evidence[unit] = dict(unit=unit, block=block.name, plan=end['plan'],
                              terminal=filehash(d/'COMPLETE.json'),
                              cost=read(d/'COST.json')['cpu_seconds'])
    require(len(blocks) == 1, 'Mixed blocks')
    return evidence


def collect(folds, groups, methods, seed):
    """Reconstruct exactly one held fold per eligible session, including its size."""
    expected = Counter(int(x) for x in groups)
    keys = sorted(expected)
    require(len(keys) >= 11 and len(folds) == 4, 'Sparse or incomplete roster')
    rows = []
    for i, fold in enumerate(folds):
        observed = sorted((r['group'], r['n']) for r in fold)
        required = [(g, expected[g]) for g in keys[i::4]] if methods else []
        require(observed == required, 'Wrong split or support')
        rows.extend(fold)
    if not methods:
        return dict(disposition='No qualifying method', eligible_sessions=len(keys))
    rows.sort(key=lambda x: x['group'])
    totals = np.asarray([r['totals'] for r in rows], dtype=float)
    n = np.asarray([r['n'] for r in rows])
    require(totals.shape == (len(keys), len(methods)+1) and np.isfinite(totals).all(),
            'Invalid contribution')
    # Each resampled session carries all its origins and all its candidate scores.
    comparisons = np.c_[totals[:, 1:], totals[:, 1:]-totals[:, [0]]]
    weights = np.random.default_rng(seed).multinomial(
        len(keys), np.full(len(keys), 1/len(keys)), size=2000)
    draws = (weights @ comparisons)/(weights @ n)[:, None]
    require(np.isfinite(draws).all(), 'Undefined session draw')
    low, high = np.quantile(draws, [.025, .975], axis=0)
    return dict(methods=methods, sessions=len(keys), origins=int(n.sum()), draws=len(draws),
                seed=seed, mean=(comparisons.sum(axis=0)/n.sum()).tolist(),
                low=low.tolist(), high=high.tolist(), withheld=(low >= high).tolist())


def inspect(phase):
    require(phase in ('controls', 'forecasts'), 'Unknown phase')
    evidence = verify_block(model.short)
    selected = model.ready()
    results = {}
    if phase == 'forecasts':
        evidence.update(verify_block(model))
    for i, role in enumerate(model.short.ROLES):
        parts = model.short.layout(role)[-1]
        groups = parts[-1].ravel()
        expected = dict(origins=len(groups), sessions=len(np.unique(groups)),
                        sha=digest([x.tolist() for x in parts]))
        require(selected[role]['schedule'] == expected, 'Changed structural keys')
        if phase == 'forecasts':
            folds = [None]*4
            for u, (actor, k) in model.GRID.items():
                if actor != role:
                    continue
                data = read(w.RAW/u/'cell-delay-forecast.json')['record']
                require(data['meta'] == selected[role] and data['role'] == role
                        and data['fold'] == k and folds[k] is None, 'Changed qualification')
                folds[k] = data['rows']
            results[role] = collect(folds, groups, selected[role]['methods'], 17981241+i)
    return dict(phase=phase, local_only=True, release=False,
                verifier=filehash(Path(__file__)), selected=selected, evidence=evidence,
                cpu_seconds=sum(x['cost'] for x in evidence.values()), forecasts=results)


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('phase', choices=['controls', 'forecasts'])
    args = cli.parse_args()
    slots.q.apply_profile()
    try:
        private = inspect(args.phase)
        proof = w.STATE/'inspections'/('five-turn-'+digest(private)+'.json')
        if not proof.exists():
            freeze(proof, private)
        require(read(proof) == private, 'Proof mismatch')
        print(args.phase, len(private['evidence']), 'verified', filehash(proof))
    finally:
        freeze(w.STATE/'overhead'/(str(time.time_ns())+'.json'),
               dict(at=now(), kind='Five-turn verification', cpu_seconds=time.process_time()))
