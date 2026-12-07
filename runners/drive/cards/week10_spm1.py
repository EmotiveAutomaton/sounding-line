"""Compare a person's daily mixture with strangers and with the dated community.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS sections 3-5.
Under the null, a random walk or a shared calendar movement can make own history beat a stranger.
Under the alternative, the stable personal mix should beat both the stranger and dated community.
Failure direction: scoring a stranger-only gain as a set point gives a false positive; the dated comparison and separately calibrated drift test guard it.
Under the null, more than one tenth of passing shuffles void the contrast. Under the alternative the lower interval should clear the shuffle band.
Verdict bands per arm, exhaustive: the registered operator returns met, missed, undecided or void.
A drift test below four-in-five planted recovery is descriptive. Changed clocks or cohort sizes stop admission to the reading.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import atomic, filehash, read
from . import week10_bundle as bundle, week10_gear as gear, week10_spm_cal as cal


def member(unit):
    if unit not in ("SPM1-0039", "SPM1-0040"):
        raise ValueError("Unregistered diary")
    return unit[-4:]


def design(unit):
    diary = member(unit)
    table, pins, extra = cal.source(diary)
    paths = bundle.materialize()
    op = bundle.BASE / "ops/op_setpoint.py"
    pins[op] = paths[op]
    return dict(inputs=[*pins, *extra, Path(cal.__file__), Path(bundle.__file__)],
                expected=pins, operations=["execute"], cap=65000, peak=4.,
                requires=[unit+"-cal"], source="openESM diary "+diary+" daily ratings")


def daily(frame, diary):
    cols = list(cal.FIELDS[diary])
    frame = frame.dropna(subset=["id", "day"]).copy()
    days = pd.to_numeric(frame["day"], errors="coerce")
    frame = frame.loc[days.notna() & (days % 1 == 0)].copy()
    frame["day"] = days.loc[frame.index].astype(int)
    date = pd.to_datetime(frame["date"], format="%Y-%m-%d", errors="raise")
    if date.isna().any():
        raise ValueError("The bound source date is missing")
    frame["date"] = (date - pd.Timestamp("1970-01-01")).dt.days
    offsets = (frame["date"] - frame["day"]).groupby(frame["id"])
    if offsets.nunique().max() != 1 or offsets.min().nunique() < 2:
        raise ValueError("The reviewed calendar-to-study-day mapping changed")
    for field, (lo, hi) in cal.FIELDS[diary].items():
        x = pd.to_numeric(frame[field], errors="coerce")
        x = x.where(x.between(lo, hi))
        if field == "affect":
            x = (x >= 9).astype(float).where(x.notna())
        if field == "stressed" or diary == "0039":
            x = -x
        frame[field] = x
    days = frame.groupby(["id", "day", "date"], as_index=False)[cols].mean().dropna()
    days = days.loc[days.groupby("id")["day"].transform("size") >= 30].copy()
    grouped = days.groupby("id")[cols]
    dev = grouped.transform("std", ddof=0)
    scaled = (days[cols] - grouped.transform("mean")).div(dev.where(dev > 0, 1))
    mix = scaled.sub(scaled.mean(axis=1), axis=0)
    peer_counts = days.groupby("date")["id"].transform("size") - 1
    peer_sums = mix.groupby(days["date"]).transform("sum") - mix
    residual = mix - peer_sums.div(peer_counts.where(peer_counts > 0), axis=0)
    pid = pd.factorize(days["id"], sort=True)[0]
    return pid, days["day"].to_numpy(), days["date"].to_numpy(), mix.to_numpy(), residual.to_numpy()


def fixture():
    dates = pd.Timestamp("2024-01-01")
    rows = []
    for person in range(24):
        for day in range(32):
            row = dict(id=person, day=day, date=str((dates + pd.Timedelta(days=day+person%3)).date()))
            row.update(loneliness=person%5, left_out=day%4, depressed=(day+person)%8, covid_anxiety=day%7)
            rows.append(row)
    pid, order, date, mix, residual = daily(pd.DataFrame(rows), "0039")
    assert len(pid) == 24*32 and np.allclose(mix.sum(axis=1), 0)
    for i in [0, 32, 33, len(pid)-1]:
        peers = (date == date[i]) & (pid != pid[i])
        assert np.allclose(residual[i], mix[i]-mix[peers].mean(axis=0))
    return dict(calendar_offsets_checked=True, other_people_only=True,
                constant_dimension_contributes_zero=True, daily_row_centered=True)


def run(unit, directory, mode):
    return run_stretch(unit, directory, mode, member(unit), 10)


def run_stretch(unit, directory, mode, diary, stretch):
    if mode != "execute":
        raise ValueError(mode)
    calibrated = read(gear.ROOT/("SPM1-"+diary+"-cal")/"execute_SUMMARY.json")
    table, _, _ = cal.source(diary)
    frame = pd.read_csv(table, sep="\t", usecols=["id","day","date",*cal.FIELDS[diary]], low_memory=False)
    pid, order, date, mix, residual = daily(frame, diary)
    sizes = np.bincount(pid)
    observed = (len(sizes), int(np.floor(np.median(sizes))), len(pid))
    expected = tuple(calibrated["shape"][k] for k in ("writers","median_complete_days","complete_days"))
    if observed != expected:
        raise ValueError("Calibration and research diary populations differ")
    op = bundle.operator("setpoint")
    scored = op.run(pid, order, mix, date, block=stretch, match_stretches=True, seed=41)
    kinds = (("own_beats_stranger","obs"),("own_beats_community","obc"))
    verdicts = {}
    for kind, key in kinds:
        margin = calibrated["margins"][key]
        verdicts[kind] = (op.verdict(scored, kind, m=margin["gain"]) if margin is not None
                          else dict(verdict="void", reason="No calibrated margin"))
    usable = np.isfinite(residual).all(axis=1)
    drift = op.drift(pid[usable], order[usable], residual[usable], block=stretch, seed=41)
    world, = [v for v in calibrated["tables"]["drift"] if v["world"]=="SETPOINT" and float(v["return_rate"])==.5]
    sensitive = float(world["ret_met"]) >= .8
    drift_checks = {k:op.drift_verdict(drift,k) for k in ("returns_to_own","drifts")}
    atomic(directory/"execute_SUMMARY.json",dict(unit=unit, stretch_days=stretch, clock="released calendar date",
           admissible_people=observed[0], admissible_days=observed[2], days_with_other_people=int(usable.sum()),
           scores=scored, readings=verdicts, drift=drift, drift_checks=drift_checks,
           drift_reading="registered" if sensitive else "descriptive", planted_return_rate_met=float(world["ret_met"])))


def check(unit,directory):
    path = directory/"execute_SUMMARY.json"
    s = read(path)
    if s["unit"]!=unit or set(s["readings"])!={"own_beats_community","own_beats_stranger"}:
        raise ValueError("Incomplete diary comparison")
    return {path.name:filehash(path)}
