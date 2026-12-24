"""Metered preflight for the speech readers, with no human outcome access.
DESIGN CHECK (2026-12-23)
Lessons read: LESSONS sections 2 to 5 and CONTROLS sections 1 and 6.
Gates, null/alternative/direction: under the null and the alternative, broken
timing can bias contrasts in either direction. Check joins without outcomes.
Verdict bands per arm, exhaustive: accept exact reader agreement for review,
hold malformed inputs or mismatches. No scientific reading.
"""
import argparse
from hashlib import sha256
import math
import os
from pathlib import Path
import subprocess
import sys
import time

from runners.drive.cards import week17 as w, week17_readers as op
from runners.drive.cards.week15 import digest, require
from runners.stage14.common import REPO, atomic, filehash, freeze, now, read
from runners.stage9.process_identity import native_identity, is_same_live_process
from tools import week17_block as b

q = b.q
CMD = [sys.executable,"-B","-m","tools.week17_readers"]


def register():
    for u in op.UNITS:
        b.UNITS[u] = ("readers",list(w.BINDS),1.0,400)


def machine():
    require(os.name=="nt" and (w.STATE/"T0.json").is_file(),"W only")
    return sha256(os.environ["COMPUTERNAME"].casefold().encode()).hexdigest()


def terminal(u):
    ds = [p.parent for p in w.RAW.glob(u+"*/COMPLETE.json")
          if p.parent.name==u or p.parent.name.removeprefix(u+"-repair").isdigit()]
    require(len(ds)==1,"Missing or duplicate qualification")
    d = ds[0]
    record = read(d/"COMPLETE.json")
    reservation = read(d/"RESERVATION.json")
    item = reservation["review"]
    require(record["verified"] and record["unit"]==u==item["unit"] and item["attempt"]==d.name
            and not (d/"FAILED.json").exists() and record["review"]==item["hash"]
            and filehash(w.STATE/"reviews"/item["review"])==item["hash"],"Identity")
    for name in ("CHECKS","COST","RESULT"):
        require(filehash(d/(name+".json"))==record[name.lower()+"_sha256"],"Terminal changed")
    cost = read(d/"COST.json")
    checks = read(d/"CHECKS.json")
    require(cost["reservation_sha256"]==filehash(d/"RESERVATION.json") and
            cost["usage_sha256"]==filehash(d/"EXECUTE_JOB_USAGE.json") and
            cost["cpu_seconds"]==read(d/"EXECUTE_JOB_USAGE.json")["cpu_seconds"],"Cost mismatch")
    require(checks["replayed"] and checks["files"] and checks["files"]==
            {p.name:filehash(p) for p in d.glob("cell-*.json")},"Verification mismatch")
    validate_rows(u,read(d/"RESULT.json"))
    return d


def validate_rows(u,result):
    names = op.ARMS[u.removeprefix(op.PREFIX)]
    require(result["unit"]==u and result["sample"]==len(names) and result["release"] is False and
            [x["reader"] for x in result["rows"]]==names and
            all(x["matched"] is True for x in result["rows"]),"Unexpected output")
    for row in result["rows"]:
        allowed = {"reader","matched"}
        if row["reader"]=="clock":
            allowed.add("bytes_reserved")
            require(0<2*row["bytes_reserved"]<=op.wc.sealed.MAX_READ_BYTES,"Read budget")
        require(set(row)==allowed,"Unexpected data in a reader receipt")


def prepare():
    custody = read(op.ROOT/"custody.json")
    require(machine()==custody["machine"] and custody["owner"]==read(w.STATE/"T0.json")["owner"],
            "Review on home workstation")
    tests = read(op.ROOT/"qualification.json")
    require(tests["passed"] and tests["pins"]=={p.name:filehash(p) for p in
            [op.TESTS,op.LAUNCH,op.SPEC,Path(op.__file__),Path(op.wc.__file__)]},"Repeat fixture")
    items = []
    for u in op.UNITS:
        if list(w.RAW.glob(u+"*/COMPLETE.json")):
            terminal(u)
            continue
        item = b.review(u)
        b.validate(item)
        items.append(item)
    require(items and q.width()==5 and not q.stopped() and not (w.STATE/"STOP").exists(),"No admission")
    plan = dict(items=items,owner=custody["owner"],test=filehash(op.ROOT/"qualification.json"),
                gear=2,threads=1,cap=None,deadline=None,stop_ladder=None,outcome_access=False)
    key = digest(plan)
    freeze(op.ROOT/(key+".json"),plan)
    print("Qualified",key,len(items),flush=True)
    return key,items


def execute(item):
    u = item["unit"]
    d = w.RAW/item["attempt"]
    with b.claim(item,d):
        issue = None
        try:
            with q.K.measured_child(d,"execute",CMD+["--child",u,d.name]) as child:
                ident = native_identity(child.pid)
                freeze(d/"CHILD.json",dict(native=ident,at=now()))
                while child.poll() is None:
                    b.floor()
                    require(not q.stopped() and not (w.STATE/"STOP").exists(),"Operator stop")
                    cpu = q.K.job_cpu(child)
                    if cpu>10*b.UNITS[u][3] and not (d/"FORECAST.json").exists():
                        freeze(d/"FORECAST.json",dict(at=now(),cpu=cpu,forecast=b.UNITS[u][3]))
                    atomic(d/"PROGRESS.json",dict(native=ident,at=now(),cpu_seconds=cpu))
                    time.sleep(1)
                require(child.poll()==0,"Native reader exit "+str(child.poll()))
            b.floor()
            b.validate(item)
            checks = read(d/"CHECKS.json")
            require(checks["replayed"] and checks["files"] and checks["files"]==
                    {p.name:filehash(p) for p in d.glob("cell-*.json")},"Checkpoints")
            require(sum(p.stat().st_size for p in d.iterdir() if p.is_file())<2**30,"Output size")
            validate_rows(u,read(d/"RESULT.json"))
        except Exception as exc:
            issue = str(exc)
        cpu = read(d/"EXECUTE_JOB_USAGE.json")["cpu_seconds"]
        require(math.isfinite(cpu) and cpu>=0,"Charge")
        freeze(d/"COST.json",dict(cpu_seconds=cpu,at=now(),usage_sha256=filehash(d/"EXECUTE_JOB_USAGE.json"),
                                   reservation_sha256=filehash(d/"RESERVATION.json")))
        term = dict(unit=u,at=now(),review=item["hash"],cost_sha256=filehash(d/"COST.json"))
        if issue is not None:
            freeze(d/"FAILED.json",dict(term,reason=issue))
            return False
        freeze(d/"COMPLETE.json",dict(term,verified=True,result_sha256=filehash(d/"RESULT.json"),
                                      checks_sha256=filehash(d/"CHECKS.json")))
        return True


def launch(key):
    approval,items = prepare()
    require(approval==key,"Review changed")
    owner = native_identity()
    folder = w.STATE/"blocks"/str(time.time_ns())
    handoff = w.poll()
    with q.K.admission_lock(q.R.OLD_SLOTS):
        require(not q.stopped() and not (w.STATE/"STOP").exists() and q.width()==5,"Recheck live gear")
        require(not any((w.RAW/i["attempt"]).exists() for i in items),"Duplicate attempt")
        freeze(folder/"PLAN.json",dict(at=now(),approval=approval,items=items,owner=owner,
            planned=q.width(),handoff=handoff,design=filehash(op.SPEC),parent=b.HEAD))
        b.watch_paths(folder,items)
        for item in items:
            path = w.RAW/item["attempt"]
            path.mkdir(exist_ok=False)
            freeze(path/"RESERVATION.json",dict(unit=item["unit"],campaign="W17",block=folder.name,
                   review=item,at=now(),stage="queue",threads=1,cap=None,deadline=None))
    states = {i["unit"]:"ready" for i in items}
    jobs = {}
    print("Admitted",folder.name,owner["pid"],flush=True)
    def update():
        atomic(folder/"STATUS.json",dict(native=owner,at=now(),states=states))
    update()
    for item in items:
        u = item["unit"]
        try:
            with (folder/(u+".log")).open("xb") as log:
                jobs[u] = (subprocess.Popen(CMD+["--worker",folder.name,item["attempt"]],cwd=REPO,
                    stdout=log,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,
                    creationflags=subprocess.CREATE_NO_WINDOW),w.RAW/item["attempt"])
        except OSError as exc:
            states[u] = "held"
            freeze(folder/(u+"-hold.json"),dict(at=now(),error=type(exc).__name__))
    while jobs:
        for u,(proc,d) in list(jobs.items()):
            if proc.poll() is None:
                if (d/"START.json").exists():
                    states[u] = "running"
                continue
            if proc.returncode==0 and (d/"COMPLETE.json").exists():
                states[u] = "complete"
            elif (d/"FAILED.json").exists():
                states[u] = "failed"
            else:
                states[u] = "held"
                freeze(folder/(u+"-hold.json"),dict(at=now(),code=proc.returncode))
            del jobs[u]
        update()
        if jobs:
            time.sleep(2)
    freeze(folder/"BLOCK_DONE.json",dict(block=folder.name,states=states,at=now(),
                                          plan=filehash(folder/"PLAN.json")))


def main():
    ap = argparse.ArgumentParser()
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--verify",action="store_true")
    group.add_argument("--arm")
    group.add_argument("--worker",nargs=2)
    group.add_argument("--child",nargs=2)
    args = ap.parse_args()
    q.apply_profile()
    os.environ.update(OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1",NUMEXPR_NUM_THREADS="1",
                      OMP_NUM_THREADS="1",CUDA_VISIBLE_DEVICES="")
    register()
    if args.verify:
        prepare()
    elif args.arm:
        launch(args.arm)
    else:
        key,name = args.worker or args.child
        require(name==Path(name).name,"Invalid path")
        d = w.RAW/name
        res = read(d/"RESERVATION.json")
        require(res["block"].isdigit(),"Block")
        plan = read(w.STATE/"blocks"/res["block"]/"PLAN.json")
        item = res["review"]
        require(item in plan["items"] and item["unit"] in op.UNITS and item["attempt"]==name and
                is_same_live_process(plan["owner"]),"Unowned reader")
        if args.worker:
            require(key==res["block"],"Block identity")
            if not execute(item):
                raise SystemExit(1)
        else:
            require(key==item["unit"],"Reader identity")
            b.child(key,d)


if __name__=="__main__":
    try:
        main()
    finally:
        if "--child" not in sys.argv:
            freeze(w.STATE/"overhead"/(str(time.time_ns())+".json"),
                   dict(at=now(),kind="reader readiness and supervision",cpu_seconds=time.process_time()))
