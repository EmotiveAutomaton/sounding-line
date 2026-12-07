"""Check the registered prompts-in-place-of-days sensitivity on the first PID1 diary.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS section 3, support invariance.
Under the null of identical clocks, each person-day has its sole scheduled beep
and averaging a singleton cannot change a score. Under the alternative, several
responses on a day, or an undocumented beep, defeat the identity check.
Failure direction: a lower bound above zero in both fits would merely repeat
the same observation if the clocks are identical. Treating that as independent
support would overstate the evidence. Verdict bands per arm, exhaustive: identical inputs
give the original fit once; ambiguous clocks are void on this one-beep source.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import atomic, filehash, read
from . import week10_pid1 as parent

UNIT = "SEN2-PID1-0039-prompts"


def design(unit):
    if unit != UNIT:
        raise ValueError(unit)
    spec = parent.design("PID1-0039")
    return spec | dict(inputs=[*spec["inputs"], Path(parent.__file__)],
                       requires=["PID1-0039"], peak=1.0, cap=1200)


def audit(frame):
    fields = sorted({k for pair in parent.PAIRS["0039"] for k in pair})
    usable = frame.dropna(subset=["id", "day"]).copy()
    usable["day"] = pd.to_numeric(usable.day, errors="raise")
    daily = parent.days(usable, "0039")
    sizes = usable.groupby(["id", "day"]).size()
    summary = dict(people=int(usable.id.nunique()), prompt_rows=len(usable),
                   excluded_clock_rows=len(frame)-len(usable), person_days=len(sizes),
                   repeated_days=int(sizes.gt(1).sum()), max_rows_per_day=int(sizes.max()),
                   non_single_beeps=int(pd.to_numeric(usable.beep, errors="coerce").ne(1).sum()))
    if summary["repeated_days"] or summary["non_single_beeps"]:
        return dict(**summary, identical=False, reason="Observed clock differs from the documented single daily beep.")
    prompt = usable.sort_values(["id","day"]).reset_index(drop=True)
    if not prompt.loc[:,["id","day"]].equals(daily.loc[:,["id","day"]].astype(prompt.dtypes[["id","day"]].to_dict())):
        raise ValueError("Occasion keys changed")
    for field in fields:
        lo, hi = parent.cal.FIELDS["0039"][field]
        value = pd.to_numeric(prompt[field], errors="coerce")
        if not np.array_equal(value.where(value.between(lo, hi)), daily[field], equal_nan=True):
            raise ValueError("Singleton ratings differ from original daily means")
    return dict(**summary, identical=True, reason="Same people, calendar gaps, values and missing ratings for all three fields.")


def fixture():
    f = pd.DataFrame(dict(id=[2,1,1], day=[1,3,1], beep=[1,1,1],
                          date=["2026-01-01","2026-01-03","2026-01-01"],
                          loneliness=[None,2,5],left_out=[1,3,12],depressed=[4,1,5]))
    assert audit(f)["identical"]
    assert not audit(pd.concat([f,f.iloc[[0]]]))["identical"]
    f.loc[0,"beep"] = None
    assert not audit(f)["identical"]
    return dict(gapped_and_unsorted_singletons=True, missing_rating_retained=True,
                duplicate_day_rejected=True, missing_beep_rejected=True)


def run(unit, directory, mode):
    if unit != UNIT or mode != "execute":
        raise ValueError((unit, mode))
    table, _, _ = parent.cal.source("0039")
    cols = ["id","day","date","beep","loneliness","left_out","depressed"]
    q = audit(pd.read_csv(table, sep="\t", usecols=cols, low_memory=False))
    original = parent.bundle.gear.ROOT/"PID1-0039"/"COMPLETE.json"
    atomic(directory/"execute_SUMMARY.json", dict(unit=unit, source_unit="PID1-0039",
           source_terminal=filehash(original), clock=q))


def check(unit, directory):
    path = directory/"execute_SUMMARY.json"
    q = read(path)
    if q["unit"] != unit or not q["clock"]["people"] or q["clock"]["person_days"] > q["clock"]["prompt_rows"]:
        raise ValueError("Invalid clock audit")
    return {path.name:filehash(path)}
