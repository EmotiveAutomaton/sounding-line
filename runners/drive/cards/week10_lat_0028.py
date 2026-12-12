"""LAT1-0028. Bound matched-window support directly from original study days."""
import csv
from pathlib import Path
import statistics

from runners.stage14.common import atomic,filehash,read
from . import week10_lat_crosswalk as reviewed

UNIT = "LAT1-0028"
CROSS = "482064d0decf616e14635bef3da788562b7990da6e13810599f6812f4fba6d68"


def binding():
    root=reviewed.week8_adm2.data_root()
    cross=root/"_handoffs/repo-requests/DC-20261207-W10-LAT1/06-item-coding-and-day-keys/CROSSWALK.json"
    if filehash(cross)!=CROSS:
        raise ValueError("Source crosswalk changed")
    edition=read(cross)["members"]["0028"]
    registry=root/"_registry/REGISTRY.json"
    terms=root/"_registry/REPORTING_R48_INDEX.json"
    held,=[s for s in read(registry)["sources"] if s["slug"]=="openesm-0028"]
    rights,=[s for s in read(terms)["sources"] if s["slug"]=="openesm-0028"]
    if (held["status"],held["path"],rights["r48_class"])!=("held","open/openesm-0028","P"):
        raise ValueError("Source or rights changed")
    folder=(root/held["path"]).resolve()
    receipt=(root/held["source"]).resolve()
    book=(root/edition["catalogue"]["path"]).resolve()
    table=(root/edition["table"]["path"]).resolve()
    for p in (receipt,book,table): p.relative_to(folder)
    original,=[f for f in read(receipt)["local_files"] if f["path"]==edition["table"]["path"]]
    inv=reviewed.diary.INVENTORY/"execute_INVENTORY.json"
    terminal=inv.with_name("COMPLETE.json")
    t=read(terminal)
    if not t["verified"] or t["results"][inv.name]!=filehash(inv):
        raise ValueError("Unverified day inventory")
    entry=read(inv)["0028"]
    if (entry["clock"],entry["table_sha256"],original["sha256"],entry["dictionary_sha256"])!=("day",edition["table"]["sha256"],edition["table"]["sha256"],edition["catalogue"]["sha256"]):
        raise ValueError("Edition or calendar changed")
    if edition["timing"]["shared_occasion_key"]!=["id","day","beep"] or edition["scale"]["explicit_integer_code_set"] is not None:
        raise ValueError("Timing or scale evidence changed")
    pins={table:entry["table_sha256"],book:entry["dictionary_sha256"],cross:CROSS}
    return table,entry,pins,[registry,terms,receipt,inv,terminal,*pins]


def bounds(days):
    spans=[max(v)-min(v)+1 for v in days.values() if v]
    median=statistics.median(spans)
    window=2 if 8<=median<=10 else 7
    possible=[sum(min(v)+window<=d<=max(v)-window for d in v) for v in days.values() if v]
    return dict(median_span=median,maximum_span=max(spans),window=window,people_dated=len(spans),
                people_with_possible_window=sum(n>0 for n in possible),possible_target_days=sum(possible))


def fixture():
    assert bounds({"a":{1,7}})["people_with_possible_window"]==0
    assert bounds({"a":{1,8,15}})["possible_target_days"]==1
    assert bounds({"a":{1,4,8}})["window"]==2
    return dict(gaps_preserved=True,boundary_day_included=True,short_window_tested=True)


def design(unit):
    if unit!=UNIT:raise ValueError(unit)
    _,_,pins,inputs=binding()
    bundle=reviewed.diary.bundle
    return dict(inputs=[*inputs,bundle.gear.AUTHORITY.parent/"LAT1_LAST_FOUR_BINDING.md",Path(reviewed.__file__),
                        Path(reviewed.diary.__file__),Path(reviewed.week8_adm2.__file__)],expected=pins,
                operations=["execute"],peak=1,cap=300,source="Contreras 0028 original study days; matched-window upper bound")


def run(unit,directory,mode):
    if unit!=UNIT or mode!="execute":raise ValueError(unit)
    table,entry,_,_=binding()
    days={}
    undated=0
    with table.open(encoding="utf-8-sig",newline="") as f:
        reader=csv.reader(f,delimiter="\t")
        header=next(reader)
        if any(header.count(k)!=1 for k in ("id","day","beep","others","manage_well","sad")):
            raise ValueError("Original form changed")
        pid,day=header.index("id"),header.index("day")
        for r in reader:
            if r[pid] in ("","NA"):continue
            dates=days.setdefault(r[pid],set())
            if r[day] in ("","NA"):
                undated+=1
                continue
            value=float(r[day])
            if not value.is_integer() or not 0<=value<=9999:
                raise ValueError("Invalid original day")
            dates.add(int(value))
    result=bounds(days)
    if (len(days),result["people_dated"],undated)!=(entry["people"],entry["ordered_people"],entry["unorderable_records"]):
        raise ValueError("Source inventory mismatch")
    atomic(directory/"execute_SUMMARY.json",dict(unit=unit,source_people=len(days),undated=undated,
           wording_bound_pairs=2,numeric_coding_verified=False,**result))


def check(unit,directory):
    path=directory/"execute_SUMMARY.json"
    r=read(path)
    if r["unit"]!=unit or r["numeric_coding_verified"] or not 0<=r["people_with_possible_window"]<=r["people_dated"]:
        raise ValueError("Invalid support bound")
    return {path.name:filehash(path)}
