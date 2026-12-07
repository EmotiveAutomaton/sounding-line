"""Participant splits and longer shuffle controls for registered positive SNS1 pairs.

DESIGN CHECK (2026-12-06). Lessons read: LESSONS sections 3 and 5 and CONTROLS.
Under the null, within-person shuffles rarely retain positive interactions.
Under the alternative, the same interaction has positive primary, rank and
curved lower bounds in both participant halves. Failure direction: a lower interval bound above zero can be spurious when refitting
on easier days or changing the feeling scale can manufacture agreement.
Verify the original pair's people, days and standardization before splitting.
Verdict bands per arm, exhaustive: the original product operator returns met,
undecided or void with no imposed margin. A valid wholly negative primary
interval describes dulling. The two pure-product readings are descriptions.
"""
import hashlib
from pathlib import Path
import pandas as pd

from runners.stage14.common import atomic, filehash, read
from . import week10_hlf2 as halves, week10_sns1 as primary


def binding(unit):
    base_unit = unit.removesuffix("-repair1")
    if base_unit != unit and base_unit != "HLF2-SNS1-0072-1":
        raise ValueError(unit)
    family, card, member, tag = base_unit.split("-")
    if family not in ("HLF2","NUL11") or card != "SNS1" or not tag.isdecimal():
        raise ValueError(unit)
    parent = "SNS1-"+member
    base = primary.diary.bundle.gear.ROOT/parent
    path = base/"execute_SUMMARY.json"
    terminal = base/"COMPLETE.json"
    receipt=read(terminal)
    if not receipt["verified"] or receipt["results"][path.name]!=filehash(path):
        raise ValueError("Unverified parent")
    members=sorted((k,p) for k,p in read(path)["panels"].items() if p["decisions"]["product"]["verdict"]=="met")
    idx=int(tag)-1
    if not 0<=idx<len(members):
        raise ValueError("No positive parent pair at this index")
    key,panel=members[idx]
    pair,=[p for p in primary.bindings(member) if "-".join(p)==key]
    return family,member,pair,panel,path,terminal


def design(unit):
    family,member,pair,panel,path,terminal=binding(unit)
    spec=primary.design("SNS1-"+member)
    spec["inputs"] += [path,terminal,Path(primary.__file__),Path(halves.__file__)]
    spec.update(requires=["SNS1-"+member],cap=15000)
    if unit.endswith("-repair1"):
        failed = primary.diary.bundle.gear.ROOT / unit.removesuffix("-repair1") / "FAILED.json"
        if read(failed)["unit"] != unit.removesuffix("-repair1"):
            raise ValueError("Original failure does not match")
        spec["inputs"].append(failed)
    return spec


def hash_half(key):
    return hashlib.sha256(str(key).encode("utf-8")).digest()[0] % 2


def fixture():
    assert len({halves.person_half(i) for i in range(50)})==2
    ids = pd.Index(["A09", "B10", "A09", "007"])
    expected = [hashlib.sha256(k.encode("utf-8")).digest()[0] % 2 for k in ids]
    assert list(ids.map(hash_half)) == expected and expected[0] == expected[2]
    return dict(**primary.fixture(),split_by_person=True)


def run(unit,directory,mode):
    if mode!="execute":
        raise ValueError(mode)
    family,member,(need,feeling),parent,_,_=binding(unit)
    frame,signs=primary.daily_source(member,[(need,feeling)])
    frame["shortfall"]=frame[need]*signs.get(need,1)
    panel,spread=primary.dated_panel(frame,"shortfall",feeling)
    ids=panel.index.get_level_values("id")
    if abs(spread-parent["within_feeling_sd"])>1e-10 or len(panel)!=parent["eligible_days"] or ids.nunique()!=parent["people"]:
        raise ValueError("Parent score, roster or eligible days differ")
    grouped=panel.groupby(ids.map(hash_half if member == "0072" else halves.person_half)) if family=="HLF2" else [("all",panel)]
    op=primary.diary.bundle.operator("product")
    readings={}
    for label,part in grouped:
        people=pd.factorize(part.index.get_level_values("id"),sort=True)[0]
        fit=op.run(part.feeling.to_numpy()/spread, part.today.to_numpy(), part.past.to_numpy(),
                   person=people,within=True,B=2000,n_shuffle=2000 if family=="NUL11" else 200,seed=41)
        readings[str(label)]=dict(result=fit,decisions={k:op.verdict(fit,k) for k in primary.KINDS})
    atomic(directory/"execute_SUMMARY.json",dict(unit=unit,need=need,feeling=feeling,readings=readings,within_feeling_sd=spread))


def check(unit,directory):
    path=directory/"execute_SUMMARY.json"
    q=read(path)
    family,member,(need,feeling),parent,_,_=binding(unit)
    if q["unit"]!=unit or (q["need"],q["feeling"])!=(need,feeling):
        raise ValueError("Unexpected pair")
    if set(q["readings"])!=({"0","1"} if family=="HLF2" else {"all"}):
        raise ValueError("Incomplete controls")
    return {path.name:filehash(path)}
