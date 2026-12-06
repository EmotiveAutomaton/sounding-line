"""Compare daily shortfall histories with their time mirrors on the first two diaries.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS sections 3-5.
Under the null, either direction of a shortfall series can smooth today's rating.
Under the alternative, the earlier total predicts the rating better.
Failure direction: a positive gain can reflect a broken clock or differences in the scored days.
Verdict bands per arm, exhaustive: the operator assesses the skip-day comparison as met,
missed, undecided or void. The other estimates remain descriptive.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from runners.stage14.common import atomic, read, filehash
from . import week10_bundle as bundle, week10_spm_cal as cal

PAIRS = {
    "0039": [("loneliness", "depressed"), ("left_out", "depressed")],
    "0040": [("social_level", "affect"), ("social_level", "stressed")],
    "support": [(k, "negative") for k in ("relatedness","competence","autonomy")],
}


def design(unit):
    member = unit.removeprefix("PID1-")
    if unit != "PID1-" + member or member not in PAIRS:
        raise ValueError(unit)
    if member=="support":
        from . import week9_set5_fits as previous
        source=previous.ratings
        review=bundle.gear.REPO/".agent-state/drive-20261129/week9/reviews/SET5-fits-ewhvs.json"
        terminal=previous.common.gear.ROOT/"SET5-fits-ewhvs"/"COMPLETE.json"
        if read(terminal)["review_sha256"]!=filehash(review) or not read(terminal)["verified"]:
            raise ValueError("SET5 source review mismatch")
        paths, _=source.inputs(source.DIARY,["data study 2.dat","data dictionary.docx","01_descriptive statistics.R"])
        previous_pins=read(review)["pins"]
        pins={p:previous_pins[str(p)] for p in paths}
        extra=[review,terminal,Path(previous.__file__)]
    else:
        _, pins, extra = cal.source(member)
    op = bundle.BASE / "ops/op_pid.py"
    pins[op] = bundle.materialize()[op]
    return dict(inputs=[*pins, *extra, Path(cal.__file__), Path(bundle.__file__)],
                expected=pins, operations=["execute"], cap=35000, peak=5.,
                source=("Neubauer Study 2, original SET5 scoring and study days" if member=="support" else
                        "openESM " + member + ", date-checked daily ratings"))


def days(frame, member):
    fields = sorted({name for pair in PAIRS[member] for name in pair})
    frame = frame.dropna(subset=["id", "day"]).copy()
    day = pd.to_numeric(frame["day"], errors="raise")
    if not (day % 1 == 0).all():
        raise ValueError("Noninteger study day")
    frame["day"] = day.astype(int)
    date = pd.to_datetime(frame["date"], format="%Y-%m-%d", errors="raise")
    offset = (date - pd.Timestamp("1970-01-01")).dt.days - day
    if offset.isna().any() or offset.groupby(frame["id"]).nunique().max() != 1:
        raise ValueError("Calendar offset changes within a person")
    for field in fields:
        lo, hi = cal.FIELDS[member][field]
        x = pd.to_numeric(frame[field], errors="coerce")
        x = x.where(x.between(lo, hi))
        if field == "affect":
            x = (x <= 8).astype(float).where(x.notna())
        if field == "social_level":
            x = 6 - x
        frame[field] = x
    return frame.groupby(["id", "day"], sort=True)[fields].mean().reset_index()


def fixture():
    frame = pd.DataFrame(dict(id=[1,1,1], day=[1,1,3],
                         date=["2026-01-01","2026-01-01","2026-01-03"],
                         social_level=[1,5,99], affect=[1,16,99], stressed=[1,5,2]))
    arr = days(frame, "0040")
    assert list(arr.day) == [1,3] and arr.social_level.iloc[0] == 3
    assert arr.affect.iloc[0] == .5 and arr.stressed.iloc[0] == 3
    assert np.isnan(arr.affect.iloc[1]) and np.isnan(arr.social_level.iloc[1])
    bad = frame.copy()
    bad.loc[2, "date"] = "2026-01-02"
    try:
        days(bad, "0040")
    except ValueError:
        pass
    else:
        raise ValueError("Broken calendar accepted")
    op = bundle.operator("pid")
    args = op.simulate_same(np.random.default_rng(41), 100, 40, "TOTAL",
                            share=.70, lam=.85, rel=.95, miss=0)
    result = op.run(*args, target="same", skip=1, window=7, m=.003, B=40,
                    n_shuffle=2, seed=41)
    assert result["gain"]["I2_minus_mirror"]["lo"] > 0
    assert result["shuffles"]["total_adds_skip"]["n"] == 2
    return dict(planted_total_recovered=True, valence_checked=True,
                missing_day_retained=True, changed_clock_refused=True)


def run(unit, directory, mode):
    run_window(unit,directory,mode,unit.removeprefix("PID1-"),7)


def run_window(unit, directory, mode, member, window):
    if mode != "execute":
        raise ValueError(mode)
    if member=="support":
        from . import week9_set5_fits as previous
        frame = previous.load("ewhvs")[0].rename(columns={"ordinal":"day"})
        if frame.id.nunique()!=1102 or not frame.day.between(1,10).all():
            raise ValueError("Source differs from the admitted ten-day study")
        for need,_ in PAIRS[member]:
            frame[need]=-frame[need]
        window=2
    else:
        table, _, _ = cal.source(member)
        fields = sorted({name for pair in PAIRS[member] for name in pair})
        frame = days(pd.read_csv(table, sep="\t", usecols=["id","day","date",*fields],
                                 low_memory=False), member)
    pid = pd.factorize(frame.id, sort=True)[0]
    op = bundle.operator("pid")
    panels = {}
    for z, y in PAIRS[member]:
        for target in ("same", "next"):
            name = f"{z}-{y}-{target}"
            path = directory / (name+".json")
            if not path.exists():
                atomic(directory/"PROGRESS.json", dict(panel=name, finished=list(panels)))
                result = op.run(pid, frame.day.to_numpy(), frame[z].to_numpy(),
                                frame[y].to_numpy(), target=target, window=window,
                                skip=int(target=="same"), m=.003, B=2000, n_shuffle=200, seed=41)
                atomic(path, result)
            panels[name] = read(path)
    metadata=(dict(registered_pairs=len(PAIRS[member]),window_days=window)
              if member=="support" or unit.startswith("SEN2-") else {})
    atomic(directory/"execute_SUMMARY.json", dict(unit=unit, panels=panels, **metadata,
        description="Each shortfall and feeling pair is filed separately. "
                    "For 0040, low-valence PAM images define distress. The skipped-day total "
                    "on the same occasion is primary. The next-day fit is descriptive."))


def check(unit, directory):
    return check_window(unit,directory,unit.removeprefix("PID1-"))


def check_window(unit, directory, member):
    path = directory/"execute_SUMMARY.json"
    summary = read(path)
    expected = {f"{z}-{y}-{target}" for z,y in PAIRS[member] for target in ("same","next")}
    if summary["unit"] != unit or set(summary["panels"]) != expected:
        raise ValueError("Incomplete panels")
    for name, panel in summary["panels"].items():
        if panel != read(directory/(name+".json")) or panel["counts"]["B"] != 2000:
            raise ValueError("Panel differs from checkpoint")
    return {path.name:filehash(path)}
