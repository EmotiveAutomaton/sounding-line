"""Verify speech reader engineering receipts after completion, without opening any corpus.
No publication, acknowledgment, or approval of the human study.
"""
import argparse
from pathlib import Path
import time

from runners.drive.cards import week17 as w, week17_readers as op
from runners.drive.cards.week15 import digest, require
from runners.stage14.common import REPO, freeze, read, filehash, now
from tools import week17_readers as host


def check_paths(proof):
    paths = [op.TESTS,op.LAUNCH,op.SPEC,Path(op.__file__),Path(op.wc.__file__)]
    expected = {p.relative_to(REPO).as_posix():filehash(p) for p in paths}
    require(len(expected)==5 and proof["pins"]==expected and proof["passed"]>=18,
            "Repeat qualification using all distinct paths")
    return {str((REPO/path).resolve()):value for path,value in expected.items()}


def evidence(u):
    d = host.terminal(u)
    item = read(d/"RESERVATION.json")["review"]
    proof = read(w.STATE/"reviews"/item["review"])
    block = w.STATE/"blocks"/read(d/"RESERVATION.json")["block"]
    plan = read(block/"PLAN.json")
    end = read(block/"BLOCK_DONE.json")
    require(end["states"][u]=="complete" and end["block"]==block.name and
            end["plan"]==filehash(block/"PLAN.json"),"Wait for reconciled block")
    key = plan["approval"]
    require(len(key)==64 and all(c in "0123456789abcdef" for c in key),"Approval")
    approved = read(op.ROOT/(key+".json"))
    require(digest(approved)==key and approved["items"]==plan["items"] and item in plan["items"]
            and approved["owner"]==read(w.STATE/"T0.json")["owner"] and not approved["outcome_access"],
            "Mismatched plan")
    verified = read(op.ROOT/("verified-"+key+".json"))
    require(verified["approval"]==key and all(proof["pins"].get(p)==sha
            for p,sha in check_paths(verified).items()),"Different review")
    start = read(d/"START.json")
    require(start["review"]==item and start["threads"]==1 and start["gear"]==2 and
            start["reservation_sha256"]==filehash(d/"RESERVATION.json") and
            all(n==1 for _,n in read(d/"THREADS.json")["pools"]),"Thread or allocation drift")
    rows = read(d/"RESULT.json")["rows"]
    for row in rows:
        require(read(d/("cell-"+row["reader"]+".json"))==
                dict(unit=u,review=item["hash"],check=row),"Replay drift")
    return dict(unit=u,terminal=filehash(d/"COMPLETE.json"),block=block.name,approval=key,
                cpu_seconds=read(d/"COST.json")["cpu_seconds"],
                bytes_reserved=sum(2*r.get("bytes_reserved",0) for r in rows),
                outcome_access=False,release=False)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--record",action="store_true")
    parser.add_argument("units",nargs="*")
    args = parser.parse_args()
    units = args.units or op.UNITS
    require(set(units)<=set(op.UNITS) and len(units)==len(set(units)),"Unit")
    results = [evidence(u) for u in units]
    for item in results:
        if args.record:
            freeze(op.ROOT/"filed"/(item["unit"]+".json"),item)
        print(item["unit"],item["block"],item["cpu_seconds"],"CPU seconds")


if __name__=="__main__":
    try:
        main()
    finally:
        freeze(w.STATE/"overhead"/(str(time.time_ns())+".json"),
               dict(at=now(),kind="speech reader review",cpu_seconds=time.process_time()))
