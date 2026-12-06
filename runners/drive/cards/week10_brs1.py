"""Bind the original CoAuthor event logs, archived pauses and pinned CPU encoder.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS sections 3-5. Under a null
or alternative relationship between a pause and a topic, intake must select
the identical verified sessions. It never filters on a topic shift or a fit.
Verdict bands are exhaustive for intake: accept only matching source hashes,
original event clocks and the pinned CPU encoder files; otherwise report
the failed binding. Failure direction: a count above or below 1,399 invalidates the roster;
any positive or negative clock discrepancy beyond numeric tolerance invalidates timing.
The intake supplies no scientific verdict.
"""
from collections import Counter
import json
from pathlib import Path
import numpy as np

from runners.stage14.common import atomic, filehash, read
from . import week10_bundle as bundle, week10_gear as gear
from .week3_pieces_input import checked_clock
from .timing_p6 import gzread

RAW=gear.ROOT.parent
PP=RAW/"drive-week3-20261025/PP1-inputs"
MODEL=RAW/"drive-content-features-v2/MODEL.json"
MODEL_PLAN=MODEL.with_name("PLAN.json")
WRITING=RAW/"drive-week6-20261115/WLG2-logs-BO-full-20261121"
FEATURE=gear.REPO/"runners/drive/content_features_v2.py"


def bindings():
    pp=read(PP/"PLAN.json")["inputs"]
    source={k:Path(v) for k,v in pp.items()}
    terminal=read(source["preparation_complete"])
    if terminal["status"]!="COMPLETE" or not terminal["fresh_process_verified"]:
        raise ValueError("Writing timing preparation lacks a verified completion")
    expected={}
    for k in ("preparation_index","preparation_result"):
        p=source[k]
        expected[p]=terminal["outputs"]["output/"+p.name]
    manifest=read(source["preparation_result"])
    expected[source["raw_roster"]]=manifest["source_bindings"][str(source["raw_roster"])]
    w=read(WRITING/"PLAN.json")
    if Path(w["inputs"]["pp1_receipt"])!=PP/"COMPLETE.json":
        raise ValueError("Different PP1 binding")
    expected[WRITING/"PLAN.json"]=read(WRITING/"COMPLETE.json")["outputs"]["PLAN.json"]
    expected[PP/"PLAN.json"]=read(PP/"COMPLETE.json")["outputs"]["PLAN.json"]
    for p,h in expected.items():
        if filehash(p)!=h:
            raise ValueError("Published source receipt differs")
    return source,expected


def design(unit):
    if unit in ("BRS1-boundaries","BRS1-purity"):
        from . import week10_brs_features as fit
        base=design(fit.INTAKE)
        base["inputs"] += [Path(fit.__file__),gear.REPO/"runners/stage9/coauthor.py",Path(__file__).with_name("events_p5.py"),Path(__file__).with_name("timing_p6.py")]
        base.update(peak=4.,cap=24500 if unit==fit.BOUND else 19000,requires=[fit.INTAKE if unit==fit.BOUND else fit.BOUND])
        return base
    if unit!="BRS1-intake-ms":
        raise ValueError("Unsupported writing operation")
    src,expected=bindings()
    model=read(MODEL)
    if model["repo"]!="sentence-transformers/all-MiniLM-L6-v2":
        raise ValueError("Unexpected encoder")
    expected.update({Path(model["path"])/f:h for f,h in model["files"].items()})
    pins=bundle.materialize()
    op=bundle.BASE/"ops/op_bursts.py"
    expected[op]=pins[op]
    return dict(inputs=list(dict.fromkeys([*src.values(),*expected,MODEL,MODEL_PLAN,FEATURE,PP/"COMPLETE.json",
                WRITING/"COMPLETE.json"])),expected=expected,source="CoAuthor original event logs",
                peak=2.,cap=8000,operations=["execute"])


def clock_ticks(events):
    checked_clock(events)
    ticks = [event["eventTimestamp"] for event in events]
    if any(type(t) is not int for t in ticks):
        raise ValueError("Clock does not have the registered integer millisecond units")
    return ticks


def same_interval(ticks, span):
    a,b = span["previous_ordinal"],span["ordinal"]
    # The source clock is integer milliseconds. Subtract at native precision
    # before converting; floating epoch seconds can lose a sub-microsecond.
    if not 0<=a<b<len(ticks):
        return False
    delta = ticks[b]-ticks[a]
    return abs(1000*span["interval_seconds"]-delta) < 1e-4


def eligible(interval):
    return interval["target"]=="single_character_insert" and interval["location"] in (
        "before_sentence","within_word","before_word") and interval["interval_seconds"]>0


def fixture():
    from . import week10_brs_features as fit
    word_checks=fit.fixture()
    x=dict(target="single_character_insert",location="before_sentence",interval_seconds=.2)
    assert eligible(x) and not eligible(dict(x,location="before_revision"))
    assert not eligible(dict(x,location="before_paragraph")) and not eligible(dict(x,interval_seconds=0))
    assert same_interval([1700000000000,1700000000008],dict(previous_ordinal=0,ordinal=1,interval_seconds=.007999999999995566))
    assert not same_interval([1700000000000,1700000000009],dict(previous_ordinal=0,ordinal=1,interval_seconds=.008))
    return dict(**word_checks,ordinal_clock=True,revisions_excluded=True,paragraph_starts_excluded=True)


def run(unit,directory,mode):
    if unit in ("BRS1-boundaries","BRS1-purity") and mode=="execute":
        from . import week10_brs_features as fit
        return fit.run(unit,directory)
    if unit!="BRS1-intake-ms" or mode!="execute":
        raise ValueError("Unregistered intake")
    src,_=bindings()
    idx=read(src["preparation_index"])
    meta={r["session"]:r for r in read(src["raw_roster"])}
    writers=set()
    counts=Counter()
    present=set()
    for j,row in enumerate(idx):
        session=row["session"]
        rec=meta[session]
        raw=gear.REPO/rec["path"]
        prepared=src["preparation_index"].parent/row["file"]
        if session in present or filehash(prepared)!=row["sha256"]:
            raise ValueError("Prepared session binding differs")
        present.add(session)
        timing=gzread(prepared)
        if filehash(raw)!=timing["raw_sha256"] or timing["raw_sha256"]!=rec["source_sha256"]:
            raise ValueError("Original event bytes differ")
        if not (row["writer"]==timing["writer"]==rec["writer"] and timing["session"]==session):
            raise ValueError("Session ownership differs")
        events=[json.loads(line) for line in raw.read_text("utf8").splitlines()]
        clocks=clock_ticks(events)
        for span in timing["intervals"]:
            if eligible(span):
                if not same_interval(clocks,span):
                    raise ValueError("Original event clock differs")
                counts[span["location"]]+=1
        writers.add(row["writer"])
        if j%25==0:
            atomic(directory/"SOURCE_PROGRESS.json",dict(sessions=j+1))
    if (len(present),len(writers))!=(1399,61):
        raise ValueError("Different writing-session roster")
    atomic(directory/"execute_SUMMARY.json",dict(unit=unit,sessions=len(present),writers=len(writers),
          eligible_intervals=dict(counts),model_revision=read(MODEL)["revision"],raw_logs_verified=True,
          limit="The source identifies 61 writers; subsequent comparisons are descriptive under the source-size rule."))


def check(unit,directory):
    if unit in ("BRS1-boundaries","BRS1-purity"):
        from . import week10_brs_features as fit
        return fit.check(unit,directory)
    p=directory/"execute_SUMMARY.json"
    s=read(p)
    if (s["unit"],s["sessions"],s["writers"])!=(unit,1399,61) or not s["eligible_intervals"]["before_sentence"]:
        raise ValueError("Incomplete event intake")
    return {p.name:filehash(p)}
