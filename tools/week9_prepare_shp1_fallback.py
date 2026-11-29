"""Rehearse the previously registered short field list through the original disclosure checks."""
import csv
import os
from pathlib import Path
from runpy import run_path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import week9_prepare_shp1 as original
from runners.stage14.common import filehash, freeze, read


def prepare():
    tool, gear, package = original.tool, original.gear, original.package
    base, prior = original.prior.parent, original.prior
    binding = gear.AUTHORITY.with_name("SHP1_BINDING.json")
    old = tool.STATE / "reviews" / (original.UNIT + ".json")
    review = read(old)
    if review["pins"][str(binding)] != filehash(binding):
        raise ValueError("Original short list changed")
    stop = gear.ROOT / original.UNIT / "FAILED.json"
    exitfile = tool.STATE / "block-1" / (original.UNIT + ".exit.json")
    if read(stop)["reason"] != "Sealed exit 4" or read(exitfile)["native"] != 12:
        raise ValueError("Unexpected original disposition")
    sys.path.insert(0,str(base.NATIVE))
    import pyreadstat
    receipt = Path(read(ROOT / ".agent-state/data_collection_root.json")["root"]) / "_handoffs/repo-requests/DC-20261124-02/SLD2_SOURCE.json"
    source = read(receipt)
    if source["slug"] != review["source"] or source["requested_access"] != "read-only":
        raise ValueError("Three-survey source mismatch")
    files = [(Path(f["mount_path"]).name,f["bytes"],f["sha256"]) for f in sorted(source["local_files"],key=lambda f:f["wave"])]
    # The short list was fixed before the first run. No choice uses the withheld result.
    fields = {w:[v["fallback"]] for w,v in read(binding)["waves"].items()}
    p2 = base.week7_gear.ROOT / "SLD2-marital-role-20261124/gated-return/purpose.csv"
    p5 = base.gear.ROOT / "SLD5-loss-comparison/gated-return/purpose.csv"
    for path in (p2,p5):
        if review["pins"][str(path)] != filehash(path):
            raise ValueError("Historical disclosure evidence differs")
    cfg = dict(files=files, known=prior.counts(p2,True), loss_counts=prior.counts(p5,False), fields=fields)
    test = run_path(str(base.TEST))
    frames, known = test["panels"]()
    _,_,_,late = test["study"].membership(frames,known)
    made = cfg | dict(files=[],known=known,loss_counts={"1":known["1-1"],"2":known["2-1"],"3":known["3-1"],"4":len(late)})
    node = package.LIB / "week9_shp1.py"
    modules = [*base.MODULES,node,package.LIB / "r48_forms.py"]
    proof = tool.STATE / "fixtures/SHP1-registered-fallback.json"
    with TemporaryDirectory(dir=proof.parent) as temp:
        root = Path(temp)
        data, out = root/"data", root/"out"
        data.mkdir()
        out.mkdir()
        for i, ((name,_,_), frame) in enumerate(zip(files,frames,strict=True), 1):
            for k in fields[str(i)][0]:
                if k not in frame:
                    frame[k] = 3.
            sav = data/name
            pyreadstat.write_sav(frame.reset_index().astype(float),str(sav))
            made["files"].append((name,sav.stat().st_size,filehash(sav)))
        script = root/"run.py"
        script.write_bytes(package.package(node,modules,made,original.CAP,fixture=True))
        subprocess.run([sys.executable,"-B",str(script),str(data),str(out)],check=True,
                       env=dict(os.environ,PYTHONPATH=str(base.NATIVE)))
        tool.gate(out)
        with (out/"rosters.csv").open(newline="") as stream:
            rows = list(csv.DictReader(stream))
        if [(int(r["wave"]),int(r["n"])) for r in rows] != [(i,len(frames[0])) for i in range(1,5)]:
            raise ValueError("Constructed short-list rosters differ")
        freeze(proof,dict(forms=["fine","coarse","summary"],distinct_people_checked=True,
            verified_table=filehash(out/"rosters.csv"),registered_fields=filehash(binding),
            original_rehearsal=review["fixture_sha256"],installed_gate_passed=True))
    unit = "SHP1-registered-short-list"
    inputs = [binding,gear.AUTHORITY.with_name("SHP1.md"),old,stop,exitfile,Path(__file__),Path(prior.__file__),
              Path(base.__file__),base.TEST,receipt,p2,p5,package.RELEASE,package.SUPPORT,Path(package.__file__),*modules]
    print(unit,tool.admit(unit,"SHP1",source["slug"],original.CAP,["rosters.csv"],
                          package.package(node,modules,cfg,original.CAP),proof,inputs))


if __name__ == "__main__":
    prepare()
