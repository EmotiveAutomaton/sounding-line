"""SNS1. Test whether a week of unmet need changes the next day's sensitivity.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS sections 3Ã¢â‚¬â€œ5 and CONTROLS.
Gates, null/alternative/direction: under the null of a sum, the interaction
interval should cross zero in at least one of the linear, rank or curved fits.
Under the alternative of amplification a planted positive interaction clears
all three lower bounds. Broken pairings should rarely retain that signal.
Failure direction: saturation can counterfeit a positive interaction after
rank transformation or in the linear fit alone. A frequent positive shuffle
invalidates that panel. Reject histories crossed between people or across gaps.
Verdict bands per arm, exhaustive: fewer than twenty eligible people, invalid
scales, missing intervals, or more than ten per cent positive shuffles are void.
Under the registered product rule, positive on all required checks is met.
A valid negative interval describes dulling; all other cases are descriptive.
Use PID1's dated daily pairs and the sheet's product
operator. An additive association should fail the product and rank checks.
A planted positive interaction should survive the curved-term control. A
shift by answered rows could turn a missing day into a complete week. Require
seven observed calendar days, excluding today, and keep person boundaries.
A positive registered verdict measures increased sensitivity. A negative
interval describes dulling if the control is valid. Other valid fits remain
descriptive. Keep the two tests for a pure product descriptive throughout.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from runners.stage14.common import atomic, filehash, read
from . import week10_pid1 as diary, week10_pid_shelf as shelf

KINDS = ("product", "not_sum_alone", "low_a_still_high")


def member_of(unit):
    member = unit.removeprefix("SNS1-")
    if member not in ("0039", "0040", "0056", "0057", "0063", "0064", "0070", "0072", "support") or unit != "SNS1-" + member:
        raise ValueError(unit)
    return member


def design(unit):
    member = member_of(unit)
    parent = "PID1-" + member
    adapter = diary if member in diary.PAIRS else shelf
    spec = adapter.design(parent)
    base = diary.bundle.gear.ROOT / parent
    terminal = base / "COMPLETE.json"
    review = diary.bundle.gear.REPO / ".agent-state/drive-20261205/week10/reviews" / (parent + ".json")
    receipt = read(terminal)
    if not receipt["verified"] or receipt["review_sha256"] != filehash(review):
        raise ValueError("PID1 source receipt differs")
    product = diary.bundle.BASE / "ops/op_product.py"
    spec["expected"][product] = diary.bundle.materialize()[product]
    spec["inputs"] += [product, terminal, review, Path(adapter.__file__)]
    spec.update(cap=30000, peak=6.0, requires=[parent, "CAL1-SNS1-" + member])
    return spec


def dated_panel(frame, need, feeling):
    # Reindex by calendar day separately inside each respondent. A gap never
    # borrows an observation from another day or another person.
    base = frame.set_index(["id", "day"], verify_integrity=True).sort_index()
    values = base[need].astype("float64")
    people, days = base.index.get_level_values("id"), base.index.get_level_values("day")
    history = np.column_stack([
        values.reindex(pd.MultiIndex.from_arrays([people, days - lag])).to_numpy()
        for lag in range(1, 8)
    ])
    panel = pd.DataFrame(dict(today=values.to_numpy(), past=history.mean(axis=1),
                              feeling=base[feeling].to_numpy(dtype=float, na_value=np.nan)), index=base.index).dropna()
    panel = panel.loc[panel.groupby(level="id").feeling.transform("size") >= 2].copy()
    residual = panel.feeling - panel.groupby(level="id").feeling.transform("mean")
    spread = float(residual.std(ddof=0)) if len(panel) else 0.0
    return panel, spread


def fixture():
    # Each person has two full histories with disjoint baselines. Removing
    # day 3 must invalidate both later histories, although ten rows remain.
    days = np.tile(np.arange(1., 10.), 2)
    people = np.repeat([1, 2], 9)
    frame = pd.DataFrame(dict(id=people, day=days, need=10*people+days, feeling=days))
    panel, spread = dated_panel(frame, "need", "feeling")
    assert list(panel.past) == [14., 15., 24., 25.] and spread == 0.5
    gap = frame.loc[(frame.id != 1) | (frame.day != 3)]
    remaining, _ = dated_panel(gap, "need", "feeling")
    assert set(remaining.index.get_level_values("id")) == {2}
    op = diary.bundle.operator("product")
    rng = np.random.default_rng(41)
    people = np.repeat(np.arange(80), 24)
    a, b = rng.normal(size=(2, len(people)))
    result = op.run(a*b + rng.normal(scale=.1, size=len(a)), a, b, person=people,
                    within=True, B=60, n_shuffle=10, seed=41)
    assert op.verdict(result, "product")["verdict"] == "met"
    return dict(calendar_week=True, person_boundaries=True, within_scale=True, planted_product=True)


def bindings(member):
    if member in diary.PAIRS:
        return diary.PAIRS[member]
    _, pairs, _, _ = shelf.binding("PID1-"+member)
    return [(need, feeling) for feeling, need in pairs]


def daily_source(member, pairs):
    fields = sorted({key for pair in pairs for key in pair})
    if member in ("0039","0040"):
        table, _, _ = diary.cal.source(member)
        raw = pd.read_csv(table, sep="\t", usecols=["id","day","date",*fields], low_memory=False)
        return diary.days(raw, member), {}
    if member == "support":
        from . import week9_set5_fits as previous
        frame = previous.load("ewhvs")[0]
        if frame.id.nunique()!=1102 or not frame.ordinal.between(1,10).all():
            raise ValueError("Neubauer day binding differs from PID1")
        return frame.rename(columns={"ordinal":"day"}), {k:-1 for k,_ in pairs}
    source = shelf.shelf
    if member in ("0056","0057"):
        table = source.diary.items.binding(member,fields)[0]
        raw = pd.read_csv(table, sep="\t", usecols=[*source.diary.clocks.CLOCKS,*fields], dtype={"id":str})
        frame = source.clock.prepare(raw,fields,source.diary.items.BOUNDS[member])
    else:
        frame = source.diary.frame_for(member,fields)
    return shelf.daily(frame,fields).rename(columns={"ordinal":"day"}), source.diary.needs(member)


def run(unit, directory, mode):
    if mode != "execute":
        raise ValueError(mode)
    member = member_of(unit)
    pairs = bindings(member)
    frame, polarity = daily_source(member, pairs)
    for need in {need for need,_ in pairs}:
        frame["shortfall_"+need] = frame[need] * polarity.get(need,1)
    op = diary.bundle.operator("product")
    panels = {}
    for need, feeling in pairs:
        name = need + "-" + feeling
        checkpoint = directory / (name + ".json")
        if not checkpoint.exists():
            panel, spread = dated_panel(frame, "shortfall_"+need, feeling)
            atomic(directory/"PROGRESS.json", dict(panel=name, finished=list(panels)))
            people = pd.factorize(panel.index.get_level_values("id"), sort=True)[0]
            if spread > 0:
                result = op.run(panel.feeling.to_numpy()/spread, panel.today.to_numpy(),
                                panel.past.to_numpy(), person=people, within=True,
                                B=2000, n_shuffle=200, seed=41)
            else:
                result = dict(void=True, reason="No eligible repeated histories" if panel.empty else "No within-person feeling variation on eligible days")
            decisions = {k: op.verdict(result,k) for k in KINDS}
            atomic(checkpoint, dict(result=result, decisions=decisions, within_feeling_sd=spread,
                                    people=int(len(np.unique(people))), eligible_days=len(panel)))
        panels[name] = read(checkpoint)
    atomic(directory/"execute_SUMMARY.json", dict(unit=unit, panels=panels,
           dated_days=len(frame), calendar_days_required=7, minimum_eligible_days_per_person=2,
           reading="Today's shortfall and the mean on all seven preceding calendar days. "
                   "The denominator is the pooled within-person spread of feeling on eligible days."))


def check(unit, directory):
    path = directory/"execute_SUMMARY.json"
    q = read(path)
    expected = {a+"-"+b for a,b in bindings(member_of(unit))}
    if q["unit"] != unit or set(q["panels"]) != expected:
        raise ValueError("Incomplete SNS1 return")
    for name, panel in q["panels"].items():
        if read(directory/(name+".json")) != panel:
            raise ValueError("SNS1 checkpoint differs")
        if not panel["result"]["void"] and panel["result"]["counts"]["n_shuffle"] != 200:
            raise ValueError("Wrong shuffle count")
    return {path.name:filehash(path)}
