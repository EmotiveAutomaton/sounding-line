"""Build ATL4's aggregate shelf tables only after every diary has a verified replay."""
import argparse
from collections import Counter, defaultdict
import csv
from pathlib import Path
import re
from statistics import median
import sys

from scipy.stats import false_discovery_control

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from runners.drive.cards import week9_atl4 as atlas
from runners.stage14.common import filehash, read
from tools import week9_queue as queue
from tools.week9_set10_reports import PUBLIC, save_csv, save_json


def mark(cells):
    # Correlated outcomes, shared people and shared predictors make independence
    # inappropriate. One Benjamini–Yekutieli family across the entire shelf.
    eligible = [c for c in cells if c["p"] is not None and not c["floor_only"]]
    if eligible:
        adjusted = false_discovery_control([c["p"] for c in eligible], method="by")
        for c, q in zip(eligible,adjusted,strict=True):
            c.update(q=float(q), fdr_mark=bool(q <= .10))


def fixture():
    cells = [dict(p=.00001,floor_only=False),dict(p=.9,floor_only=False),
             dict(p=.00001,floor_only=True),dict(p=None,floor_only=False)]
    mark(cells)
    assert cells[0]["fdr_mark"] and not cells[1]["fdr_mark"]
    assert all("q" not in c for c in cells[2:])


def build(block):
    plan = read(queue.STATE/f"block-{block}/plan.json")
    with atlas.CATALOG.open(encoding="utf8",newline="") as f:
        roles = defaultdict(set)
        for row in csv.DictReader(f):
            roles[row["diary"]].update(re.findall(r"(?:^|, )(feeling|event|need) \(", row["registered_roles"]))
    commissioned = {m for m,r in roles.items() if "feeling" in r and r.intersection({"event","need"})}
    units = {i["unit"].removeprefix(atlas.PREFIX):i for i in plan["units"] if i["unit"].startswith(atlas.PREFIX)}
    if units.keys() != commissioned:
        raise ValueError("The block does not contain the entire registered diary shelf")
    receipts, reasons, cells = {}, Counter(), []
    for member,item in units.items():
        d = queue.gear.ROOT/item["unit"]
        end = read(d/"COMPLETE.json")
        if not end["verified"] or end["unit"] != item["unit"] or end["card"] != "ATL4":
            raise ValueError("Diary did not complete its own replay")
        if end["review_sha256"] != item["review_sha256"] or filehash(ROOT/item["review"]) != end["review_sha256"] or filehash(d/"LOCAL_REVIEW.json") != end["review_sha256"]:
            raise ValueError("Diary review changed")
        hashes = {k:filehash(d/k) for k in ("execute_SUMMARY.json","verify_SUMMARY.json")}
        cost = read(d/"COST.json")
        if (end["results"] != hashes or len(set(hashes.values())) != 1
                or cost["reservation_sha256"] != filehash(d/"RESERVATION.json")
                or cost["charged_cpu_seconds"] != sum(read(p)["cpu_seconds"] for p in d.glob("*_JOB_USAGE.json"))):
            raise ValueError("Diary replay or metering differs")
        receipts[member] = dict(review=end["review_sha256"],terminal=filehash(d/"COMPLETE.json"),
                                cost=filehash(d/"COST.json"),outputs=hashes)
        result = read(d/"execute_SUMMARY.json")["readings"]
        if "cells" not in result:
            reasons[result["status"]] += 1
        for pair,c in result.get("cells",{}).items():
            if "void" in c:
                reasons[c["void"]] += 1
                continue
            names = re.findall(r"(?:^|, )feeling \(([^)]+)\)",c["feeling_family"])
            # Keep multiple registered labels together. Each physical pair counts once.
            cells.append(dict(member=member,pair=pair,feeling=" / ".join(names),
                              days=c["days_per_person_median"],floor_only=c["plain_description_only"],
                              floor_share=c["floor_share"],n=c["counts"]["n_people"],repeat_n=c["counts"]["n_repeat"],
                              heldout_n=c["counts"]["n_heldout"],level=(c["level"] or {}).get("repeat_sb"),
                              slope=(c["slope"] or {}).get("repeat_sb"),heldout=c["heldout"]["d"],
                              p=c["slope_repeat_p"],q=None,fdr_mark=None))
    mark(cells)
    groups = defaultdict(list)
    for c in cells:
        for grouping,label in (("registered feeling",c["feeling"]),("median observed days",str(c["days"]))):
            groups[grouping,label,c["floor_only"]].append(c)
    grouped = []
    for (group,label,floor_only),rows in sorted(groups.items()):
        row = dict(group=group,label=label,plain_description_only=floor_only,cells=len(rows),
                   diaries=len({r["member"] for r in rows}),fdr_tested=sum(r["q"] is not None for r in rows),
                   fdr_marked=sum(bool(r["fdr_mark"]) for r in rows))
        # Equal weight per diary after taking the median of that diary's cells.
        for k in ("level","slope","heldout"):
            by = defaultdict(list)
            for r in rows:
                if r[k] is not None:
                    by[r["member"]].append(r[k])
            row[k+"_median"] = median(median(v) for v in by.values()) if by else None
            row[k+"_diaries"] = len(by)
        grouped.append(row)
    if not cells or not grouped:
        raise ValueError("No reportable atlas cells")
    save_csv(PUBLIC/"ATL4-shelf-cells.csv",list(cells[0]),cells)
    save_csv(PUBLIC/"ATL4-shelf-groups.csv",list(grouped[0]),grouped)
    save_json(PUBLIC/"ATL4-shelf-coverage.json",dict(receipts=receipts,registered_diaries=len(roles),
        no_registered_pairs=sorted(roles.keys()-commissioned),void_reasons=reasons,
        family="One-sided positive slope rank repeat across odd and even days, 2,000 whole-person permutations. BY q <= 0.10 across all eligible slope repeats.",
        grouping="Equal diary weight. Each group is a descriptive median without a pooled confidence interval."))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--block",type=int)
    args = parser.parse_args()
    fixture()
    if args.block is not None:
        build(args.block)
