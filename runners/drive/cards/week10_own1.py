"""Round 41 OWN1 on held-back records of the returning B2 cohort.

DESIGN CHECK (2026-12-07). Lessons read: L132 on null gates and L73 on exhaustive bands.
Under the alternative a visitor's record predicts held-back choices better
than both baselines. Failure direction: excess shuffle positives falsely
attribute a baseline advantage to individual preference. This false positive
is the failure the guard protects against. A false negative remains possible
when sparse traces shrink toward the crowd.
Under null, the gain is zero. Under alternative, the gain is positive.
Direction guarded: too high a shuffled met rate (> 0.10) would admit a
spurious positive. The gate rejects when the shuffled rate is too high,
not when it is too low. Exchanging whole traces should erase
individual information. Over 10% met shuffles voids that comparison even
when the observed gain is positive. Under recoverable preferences both
gains should clear zero, including crowd gain on the dimension nearest
chance. A careless subgroup can pass both primary tests on skewed dimensions.
Verdict bands per arm, exhaustive: apply the pinned operator's priority
to missing intervals, the shuffle guard, zero and the 0.000136 margin.
The dimension guard and the pooled comparison do not create a third verdict.
"""
from array import array
import gzip
import hashlib
from itertools import groupby
import json
from pathlib import Path
import sqlite3

import numpy as np

from runners.stage14.common import atomic, filehash, read
from . import week10_bundle as bundle
from . import week10_gear as gear

BASE = gear.REPO / "results/phase_2_4_stage_15/raw/theory-days-20261106/B2-source"
DATA = BASE / "output"
DIMS = ("Species", "Intervention", "Gender", "Fitness")
LABEL = "held back, not later"
MARGIN = 0.000136
KINDS = ("own_beats_crowd", "own_beats_stranger")
PARENT = "OWN1-all-heldback-b2"
CHECKS = {"HLF2-OWN1-half0": 0, "HLF2-OWN1-half1": 1, "NUL11-OWN1-traces": None}


def visitor_half(key):
    return hashlib.sha256(key.encode("utf-8")).digest()[0] % 2


def design(unit):
    if unit not in {PARENT, *CHECKS} or not read(BASE / "VERIFIED.json")["verified"]:
        raise ValueError("Expected the verified B2 source and registered OWN1 unit")
    if read(DATA / "SOURCE.json")["common_returning_fingerprints"] != 301689:
        raise ValueError("B2 roster changed")
    bundle.materialize()
    spec = dict(source="Awad et al. Moral Machine, verified B2 returning browser cohort",
                inputs=[DATA / name for name in ("source.sqlite", "PRIVATE_COUNTS.jsonl.gz", "SOURCE.json")]
                + [BASE / "VERIFIED.json", bundle.BASE / "ops/op_own_choice.py"],
                # The verified cohort has 23,373,600 dimension records. The
                # operator's record vectors at 136 bytes/record use 2.97 GiB.
                # Allow a further 4 GiB for visitor matrices, SQL and runtime.
                operations=["execute"], peak=7, cap=40000)
    if unit in CHECKS:
        result = gear.ROOT / PARENT / "execute_SUMMARY.json"
        if not all(read(result)["verdicts"][k]["verdict"] == "met" for k in KINDS):
            raise ValueError("Parent comparisons did not qualify")
        spec["inputs"].append(result)
        spec.update(requires=[PARENT], peak=4 if CHECKS[unit] is not None else 7,
                    cap=4000 if CHECKS[unit] is not None else 16000)
    return spec


def held_keys(records):
    # One ResponseID can contribute on both intervention and character dimensions.
    def rank(key):
        return hashlib.sha256(b"OWN1:41:" + key.encode("utf-8")).digest(), key
    keys = sorted((row[1] for row in records), key=rank)
    return set(keys[:len(keys) // 2])


def fixture():
    records = [("test", str(i)) for i in range(11)]
    split = held_keys(records)
    assert len(split) == 5 and held_keys(records[::-1]) == split
    assert {visitor_half(str(i)) for i in range(16)} == {0, 1}
    bundle.operator("own_choice").selftest()
    return dict(split_seed=41, odd_count=5, permutation_invariant=True, registered_selftest=True)


def run(unit, directory, mode):
    with gzip.open(DATA / "PRIVATE_COUNTS.jsonl.gz", "rt", encoding="utf-8") as source:
        roster = {r["user"]:r["dimensions"] for r in map(json.loads, source) if r["eligible"]}
    if len(roster) != 301689:
        raise ValueError("Common cohort changed")
    half = CHECKS.get(unit)
    if half is not None:
        roster = {user: counts for user, counts in roster.items() if visitor_half(user) == half}
    expected_visitors = len(roster)
    expected_records = sum(sum(v[0] for v in counts.values()) for counts in roster.values())
    people, dims, choices, blocks = array("i"), bytearray(), bytearray(), bytearray()
    totals = np.zeros(4, dtype=np.int64)
    positive = totals.copy()
    query = """SELECT usr,rid,chosen,dim,levels,positive FROM pairs
               WHERE n=2 AND saved=1 AND interventions=1 AND bad=0 ORDER BY usr,rid"""
    db = sqlite3.connect((DATA / "source.sqlite").as_uri() + "?mode=ro&immutable=1", uri=True)
    visitors = 0
    try:
        for user, rows in groupby(db.execute(query), key=lambda r:r[0]):
            if user not in roster:
                continue
            records = list(rows)
            held = held_keys(records)
            counts = [0]*4
            ones = [0]*4
            for _, key, action, dim, levels, outcome in records:
                entries = [(1, action)]
                if dim in DIMS and dim != "Intervention" and levels == 1:
                    entries.append((DIMS.index(dim), outcome))
                test = int(key in held)
                for d, value in entries:
                    people.append(visitors)
                    dims.append(d)
                    choices.append(value)
                    blocks.append(test)
                    counts[d] += 1
                    ones[d] += value
                    if not test:
                        totals[d] += 1
                        positive[d] += value
            expected = roster.pop(user)
            if any([counts[d], ones[d]] != expected[name][:2] for d,name in enumerate(DIMS)):
                raise ValueError("Choice reconstruction differs from original per-visitor counts")
            visitors += 1
    finally:
        db.close()
    if roster or visitors != expected_visitors or len(people) != expected_records:
        raise ValueError("Incomplete roster")
    rates = positive / totals
    op = bundle.operator("own_choice")
    result = op.run(np.frombuffer(people,np.int32), np.frombuffer(dims,np.uint8),
                    np.frombuffer(choices,np.uint8), np.frombuffer(blocks,np.uint8), m=MARGIN, seed=41,
                    n_shuffle=2000 if unit == "NUL11-OWN1-traces" else 200)
    atomic(directory / "execute_SUMMARY.json", dict(unit=unit, label=LABEL, fit=result,
           verdicts={kind:op.verdict(result,kind,m=MARGIN) for kind in KINDS},
           dimensions=list(DIMS), crowd_trace_rates=rates.tolist(),
           closest_to_half=DIMS[int(np.argmin(abs(rates-.5)))], seed=41))


def check(unit, directory):
    path = directory / "execute_SUMMARY.json"
    result = read(path)
    counts = result["fit"]["counts"]
    if (result["label"] != LABEL or counts["n_refused"] != 0 or counts["n_people"] < 100
            or (CHECKS.get(unit) is None and (counts["n_people"],counts["n_rows"]) != (301689,23373600))
            or counts["n_shuffle"] != (2000 if unit == "NUL11-OWN1-traces" else 200)
            or set(result["verdicts"]) != set(KINDS) or len(result["fit"]["by_dim"]) != 4):
        raise ValueError("Incomplete held-back comparison")
    return {path.name:filehash(path)}
