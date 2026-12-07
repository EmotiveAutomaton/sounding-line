"""Repeat the activity and writing comparisons under the sheet's alternative definitions.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS sections 3 to 5.
Under the null, shuffled episodes and session pauses rarely meet the parent
criterion. Under the alternative, a positive effect clears the original margin.
Failure direction: a missing company code treated as alone could bias the
interaction upward. Relaxing authorship as well as length could inflate the
pause association. Keep the roster, authorship and shuffle guards in place.
Verdict bands per arm, exhaustive: the product operator gives met, missed,
undecided or void. The writing association remains below floor and descriptive.
"""
from pathlib import Path
import pandas as pd

from . import week10_brs1 as writing, week10_brs_features as features, week10_tus1 as activity
from runners.stage14.common import atomic, filehash, read

ACTIVITY = "SEN2-TUS1-any-company"
WRITING = "SEN2-BRS1-three-words"


def design(unit):
    if unit == ACTIVITY:
        result = activity.design("TUS1-product")
        result["inputs"].append(Path(activity.__file__))
        result["requires"] = ["TUS1-product"]
    elif unit == WRITING:
        result = writing.design("BRS1-boundaries")
        result["inputs"].append(Path(writing.__file__))
        result["requires"] = ["BRS1-boundaries"]
    else:
        raise ValueError(unit)
    return result


def any_company(values):
    return values.clip(upper=1)


def fixture():
    assert any_company(pd.Series([-1,0,1,2,3,4,5])).tolist() == [-1,0,1,1,1,1,1]
    assert features.eligible_boundary_sentence([(1,), (0,), (1,)], 3)
    assert not features.eligible_boundary_sentence([(1,), (1,)], 3)
    assert not features.eligible_boundary_sentence([(1,), (0,), (0,)], 3)
    return dict(activity=activity.fixture(), writing=features.fixture(), company_missing_preserved=True,
                three_word_authorship_checked=True)


def run(unit, directory, mode):
    if mode != "execute":
        raise ValueError(mode)
    if unit == ACTIVITY:
        frame, years = activity.load_episodes()
        frame["group"] = any_company(frame.group)
        keep = frame.group.ge(0)
        result = activity.panel(frame.loc[keep], activity.bundle.operator("product"), True)
        summary = dict(unit=unit, years=years, company_missing=int((~keep).sum()),
                       episodes=int(keep.sum()), results=result)
    elif unit == WRITING:
        result = features.boundary_run(directory, minimum_words=3)
        summary = dict(unit=unit, minimum_words=3, reading="description", result=result)
    else:
        raise ValueError(unit)
    atomic(directory/"execute_SUMMARY.json", summary)


def check(unit, directory):
    path = directory/"execute_SUMMARY.json"
    result = read(path)
    if result["unit"] != unit:
        raise ValueError("Unit mismatch")
    if unit == ACTIVITY and (set(result["results"]) != {"joint","half0","half1","mean_half_interaction"}
                             or result["episodes"] + result["company_missing"] != 121644):
        raise ValueError("Incomplete registered activity census or comparison")
    if unit == WRITING and (result["minimum_words"] != 3 or not result["result"]["counts"]["n_used"]):
        raise ValueError("Incomplete registered writing sensitivity")
    return {path.name:filehash(path)}
