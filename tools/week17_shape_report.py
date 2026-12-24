"""Reconcile the complete synthetic PERSON banks for one additional report.
No partial estimates. This tool writes local report inputs only on explicit request.
"""
from collections import defaultdict
import argparse
import csv
import hashlib
import io
import math
from pathlib import Path
import time

from runners.drive.cards import week17 as w, week17_shape as shape
from runners.drive.cards.week15 import require, digest
from runners.stage14.common import REPO, read, filehash, now, freeze
from tools import r48_reports as rr
from tools.week11_reports import field, save
from tools.week17_reports import proof

BASE = "PERSON-1-cal"
KEY = shape.UNIT
OUTPUT = w.PUB/(KEY[4:]+".json")
WORLDS = [("domains",0),("halo",0),("small",.12),("medium",.22),("large",.35)]


def audit(counts, checks):
    """Evaluate the registered decisions independently for each estimator."""
    flags = {}
    require(set(counts)==set(checks)==set(shape.FIELDS),"Missing component")
    for name,series in counts.items():
        require(len(series)==5 and all(type(x) is int and 0<=x<=200 for x in series),
                "Require five complete counts")
        a,b,c,d,e = series
        passed = dict(nulls=a<=12 and b<=10, pooled=a+b<=20, ordered=c<=d<=e, recovery=d>=165)
        require(checks[name]==dict(checks=passed,passed=all(passed.values())),"Gate mismatch")
        flags[name] = [k for k,v in passed.items() if not v]
    return flags


def parent_counts(d, original, token):
    require(original["unit"]=="W17-"+BASE and original["sample"]==1000 and
            len(original["rows"])==5 and len(list(d.glob("cell-*.json")))==105,"Parent count")
    counts = defaultdict(list)
    for (world,dose),row in zip(WORLDS,original["rows"]):
        require((row["world"],row["dose"],row["panels"])==(world,dose,200),"Parent world")
        values = []
        for start in [0,1,*range(10,200,10)]:
            data = read(d/f"cell-{world}-{start:03d}.json")
            require((data["unit"],data["token"],data["label"],data["dose"],data["start"])==
                    (original["unit"],token,world,dose,len(values)) and
                    data["simulation_sha256"]==digest(data["tests"]) and
                    len(data["tests"])==(1 if not start else 9 if start==1 else 10),"Parent checkpoint")
            values.extend(data["tests"])
        require(len(values)==200,"Parent panels")
        for k in shape.FIELDS:
            sample = [p["call" if k=="joint" else k+"_call"] for p in values]
            require(all(type(v) in (int,bool) and v in (0,1) for v in sample),"Parent call")
            hits = sum(sample)
            reported = (row["calls"] if k=="joint" else row["diagnostics"][k+"_call"]["mean"]*200)
            require(abs(hits-reported)<1.e-9,"Parent counts disagree")
            counts[k].append(hits)
    return dict(counts)


def joined_counts(cells, result):
    expected = {(label,dose,i) for label,dose in WORLDS for i in range(200)}
    require(len(cells)==len(expected)==result["sample"] and result["unit"]==KEY and
            len(result["rows"])==5,"Shape coverage")
    counts = {f:[0]*5 for f in shape.FIELDS}
    for rec in cells:
        task = rec["world"],rec["dose"],rec["index"]
        require(task in expected,"Duplicate or incorrect panel")
        expected.remove(task)
        j = WORLDS.index(task[:2])
        for k in counts:
            gain = rec["result"][k]
            low = rec["result"][k+"_lower"]
            require(math.isfinite(gain) and math.isfinite(low),"Nonfinite diagnostic")
            counts[k][j] += int(gain>=.005 and low>0)
    for i,row in enumerate(result["rows"]):
        require((row["world"],row["dose"],row["panels"])==(*WORLDS[i],200) and
                row["calls"]=={k:c[i] for k,c in counts.items()},"Shape counts disagree")
    return counts


def verified():
    # Require every terminal before loading even the first bank's diagnostics.
    parent = w.completed(BASE)
    d = shape.terminal(KEY)
    parts = [shape.terminal(u) for u in shape.PARTS]
    for folder in [d,*parts]:
        require(all(t==1 for _,t in read(folder/"THREADS.json")["pools"]),"Thread profile")
        require(read(folder/"START.json")["threads"]==1,"Profile mismatch")
    link = read(d/"cell-join.json")
    item = read(d/"COMPLETE.json")
    result = read(d/"RESULT.json")
    parts_sha = [filehash(p/"COMPLETE.json") for p in parts]
    require(link["unit"]==KEY and link["token"]==item["review"] and
            result["parts"]==link["parts"]==parts_sha,"Join receipt")
    cells = []
    for j,p in enumerate(parts):
        token = read(p/"COMPLETE.json")["review"]
        tasks = shape.schedule(j)
        require(len(tasks)==len(list(p.glob("cell-*.json")))==[334,333,333][j],"Partition size")
        cells.extend(shape.read_cell(p,shape.PARTS[j],token,t) for t in tasks)
    require(digest(cells)==link["panels"],"Join checksum")
    base_proof,original = proof(BASE)
    baseline = parent_counts(parent,original,base_proof["review"])
    uneven = joined_counts(cells,result)
    old = audit(baseline,original["decision"]["checks"])
    new = audit(uneven,result["checks"])
    require(original["decision"]["passed"]==all(not v for v in old.values()),"Parent gate")
    costs = [read(p/"COST.json")["cpu_seconds"] for p in [*parts,d]]
    require(all(math.isfinite(x) and x>=0 for x in costs),"Charge")
    return dict(scope="synthetic",completed=item["at"],review=item["review"],
        terminal_sha256=filehash(d/"COMPLETE.json"),cpu_seconds=sum(costs),
        checkpoints=len(cells),parts=parts_sha,parent=base_proof["terminal_sha256"],
        original=baseline,uneven=uneven,original_misses=old,uneven_misses=new)


def render(data):
    rows = []
    notes = []
    labels = {"pooled":"pooled null", "nulls":"individual null", "ordered":"dose order",
              "recovery":"middle-dose recovery"}
    for k in ("joint","transfer","diary"):
        def status(key):
            problems = data[key][k]
            return "missed "+", ".join(labels[t] for t in problems) if problems else "passed"
        notes.append(k.capitalize()+" originally "+status("original_misses")+
                     " and "+status("uneven_misses")+" with unequal lengths.")
        for j,(world,dose) in enumerate(WORLDS):
            name = (world+" null" if not dose else str(dose)+" SD plant")
            for key,layout in (("original","61,957 prompts"),("uneven","50,215 prompts")):
                rows.append(field(f"{k} · {name} · {layout} · calls", data[key][k][j],
                                  200,kind="control",unit="panels"))
    changed = [k for k in shape.FIELDS if bool(data["original_misses"][k])!=bool(data["uneven_misses"][k])]
    question = "Does the trait calibration decision survive the smaller, uneven diary?"
    wording = " ".join(notes)
    if all(data[key][k]==["recovery"] for k in shape.FIELDS for key in ("original_misses","uneven_misses")):
        def middle(k):
            return f"{data['original'][k][3]} and {data['uneven'][k][3]}"
        wording = ("Both banks missed the recovery requirement on all three measures. "
                   "At 0.22 SD, comparing the original and uneven diaries in that order, "
                   f"transfer detected {middle('transfer')} splits per 200 panels, "
                   f"diary detected {middle('diary')} and the joint check detected {middle('joint')}. "
                   "Both banks met the false-call limits and preserved dose ordering.")
    if changed:
        wording += " Withhold interpretation of the changed components."
    spec = dict(week=17,question=question,short=question,record=OUTPUT.relative_to(REPO).as_posix(),
        prediction="Allow at most 12 domain and 10 halo false calls, 20 pooled, nondecreasing recovery and at least 165 calls at .22 SD per component.",
        source="Two independently seeded synthetic banks. The second uses the distribution of eligible diary lengths.",
        sample="Each bank contains 200 panels in each of five conditions. Each panel represents 706 survey participants and 1,645 diarists.",
        method="Compare transfer, diary and joint detection counts with 2,000 whole-person draws per panel. A detection requires a gain of at least .005 nats and a positive lower bound.",
        verdict="Sensitivity changed a decision" if changed else "Sensitivity decisions unchanged",
        basis=wording,limit="Size and imbalance change together. Simulation noise can also change a decision. This check cannot rescue a failed gate or establish a human effect.",
        headline="transfer · 0.22 SD plant · 50,215 prompts · calls",status="Simulation only",
        withheld="Only simulation totals appear here. The observed length distribution stays local.",
        **{"class":"P"})
    buf = io.StringIO()
    writer = csv.DictWriter(buf,fieldnames=rr.FIELDS,lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    body = buf.getvalue().encode("utf8")
    return spec,body,dict(data,table_sha256=hashlib.sha256(body).hexdigest())


def prepare():
    spec,body,record = render(verified())
    specs = read(rr.SPECS)
    path = rr.OUT/(KEY+".csv")
    require(not path.exists() or path.read_bytes()==body,"Table changed")
    require(not OUTPUT.exists() or read(OUTPUT)==record,"Aggregate changed")
    require(KEY not in specs or specs[KEY]==spec,"Report changed")
    if not path.exists():
        path.write_bytes(body)
    save(OUTPUT,record)
    save(rr.SPECS,dict(specs,**{KEY:spec}))


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--prepare",action="store_true")
    try:
        if parser.parse_args().prepare:
            prepare()
        else:
            verified()
    finally:
        freeze(w.STATE/"overhead"/(str(time.time_ns())+".json"),
               dict(at=now(),kind="complete shape comparison audit",cpu_seconds=time.process_time()))
