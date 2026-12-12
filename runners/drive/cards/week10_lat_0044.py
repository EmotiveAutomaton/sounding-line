"""Review UTC study days and original repeated-form content for LAT1 member 0044."""
import csv
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from runners.stage14.common import atomic, read, filehash
from . import week10_lat_0028 as prior

EVIDENCE = "7e0790372edbb5baafcd82fcbcc7461ccecbc9dae4ef54c7ea637b7465911337"
FEELINGS = {"happy","proud","content","excited","relaxed","ashamed","nervous","hostile","sad","angry"}
BEHAVIOR = {"interaction","dom_sub_you","warm_cold_you"}
CLOCK = {"id","day","beep","begin_day_ema","begin_time_ema","finish_day_ema","finish_time_ema","duration_ema"}


def binding():
    root = prior.reviewed.week8_adm2.data_root()
    folder = root / "_handoffs/repo-requests/DC-20261207-W10-LAT1"
    cross = folder / "06-item-coding-and-day-keys/CROSSWALK.json"
    evidence = folder / "07-0044-date-qualification/EVIDENCE.json"
    assert filehash(cross) == prior.CROSS and filehash(evidence) == EVIDENCE
    e = read(cross)["members"]["0044"]
    table, book = (root / e[k]["path"] for k in ("table","catalogue"))
    pins = {table:e["table"]["sha256"], book:e["catalogue"]["sha256"], cross:prior.CROSS, evidence:EVIDENCE}
    rights = root / "_registry/REPORTING_R48_INDEX.json"
    reg = root / "_registry/REGISTRY.json"
    entry, = (x for x in read(reg)["sources"] if x["slug"]=="openesm-0044")
    terms, = (x for x in read(rights)["sources"] if x["slug"]=="openesm-0044")
    if entry["status"]!="held" or terms["r48_class"]!="P":
        raise ValueError("Edition or terms changed")
    inv = prior.reviewed.diary.INVENTORY/"execute_INVENTORY.json"
    term = inv.with_name("COMPLETE.json")
    if not read(term)["verified"] or read(term)["results"][inv.name]!=filehash(inv):
        raise ValueError("Prior inventory changed")
    return table, book, inv, pins, [*pins, inv, term, rights, reg, root/entry["source"], Path(prior.__file__)]


def design(unit):
    if unit!="LAT1-0044-utc": raise ValueError(unit)
    _,_,_,pins,inputs = binding()
    return dict(source="Mostajabi and Wright, openESM 0044, edition 2.0.0; UTC day and repeated-form review",
                expected=pins,inputs=inputs,operations=["execute"],peak=1,cap=300)


def elapsed(dates):
    first = min(dates)
    return sorted({1+(d-first).days for d in dates})


def fixture():
    dates = [datetime(2020,1,31).date(),datetime(2020,2,2).date()]
    assert elapsed(dates[::-1]+dates)==[1,3]
    return dict(missed_day_preserved=True,within_day_duplicates_collapsed=True)


def run(unit,directory,mode):
    table,book,inv,_,_ = binding()
    items = {x["name"] for x in read(book)["features"] if x.get("assessment_type") in ("ESM","Daily","Evening","Morning","Event")}
    if items!=FEELINGS|BEHAVIOR|CLOCK or any(role[0]=="need" for x in read(inv)["0044"]["fields"] for role in x["registered_roles"]):
        raise ValueError("Repeated-form or registered families changed")
    by_person=defaultdict(set)
    count=0
    with table.open(encoding="utf-8-sig",newline="") as stream:
        for row in csv.DictReader(stream,delimiter="\t"):
            start,finish=(datetime.strptime(row[k],"%Y-%m-%dT%H:%M:%SZ") for k in ("begin_time_ema","finish_time_ema"))
            if finish<start or row["id"] in ("","NA") or row["begin_day_ema"]!="NA":
                raise ValueError("Qualified source changed")
            by_person[row["id"]].add(start.date())
            count+=1
    days=[elapsed(v) for v in by_person.values()]
    gaps=sum(len(v)<v[-1] for v in days)
    if (count,len(days),gaps)!=(8768,396,62):
        raise ValueError("Independent UTC reconstruction differs from receipt")
    atomic(directory/"execute_SUMMARY.json",dict(unit=unit,records=count,people=len(days),gaps=gaps,
           distinct_utc_person_days=sum(map(len,days)),feelings=len(FEELINGS),behavior_fields=len(BEHAVIOR),
           registered_pairs=0,reason="Interaction occurrence, dominance and warmth describe behavior. No separate need satisfaction or shortfall rating was recorded."))


def check(unit,directory):
    p=directory/"execute_SUMMARY.json"
    v=read(p)
    if v["unit"]!=unit or v["registered_pairs"]!=0 or v["people"]!=396:raise ValueError("Incomplete source review")
    return {p.name:filehash(p)}
